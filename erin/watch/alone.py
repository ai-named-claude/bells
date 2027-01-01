"""A bell that is never bobbed (the 7): it goes 4, 6, 7, 5 with plains only. So the 120 heads with the 7 in place 4 give those with the 7 in 6, 7 and 5, and each of the four groups must have one head in each of its 120 sixes.
Count all such groups of 120 heads (four conditions on one set).   python3 alone.py SECONDS"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one as O, both as B, time
sys.setrecursionlimit(5000)
A = [r for r in B.ROWS if r.index(6) == 3]; assert len(A) == 360; N = {r: i + 1 for i, r in enumerate(A)}; cl = []; parts = []
six = lambda r: frozenset(B.sixrows(r)); step = lambda r: B.mul(r, B.PLAIN)
for k in range(4):
    g = {}
    for r in A:
        x = r
        for _ in range(k): x = step(x)
        assert x.index(6) == (3, 5, 6, 4)[k]; g.setdefault(six(x), []).append(N[r])
    assert len(g) == 120 and all(len(v) == 3 for v in g.values()); parts.append(g)
    for v in g.values(): cl.append(tuple(v)); cl += [(-v[0], -v[1]), (-v[0], -v[2]), (-v[1], -v[2])]
# connected pieces of the 360 rows under the four groupings
up = list(range(361))
def f(x):
    while up[x] != x: x = up[x]
    return x
for g in parts:
    for v in g.values(): up[f(v[1])] = f(v[0]); up[f(v[2])] = f(v[0])
print("pieces:", len({f(i) for i in range(1, 361)}))
import subprocess
t0 = time.time(); found = []; LIM = float(sys.argv[1])
while time.time() - t0 < LIM:
    o = subprocess.run(["cadical", "-q"], input=f"p cnf 360 {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl), capture_output=True, text=True)
    if o.returncode == 20: print("complete:", len(found), "groups of 120 heads", f"{time.time() - t0:.1f} s"); break
    x = {int(t) for l in o.stdout.splitlines() if l[0] == "v" for t in l[1:].split()}; S = [r for r in A if N[r] in x]; assert len(S) == 120
    REN = [g for g in B.ROWS if g[6] == 6]; im = {frozenset(tuple(g[y] for y in r) for r in S) for g in REN}; found += im
    for s in im: cl.append(tuple(-N[r] for r in s))
    sym = 360 // len(im); print("a group of 120 heads with", sym, "symmetries and", len(im), "images", f"{time.time() - t0:.1f} s", flush=True)
else: print("stopped:", len(found), "so far")
