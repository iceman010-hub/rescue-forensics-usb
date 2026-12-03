"""Draws docs/images/menu-map.svg.

Edit the cards list, then run:  py docs/images/make_menu_map.py docs/images/menu-map.svg
"""
import sys
W,H=1200,715
F='font-family="Segoe UI, Inter, Helvetica, Arial, sans-serif"'
ICON={
"win":'<rect x="-11" y="-11" width="10" height="10" rx="1.5"/><rect x="1" y="-11" width="10" height="10" rx="1.5"/><rect x="-11" y="1" width="10" height="10" rx="1.5"/><rect x="1" y="1" width="10" height="10" rx="1.5"/>',
"disk":'<ellipse cx="0" cy="-7" rx="11" ry="4.5"/><path d="M-11 -7v13c0 2.5 5 4.5 11 4.5s11-2 11-4.5v-13" fill="none" stroke-width="2.2"/><path d="M-11 0c0 2.5 5 4.5 11 4.5s11-2 11-4.5" fill="none" stroke-width="2.2"/>',
"wipe":'<rect x="-9" y="-6" width="18" height="17" rx="2.5" fill="none" stroke-width="2.2"/><path d="M-12 -9h24M-4 -12h8M-3 -1v8M3 -1v8" stroke-width="2.2" fill="none"/>',
"chip":'<rect x="-8" y="-8" width="16" height="16" rx="2.5" fill="none" stroke-width="2.2"/><rect x="-3.5" y="-3.5" width="7" height="7" rx="1"/><path d="M-4 -12v4M0 -12v4M4 -12v4M-4 8v4M0 8v4M4 8v4M-12 -4h4M-12 0h4M-12 4h4M8 -4h4M8 0h4M8 4h4" stroke-width="1.8" fill="none"/>',
"lens":'<circle cx="-3" cy="-3" r="8" fill="none" stroke-width="2.6"/><path d="M3 3l8 8" stroke-width="3.2" stroke-linecap="round" fill="none"/>',
"inst":'<path d="M0 -12v14M-6 -4l6 6 6-6" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M-11 4v6h22v-6" stroke-width="2.4" fill="none" stroke-linejoin="round"/>',
"live":'<circle r="11" fill="none" stroke-width="2.2"/><path d="M-3.5 -6v12l9.5-6z"/>',
"case":'<rect x="-12" y="-6" width="24" height="16" rx="2.5" fill="none" stroke-width="2.2"/><path d="M-4 -6v-4h8v4M-12 1h24" stroke-width="2.2" fill="none"/>',
}
cards=[
("01","Windows toolkit","WinPE desktop","win","#3b82f6",["Hiren's BootCD PE","Passwords · partitions · recovery"],("CAN WRITE TO DISKS","#f59e0b")),
("02","Backup + clone","Whole-disk images","disk","#06b6d4",["Rescuezilla","Clonezilla"],None),
("03","Disk wipe","Secure erase","wipe","#ef4444",["ShredOS (nwipe)"],("DESTROYS DATA","#ef4444")),
("04","Hardware tests","RAM + drive health","chip","#f59e0b",["Memtest86+","CrystalDiskInfo (portable)"],None),
("07","Forensics","Read-only boot","lens","#22c55e",["PALADIN","CAINE","Kali Live (Secure Boot OFF)"],("READ-ONLY","#22c55e")),
("08","Install an OS","Installers","inst","#a78bfa",["Windows 11","Ubuntu Desktop","Proxmox VE"],("ERASES TARGET DISK","#a78bfa")),
("09","Live systems","Run without installing","live","#ec4899",["Tails · via Tor","SystemRescue","Dr.Web LiveDisk (PCs to 2017)"],("SYSTEMRESCUE: SECURE BOOT OFF","#f59e0b")),
("+","Portable tools","Run on a live Windows PC","case","#94a3b8",["Velociraptor · Magnet tools","Zimmerman tools (24)","Sysinternals · TestDisk"],None),
]
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {F}>',
'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a0f1e"/><stop offset="1" stop-color="#111a2e"/></linearGradient>
<radialGradient id="glow" cx="0.5" cy="0" r="0.7"><stop offset="0" stop-color="#3b82f6" stop-opacity="0.28"/><stop offset="1" stop-color="#3b82f6" stop-opacity="0"/></radialGradient>
<linearGradient id="title" x1="0" x2="1"><stop offset="0" stop-color="#60a5fa"/><stop offset="0.5" stop-color="#a78bfa"/><stop offset="1" stop-color="#34d399"/></linearGradient>
<linearGradient id="card" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#18223a"/><stop offset="1" stop-color="#121a2d"/></linearGradient>
<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff" stroke-opacity="0.035"/></pattern>
<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity="0.45"/></filter>
</defs>''',
f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/><rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/><rect width="{W}" height="{H}" rx="18" fill="url(#glow)"/>',
# header
'<g transform="translate(600 34)"><rect x="-74" y="-13" width="148" height="26" rx="13" fill="#3b82f6" fill-opacity="0.15" stroke="#3b82f6" stroke-opacity="0.5"/><text y="5" text-anchor="middle" fill="#93c5fd" font-size="12" font-weight="700" letter-spacing="2.5">BOOT MENU MAP</text></g>',
'<text x="600" y="88" text-anchor="middle" fill="url(#title)" font-size="36" font-weight="800" letter-spacing="1.5">Rescue + Forensics USB</text>',
'<text x="600" y="120" text-anchor="middle" fill="#94a3b8" font-size="15">Ventoy 1.1.18  ·  Secure Boot ON  ·  every file hash- or signature-checked</text>',
]
cw,ch,gap,x0=265,210,20,40
for i,(num,title,sub,ic,col,items,tag) in enumerate(cards):
    x=x0+(i%4)*(cw+gap); y=155+(i//4)*(ch+gap)
    o.append(f'<g transform="translate({x} {y})">')
    o.append(f'<rect width="{cw}" height="{ch}" rx="16" fill="url(#card)" stroke="{col}" stroke-opacity="0.35" filter="url(#sh)"/>')
    o.append(f'<rect x="16" y="0" width="{cw-32}" height="3" rx="1.5" fill="{col}"/>')
    o.append(f'<rect x="{cw-52}" y="12" width="36" height="18" rx="9" fill="{col}" fill-opacity="0.14"/><text x="{cw-34}" y="25" text-anchor="middle" fill="{col}" font-size="11" font-weight="800" letter-spacing="1">{num}</text>')
    o.append(f'<circle cx="38" cy="52" r="23" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.6"/>')
    o.append(f'<g transform="translate(38 52)" fill="{col}" stroke="{col}">{ICON[ic]}</g>')
    o.append(f'<text x="72" y="50" fill="#f8fafc" font-size="18" font-weight="700">{title}</text>')
    o.append(f'<text x="72" y="70" fill="#94a3b8" font-size="12.5">{sub}</text>')
    o.append(f'<line x1="18" y1="92" x2="{cw-18}" y2="92" stroke="#ffffff" stroke-opacity="0.07"/>')
    for k,it in enumerate(items):
        yy=116+k*22
        o.append(f'<circle cx="26" cy="{yy-4.5}" r="3" fill="{col}"/><text x="38" y="{yy}" fill="#e2e8f0" font-size="14">{it.replace("&","&amp;")}</text>')
    if tag:
        t,tc=tag; tw=len(t)*6.9+22
        o.append(f'<rect x="18" y="{ch-32}" width="{tw:.0f}" height="20" rx="10" fill="{tc}" fill-opacity="0.15" stroke="{tc}" stroke-opacity="0.55"/><text x="{18+tw/2:.0f}" y="{ch-18}" text-anchor="middle" fill="{tc}" font-size="10.5" font-weight="700" letter-spacing="0.8">{t}</text>')
    o.append('</g>')
stats=[("14","bootable ISOs","#60a5fa"),("30+","portable tools","#94a3b8"),("100%","hash / signature verified","#34d399"),("$0","free + legal, no cracks","#a78bfa")]
for i,(big,small,col) in enumerate(stats):
    x=x0+i*(cw+gap); y=625
    o.append(f'<g transform="translate({x} {y})"><rect width="{cw}" height="62" rx="14" fill="#ffffff" fill-opacity="0.03" stroke="#ffffff" stroke-opacity="0.08"/><text x="20" y="41" fill="{col}" font-size="28" font-weight="800">{big}</text><text x="{20+len(big)*17+10}" y="38" fill="#cbd5e1" font-size="14">{small}</text></g>')
o.append('</svg>')
open(sys.argv[1],"w",encoding="utf-8").write("\n".join(o))
