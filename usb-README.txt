RESCUE + FORENSICS USB
======================
Ventoy drive. Every tool: official source, SHA256-checked.
List of what is here + hashes: ventoy\fetched.json


HOW TO BOOT (no BIOS changes)
-----------------------------
From Windows:   Shift + Restart -> Use a device -> USB
                or:  shutdown /r /o /t 0
At power-on:    one-time boot menu key
                Dell / Lenovo  F12
                HP             F9
                ASUS           F8 or Esc
                MSI            F11
Secure Boot:    first boot on a new PC -> blue MokManager screen
                -> Enroll key from disk -> VTOYEFI -> ENROLL_THIS_KEY_IN_MOKMANAGER.cer
                Your own PCs only. On work / client PCs, ask first.


FORENSICS RULES
---------------
1. Boot CAINE, PALADIN or Kali (forensic mode).
   They do NOT mount disks read-write.
2. Hiren's PE and Windows CAN write to disks.
   Never use them on evidence.
3. Save images to a SEPARATE evidence drive.
   Never to this USB.
4. Hash every image (FTK Imager / Guymager do it for you).
   Write the hash in your notes.
5. Only examine devices you own or are authorized to examine.


QUICK JOBS
----------
RAM capture (live Windows PC, do this FIRST, before shutting down):
    Portable\Forensics -> Magnet RAM Capture
    Save to the evidence drive.

Live triage (live Windows PC):
    Portable\Forensics\velociraptor-*.exe gui
    (or build an offline collector on your own PC first)

Disk image (PC off):
    Boot CAINE -> Guymager -> pick the suspect disk -> E01 -> evidence drive

Backup / clone a disk:      Rescuezilla
Wipe a drive:               ShredOS   (DESTROYS DATA, check the serial)
RAM test:                   Memtest86+ (1 full pass minimum)
Virus scan (PC off):        6. Antivirus -> Dr.Web LiveDisk (Intel 7th gen / 2017 and older)
Virus scan (new PC):        Windows Security -> Scan options -> Defender offline scan
Virus scan (Windows on):    Portable\Antivirus\msert.exe (expires 10 days after download)
Partitions / lost files:    Rescuezilla or CAINE -> GParted / testdisk / photorec
Reset local Windows pwd:    CAINE or SystemRescue -> chntpw  (not BitLocker drives)
Install Windows / Linux:    8. Install an OS

SECURE BOOT NOTE
----------------
SystemRescue is NOT Secure Boot signed. With Secure Boot ON it stops at grub>.
Use it only on PCs with Secure Boot off. Type 'exit' at grub> to go back.
Kali Live: same, shows a blue Security Violation screen. Press Enter, Reset.
Don't enroll keys you didn't check. Turn SB off, use Kali, turn SB back on.


START HERE: HIREN'S (1. Windows toolkit)
----------------------------------------
Is the drive dying?            CrystalDiskInfo  (Good / Caution / Bad)
Copy files off a dead PC:      File Explorer -> copy to another USB
Deleted files:                 Recuva or PhotoRec
Forgot local Windows password: NT Password Edit  (not BitLocker drives)
Fix partitions:                AOMEI Partition Assistant or GParted
What hardware is this?         HWiNFO
NOTE: Hiren's is Windows. It CAN write to the PC's disks.


START HERE: KALI (7. FORENSICS, Secure Boot OFF)
-------------------------------------------------
Your own lab, Hack The Box or TryHackMe ONLY.
1. nmap        what devices and ports are on a network
2. Wireshark   watch network traffic
3. Burp Suite  test websites (Community edition)
4. Metasploit  exploit practice  (msfconsole)
5. hashcat / john   password hash cracking
Boot "Live (forensic mode)" when you must not touch the PC's disks.


TRACES THIS USB LEAVES
----------------------
Booting a live OS (Kali, CAINE, Tails...):
  - The PC's Windows never runs, so no Windows logs are made.
  - The Secure Boot key you enrolled stays in that PC's firmware.
  - Network: the PC's real MAC address + IP show up in the router logs
    (Tails is the exception: random MAC + Tor).
  - Hiren's, Ubuntu, Kali (normal mode) can mount + write to disks.
    CAINE and Kali forensic mode do not.
Plugging this USB into a RUNNING Windows PC:
  - Windows records the USB (name + serial) in the registry and logs.
  - Every program you run from Portable\ leaves execution traces
    (Prefetch, Amcache, etc.). That's normal in incident response:
    write down what you ran and when.
Real anonymity: use a dedicated Tails USB made the official way
(tails.net), not Tails from this Ventoy drive.
