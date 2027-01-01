"""seven.svg: the seven lines of the nim plane, and the beginning of the block from 1234567"""
import math
from nim import rule, after
INK, SOFT, PLAIN, BOB = "#22303c", "#8a97a3", "#1d6fa5", "#b5471f"; LINES = [(1, 3, 2), (1, 5, 4), (2, 6, 4), (1, 7, 6), (2, 7, 5), (4, 7, 3)]; S = 300; X, Y = 50, 48; h = S * math.sqrt(3) / 2
P = {1: (X + S / 2, Y), 2: (X, Y + h), 4: (X + S, Y + h)}; mid = lambda a, b: ((P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2); P[3], P[5], P[6] = mid(1, 2), mid(1, 4), mid(2, 4); P[7] = (X + S / 2, Y + 2 * h / 3)
assert all(a ^ b ^ c == 0 for a, b, c in LINES + [(3, 5, 6)])
W, H = 760, 370
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Left: seven points, 1 to 7, and seven lines of three: 1 2 3, 1 4 5, 1 6 7, 2 4 6, 2 5 7, 3 4 7 and, as a circle, 3 5 6. Right: the first eight sixes from 1234567, with the bells in places 1, 4 and 7 marked and the call.">', f'<rect width="{W}" height="{H}" fill="#fbfaf6"/>']
for a, _, b in LINES: o.append(f'<line x1="{P[a][0]:.1f}" y1="{P[a][1]:.1f}" x2="{P[b][0]:.1f}" y2="{P[b][1]:.1f}" stroke="{SOFT}" stroke-width="3"/>')
r = math.dist(P[7], P[6]); assert all(abs(math.dist(P[7], P[k]) - r) < 1e-9 for k in (3, 5, 6)); o.append(f'<circle cx="{P[7][0]:.1f}" cy="{P[7][1]:.1f}" r="{r:.1f}" fill="none" stroke="{SOFT}" stroke-width="3"/>')
for k, (x, y) in P.items(): o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="#fff" stroke="{INK}" stroke-width="2.5"/><text x="{x:.1f}" y="{y + 7:.1f}" font-size="21" font-weight="bold" fill="{INK}" text-anchor="middle">{k}</text>')
x0, dx, y0, dy = 430, 27, 58, 36
for p in range(7): o.append(f'<text x="{x0 + p * dx}" y="{y0 - 26}" font-size="12" fill="{SOFT}" text-anchor="middle">{p + 1}</text>')
q = (1, 2, 3, 4, 5, 6, 7)
for i in range(8):
    y = y0 + i * dy; c = rule(q); col = BOB if c == "bob" else PLAIN
    for p, b in enumerate(q):
        if p in (0, 3, 6): o.append(f'<circle cx="{x0 + p * dx}" cy="{y}" r="13" fill="{col}"/>')
        o.append(f'<text x="{x0 + p * dx}" y="{y + 6}" font-size="18" fill="{"#fff" if p in (0, 3, 6) else INK}" text-anchor="middle">{b}</text>')
    o.append(f'<text x="{x0 + 7 * dx + 4}" y="{y + 6}" font-size="17" fill="{col}">{c}</text>'); q = after(q)
o.append('</svg>'); open("seven.svg", "w").write("\n".join(o) + "\n"); print("seven.svg")
