"""rings.py OUT.svg : the 70 circles of three bells, sorted by the part end 2341657 into 17 rings of four and one of two, black and white in turn."""
import math, sys
from itertools import permutations
G = "2341657"; g = str.maketrans("1234567", G)
def circle(x): i = x.index(min(x)); return x[i:]+x[:i]
C = sorted({circle("".join(x)) for x in permutations("1234567", 3)}); rings = []; seen = set()
for c in C:
    if c not in seen:
        r = [c]
        while (n := circle(r[-1].translate(g))) != c: r.append(n)
        seen |= set(r); rings.append(r)
rings.sort(key=lambda r: (-len(r), r)); assert [len(r) for r in rings] == [4]*17+[2]
W, H, R, N = 150, 128, 45, 19; cols = 6; rows = 3; out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cols*W} {rows*H}" width="{cols*W}" height="{rows*H}" font-family="Helvetica, Arial, sans-serif" font-size="13" text-anchor="middle">',
    f'<title>The 70 circles in 18 rings, black and white in turn. The part end {G} goes one step along each arrow.</title>', f'<rect width="{cols*W}" height="{rows*H}" fill="#ffffff"/>',
    '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9" fill="none" stroke="#777" stroke-width="1.6"/></marker></defs>']
for k, r in enumerate(rings):
    x0 = W*(k % cols)+W/2; y0 = H*(k//cols)+H/2; n = len(r); p = [(x0+R*math.cos(a), y0+R*math.sin(a)) for a in (2*math.pi*i/n-math.pi*(3/4 if n == 4 else 1) for i in range(n))]
    for i in range(n):
        (x, y), (u, v) = p[i], p[(i+1) % n]; d = math.dist((x, y), (u, v)); s = (N+2)/d; bend = 14 if n == 2 else 9; mx, my = (x+u)/2+bend*(v-y)/d, (y+v)/2-bend*(u-x)/d
        def edge(px, py): e = math.dist((px, py), (mx, my)); return px+(mx-px)*(N+3)/e, py+(my-py)*(N+3)/e
        a, b = edge(x, y), edge(u, v); out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{mx:.1f} {my:.1f} {b[0]:.1f} {b[1]:.1f}" fill="none" stroke="#777" stroke-width="1.4" marker-end="url(#a)"/>')
    for i, c in enumerate(r):
        x, y = p[i]; black = i % 2 == 0; out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{N}" fill="{"#222222" if black else "#ffffff"}" stroke="#222222" stroke-width="1.5"/><text x="{x:.1f}" y="{y+4.6:.1f}" fill="{"#ffffff" if black else "#222222"}">{c}</text>')
out.append('</svg>'); open(sys.argv[1], "w").write("\n".join(out)+"\n"); print(len(rings), "rings,", sum(map(len, rings)), "circles")
