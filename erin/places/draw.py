"""five.svg: the five patterns and the calls between them"""
from five_planes import LINES, WAYS
W, H = 920, 560; CW, CH = 170, 178; INK, SOFT, PLAIN, BOB = "#22303c", "#8a97a3", "#1d6fa5", "#b5471f"
POS = {"B": (40, 40), "C": (360, 40), "D": (360, 330), "E": (40, 330), "A": (690, 185)}
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Five cards A to E, each with seven lines of three places. Bob leads from B to C and from C to D, plain from D to E, from E to B and from A to A.">',
     f'<rect width="{W}" height="{H}" fill="#fbfaf6"/>',
     '<defs>' + "".join(f'<marker id="{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for n, c in (("p", PLAIN), ("b", BOB))) + '</defs>']
def card(n):
    x, y = POS[n]; o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="10" fill="#fff" stroke="{SOFT}"/>')
    o.append(f'<text x="{x - 10}" y="{y + 18}" font-size="20" font-weight="bold" fill="{INK}" text-anchor="end">{n}</text>')
    px = lambda p: x + 23 + (p - 1)*20 + (6 if p > 3 else 0)
    o.append(f'<rect x="{px(1) - 10}" y="{y + 24}" width="60" height="{CH - 32}" rx="6" fill="#f0ede2"/>')
    for p in range(1, 8): o.append(f'<text x="{px(p)}" y="{y + 18}" font-size="12" fill="{SOFT}" text-anchor="middle">{p}</text>')
    for i, l in enumerate(LINES[n].split()):
        yy = y + 36 + i*20; q = [px(int(c)) for c in l]; mark = l in ("123", "456", "457", "467", "567"); c = INK if not mark else "#7a3d8c"
        o.append(f'<line x1="{q[0]}" x2="{q[2]}" y1="{yy}" y2="{yy}" stroke="{c}" stroke-width="{3 if mark else 1.4}"/>' + "".join(f'<circle cx="{t}" cy="{yy}" r="5.2" fill="{c}"/>' for t in q))
def arrow(d, call, tx, ty):
    c, m = (PLAIN, "p") if call == "plain" else (BOB, "b")
    o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="3" marker-end="url(#{m})"/><text x="{tx}" y="{ty}" font-size="17" fill="{c}" text-anchor="middle">{call}</text>')
for n in LINES: card(n)
mid = CH / 2
assert WAYS == {"A": ("plain", "A"), "B": ("bob", "C"), "C": ("bob", "D"), "D": ("plain", "E"), "E": ("plain", "B")}
arrow(f"M{40 + CW + 6} {40 + mid}H{360 - 30}", "bob", 275, 40 + mid - 10)
arrow(f"M{360 + CW/2} {40 + CH + 6}V{330 - 6}", "bob", 360 + CW/2 + 28, 280)
arrow(f"M{360 - 30} {330 + mid}H{40 + CW + 6}", "plain", 275, 330 + mid - 10)
arrow(f"M{40 + CW/2} {330 - 6}V{40 + CH + 6}", "plain", 40 + CW/2 - 30, 280)
arrow(f"M{690 + 45} {185 + CH + 4}C{690 + 30} {185 + CH + 62} {690 + CW - 30} {185 + CH + 62} {690 + CW - 45} {185 + CH + 6}", "plain", 690 + CW/2, 185 + CH + 72)
o.append('</svg>'); open("five.svg", "w").write("\n".join(o) + "\n"); print("five.svg")
