# 🚑 Troubleshooting

Every problem I actually hit while building this, and the fix.

---

## 🛠️ Setup (`SETUP.bat`)

### Smart App Control blocks setup
- **Cause:** Windows 11 Smart App Control blocks apps without a known signature. `Ventoy2Disk.exe`
  and several tools are unsigned, so it blocks them. `SETUP.bat` checks for this first and stops
  before changing anything.
- **Fix:** Start → type **Smart App Control** → pick **Off** → run `SETUP.bat` again.
- **After:** turn it back **On** the same way. Current Windows 11 (25H2/26H2, updated) allows this
  in one click. Older builds needed a Windows reset to turn it back on, so check you're up to date.
  "Evaluation" mode can't come back once it's off.

---

## 🔌 Booting

### F12 menu doesn't list the USB
- **Cause:** the USB had come loose. Windows didn't see it either.
- **Fix:** reseat it (or try another port), check it shows in File Explorer, reboot, tap F12.

### `grub>` prompt instead of the tool (SystemRescue)
- **Cause:** SystemRescue isn't **Secure Boot signed**. With Secure Boot on, its boot stops.
- **Fix:** type `exit` + Enter to go back to the Ventoy menu.
  Use Rescuezilla / CAINE / Hiren's instead, or turn Secure Boot off on that PC.
- ❌ Typing Linux commands there (`startx`…) won't work:
  `grub>` is the **boot loader**, not Linux. Linux never started.

![GRUB command line](images/grub-prompt.png)
*What a `grub>` prompt looks like (old GRUB version, same idea). You're in the boot loader, not Linux. (Screenshot: Krzysztof Burghardt, GPL)*

### Blue "Security Violation" screen (Kali)
- **Cause:** Kali's live boot files aren't trusted by Secure Boot.
  The blue screen is **MokManager**, offering to trust a new key or file.
- **Fix:** press **Enter** on OK, then pick **Reset**.
- 🔁 **Continue boot loops** back to the same screen. That's normal.
  Hold the power button to turn off, then pick Windows in the F12 menu.
- 🔑 Re-enrolling Ventoy's key (`ENROLL_THIS_KEY_IN_MOKMANAGER.cer`) changes nothing.
  Ventoy is already trusted; Kali's own boot loader is the unsigned part.
- To use Kali: turn Secure Boot **off** in BIOS, boot Kali,
  then turn Secure Boot back **on** when done.
  On your **own pentest laptop**, leaving it off is fine.
  Keep it **on** for rescue jobs on other people's PCs.
- 💡 For daily practice, Kali in a VM is easier.

#### ❓ Why not "Enroll hash" for Kali? The ISO is verified!

The file is genuine (the ISO hash matched Kali's). It's not malware.
The problem is what it does once trusted:

1. Secure Boot is a **chain**: each step checks the next one's signature.
2. Kali's GRUB **doesn't check** what it loads next.
3. Trusted, it will start **anything**, including malware.
4. The PC trusts that exact file **forever**, from any USB or disk.
   An attacker could copy the same genuine file and use it to skip Secure Boot.

So enrolling its hash leaves a **permanent hole** in Secure Boot.
Turning Secure Boot off for an hour is **temporary**, and you know you did it.
It's also impractical: MokManager probably can't see the file inside the ISO,
and every Kali update changes it.

#### ❓ Would Parrot OS fix it?

No. Parrot isn't Secure Boot signed either, and Parrot users see the same
Security Violation. Kali stays: same problem, more learning material.

### Black screen after picking a language (Dr.Web LiveDisk)
- **Cause:** Dr.Web LiveDisk 9 runs **Linux 4.13** (Ubuntu 16.04 base, Sept 2017).
  That kernel has no graphics driver for newer chips:

  | Graphics | Expected |
  |---|---|
  | Intel 7th gen Core (Kaby Lake, 2017) and older | ✅ should work |
  | Intel 8th gen+ (2018 on) | ⚠️ may black screen |
  | Intel Core Ultra (2023 on) | ❌ black screen (tested: Dell Latitude 5550) |
  | AMD Ryzen with built-in graphics | ⚠️ may black screen (needs Linux 4.15+) |

  Check the kernel yourself: mount the ISO, the version string is inside `casper/vmlinuz`.
- ❌ Didn't help: Failsafe mode, `nomodeset`, `gfxpayload=text`.
- **Fix:** hold power to turn off. On new PCs use **Microsoft Defender Offline**:
  Windows Security → Virus & threat protection → Scan options →
  **Microsoft Defender Antivirus (offline scan)** → Scan now.
- Dr.Web still makes sense for PCs from 2017 or older.

### "No bootfile found" in grub2 mode
- **Cause:** same as above. grub2 mode doesn't get around Secure Boot.
- **Fix:** use **normal mode**. If normal mode also fails, it's Secure Boot.
- **Rule out a broken file:** Ventoy menu → the ISO → **File checksum** → SHA256 →
  compare with `ventoy\fetched.json`. Mine matched.

### Picked an ISO, got a second menu (normal / grub2 / memdisk / checksum)
- That's Ventoy's normal second menu. Pick **Boot in normal mode**.

### Blue "MOK management" screen
- Normal on the first boot on each PC. See [BOOTING.md](BOOTING.md#-first-boot-on-a-new-pc-the-blue-screen-mokmanager).

### Tool exits and the PC boots Windows instead of the USB
- After leaving Memtest86+ the PC rebooted into Windows.
- **Fix:** reboot and tap the boot key again. Each boot from USB needs the one-time menu.

---

## ⬇️ Downloads (`fetch.py`)

### `SSL: CERTIFICATE_VERIFY_FAILED ... Missing Subject Key Identifier`
- **Cause:** Python 3.13+ is strict about some mirror certificates (Clonezilla's).
- **Fix (already in `fetch.py`):** turn off only the extra strict check.
  The certificate chain and hostname are still checked, and the file's SHA256 is pinned anyway.

### Kali Live ISO returns 404
- **Cause:** Kali publishes the **live** ISO by torrent only.
- **Fix:** `aria2c --seed-time=0 "<.torrent URL>"` into Downloads, then `py fetch.py --only kali`.
- `aria2c` not found right after `winget install`? Open a new terminal.

### Download crawls (0.1 MB/s)
- **Cause:** CAINE's own server is slow.
- **Fix:** use an official mirror. The SHA256 is the same, so the file is provably the same.

### SourceForge / Cloudflare sites block the script
- GParted, Super GRUB2, HWiNFO returned challenge pages.
- **Fix:** download by hand, or skip. `downloads.sourceforge.net/project/...` links worked for CrystalDiskInfo.

### `HASH MISMATCH`
- File renamed `.BAD`, **never copied**.
- **Fix:** delete the `.BAD` file and run again. Still wrong? Check that the hash in `tools.json`
  is for this exact version. If it is, **don't use the file**.

### "still downloading; run again when it finishes"
- A `.aria2` / `.part` / `.crdownload` file is next to the ISO. Wait for it to finish.

---

## 💾 Copying

### C: drive almost full
- **Fix:** `add_local.py --member` streams one file out of a zip **straight to the USB**.
  A 15 GB PALADIN ISO needed zero space on C:.
- After the build, delete `downloads\cache` and the files left in Downloads.

### Laptop went to sleep during a copy
- **Fix:** delete the leftover `*.copying` file on the USB and run the command again.
  Scripts copy to `.copying` first, so a half-copied file never looks finished.
- 💡 Set sleep to "Never" while plugged in during the build.

### `menu.py` says `no name for /ISO/...`
- The ISO's file name doesn't match any pattern (Windows ISO names change a lot).
- **Fix:** add a pattern to `IMAGES` in `menu.py`, e.g. `"Win*11*.iso"`, and run it again.

### Two scripts at once
- Both write `ventoy/fetched.json`. The scripts re-read and merge before saving,
  so entries aren't lost. Still: one at a time is simpler.

---

## 🧠 Not a problem, just surprising

- **No Wi-Fi needed** to use the USB. Every tool is on the stick.
  Wi-Fi only matters for updates or for network tools.
- **Hiren's has hundreds of tools.** Start with the short list in `usb-README.txt`.
- **The USB can still be written** from any OS that mounts it. It's not write-protected.
  Forensic OSes protect the **PC's** disks, not this USB.
