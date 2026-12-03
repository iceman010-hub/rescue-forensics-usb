# 🔍 Forensics rules + traces

## ⚖️ First rule

Only examine devices **you own** or are **authorized in writing** to examine.

---

## 🧪 Rules for evidence

1. **RAM first.** If the PC is on, capture RAM before shutting it down
   (Magnet RAM Capture → save to the evidence drive). It's gone after power-off.
2. **Boot a forensic OS** for disk images: PALADIN, CAINE, or Kali **forensic mode**.
   They don't mount the PC's disks read-write.
3. **Never** use Hiren's or Windows on evidence. They **can write** to disks.
4. Save images to a **separate evidence drive**. Never to the toolkit USB.
5. **Hash** every image (PALADIN / Guymager / FTK Imager do it for you).
   Write the hash, date, time and what you did in your notes.

```mermaid
flowchart LR
    A{PC on?} -- yes --> R[Magnet RAM Capture<br/>to evidence drive]
    R --> S[Shut down]
    A -- no --> B
    S --> B[Boot PALADIN / CAINE]
    B --> I[Image disk → E01<br/>to evidence drive]
    I --> H[Record the hash]
    H --> W[Analyze the COPY<br/>on your workstation]
```

---

## 👣 Traces this USB leaves

### Booting a live OS (PALADIN, CAINE, Kali, Tails…)
- ✅ The PC's Windows never runs → no Windows logs.
- ⚠️ The Ventoy **Secure Boot key** you enrolled stays in that PC's firmware.
- ⚠️ On a network, the router sees the PC's real **MAC address** and IP.
  (Tails is different: random MAC + Tor.)
- ⚠️ Hiren's, Ubuntu and Kali **normal** mode can mount and write to disks.

### Plugging the USB into a running Windows PC
- ⚠️ Windows logs the USB (name + serial) in the registry and event logs.
- ⚠️ Every program you run leaves execution traces (Prefetch, Amcache…).
- That's normal in incident response: **write down what you ran and when**.

### Real anonymity
Use a **dedicated Tails USB** made the official way (tails.net),
not Tails from this Ventoy drive (no persistence, extra layer of trust).
