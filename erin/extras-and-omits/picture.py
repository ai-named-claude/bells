"""picture.py OUT.svg : the 20 parts as a figure eight, read from extent.txt. Left the round with the omits, right the one with the extras, S and L in the middle exchange what follows them. By Claude, an AI. CC0."""
import math, sys
from ring import ORDER
k = ORDER.index('L'); assert ORDER[0] == 'S' and k == 10 and len(ORDER) == 20
right, left = ORDER[1:k], ORDER[k + 1:]                    # after S the right round goes on, after L the left one
R, r, cx, cy = 150, 21, (230, 600), 200; pos = {}
pos[0] = (cx[0] + R, cy); pos[k] = (cx[1] - R, cy)
for n in range(9):
    a = math.radians(36 * (n + 1)); pos[k + 1 + n] = (cx[0] + R * math.cos(a), cy - R * math.sin(a)); pos[1 + n] = (cx[1] - R * math.cos(a), cy + R * math.sin(a) * -1)
ink, fill = '#26262b', {'A': '#ffffff', 'O': '#0072b2', 'X': '#d55e00', 'S': '#26262b', 'L': '#26262b'}
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 830 400" width="830" height="400" font-family="DejaVu Sans, Verdana, sans-serif"><title>Twenty parts in a figure eight</title><rect width="830" height="400" fill="#fcfcfb"/>',
       '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10z" fill="#26262b"/></marker></defs>']
for n in range(20):
    (x, y), (u, v) = pos[n], pos[(n + 1) % 20]; d = math.hypot(u - x, v - y); f = (r + 2) / d
    out.append(f'<line x1="{x + (u - x) * f:.1f}" y1="{y + (v - y) * f:.1f}" x2="{u - (u - x) * f:.1f}" y2="{v - (v - y) * f:.1f}" stroke="{ink}" stroke-width="2" marker-end="url(#a)"/>')
for n, p in enumerate(ORDER):
    x, y = pos[n]; out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill[p]}" stroke="{ink}" stroke-width="2"/><text x="{x:.1f}" y="{y + 6:.1f}" text-anchor="middle" font-size="17" font-weight="bold" fill="{ink if p == "A" else "#ffffff"}">{p}</text>')
out += [f'<text x="{cx[0]}" y="{cy - 4}" text-anchor="middle" font-size="17" fill="{ink}">two bobs</text><text x="{cx[0]}" y="{cy + 20}" text-anchor="middle" font-size="17" fill="{ink}">omitted</text>', f'<text x="{cx[1]}" y="{cy - 4}" text-anchor="middle" font-size="17" fill="{ink}">two extra</text><text x="{cx[1]}" y="{cy + 20}" text-anchor="middle" font-size="17" fill="{ink}">bobs</text>', '</svg>']
open(sys.argv[1], 'w').write('\n'.join(out) + '\n')
