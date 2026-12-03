# 🧾 Tools

💲 **Everything here is $0.** A few need a free sign-up.
Versions are what I used (December 2026). `tools.json` has the exact URLs and hashes.

Legend:
- 🔒 **SHA256**: the official site publishes a hash; the script checks it.
- ✍️ **Signature**: no hash published; every `.exe` must be validly signed by the vendor.
- 🖐️ **Manual**: you download it, the script records its hash.
- 🔁 **MD5 file**: rebuilt daily, so the script checks the checksum file the vendor publishes next to it.

---

## 💿 Bootable ISOs (in the Ventoy menu)

| Menu | Tool | What it's for | Check | Source |
|---|---|---|---|---|
| 1 | **Hiren's BootCD PE** | Windows desktop with repair tools: passwords, partitions, recovery, HWiNFO | 🔒 | hirensbootcd.org |
| 2 | **Rescuezilla 2.6.2** | Point-and-click backup / clone / restore of whole disks | 🔒 | github.com/rescuezilla |
| 2 | **Clonezilla 3.3.5** | Same job, text menus, faster, more formats | 🔒 | clonezilla.org (NCHC mirror) |
| 3 | **ShredOS 0.43** | Wipe drives (nwipe). **Destroys data** | 🔒 | github.com/PartialVolume |
| 4 | **Memtest86+ 9.00** | RAM test | 🔒 | memtest.org |
| 6 | **Dr.Web LiveDisk 9** | Boot and scan a PC for viruses (free). Rebuilt daily: rerun `fetch.py` for fresh databases. ⚠️ Linux 4.13 (2017): works up to Intel 7th gen; black screen on Core Ultra | 🔁 MD5 file | free.drweb.com |
| 7 | **PALADIN 9.4 LTS** | Forensic imaging, write-protected | 🖐️ | sumuri.com ($0 checkout) |
| 7 | **CAINE 14.0** | Forensic Linux, disks read-only by default | 🔒 | caine-live.net (Parrot mirror, same hash) |
| 7 | **Kali Linux 2026.3 Live** | Pentest + forensic mode. ⚠️ Secure Boot OFF only | 🔒 | kali.org (torrent) |
| 8 | **Windows 11** | Install or repair Windows | 🖐️ | microsoft.com |
| 8 | **Ubuntu 26.04 Desktop** | Try or install Linux | 🔒 | ubuntu.com |
| 8 | **Proxmox VE 9.3** | Homelab hypervisor installer. **Erases target disk** | 🔒 | proxmox.com |
| 9 | **SystemRescue 13.03** | Linux repair: GParted, TestDisk, chntpw. ⚠️ Secure Boot OFF only | 🔒 | system-rescue.org |
| 9 | **Tails 7.18** | Private live OS (Tor) | 🔒 | tails.net |

---

## 🧳 Portable Windows tools (`Portable\`)

Run these on a **running** Windows PC, or from inside Hiren's.

| Folder | Tool | What it's for | Check |
|---|---|---|---|
| Forensics | **Velociraptor 0.77** | Live triage + artifact collection | 🔒 |
| Forensics | **Magnet RAM Capture** | Dump RAM before shutdown | 🖐️ ✍️ |
| Forensics | **Magnet EDD** | Detect encrypted disks (BitLocker, VeraCrypt) | 🖐️ ✍️ |
| Forensics | **Magnet Response** | Quick live-response collection | 🖐️ ✍️ |
| Forensics/Zimmerman | **Eric Zimmerman tools (24)** | Parse Windows artifacts: MFT, registry, event logs, prefetch, shellbags, Amcache… | ✍️ ZimTech LLC |
| Forensics/Installers-workstation-only | **FTK Imager 8.3** | Disk + RAM imaging. Installer: install on **your** PC, not on evidence | 🖐️ ✍️ |
| Antivirus | **Microsoft Safety Scanner** | Portable virus scan on a running Windows PC. **Expires 10 days after download** | ✍️ Microsoft |
| Antivirus | **Microsoft Defender Offline** | Built into Windows, nothing to download. Windows Security → Virus & threat protection → Scan options → **Microsoft Defender Antivirus (offline scan)**. Reboots and scans before Windows loads | ✍️ built in |
| Sysadmin | **Sysinternals Suite** | Process Explorer, Autoruns, TCPView, Procmon… (151 tools) | ✍️ Microsoft |
| Recovery | **TestDisk + PhotoRec 7.2** | Fix partitions, recover deleted files | 🔒 |
| Diagnostics | **CrystalDiskInfo 9.9** | Drive health (SMART): Good / Caution / Bad | ✍️ CrystalMark |

### Zimmerman tools I picked

AmcacheParser · AppCompatCacheParser · EZViewer · EvtxECmd · JLECmd ·
JumpListExplorer · LECmd · MFTECmd · MFTExplorer · PECmd · RBCmd · RECmd ·
RecentFileCacheParser · RegistryExplorer · SBECmd · SDBExplorer · SQLECmd ·
ShellBagsExplorer · SrumECmd · SumECmd · TimeApp · TimelineExplorer · VSCMount · WxTCmd

> ⚠️ They need the **.NET runtime** on the PC that runs them.

---

## 🚫 Left out, and why

| Tool | Why |
|---|---|
| Medicat bundle | Contains cracked paid software |
| GParted Live | SourceForge blocks scripts; GParted is inside SystemRescue + Hiren's |
| Boot-Repair-Disk | Old; SystemRescue + Windows installer cover it |
| Super GRUB2 Disk | SourceForge blocks scripts |
| MemTest86 (Free) | Ships as `.img`; Memtest86+ does the job |
| ESET SysRescue | ESET discontinued it (End of Life Sept 2023): no download, no virus updates |
| Tsurugi Linux | Not scriptable; overlaps CAINE + Kali |
| HWiNFO portable | Site blocks scripts; it's inside Hiren's |
| Parrot OS | Overlaps Kali, and has the same Secure Boot problem (not signed) |
| Kaspersky Rescue Disk | Still updated, but Kaspersky is banned in the US since 2024 |
| Avast Rescue Disk | Must install Avast first to build it; Avast was fined in 2024 for selling browsing data |
| Bitdefender / Avira rescue disks | Discontinued |
| ClamAV portable (run in Hiren's) | Works with Secure Boot on new PCs; not added yet, an option for later |

## 🔜 Maybe later

Belkasoft RAM Capturer · Arsenal Image Mounter · DMDE Free · Victoria

---

## 🖥️ Analysis side (on your PC, not the USB)

Imaging is done on the USB. **Analysis** happens on a workstation or VM:

| Tool | For |
|---|---|
| Autopsy | Full disk image analysis (free) |
| Volatility 3 | RAM dump analysis |
| iLEAPP / ALEAPP | iPhone / Android extractions |
| Cyber Triage Lite | Fast triage of a Windows image |

## 💰 Paid suites

AXIOM, FTK, Belkasoft X, Cellebrite: thousands of dollars per year.
Student / academic licenses are usually sold to **schools**, not to individual students.
Ask your school's cyber department about lab access.

---

## 🖼️ Screenshots

| Clonezilla | Tails |
|---|---|
| ![Clonezilla boot menu](images/clonezilla-menu.png) | ![Tails desktop](images/tails-desktop.png) |

More in the main README. Credits: [images/CREDITS.md](images/CREDITS.md).
