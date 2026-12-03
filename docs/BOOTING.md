# 🔌 Booting (no BIOS changes)

You never need to change the boot order in the BIOS.
Use a **one-time** boot menu instead.

---

## Way 1: from Windows (easiest)

1. Plug in the USB.
2. Hold **Shift** and click **Restart**.
   (or run `shutdown /r /o /t 0`)
3. **Use a device** → pick the USB (often "UEFI: <USB brand>").

![Choose an option: Use a device](images/use-a-device.png)
*Pick **Use a device**, then the USB. (Image: Microsoft Learn, CC BY 4.0)*

## Way 2: at power-on

Turn the PC on and tap the boot-menu key right away:

| Brand | Key |
|---|---|
| Dell / Lenovo | **F12** |
| HP | **F9** (or Esc → F9) |
| ASUS | **F8** or **Esc** |
| MSI | **F11** |
| Acer | **F12** |

![One-time boot menu with a USB stick](images/f12-menu.jpg)
*Example: a Lenovo one-time boot menu. Pick the USB entry. (Photo: Cirosantilli2, CC BY-SA 4.0)*

> 💡 Tap the key every half second from the moment you press power.
> Holding it down doesn't always work.

---

## 🔐 First boot on a new PC: the blue screen (MokManager)

With Secure Boot on, the **first** time Ventoy boots on a PC you see a blue
"Perform MOK management" screen. This happens **once per PC**.

1. Press any key → **Enroll key from disk**
2. Pick **VTOYEFI**
3. Pick **ENROLL_THIS_KEY_IN_MOKMANAGER.cer**
4. **Continue** → **Yes** → **Reboot**
5. Boot the USB again. The Ventoy menu shows up now.

First you may see this. It's normal: press **OK**.

![Security Violation](images/ventoy-mok.png)

Then enroll the key (animation):

![Enrolling the Ventoy key](images/ventoy-secure-key.gif)
*(Screenshots: ventoy.net)*

> ⚠️ The key **stays in that PC's firmware** and tells it to trust Ventoy.
> Do this on **your own** PCs. On work or client PCs, ask first.
> Some new PCs won't show this screen. There, Secure Boot must be turned off.

---

## 🧭 The Ventoy menu

```mermaid
flowchart TD
    M[Ventoy menu<br/>numbered folders] --> F[Open a folder]
    F --> I[Pick an ISO<br/>tip shows at the bottom]
    I --> S{Second menu}
    S --> N[Boot in normal mode ✅ use this]
    S --> G[Boot in grub2 mode<br/>only if normal fails]
    S --> D[Boot in memdisk mode<br/>small ISOs only]
    S --> C[File checksum<br/>check the ISO isn't corrupt]
```

![Our Ventoy main menu](images/ventoy-main-menu.jpg)
*Our main menu (Ventoy 1.1.18, Dell Latitude 5550). Numbered folders, made by `menu.py`.*

![Inside 7. FORENSICS](images/ventoy-07-forensics.jpg)
*Inside **7. FORENSICS**: friendly names instead of file names. `[/ISO/07-Forensics/..]` goes back.*

<details>
<summary>📸 Every folder (click to open)</summary>

| Folder | Photo |
|---|---|
| 1. Windows toolkit | ![](images/ventoy-01-winpe.jpg) |
| 2. Backup + clone | ![](images/ventoy-02-backup.jpg) |
| 3. Disk wipe | ![](images/ventoy-03-disk.jpg) |
| 4. Hardware tests | ![](images/ventoy-04-diagnostics.jpg) |
| 8. Install an OS | ![](images/ventoy-08-install.jpg) |
| 9. Live systems | ![](images/ventoy-09-live.jpg) |

</details>

- **Normal mode** is right 99% of the time.
- **File checksum** → SHA256 → compare with `ventoy\fetched.json`.
  Good test if an ISO acts weird.
- **Esc** goes back. **F1** = help, **F3** = switch tree / list view.

---

## ✅ What boots with Secure Boot ON

Tested on a Dell Latitude 5550:

| ISO | Secure Boot ON |
|---|---|
| Hiren's BootCD PE | ✅ |
| Memtest86+ | ✅ |
| PALADIN | ✅ |
| CAINE | ✅ |
| SystemRescue | ❌ not signed: stops at `grub>` |
| Kali Linux Live | ❌ blue **Security Violation** screen |
| Dr.Web LiveDisk | ⚠️ boots, then black screen (Linux 4.13 from 2017: no Core Ultra graphics driver) |
| Rescuezilla, Clonezilla, ShredOS, Ubuntu, Proxmox, Tails, Windows | ⬜ not tested yet |

If something fails: [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
