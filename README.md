# 🧰 Rescue + Forensics USB

One 64 GB USB stick that boots **13 tools**:
repair, backup, disk wipe, RAM test, forensics, OS installers.

- ✅ 100% free and legal tools. No cracked software.
- ✅ Every file from its official source, **checked by SHA256 or code signature**.
- ✅ Boots on most PCs **without changing BIOS settings** (Secure Boot stays on).
- ✅ Python scripts download, verify and copy everything for you.

![Our Ventoy main menu](docs/images/ventoy-main-menu.jpg)

![Boot menu map](docs/images/menu-map.svg)

| CAINE | Kali | Memtest86+ |
|---|---|---|
| ![CAINE](docs/images/caine-desktop.jpg) | ![Kali](docs/images/kali-desktop.png) | ![Memtest86+](docs/images/memtest.png) |

*Screenshots from Wikimedia Commons, credits in [docs/images/CREDITS.md](docs/images/CREDITS.md).*

---

## 📖 Docs

| Read this | When |
|---|---|
| [docs/GUIDE.md](docs/GUIDE.md) | 🛠️ Build your own USB, step by step |
| [docs/TOOLS.md](docs/TOOLS.md) | 🧾 Every tool: what it does, cost, where it comes from |
| [docs/BOOTING.md](docs/BOOTING.md) | 🔌 Boot it on any PC, no BIOS changes |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | 🚑 Every problem I hit, and the fix |
| [docs/FORENSICS.md](docs/FORENSICS.md) | 🔍 Forensics rules + what traces the USB leaves |
| [docs/LEARNING.md](docs/LEARNING.md) | 🎓 What to learn first with each tool |
| [usb-README.txt](usb-README.txt) | 📄 Cheat sheet that lives on the USB itself |

---

## 💡 Why I built this

I wanted a "boot anything" USB like Medicat.
Medicat's bundle includes cracked copies of paid software.
I didn't want that on a drive I use for real work.

So I rebuilt the idea with:
- **[Ventoy](https://www.ventoy.net)**: copy ISO files to the USB, it boots them. No re-flashing.
- Free, official ISOs and portable tools only.
- Scripts that refuse any file whose hash or signature doesn't match.

---

## 📦 What's on it

```
USB (Ventoy, exFAT)
├── ISO/
│   ├── 01-WinPE/          Hiren's BootCD PE
│   ├── 02-Backup/         Rescuezilla, Clonezilla
│   ├── 03-Disk/           ShredOS (wipe)
│   ├── 04-Diagnostics/    Memtest86+
│   ├── 07-Forensics/      PALADIN, CAINE, Kali Linux Live
│   ├── 08-Install/        Windows 11, Ubuntu, Proxmox VE
│   └── 09-Live/           SystemRescue (Secure Boot OFF only), Tails
├── Portable/              run on a live Windows PC or from Hiren's
│   ├── Forensics/         Velociraptor, Magnet EDD / Response / RAM Capture,
│   │                      Zimmerman tools (24), FTK Imager installer
│   ├── Sysadmin/          Sysinternals Suite
│   ├── Recovery/          TestDisk + PhotoRec
│   └── Diagnostics/       CrystalDiskInfo
├── ventoy/ventoy.json     boot menu names + tips (made by menu.py)
├── ventoy/fetched.json    every file + its SHA256 (made by the scripts)
└── README.txt             cheat sheet
```

About 52 GB used, 6 GB free.

---

## ✅ Status

| # | Phase | Status |
|---|---|---|
| 1 | Pick the drive: 64 GB USB 3.0 | ✅ |
| 2 | Install Ventoy 1.1.18 (hash checked, GPT, Secure Boot support) | ✅ |
| 3 | `fetch.py` + `add_local.py`: download, verify, copy | ✅ |
| 4 | `menu.py`: friendly boot menu names + tips | ✅ |
| 5 | Boot test on a Dell Latitude 5550, Secure Boot ON | 🟡 see below |
| 6 | Cheat sheet on the USB | ✅ |
| 7 | Monthly update: new versions + hashes | ⬜ |

**Boot test (Secure Boot ON):**

| Tool | Result |
|---|---|
| Ventoy menu | ✅ |
| Memtest86+ | ✅ |
| Hiren's BootCD PE | ✅ |
| PALADIN | ✅ |
| SystemRescue | ❌ not Secure Boot signed → needs SB off |
| CAINE, Kali | ⬜ not tested yet |

---

## 🗂️ Files in this repo

| File | What it does |
|---|---|
| `tools.json` | Every tool: URL, pinned SHA256, USB folder, signer |
| `fetch.py` | Download → verify → extract → copy to USB |
| `add_local.py` | Copy a file you downloaded by hand (or one file out of a zip) |
| `menu.py` | Writes `ventoy/ventoy.json` (menu names, folders, tips) |
| `usb-README.txt` | Cheat sheet, copy to the USB as `README.txt` |
| `docs/` | Guides + images |

Needs: Windows, Python 3.10+, PowerShell (built in).
No extra Python packages.

---

## ⚖️ Legal

- Only boot or examine devices **you own or are authorized** to examine.
- Kali is for your own lab, Hack The Box, TryHackMe and similar.
- The scripts are MIT licensed (see `LICENSE`).
  Each tool keeps its own license; this repo ships **no** tool binaries.
