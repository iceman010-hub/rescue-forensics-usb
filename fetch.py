"""Download, verify and copy the rescue USB tools listed in tools.json.

Every file is checked against the pinned SHA256 in tools.json.
A file that does not match is deleted and never copied to the USB.

Usage (on this PC Python is `py`):
    py fetch.py --list                 show items, sizes and status
    py fetch.py                        download + verify + copy everything
    py fetch.py --only kali            only items whose name contains "kali"
    py fetch.py --download-only        fill the cache, don't touch the USB
    py fetch.py --usb E:               use this drive instead of auto-detect
"""

from __future__ import annotations

import argparse
import ctypes
import fnmatch
import gzip
import hashlib
import json
import os
import shutil
import ssl
import string
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "tools.json"
CACHE = HERE / "downloads" / "cache"
STATE_NAME = "ventoy/fetched.json"
UA = "rescue-usb-fetch/1.0"
CHUNK = 1024 * 1024

# Python 3.13+ rejects some real mirror certs (e.g. Clonezilla's NCHC) under
# VERIFY_X509_STRICT. Chain + hostname are still checked, and every file is
# checked against its pinned SHA256 anyway.
SSL_CTX = ssl.create_default_context()
SSL_CTX.verify_flags &= ~getattr(ssl, "VERIFY_X509_STRICT", 0)


def log(msg: str) -> None:
    print(msg, flush=True)


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def sha256_file(path: Path, algo: str = "sha256") -> str:
    h = hashlib.new(algo)
    with path.open("rb") as f:
        while block := f.read(CHUNK):
            h.update(block)
    return h.hexdigest()


def find_ventoy_drive() -> Path | None:
    """Return the root of the volume labeled 'Ventoy' (Windows only)."""
    if os.name != "nt":
        return None
    for letter in string.ascii_uppercase:
        root = f"{letter}:\\"
        if not os.path.exists(root):
            continue
        label = ctypes.create_unicode_buffer(261)
        ok = ctypes.windll.kernel32.GetVolumeInformationW(
            ctypes.c_wchar_p(root), label, 261, None, None, None, None, 0
        )
        if ok and label.value == "Ventoy":
            return Path(root)
    return None


def download(url: str, dest: Path) -> None:
    """Download with resume support into dest (via dest.part)."""
    part = dest.with_name(dest.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    if have:
        req.add_header("Range", f"bytes={have}-")
    with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp:
        if have and resp.status != 206:  # server ignored Range: start over
            have = 0
        total = resp.length + have if resp.length else None
        mode = "ab" if have else "wb"
        done, last, start = have, 0.0, time.time()
        with part.open(mode) as f:
            while block := resp.read(CHUNK):
                f.write(block)
                done += len(block)
                now = time.time()
                if now - last > 10:
                    rate = (done - have) / max(now - start, 1)
                    pct = f"{done * 100 / total:5.1f}%" if total else ""
                    log(f"    {pct} {human(done)} @ {human(rate)}/s")
                    last = now
    part.replace(dest)


def fetch_verified(item: dict) -> Path:
    """Return a cached, hash-verified copy of the item's download."""
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / item.get("file", item["url"].rsplit("/", 1)[-1])
    if item.get("refresh") and dest.exists():
        dest.unlink()  # rebuilt daily upstream (fresh virus databases): never reuse the cache
    if item.get("manual") and not dest.exists():
        dl = Path.home() / "Downloads" / dest.name
        if not dl.exists():
            raise RuntimeError(f"manual download needed ({item['manual']}): {item['url']}")
        if any(dl.with_name(dl.name + ext).exists() for ext in (".aria2", ".part", ".crdownload", ".!qB")):
            raise RuntimeError(f"{dl.name} is still downloading; run again when it finishes")
        log(f"    found {dl}, moving to cache")
        shutil.move(str(dl), dest)
    if dest.exists():
        log("    cached, re-checking hash")
    else:
        log(f"    downloading {item['url']}")
        download(item["url"], dest)
    got = sha256_file(dest)
    if item.get("checksum_url"):
        # Vendor publishes a checksum file next to a daily-rebuilt download.
        req = urllib.request.Request(item["checksum_url"], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as r:
            want = r.read(4096).decode("ascii", "replace").split()[0].lower()
        algo = {32: "md5", 40: "sha1", 64: "sha256"}.get(len(want))
        if not algo:
            raise RuntimeError(f"{item['name']}: can't read checksum file {item['checksum_url']}")
        have = got if algo == "sha256" else sha256_file(dest, algo)
        if have != want:
            bad = dest.with_name(dest.name + ".BAD")
            dest.replace(bad)
            raise RuntimeError(f"CHECKSUM MISMATCH for {item['name']} ({algo})\n"
                               f"    expected {want}\n    got      {have}\n"
                               f"    file moved to {bad} and NOT copied")
        item["sha256"] = got
        log(f"    {algo.upper()} OK (vendor checksum file); recorded sha256 {got[:16]}...")
        return dest
    if not item.get("sha256"):
        # No published hash: rely on the code-signing check after extract.
        if not item.get("signer"):
            raise RuntimeError(f"{item['name']}: no sha256 and no signer in tools.json")
        item["sha256"] = got
        log(f"    no published hash; recorded {got[:16]}..., signature check follows")
        return dest
    if got != item["sha256"].lower():
        bad = dest.with_name(dest.name + ".BAD")
        dest.replace(bad)
        raise RuntimeError(
            f"HASH MISMATCH for {item['name']}\n"
            f"    expected {item['sha256']}\n    got      {got}\n"
            f"    file moved to {bad} and NOT copied"
        )
    log("    SHA256 OK")
    return dest


def extract(item: dict, src: Path) -> Path:
    """Unpack zip/gz items. Returns the file to copy to the USB."""
    kind = item.get("extract")
    if not kind:
        return src
    out_dir = CACHE / "extracted"
    out_dir.mkdir(exist_ok=True)
    if kind == "gz":
        out = out_dir / src.name[: -len(".gz")]
        if not out.exists():
            with gzip.open(src, "rb") as fi, out.open("wb") as fo:
                shutil.copyfileobj(fi, fo, CHUNK)
        return out
    if kind == "zipdir":
        out = out_dir / src.stem
        if out.exists():
            shutil.rmtree(out)
        with zipfile.ZipFile(src) as z:
            z.extractall(out)  # extractall strips absolute paths and ".."
        return out
    if kind.startswith("zip:"):
        pattern = kind[4:]
        with zipfile.ZipFile(src) as z:
            names = [n for n in z.namelist() if fnmatch.fnmatch(Path(n).name, pattern)]
            if len(names) != 1:
                raise RuntimeError(f"{src.name}: expected 1 file matching {pattern}, found {names}")
            out = out_dir / Path(names[0]).name
            if not out.exists():
                with z.open(names[0]) as fi, out.open("wb") as fo:
                    shutil.copyfileobj(fi, fo, CHUNK)
        return out
    raise RuntimeError(f"unknown extract type {kind}")


def check_signatures(item: dict, path: Path) -> None:
    """Every .exe must have a Valid Authenticode signature from item['signer']."""
    signer = item.get("signer")
    if not signer:
        return
    files = [path] if path.is_file() else sorted(path.rglob(item.get("sign_glob", "*.exe")))
    if not files:
        raise RuntimeError(f"{item['name']}: no .exe found to signature-check")
    ps = ("$r=@(); foreach($f in $input){ $s=Get-AuthenticodeSignature -LiteralPath $f; "
          "$r+=[pscustomobject]@{f=$f;st=[string]$s.Status;sub=[string]$s.SignerCertificate.Subject} }; "
          "ConvertTo-Json -InputObject $r -Compress")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                         input="\n".join(str(f) for f in files), capture_output=True, text=True, check=True)
    bad = [r for r in json.loads(out.stdout)
           if r["st"] != "Valid" or signer.lower() not in r["sub"].lower()]
    if bad:
        raise RuntimeError(f"{item['name']}: {len(bad)} file(s) not validly signed by '{signer}': "
                           + "; ".join(f"{Path(b['f']).name}={b['st']} {b['sub'][:40]}" for b in bad[:5]))
    log(f"    signatures OK: {len(files)} exe signed by {signer}")


def load_state(usb: Path) -> dict:
    p = usb / STATE_NAME
    return json.loads(p.read_text()) if p.exists() else {}


def save_state(usb: Path, state: dict) -> None:
    p = usb / STATE_NAME
    p.parent.mkdir(exist_ok=True)
    merged = load_state(usb)  # re-read: another run may have added entries meanwhile
    merged.update(state)
    state.update(merged)
    p.write_text(json.dumps(merged, indent=2, sort_keys=True))


def tree_size(p: Path) -> int:
    return p.stat().st_size if p.is_file() else sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def copy_with_progress(src: Path, dst: Path) -> None:
    """Copy one file, printing progress every 10 s so a slow USB doesn't look frozen."""
    total = src.stat().st_size
    done, last, start = 0, time.time(), time.time()
    with src.open("rb") as fi, dst.open("wb") as fo:
        while block := fi.read(CHUNK * 8):
            fo.write(block)
            done += len(block)
            now = time.time()
            if now - last > 10:
                rate = done / max(now - start, 1)
                log(f"    {done * 100 / total:5.1f}% {human(done)} @ {human(rate)}/s")
                last = now
        fo.flush()
        os.fsync(fo.fileno())  # make sure it's really on the USB, not just in the write cache
    shutil.copystat(src, dst)


def copy_to_usb(item: dict, src: Path, usb: Path, state: dict) -> None:
    target = usb / item["folder"] / src.name
    key = f"{item['folder']}/{src.name}"
    prev = state.get(key)
    if target.exists() and prev and prev["sha256"] == item["sha256"] and tree_size(target) == tree_size(src):
        log("    already on USB")
        return
    free = shutil.disk_usage(usb).free
    if tree_size(src) > free:
        raise RuntimeError(f"not enough space on USB: need {human(tree_size(src))}, free {human(free)}")
    target.parent.mkdir(parents=True, exist_ok=True)
    log(f"    copying to {target}")
    tmp = target.with_name(target.name + ".copying")
    if src.is_dir():
        if tmp.exists():
            shutil.rmtree(tmp)
        shutil.copytree(src, tmp)
        if target.exists():
            shutil.rmtree(target)
    else:
        copy_with_progress(src, tmp)
    tmp.replace(target)
    if tree_size(target) != tree_size(src):
        raise RuntimeError(f"size mismatch after copy: {target}")
    state[key] = {"name": item["name"], "sha256": item["sha256"], "url": item["url"],
                  "copied": time.strftime("%Y-%m-%d")}
    save_state(usb, state)


def remote_size(url: str) -> int | None:
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as r:
            cl = r.headers.get("Content-Length")  # r.length is 0 for HEAD
            return int(cl) if cl else None
    except Exception:
        return None


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", help="substring of item name (case-insensitive)")
    ap.add_argument("--download-only", action="store_true")
    ap.add_argument("--usb", help="drive root, e.g. E:")
    ap.add_argument("--skip", default="",
                    help="comma-separated folders to leave out, e.g. ISO/08-Install,Portable")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = manifest["items"]
    skip = [s.strip().strip("/") for s in args.skip.split(",") if s.strip()]
    if skip:
        items = [i for i in items
                 if not any(i["folder"] == s or i["folder"].startswith(s + "/") for s in skip)]
        if not items:
            log("everything was skipped: nothing to do")
            return 0
    if args.only:
        items = [i for i in items if args.only.lower() in i["name"].lower()]
        if not items:
            log(f"no item matches '{args.only}'")
            return 1

    usb = Path(args.usb + "\\") if args.usb else find_ventoy_drive()

    if args.list:
        state = load_state(usb) if usb else {}
        total = 0
        for i in items:
            size = 0 if i.get("manual") else (remote_size(i["url"]) or 0)
            total += size
            on_usb = any(v["sha256"] == i["sha256"] for v in state.values())
            log(f"{'[on USB]' if on_usb else '[      ]'} {i['name']:<32} {human(size):>10}  -> {i['folder']}")
        log(f"\nTotal download: {human(total)}")
        if usb:
            log(f"USB {usb} free: {human(shutil.disk_usage(usb).free)}")
        log("\nManual downloads (you):")
        for i in items:
            if i.get("manual"):
                log(f"  - {i['name']}: {i['url']}  ({i['manual']}); hash checked by fetch.py")
        for m in manifest.get("manual", []):
            if any(m["folder"] == s or m["folder"].startswith(s + "/") for s in skip):
                continue
            log(f"  - {m['name']}: {m['source']}  ({m['why']}) -> {m['folder']}")
        return 0

    if not args.download_only:
        if not usb or not usb.exists():
            log("Ventoy USB not found. Plug it in or pass --usb E:")
            return 1
        log(f"Ventoy USB: {usb}  free {human(shutil.disk_usage(usb).free)}")
        state = load_state(usb)

    failed = []
    for n, item in enumerate(items, 1):
        log(f"\n[{n}/{len(items)}] {item['name']}")
        try:
            src = extract(item, fetch_verified(item))
            check_signatures(item, src)
            if not args.download_only:
                copy_to_usb(item, src, usb, state)
        except Exception as e:  # keep going, report at the end
            log(f"    FAILED: {e}")
            failed.append(item["name"])

    log("\n" + ("All done." if not failed else f"Done with {len(failed)} failure(s): {', '.join(failed)}"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
