# 🛠️ Build guide, step by step

Time: about 2–3 hours (mostly downloads).
Follow the steps in order. Each step says **what**, **how**, and **check**.

```mermaid
flowchart LR
    A[1. Get a USB] --> B[2. Install Ventoy]
    B --> C[3. Get the scripts]
    C --> D[4. fetch.py<br/>auto downloads]
    D --> E[5. Manual downloads<br/>add_local.py]
    E --> F[6. menu.py<br/>boot menu]
    F --> G[7. Cheat sheet]
    G --> H[8. Boot test]
```

---

## 0. What you need

| Item | Notes |
|---|---|
| 💾 USB stick, **64 GB+**, USB 3.0 | Everything on it gets **erased** |
| 💻 Windows 10/11 PC | Runs the scripts |
| 🐍 Python 3.10+ | `winget install Python.Python.3.13` |
| 🌊 aria2 (torrent client) | `winget install aria2.aria2` (only for Kali) |
| 💽 ~60 GB free on C: | Download cache. Can be less: see step 5 |

> 💡 On Windows, Python may be `py` instead of `python`. This guide uses `py`.

---

## 1. Pick the USB

- 64 GB fits everything here with ~6 GB spare.
- 32 GB works if you skip PALADIN (15 GB) and Windows 11 (7 GB).
- USB 3.0 or faster. A slow stick makes every boot slow.

---

## 2. Install Ventoy

Ventoy turns the USB into a "drop ISO files here, they boot" drive.

**How:**

1. Download the Windows zip from the official GitHub releases:
   https://github.com/ventoy/Ventoy/releases
2. ✅ **Check the hash.** The release page lists a SHA256 for each file.
   ```powershell
   Get-FileHash .\ventoy-1.1.18-windows.zip -Algorithm SHA256
   ```
   The two must match exactly. If not, delete it and download again.
3. Unzip, run `Ventoy2Disk.exe`.
4. Pick your USB in the **Device** list. Double-check it's the USB, not a PC disk!
5. Menu **Option**:
   - ✅ **Secure Boot Support** → ON
   - **Partition Style** → **GPT**
6. Click **Install**. Confirm twice.

![Ventoy2Disk](images/ventoy2disk.png)
*Ventoy2Disk: Device = your USB. Secure Boot + GPT are under **Option**. (Screenshot: ventoy.net)*

**Check:** the USB now shows in File Explorer as a drive named **Ventoy**.

> ⚠️ Pick exFAT (the default). It handles files over 4 GB (Windows and PALADIN ISOs are).

---

## 3. Get the scripts

```powershell
git clone https://github.com/<your-user>/rescue-forensics-usb.git
cd rescue-forensics-usb
py fetch.py --list
```

`--list` shows every tool, its size, and whether it's already on the USB.
Nothing is downloaded yet.

---

## 4. Auto downloads: `fetch.py`

```powershell
py fetch.py
```

What it does, for each tool in `tools.json`:

```mermaid
flowchart TD
    A[Download from official URL<br/>resumes if cut off] --> B{SHA256 in tools.json?}
    B -- yes --> C{Hash matches?}
    C -- no --> X[❌ renamed .BAD<br/>never copied]
    C -- yes --> E[Extract zip / gz if needed]
    B -- no --> S[Extract, then check<br/>code signature of every .exe]
    S -- not Valid / wrong company --> X
    S -- Valid --> F
    E --> F[Copy to USB folder<br/>via .copying temp file]
    F --> G[Write hash to<br/>ventoy/fetched.json]
```

Useful options:

| Command | Does |
|---|---|
| `py fetch.py --only kali` | Only tools whose name contains "kali" |
| `py fetch.py --download-only` | Fill the cache, don't touch the USB |
| `py fetch.py --usb E:` | Use this drive (normally found by its "Ventoy" label) |

**Check:** the last line says `All done.`
If a tool fails, the others keep going and the failures are listed at the end.

> 🔒 **Where do the hashes come from?**
> Each item in `tools.json` has `hash_source`: the official page I copied it from.
> Tools with no published hash (Sysinternals, Zimmerman tools, CrystalDiskInfo)
> are accepted only if every `.exe` has a **Valid** signature from the expected company.

---

## 5. Manual downloads

Some tools can't be scripted. Download these yourself.

| Tool | Where | Why manual |
|---|---|---|
| 🐉 Kali Live | kali.org/get-kali → Live → **torrent** | Live ISO is torrent-only |
| 🪟 Windows 11 | microsoft.com/software-download/windows11 | Link expires after 24 h |
| 🛡️ PALADIN | sumuri.com/paladin | Store checkout at $0 |
| 🔍 FTK Imager | exterro.com (FTK Imager) | Sign-up form |
| 🧲 Magnet RAM Capture, EDD, Response | magnetforensics.com/free-tools | Sign-up form |

### Kali with aria2

```powershell
cd $HOME\Downloads
aria2c --seed-time=0 "<kali .torrent URL from kali.org>"
py fetch.py --only kali
```

`fetch.py` finds the ISO in Downloads, checks its SHA256 against the one
pinned in `tools.json`, and copies it.
It refuses while the download is still running (`.aria2` / `.part` file present).

### Everything else: `add_local.py`

```powershell
# a plain file
py add_local.py "$HOME\Downloads\Win11_x64.iso" ISO/08-Install "Windows 11"

# one file INSIDE a zip, streamed straight to the USB (needs no space on C:)
py add_local.py "$HOME\Downloads\paladin.zip" ISO/07-Forensics "PALADIN" `
    --member "PALADIN LTS.iso" --as paladin.iso
```

It records the file's SHA256 in `ventoy/fetched.json`.

> ✅ **Verify these yourself**:
> - Compare with the vendor's published hash when there is one.
> - For `.exe` files: right-click → Properties → **Digital Signatures** tab.
>   The signer must be the vendor (Exterro, Magnet Forensics…).

![Digital Signatures tab](images/digital-signature.png)
*Properties → Digital Signatures. The signer here is the Python Software Foundation. For FTK Imager it should say Exterro, for Magnet tools Magnet Forensics.*

---

## 6. Boot menu: `menu.py`

```powershell
py menu.py
```

Writes `ventoy/ventoy.json` on the USB:
- Folders get names: `07-Forensics` → **7. FORENSICS (read-only boot)**
- ISOs get names: `caine14.0.iso` → **CAINE (forensics, read-only)**
- Highlighting an entry shows a tip at the bottom of the screen.
- Tree view, so the menu shows folders instead of one long list.

**Check:** the output says `Wrote ...ventoy.json: N named images`.
If it prints `no name for /ISO/...`, add a pattern for that file to `IMAGES` in `menu.py`.

> 🔁 Run `menu.py` again every time you add or rename an ISO.

---

## 7. Cheat sheet

```powershell
Copy-Item usb-README.txt E:\README.txt
```

Boot keys, forensics rules, quick jobs and traces, on the USB itself.

---

## 8. Boot test

See **[BOOTING.md](BOOTING.md)**.
Test every ISO once on your own PC **with Secure Boot ON**,
and write down what works. Mine are in the main README.

---

## 9. Eject properly

Always use **Safely Remove** / Eject before unplugging.
exFAT can corrupt files that were still being written.

```powershell
(New-Object -ComObject Shell.Application).Namespace(17).ParseName("E:").InvokeVerb("Eject")
```

---

## 🔁 Keeping it updated (monthly)

1. Check each tool's site for a new version.
2. In `tools.json`, update `url`, `sha256` and `name`.
   Copy the hash from the **official** page, never from a forum.
3. `py fetch.py` → downloads only what changed.
4. Delete the old ISO from the USB.
5. `py menu.py`.
