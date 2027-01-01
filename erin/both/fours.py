"""Families of threes of places: is there a set of 840 EVEN rows in which, for every three F of the family, each order of four bells comes once in the places outside F?
All families of one to four threes up to other numbers for the places, asked of a solver (the equations modulo 3 in triples.cpp see only a part of it).
Every set found is checked from the rows. Then: which rearrangements of order 7 contain an impossible family of four?
python3 fours.py kissat|cadical WORKERS SECONDS OUT"""
import sys, subprocess, time
from itertools import permutations, combinations
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
SOLVER, W, LIM, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
even = lambda r: sum(r[i] > r[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
ALL = list(permutations(range(7))); ROWS = [r for r in ALL if even(r)]; TH = list(combinations(range(7), 3))
CL = {}
for F in TH:
    d = {}
    for i, r in enumerate(ROWS): d.setdefault(tuple(r[p] for p in range(7) if p not in F), []).append(i + 1)
    assert len(d) == 840 and all(len(v) == 3 for v in d.values()); CL[F] = "".join(f"{a} {b} {c} 0\n-{a} -{b} 0\n-{a} -{c} 0\n-{b} -{c} 0\n" for a, b, c in d.values())
def canon(f): return min(tuple(sorted(tuple(sorted(p[i] for i in F)) for F in f)) for p in ALL)
def ask(f):
    c = ["kissat", "-q", "--time=" + LIM] if SOLVER == "kissat" else ["cadical", "-q", "-t", LIM]
    r = subprocess.run(c, input=f"p cnf 2520 {3360 * len(f) + 1}\n1 0\n" + "".join(CL[F] for F in f), capture_output=True, text=True)     # row 1 given: every set can be renamed so
    if r.returncode == 10:
        v = {int(x) for l in r.stdout.splitlines() if l[0] == "v" for x in l[1:].split()}; S = [x for i, x in enumerate(ROWS) if i + 1 in v]
        assert len(S) == 840 and all(len({tuple(x[p] for p in range(7) if p not in F) for x in S}) == 840 for F in f)
    return {10: "exists", 20: "impossible"}.get(r.returncode, "open")
show = lambda f: " ".join("".join(str(i + 1) for i in F) for F in f)
t0 = time.time(); level = {()}; bad4 = []
with open(OUT, "w") as O, ThreadPoolExecutor(W) as ex:
    for n in range(1, 5):
        level = sorted({canon(f + (F,)) for f in level for F in TH if F not in f}); ans = list(ex.map(ask, level)); c = Counter(ans)
        print(n, "threes:", len(level), "families,", dict(c), f"{time.time() - t0:.0f} s", flush=True)
        if n == 3: ans3 = dict(zip(level, ans))
        for f, a in zip(level, ans):
            print(n, show(f), a, file=O)
            if n == 4 and a == "impossible": bad4.append(f); print("  ", show(f))
# for a k of order 7 only the type of the seven threes counts, so sort by type first
if "open" in ans3.values():                                        # a family inside a possible family is possible
    for f in [f for f, a in ans3.items() if a == "open"]:
        up = [g for g, a in zip(level, ans) if a == "exists" and any(canon(x) == f for x in combinations(g, 3))]; print(show(f), "was open, but it lies inside", show(up[0]) if up else "nothing", "-> exists" if up else "")
types = Counter()
for k in ALL:
    p = k; o = 1
    while p != tuple(range(7)): p = tuple(p[i] for i in k); o += 1
    if o == 7:
        F = (0, 1, 2); fam = []
        for _ in range(7): fam.append(tuple(sorted(F))); F = tuple(k[i] for i in F)
        types[canon(tuple(fam))] += 1
for f, c in types.items(): print(c, "rearrangements of order 7 lead 123 through a family like", show(f), "| impossible fours inside:", sorted({show(canon(g)) for g in combinations(f, 4)} & {show(b) for b in bad4}))
