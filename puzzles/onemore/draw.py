"""draw.py : pictures of the arrangements coins-KxN.txt, one SVG each.  Copper: coins of a block that stands on the floor; silver: of a block that hangs from the ceiling; pale: the others.  In frames 5 or 6 high: columns that stand on the floor, and those between them."""
import os, sys
from math import sqrt
H = os.path.dirname(os.path.abspath(__file__)); S = sqrt(3)/2
def picture(K, N, cut=None):
    P = [tuple(map(float, l.split())) for l in open(f'{H}/coins-{K}x{N}.txt')]; T = K-1; cut = cut or N; rows = -(-N//cut); u = 40 if N < 12 else 30; gap = 1.1; o = []; w = min(N, cut)*u+20; h = rows*K*u+(rows-1)*gap*u+20
    def kind(y):
        if K > 4: return 'c' if abs(y-round(y)) < .02 else 's'          # whole columns
        a = any(abs(y-k*S) < .02 for k in range(K)); b = any(abs(T-y-k*S) < .02 for k in range(K)); return 'g' if a == b else 'c' if a else 's'
    for r in range(rows):
        x0, y0 = r*cut, 10+r*(K+gap)*u; n = min(cut, N-x0)
        o.append(f'<g transform="translate({10-x0*u:g} {y0:g})"><clipPath id="c{K}x{N}r{r}"><rect x="{x0*u-3}" y="-3" width="{n*u+6}" height="{K*u+6}"/></clipPath><g clip-path="url(#c{K}x{N}r{r})">')
        o.append(f'<rect x="0" y="0" width="{N*u}" height="{K*u}" class="f"/>')
        for x, y in P:
            if x0-1 < x < x0+n: o.append(f'<circle cx="{(x+.5)*u:.2f}" cy="{(T-y+.5)*u:.2f}" r="{u/2-.6:g}" class="{kind(y)}"/>')
        o.append('</g></g>')
    css = '.f{fill:#fffdf6;stroke:#5b4630;stroke-width:3}.c{fill:#d39a5f;stroke:#6d4320}.s{fill:#b9c3cc;stroke:#47525c}.g{fill:#eee6d2;stroke:#7a6f55}svg{background:#fcfcfb}'
    open(f'{H}/frame-{K}x{N}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}"><style>{css}</style><rect width="100%" height="100%" fill="#fcfcfb"/>'+''.join(o)+'</svg>\n'); print(K, N, len(P), 'coins')
picture(5, 8); picture(6, 8); picture(4, 23); picture(3, 28); picture(3, 43, 22)
