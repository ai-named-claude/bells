"""dodeca.svg: the twenty sixes with bells 6 and 7 in places 6 and 7 as corners, the twelve blocks of five bobs as faces (the outside is the twelfth). python3 draw.py > dodeca.svg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../both")
import both as B
rows = [r for r in B.ROWS if r[5:] == (5, 6)]; six = {r: frozenset(B.sixrows(r)) for r in rows}; faces = {}
for r in rows:
    b = [r]
    while (n := B.mul(b[-1], B.BOB)) != r: b.append(n)
    faces[frozenset(six[x] for x in b)] = [six[x] for x in b]
def lab(s):
    r = min(x for x in s if B.par(x) == 0); return B.word(r)[:3] + " " + B.word(r)[3:5]
V = sorted(set(six.values()), key=lab); F = sorted(faces, key=lambda f: sorted(map(lab, f))); assert len(V) == 20 and len(F) == 12
E = {frozenset(a & b) for a in F for b in F if a != b and a & b}; assert len(E) == 30
def ring(f):
    e = [x for x in E if x <= f]; o = [sorted(f, key=lab)[0]]
    while len(o) < 5: o.append(next(y for x in e if o[-1] in x for y in sorted(x, key=lab) if y not in o))
    return o
out = ring(F[0]); P = {v: (0.0, 0.0) for v in V}; C, Rad = 330, 300
for i, v in enumerate(out): P[v] = (Rad * math.sin(2 * math.pi * i / 5), -Rad * math.cos(2 * math.pi * i / 5))
nb = {v: [y for x in E if v in x for y in x if y != v] for v in V}; assert all(len(n) == 3 for n in nb.values())
for _ in range(3000):
    for v in V:
        if v not in out: P[v] = tuple(sum(P[y][k] for y in nb[v]) / 3 for k in (0, 1))
# spread the inner rings: the radius of the average drawing is small inside
def spread(p):
    r = math.hypot(*p); return tuple(x / r * LEVEL[round(r)] for x in p)
LEVEL = dict(zip(sorted({round(math.hypot(*p)) for p in P.values()}), (72, 172, 196, 300))); assert len(LEVEL) == 4
P = {v: spread(p) for v, p in P.items()}
far = [f for f in F if not f & F[0]]; opp = next(f for f in far if sum(bool(f & g) for g in far) == 6); side = sorted((f for f in far if f != opp), key=lambda f: sorted(map(lab, f)))
pick = [side[0]]; pick.append(next(f for f in side if f != pick[0] and not f & pick[0]))               # with the outside: three faces without a common corner
xy = lambda v: f"{C + P[v][0]:.1f},{C + P[v][1]:.1f}"
print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * C} {2 * C - 30}" role="img" aria-label="A dodecahedron drawn flat: twenty corners with the names of sixes, twelve faces. The outside and two faces inside are shaded; they have no corner in common, and every other face touches one of them.">')
print(f'<rect width="{2 * C}" height="{2 * C - 30}" fill="#e9dcc3"/><polygon points="{" ".join(xy(v) for v in out)}" fill="#fffdf8"/>')
for f in pick: print(f'<polygon points="{" ".join(xy(v) for v in ring(f))}" fill="#e9dcc3"/>')
for x in sorted(E, key=lambda x: sorted(map(lab, x))): a, b = sorted(x, key=lab); print(f'<path d="M{xy(a)}L{xy(b)}" stroke="#5b4a33" stroke-width="2.5"/>')
for v in V:
    x, y = (C + P[v][0], C + P[v][1]); print(f'<rect x="{x - 33:.1f}" y="{y - 12:.1f}" width="66" height="24" rx="7" fill="#5b4a33"/><text x="{x:.1f}" y="{y + 5.5:.1f}" font-family="Georgia,serif" font-size="16" text-anchor="middle" fill="#fff">{lab(v)}</text>')
print("</svg>")
covered = set().union(F[0], *pick); print("corners in the three shaded faces:", len(covered), "| faces that touch none of them:", sum(not f & covered for f in F), file=sys.stderr)
