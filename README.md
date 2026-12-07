# 🧰 Rescue + Forensics USB

One 64 GB USB stick that boots **14 tools**:
repair, backup, disk wipe, RAM test, virus scan, forensics, OS installers.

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

## 🚀 Quick start (one click)

1. Download **`rescue-forensics-usb-vX.Y.Z.zip`** from the [latest release](https://github.com/iceman010-hub/rescue-forensics-usb/releases/latest).
   Right-click it → **Properties** → tick **Unblock** → OK. Then right-click → **Extract All**.
   (Don't run it from inside the zip.)
   (Or `git clone` the repo: same files.)
2. Plug in a **64 GB or bigger** USB stick.
3. 🛑 **Turn off Smart App Control** (Windows 11). It blocks Ventoy and the tools.
   Start → type **Smart App Control** → pick **Off**.
   Turn it back on when the USB is done. ([Why](docs/TROUBLESHOOTING.md#smart-app-control-blocks-setup))
4. Double-click **`SETUP.bat`**.

What it does:

| Step | What happens |
|---|---|
| Python | Checks for Python 3.10+. Offers to install it with winget if it's missing |
| USB | Lists **USB drives only** (never the drive Windows runs on). You pick one and type `YES`, then it installs Ventoy (GPT, Secure Boot support on) |
| Choose | **Enter** = everything. **I** = bootable ISOs only, **T** = Windows tools only (about 1.3 GB), **P** = pick categories to skip by their boot menu number (e.g. `8 9 W`) |
| Tools | Downloads up to **22 GB** from the official sites, checks every hash, copies to the USB, builds the boot menu |
| By hand | Lists the 5 files no script can get (sign-up forms, torrent, Microsoft link) and where they go |

> ⚠️ **Installing Ventoy erases the USB stick.** If a Ventoy USB is already plugged in,
> setup reuses it and wipes nothing. Running it again only adds what's missing.
>
> 🛡️ Windows may say "Windows protected your PC" because the file came from the internet.
> Click **More info → Run anyway**. Want to check first? Run `SETUP.bat -DryRun`
> in a terminal: it shows every step and changes nothing.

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

I wanted one USB that could boot anything.
The idea came from **Medicat**, a popular all-in-one rescue bundle.

### 🚩 The problem with bundles like that

- **Cracked software.** Medicat ships pirated copies of paid tools.
  Cracked files are a classic way to hide malware.
- **No way to check it.** It's a big pre-made image.
  You can't easily see where each file came from, or verify it.
- **Secure Boot off.** Many rescue bundles tell you to turn off Secure Boot first.
  That disables the protection against boot-level malware, on the very PC you're trying to fix.

That's not something I want to plug into my own PCs, or into a work machine.

### ✅ So I built my own

- **Open source and free tools only**, each from its official site.
- **Every file is checked**: SHA256 hash or a valid code signature, or it never touches the USB.
- **Secure Boot stays ON.** The few tools that aren't signed are clearly labeled.
- **I know exactly what's on it**, because the scripts and the manifest list every file and its hash.
- **[Ventoy](https://www.ventoy.net)** boots the ISOs: copy a file on, it shows up in the menu. No re-flashing.
- **Easy to keep current**: change a version + hash in `tools.json`, rerun the script.

### 🧰 What I use it for

| Job | Tools |
|---|---|
| 🛠️ Fix a PC that won't boot, rescue its data | Hiren's, Rescuezilla, TestDisk |
| 🪟 Reinstall Windows or Linux | Windows 11, Ubuntu, Proxmox installers |
| 🧪 Test RAM and drives | Memtest86+, CrystalDiskInfo |
| 🔍 Digital forensics | PALADIN, CAINE, Zimmerman tools |
| 🐉 Pentest practice, **legally**: my own lab, Hack The Box, TryHackMe | Kali Linux |

It works for home use and, with permission, at work.
Using it often keeps my skills sharp, and I add tools as I learn.

### 🤝 Why share it

So anyone can build the same thing in an afternoon,
know what's on their drive, and keep their data safe.

---

## 📦 What's on it

```
USB (Ventoy, exFAT)
├── ISO/
│   ├── 01-WinPE/          Hiren's BootCD PE
│   ├── 02-Backup/         Rescuezilla, Clonezilla
│   ├── 03-Disk/           ShredOS (wipe)
│   ├── 04-Diagnostics/    Memtest86+
│   ├── 06-Antivirus/      Dr.Web LiveDisk (Intel 7th gen / 2017 and older)
│   ├── 07-Forensics/      PALADIN, CAINE, Kali Linux Live (Secure Boot OFF only)
│   ├── 08-Install/        Windows 11, Ubuntu, Proxmox VE
│   └── 09-Live/           SystemRescue (Secure Boot OFF only), Tails
├── Portable/              run on a live Windows PC or from Hiren's
│   ├── Forensics/         Velociraptor, Magnet EDD / Response / RAM Capture,
│   │                      Zimmerman tools (24), FTK Imager installer
│   ├── Antivirus/         Microsoft Safety Scanner
│   ├── Sysadmin/          Sysinternals Suite
│   ├── Recovery/          TestDisk + PhotoRec
│   └── Diagnostics/       CrystalDiskInfo
├── ventoy/ventoy.json     boot menu names + tips (made by menu.py)
├── ventoy/fetched.json    every file + its SHA256 (made by the scripts)
└── README.txt             cheat sheet
```

About 52 GB used, 6 GB free.

---

## ➕ Add your own

Any ISO works: copy it into a folder, run `py menu.py`, done.
Some I'd add on a bigger stick (not on mine):

| ISO | Good for | Get it from | Secure Boot |
|---|---|---|---|
| 🐧 **Linux Mint** (Cinnamon) | Easiest Linux for Windows users | linuxmint.com | ✅ signed |
| 🏔️ **Arch Linux** | Build-it-yourself Linux, learn how Linux fits together | archlinux.org | ⚠️ turn off |
| 🏭 **Windows 11 IoT Enterprise LTSC** | Lean Windows, no Store apps, 10-year support | Microsoft Evaluation Center (90-day eval) | ✅ signed |
| 🪶 **Tiny11** (lite Windows 11) | Old or low-RAM PCs | Build it yourself: [tiny11builder](https://github.com/ntdevlabs/tiny11builder) + Microsoft's official ISO | ✅ Microsoft boot files |

> ⚠️ **"Lite" Windows:** never download a pre-made lite ISO from a random site.
> They're modified by strangers, which is the same problem as Medicat.
> Build it yourself from Microsoft's ISO with an open-source script, so you can read what it removes.
>
> 🔑 Windows IoT and Tiny11 still need a valid Windows license to activate. not needed btw ( ͡~ ͜ʖ ͡°)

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
| CAINE | ✅ |
| Kali Linux Live | ❌ Security Violation → needs SB off |
| Dr.Web LiveDisk | ⚠️ passes Secure Boot, then black screen: Linux 4.13 has no driver for Intel Core Ultra graphics (use Defender Offline) |

---

## 🗂️ Files in this repo

| File | What it does |
|---|---|
| `SETUP.bat` | Double-click: runs `setup.ps1` |
| `setup.ps1` | One-click setup: Python check → Ventoy install → `fetch.py` → `menu.py` |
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
