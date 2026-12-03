"""Draws docs/images/menu-map.svg.

Flat, monotone style: one dark background, no gradients, glows or shadows.
Dyslexia-friendly: 2 columns so text can be big (GitHub shrinks wide images),
no all-caps, extra line spacing, high contrast.
Color is used only as a thin accent per tile, so you can find each folder fast.

Edit the cards list, then run:  py docs/images/make_menu_map.py docs/images/menu-map.svg
"""
import sys

W, H = 1000, 1420
FONT = 'font-family="Segoe UI, Inter, Helvetica, Arial, sans-serif"'

BG = "#0e1014"      # page
CARD = "#15181e"    # tile
LINE = "#252a33"    # borders + dividers
TEXT = "#e6e8eb"    # main text
MUTED = "#a9b0bc"   # secondary text
FAINT = "#6b7380"   # numbers, bullets
WARN = "#d4a24c"    # caution tags
DANGER = "#d0605a"  # data-loss tags

# Simple line icons, drawn in a 24x24 box centered on 0,0 (stroke only).
ICON = {
    "win": '<path d="M-9 -9h8v8h-8zM1 -9h8v8h-8zM-9 1h8v8h-8zM1 1h8v8h-8z"/>',
    "disk": '<ellipse cx="0" cy="-6" rx="9" ry="3.5"/><path d="M-9 -6v12c0 2 4 3.5 9 3.5s9-1.5 9-3.5v-12M-9 0c0 2 4 3.5 9 3.5s9-1.5 9-3.5"/>',
    "wipe": '<path d="M-10 -7h20M-3 -10h6M-7 -7l1.5 17h11l1.5-17M-2 -2v8M2 -2v8"/>',
    "chip": '<path d="M-7 -7h14v14h-14zM-3 -3h6v6h-6zM-3 -10v3M3 -10v3M-3 7v3M3 7v3M-10 -3h3M-10 3h3M7 -3h3M7 3h3"/>',
    "lens": '<circle cx="-2" cy="-2" r="7"/><path d="M3 3l7 7"/>',
    "inst": '<path d="M0 -10v12M-5 -3l5 5 5-5M-9 4v5h18v-5"/>',
    "live": '<circle r="9.5"/><path d="M-3 -5v10l8-5z"/>',
    "case": '<path d="M-10 -5h20v14h-20zM-4 -5v-4h8v4M-10 1h20"/>',
}

# (number, title, subtitle, icon, accent, items, tag)  tag = (text, color) or None
cards = [
    ("01", "Windows toolkit", "WinPE desktop", "win", "#5b8def",
     ["Hiren's BootCD PE", "Passwords · partitions · recovery"], ("Can write to disks", WARN)),
    ("02", "Backup + clone", "Whole-disk images", "disk", "#4fa9b8",
     ["Rescuezilla", "Clonezilla"], None),
    ("03", "Disk wipe", "Secure erase", "wipe", "#c9625c",
     ["ShredOS (nwipe)"], ("Destroys data", DANGER)),
    ("04", "Hardware tests", "RAM + drive health", "chip", "#c99a4c",
     ["Memtest86+", "CrystalDiskInfo (portable)"], None),
    ("07", "Forensics", "Read-only boot", "lens", "#5fae7e",
     ["PALADIN", "CAINE", "Kali Live (Secure Boot OFF)"], ("Read-only", MUTED)),
    ("08", "Install an OS", "Installers", "inst", "#8d84d0",
     ["Windows 11", "Ubuntu Desktop", "Proxmox VE"], ("Erases target disk", DANGER)),
    ("09", "Live systems", "Run without installing", "live", "#bf7294",
     ["Tails · via Tor", "SystemRescue", "Dr.Web LiveDisk (PCs to 2017)"], ("SystemRescue: Secure Boot OFF", WARN)),
    ("+", "Portable tools", "Run on a live Windows PC", "case", "#8b93a1",
     ["Velociraptor · Magnet tools", "Zimmerman tools (24)", "Sysinternals · TestDisk"], None),
]

stats = [("14", "bootable ISOs"), ("30+", "portable tools"),
         ("100%", "checked by hash or signature"), ("$0", "free and legal, no cracks")]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
     f'<rect width="{W}" height="{H}" rx="8" fill="{BG}"/>']

# Header: left-aligned, plain white title, thin rule under it.
x0 = 36
o.append(f'<text x="{x0}" y="62" fill="{TEXT}" font-size="38" font-weight="600">Rescue + Forensics USB: boot menu</text>')
o.append(f'<text x="{x0}" y="102" fill="{MUTED}" font-size="21">'
         f'Ventoy 1.1.18  ·  Secure Boot ON  ·  every file checked</text>')
o.append(f'<line x1="{x0}" y1="128" x2="{W - x0}" y2="128" stroke="{LINE}"/>')

# Tiles: 2 x 4 grid, flat, 1px border, thin colored bar on the left.
cw, ch, gap, top = 452, 262, 24, 156
for i, (num, title, sub, ic, col, items, tag) in enumerate(cards):
    x = x0 + (i % 2) * (cw + gap)
    y = top + (i // 2) * (ch + gap)
    o.append(f'<g transform="translate({x} {y})">')
    o.append(f'<rect width="{cw}" height="{ch}" rx="6" fill="{CARD}" stroke="{LINE}"/>')
    o.append(f'<rect x="0" y="0" width="4" height="{ch}" fill="{col}"/>')
    o.append(f'<g transform="translate(40 44) scale(1.3)" fill="none" stroke="{col}" stroke-width="1.7" '
             f'stroke-linecap="round" stroke-linejoin="round">{ICON[ic]}</g>')
    o.append(f'<text x="{cw - 22}" y="42" text-anchor="end" fill="{FAINT}" font-size="18" '
             f'font-family="Consolas, Menlo, monospace">{num}</text>')
    o.append(f'<text x="74" y="42" fill="{TEXT}" font-size="25" font-weight="600">{esc(title)}</text>')
    o.append(f'<text x="74" y="68" fill="{MUTED}" font-size="18">{esc(sub)}</text>')
    o.append(f'<line x1="22" y1="88" x2="{cw - 22}" y2="88" stroke="{LINE}"/>')
    for k, it in enumerate(items):
        yy = 122 + k * 32
        o.append(f'<line x1="24" y1="{yy - 7}" x2="32" y2="{yy - 7}" stroke="{FAINT}" stroke-width="2"/>'
                 f'<text x="44" y="{yy}" fill="{TEXT}" font-size="21">{esc(it)}</text>')
    if tag:
        t, tc = tag
        o.append(f'<rect x="24" y="{ch - 31}" width="9" height="9" fill="{tc}"/>'
                 f'<text x="44" y="{ch - 20}" fill="{tc}" font-size="19" font-weight="600">{esc(t)}</text>')
    o.append('</g>')

# Stats: one plain row, number on top, label under it, thin dividers.
sy = top + 4 * ch + 3 * gap + 30
sw = (W - 2 * x0) / 4
o.append(f'<line x1="{x0}" y1="{sy}" x2="{W - x0}" y2="{sy}" stroke="{LINE}"/>')
for i, (big, small) in enumerate(stats):
    x = x0 + i * sw
    if i:
        o.append(f'<line x1="{x}" y1="{sy + 20}" x2="{x}" y2="{sy + 96}" stroke="{LINE}"/>')
    o.append(f'<text x="{x + sw / 2}" y="{sy + 56}" text-anchor="middle" fill="{TEXT}" font-size="34" font-weight="600">{big}</text>'
             f'<text x="{x + sw / 2}" y="{sy + 88}" text-anchor="middle" fill="{MUTED}" font-size="17">{esc(small)}</text>')

o.append('</svg>')
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(o))
