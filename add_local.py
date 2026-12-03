"""Copy a manually downloaded file (or one file inside a zip) to the USB.

Streams straight from the zip, so a 15 GB ISO never needs space on C:.
The zip's CRC32 is checked while reading; SHA256 is recorded in ventoy/fetched.json.

    py add_local.py <file-or-zip> <usb folder> <name> [--member NAME] [--as NEWNAME] [--usb E:]
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import time
import zipfile
from pathlib import Path

from fetch import CHUNK, find_ventoy_drive, human, load_state, save_state


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("folder")
    ap.add_argument("name")
    ap.add_argument("--member", help="file inside the zip to extract")
    ap.add_argument("--as", dest="as_name", help="file name on the USB")
    ap.add_argument("--usb")
    a = ap.parse_args()

    usb = Path(a.usb + "\\") if a.usb else find_ventoy_drive()
    if not usb:
        print("Ventoy USB not found")
        return 1
    src = Path(a.src)
    if a.member:
        zf = zipfile.ZipFile(src)
        info = zf.getinfo(a.member)
        size, reader = info.file_size, zf.open(info)  # CRC32 checked at end of read
        out_name = a.as_name or Path(a.member).name
    else:
        size, reader = src.stat().st_size, src.open("rb")
        out_name = a.as_name or src.name
    free = shutil.disk_usage(usb).free
    if size > free:
        print(f"not enough space: need {human(size)}, free {human(free)}")
        return 1

    target = usb / a.folder / out_name
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".copying")
    h, done, last = hashlib.sha256(), 0, 0.0
    print(f"{a.name}: {human(size)} -> {target}", flush=True)
    with reader, tmp.open("wb") as fo:
        while block := reader.read(CHUNK):
            fo.write(block)
            h.update(block)
            done += len(block)
            if time.time() - last > 30:
                print(f"  {done * 100 / size:5.1f}%", flush=True)
                last = time.time()
    tmp.replace(target)
    if target.stat().st_size != size:
        print("size mismatch after copy")
        return 1
    state = load_state(usb)
    state[f"{a.folder}/{out_name}"] = {"name": a.name, "sha256": h.hexdigest(),
                                       "url": f"manual: {src.name}" + (" (zip CRC OK)" if a.member else ""),
                                       "copied": time.strftime("%Y-%m-%d")}
    save_state(usb, state)
    print(f"  done, sha256 {h.hexdigest()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
