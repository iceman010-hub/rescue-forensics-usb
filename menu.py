"""Write ventoy/ventoy.json on the USB: friendly names, folder names and tips.

Scans the USB's ISO folder, so manual downloads (Windows 11, Kali, PALADIN)
get their names too once they are copied in. Run again after adding ISOs:
    py menu.py            (auto-detects the Ventoy USB)
    py menu.py --usb E:
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import sys
from pathlib import Path

from fetch import find_ventoy_drive

FOLDERS = {
    "01-WinPE": "1. Windows toolkit (PE)",
    "02-Backup": "2. Backup + clone",
    "03-Disk": "3. Disk wipe",
    "04-Diagnostics": "4. Hardware tests",
    "05-Boot-Repair": "5. Boot repair",
    "06-Antivirus": "6. Antivirus",
    "07-Forensics": "7. FORENSICS (read-only boot)",
    "08-Install": "8. Install an OS",
    "09-Live": "9. Live systems",
}

# filename glob -> (menu name, tip shown when the entry is highlighted)
IMAGES = {
    "HBCD_PE_x64.iso": ("Hiren's BootCD PE", "Windows desktop + tools. CAN WRITE to disks: not for evidence."),
    "rescuezilla-*.iso": ("Rescuezilla (backup / clone / restore)", "Point-and-click disk images."),
    "clonezilla-live-*.iso": ("Clonezilla (backup / clone)", "Text menus. Fast, many formats."),
    "shredos-*.iso": ("ShredOS (WIPE DRIVES)", "DESTROYS DATA. Check the drive serial before wiping."),
    "memtest.iso": ("Memtest86+ (RAM test)", "Let it run at least 1 full pass."),
    "caine*.iso": ("CAINE (forensics, read-only)", "Drives are blocked read-only. Unlock only the evidence target drive."),
    "kali-linux-*-live-*.iso": ("Kali Linux Live (needs Secure Boot OFF)", "Not Secure Boot signed: Security Violation if SB is on. Choose 'Live (forensic mode)'."),
    "*paladin*.iso": ("PALADIN (forensic imaging)", "Write-protected imaging."),
    "Win*11*.iso": ("Windows 11 installer", "Shift+F10 in setup = command prompt for repairs."),
    "ubuntu-*-desktop-*.iso": ("Ubuntu Desktop (try or install)", ""),
    "linuxmint-*.iso": ("Linux Mint (try or install)", ""),
    "archlinux-*.iso": ("Arch Linux (needs Secure Boot OFF)", "Arch ISO is not Secure Boot signed."),
    "tiny11*.iso": ("Tiny11 (lite Windows 11)", "Built from Microsoft's ISO. Needs a Windows license."),
    "proxmox-ve_*.iso": ("Proxmox VE installer", "ERASES the target disk."),
    "systemrescue-*.iso": ("SystemRescue (needs Secure Boot OFF)", "Not Secure Boot signed: drops to grub> if SB is on. Use Rescuezilla/CAINE instead."),
    "drweb-livedisk-*.iso": ("Dr.Web LiveDisk (virus scan, Intel 7th gen / 2017 and older)", "Linux 4.13: black screen on newer graphics (Core Ultra). There, use Defender Offline in Windows Security."),
    "tails-*.iso": ("Tails (private live OS)", "Private live OS. For real anonymity use a dedicated Tails USB."),
}


def build(usb: Path) -> tuple[dict, list[str]]:
    iso_root = usb / "ISO"
    aliases, tips, unknown = [], [], []
    for d, name in FOLDERS.items():
        if (iso_root / d).is_dir():
            aliases.append({"dir": f"/ISO/{d}", "alias": name})
    for f in sorted(iso_root.rglob("*")):
        if f.suffix.lower() not in (".iso", ".img", ".wim", ".vhd", ".vhdx", ".efi"):
            continue
        path = "/" + f.relative_to(usb).as_posix()
        for pat, (alias, tip) in IMAGES.items():
            if fnmatch.fnmatch(f.name, pat):
                aliases.append({"image": path, "alias": alias})
                if tip:
                    tips.append({"image": path, "tip": tip})
                break
        else:
            unknown.append(path)
    cfg = {
        "control": [
            {"VTOY_DEFAULT_MENU_MODE": "1"},          # tree view: shows the numbered folders
            {"VTOY_TREE_VIEW_MENU_STYLE": "1"},       # hide DIR / size columns
            {"VTOY_DEFAULT_SEARCH_ROOT": "/ISO"},     # don't scan Portable/
            {"VTOY_FILT_DOT_UNDERSCORE_FILE": "1"},   # hide macOS ._ junk files
        ],
        "menu_alias": aliases,
        "menu_tip": {"left": "10%", "top": "81%", "color": "blue", "tips": tips},
    }
    return cfg, unknown


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--usb")
    args = ap.parse_args()
    usb = Path(args.usb + "\\") if args.usb else find_ventoy_drive()
    if not usb or not usb.exists():
        print("Ventoy USB not found. Plug it in or pass --usb E:")
        return 1
    cfg, unknown = build(usb)
    out = usb / "ventoy" / "ventoy.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    n = sum(1 for a in cfg["menu_alias"] if "image" in a)
    print(f"Wrote {out}: {n} named images, {len(cfg['menu_tip']['tips'])} tips")
    for u in unknown:
        print(f"  no name for {u} (add a pattern to IMAGES in menu.py)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
