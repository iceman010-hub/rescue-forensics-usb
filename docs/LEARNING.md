# 🎓 Learning path

Practice on **your own** old PCs, USB sticks and VMs.
Never on someone else's device without permission.

---

## 1️⃣ PALADIN: your first disk image

1. Boot PALADIN on a spare PC (or image a spare USB stick).
2. Plug in a second drive as the **evidence drive**.
3. Open **PALADIN Toolbox** → **Imager** (top of the left list).
4. **Source**: the disk to image.
5. **Image Type**: change it from *Device (Clone)* to **E01** (forensic image file).
6. **Destination**: the evidence drive. **Label**: a case name, e.g. `case001-laptop`.
7. Check **Verify after creation** → **Start**.
8. When it finishes, open **Task Logs** and write down the hashes.

![PALADIN desktop](images/paladin-toolbox.webp)
*PALADIN 9 LTS desktop: all tools in one grid. (Image: SUMURI)*

![PALADIN Toolbox Imager](images/paladin-imager.webp)
*PALADIN Toolbox → Imager. (Screenshot: SUMURI)*

**Next:** open that E01 in **Autopsy** on your PC and look around:
deleted files, web history, recent documents.

---

## 2️⃣ CAINE

- Same idea, more tools. Disks are read-only until you unlock one.
- Try **Guymager** (imaging) and **Autopsy** inside CAINE.

## 3️⃣ Windows artifacts (Zimmerman tools)

On a copy of the evidence, not the original:

| Question | Tool |
|---|---|
| What programs ran? | PECmd (Prefetch), AmcacheParser |
| What files were opened? | LECmd (LNK files), JLECmd (Jump Lists) |
| What folders were browsed? | ShellBagsExplorer |
| What happened, when? | EvtxECmd → TimelineExplorer |
| What's in the registry? | RegistryExplorer |

Free course material: SANS posters "Windows Forensic Analysis" and "Hunt Evil".

## 4️⃣ RAM

- Capture with Magnet RAM Capture on your own PC.
- Analyze with **Volatility 3** on your workstation:
  `vol -f mem.raw windows.pslist`

## 5️⃣ Kali (offense, to understand defense)

Only in your own lab, **Hack The Box** or **TryHackMe**.

| Start with | Why |
|---|---|
| `nmap` | What's on the network |
| Wireshark | What's on the wire |
| Burp Suite Community | How web apps break |
| Metasploit | Exploit practice |
| hashcat / john | Why weak passwords fail |

---

## 📚 Free practice

- **TryHackMe**: beginner rooms for forensics + Kali.
- **Hack The Box Academy**: SOC + DFIR paths.
- **CyberDefenders** / **Blue Team Labs Online**: real forensic images to investigate.
- **Autopsy training**: free from Basis Technology.
