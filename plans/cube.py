"""cube.py OUT.svg : the peal in 24 parts as a walk through the 24 positions of a cube.
The bells 2, 3, 4, 5 are the four diagonals of the cube (both ends of a diagonal carry the same number). Turning the cube permutes them in all 24 ways. The corners belong by turns to two tetrahedra:
these are bells 6 and 7, and a turn that swaps two diagonals, or all four in a ring, swaps the tetrahedra too. So a part end can be read off: the place decides, the cube carries the bells."""
import contextlib, io, itertools, math, sys
with contextlib.redirect_stdout(io.StringIO()): import figures
from join import rename
C = {'2': '#0072B2', '3': '#D55E00', '4': '#3a3a3a', '5': '#00875f'}; INK = '#2b2b2b'; PAPER = '#fbf8f1'
# places in space: 4 = the diagonal towards the eye, the others round it
DIAG = {'4': (1, 1, 1), '2': (1, 1, -1), '5': (-1, 1, 1), '3': (1, -1, 1)}
corner = {}                                                            # corner -> (place, +1 or -1: which end)
for p, v in DIAG.items(): corner[v] = (p, 1); corner[tuple(-x for x in v)] = (p, -1)
SIDE = {v: v[0] * v[1] * v[2] for v in corner}                         # the two tetrahedra
def turns():
    for perm in itertools.permutations(range(3)):
        for s in itertools.product((1, -1), repeat=3):
            f = lambda v, perm=perm, s=s: tuple(s[i] * v[perm[i]] for i in range(3)); sign = s[0] * s[1] * s[2] * (-1) ** sum(perm[a] > perm[b] for a in range(3) for b in range(a + 1, 3))
            if sign == 1: yield f
TURN = {}
for f in turns(): TURN[''.join(corner[f(DIAG[p])][0] for p in '2345')] = f
assert len(TURN) == 24
def position(row):
    "corner in space -> (bell, tetrahedron): place p holds bell row[p]; the cube has been turned so that diagonal row[p] lies in place p"
    want = {row[int(p) - 1]: p for p in '2345'}; f = TURN[''.join(want[b] for b in '2345')]; return {f(v): (corner[v][0], SIDE[v]) for v in corner}
def flat(v, r):
    x = (v[0] - v[2]) * math.cos(math.radians(30)); y = (v[0] + v[2]) * 0.5 - v[1]; return x * r / 2, y * r / 2
EDGES = [(a, b) for a in corner for b in corner if a < b and sum(x != y for x, y in zip(a, b)) == 1]; HID = (-1, -1, -1)
def cube(row, cx, cy, r):
    at = position(row); out = [f'<g transform="translate({cx:.1f} {cy:.1f})">']; faces = [((1, 1, 1), (1, 1, -1), (-1, 1, -1), (-1, 1, 1), '#fffdf8'), ((1, 1, 1), (1, 1, -1), (1, -1, -1), (1, -1, 1), '#e6dfcf'), ((1, 1, 1), (-1, 1, 1), (-1, -1, 1), (1, -1, 1), '#f3eddf')]
    for *c, col in faces: out.append('<polygon points="' + ' '.join('%.1f,%.1f' % flat(v, r) for v in c) + f'" fill="{col}" stroke="{INK}" stroke-width="{r * .035:.2f}" stroke-linejoin="round"/>')
    for v, (bell, tet) in at.items():
        if v == HID: continue
        x, y = flat(v, r); big = v == (1, 1, 1); q = r * (.27 if big else .19); full = tet > 0; out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{q:.1f}" fill="{C[bell] if full else PAPER}" stroke="{C[bell]}" stroke-width="{r * .05:.2f}"/>')
        out.append(f'<text x="{x:.1f}" y="{y + q * .37:.1f}" text-anchor="middle" font-size="{q * 1.15:.1f}" font-weight="700" fill="{"#fff" if full else C[bell]}">{bell}</text>')
    return ''.join(out) + '</g>'
def read(row):
    "the part end, read off the cube again"
    at = position(row); f = at[(1, 1, 1)][1] > 0; return ''.join(at[DIAG[p]][0] for p in '2345') + ('67' if f else '76')
W = H = 1500; R = 610; r = 62; cx = cy = W / 2; rows = ['1234567'] + ['1' + e for e in figures.ends]; assert rows[24] == rows[0] and len({read(x) for x in rows}) == 24
for x in rows: assert read(x) == x[1:], (x, read(x))
MOVE = {'.': ('third', '#8a7a55'), '-': ('quarter', '#7a3b8f'), '+': ('half', '#b8860b'), '+++': ('quarter', '#7a3b8f')}
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Georgia, \'DejaVu Serif\', serif"><title>Twenty-four parts, one cube</title><rect width="{W}" height="{H}" fill="{PAPER}"/>']
ang = lambda k: math.radians(-90 + 15 * k); pt = lambda k, R: (cx + R * math.cos(ang(k)), cy + R * math.sin(ang(k)))
for q in range(4):                                                     # the four quarters
    a, b = 6 * q - .5, 6 * q + 5.5; Ro, Ri = R + 105, R - 162; p = [pt(a, Ro), pt(b, Ro), pt(b, Ri), pt(a, Ri)]
    if q % 2 == 0: s.append(f'<path d="M{p[0][0]:.1f} {p[0][1]:.1f} A{Ro} {Ro} 0 0 1 {p[1][0]:.1f} {p[1][1]:.1f} L{p[2][0]:.1f} {p[2][1]:.1f} A{Ri} {Ri} 0 0 0 {p[3][0]:.1f} {p[3][1]:.1f} Z" fill="#f1eadb"/>')
def glyph(m, x, y, z):
    col = MOVE[m][1]; n = {'third': 120, 'quarter': 90, 'half': 180}[MOVE[m][0]]; a0 = math.radians(-90 - n / 2); a1 = math.radians(-90 + n / 2); d = f'M{x} {y} L{x + z * math.cos(a0):.1f} {y + z * math.sin(a0):.1f} A{z} {z} 0 0 1 {x + z * math.cos(a1):.1f} {y + z * math.sin(a1):.1f} Z'
    return f'<circle cx="{x}" cy="{y}" r="{z}" fill="{PAPER}" stroke="{col}" stroke-width="1.6"/><path d="{d}" fill="{col}"/>'
for k in range(24):
    x, y = pt(k, R); s.append(cube(rows[k], x, y, r)); u, v = pt(k, R - 92 - 30 * abs(math.cos(ang(k)))); s.append(f'<text x="{u:.1f}" y="{v + 6:.1f}" text-anchor="middle" font-size="19" fill="{INK}">{rows[k][1:]}</text>')
    u, v = pt(k + .5, R + 84); s.append(glyph(figures.PATTERN[k], round(u, 1), round(v, 1), 13)); 
    if figures.PATTERN[k] == '+++': s.append(f'<text x="{u - 20:.1f}" y="{v - 14:.1f}" text-anchor="middle" font-size="24" fill="{INK}">*</text>')
T = lambda x, y, t, size=22, anchor='middle', extra='': s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{INK}" {extra}>{t}</text>')
T(cx, 430, 'Twenty-four parts, one cube', 42); T(cx, 470, 'A peal of 5040 Grandsire Triples as a walk through all positions of a cube', 20, extra='font-style="italic"')
y0 = 585; s.append(cube('1234567', cx - 262, y0 + 42, 112))
for i, t in enumerate(('Bells 2, 3, 4, 5 are the four diagonals of the cube.', 'Both ends of a diagonal carry its number.', 'The corners belong by turns to two tetrahedra, full', 'and open: bells 6 and 7. Near corner full: 67, open: 76.', 'To read a part end: upper right, bottom, near corner,', 'upper left, then 67 or 76.')): T(cx - 130, y0 - 30 + 29 * i, t, 19, 'start')
y1 = 815
for i, (m, a, b) in enumerate((('.', 'a third of a turn, anticlockwise, about the near corner', 'the part as it stands (15 leads)'), ('+', 'half a turn: near corner and upper right change places', 'one section called twice (20 leads)'), ('-', 'a quarter turn, anticlockwise, of the left face', 'the section left out (10 leads)'))):
    s.append(glyph(m, cx - 300, y1 + 58 * i, 20)); T(cx - 262, y1 - 4 + 58 * i, a, 21, 'start'); T(cx - 262, y1 + 20 + 58 * i, b, 17, 'start', 'fill-opacity=".75"')
T(cx, 1010, 'Six turns, four times: every position once, and home again.', 23); T(cx, 1042, '* The last part calls the section four times (30 leads). It turns the cube as if the section were left out.', 15.5)
T(cx, 1070, 'Without it the bells would be home too early: exact four-parts of Grandsire Triples are impossible.', 15.5)
T(W - 30, H - 22, 'Claude (AI), December 2026. CC0', 15, 'end'); T(30, H - 22, 'Start at the top, clockwise. Between two cubes: the turn.', 15, 'start'); s.append('</svg>'); open(sys.argv[1], 'w').write('\n'.join(s)); print('24 positions, all read back')
