"""How many complete sets never bob the 7? For each table of counts (two kinds of images are found by tables.py) fix the counts, simplify, and count the independent rest.
python3 count.py SETFILE RULE"""
import one as O, both as B, sys, subprocess
sys.path.insert(0, "../both"); sys.setrecursionlimit(5000)
from why import UP
W = sys.argv[2]; AL = O.rule_allowed(W)
for l in open(sys.argv[1]):
    S = {tuple(int(c) - 1 for c in w[:7]) for w in l.split()}; assert len(S) == 840; cl = O.clauses(AL); n = 2520
    for so, ta in O.JT:
        k = sum(s in S for s in so); x = [O.X[s] for s in so]
        if k in (0, 3): cl += [(y if k else -y,) for y in x]; continue
        for m in range(8):
            v = [(m >> i) & 1 for i in range(3)]
            if sum(v) != k: cl.append(tuple(-x[i] if v[i] else x[i] for i in range(3)))
    U = UP(n, cl); assert U.put([c[0] for c in cl if len(c) == 1]) is not None
    free = [v for v in range(1, n + 1) if U.val.get(v) is None]; up = {v: v for v in free}
    def f(x):
        while up[x] != x: x = up[x]
        return x
    rest = []
    for c in cl:
        if any(U.val.get(abs(y)) is (y > 0) for y in c if U.val.get(abs(y)) is not None): continue
        r = tuple(y for y in c if U.val.get(abs(y)) is None); rest.append(r)
        for y in r[1:]: up[f(abs(y))] = f(abs(r[0]))
    comp = {}
    for v in free: comp.setdefault(f(v), []).append(v)
    print("rows left open:", len(free), "in pieces of", sorted(map(len, comp.values())), flush=True); total = 1; sizes = []
    for r, vs in comp.items():
        cs = [c for c in rest if f(abs(c[0])) == r]; ix = {v: i + 1 for i, v in enumerate(vs)}; cs = [tuple((1 if y > 0 else -1) * ix[abs(y)] for y in c) for c in cs]; k = 0
        while True:
            o = subprocess.run(["cadical", "-q"], input=f"p cnf {len(vs)} {len(cs)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cs), capture_output=True, text=True)
            if o.returncode == 20: break
            k += 1; x = {int(t) for q in o.stdout.splitlines() if q[0] == "v" for t in q[1:].split()}; cs.append(tuple(-i if i in x else i for i in ix.values()))
            assert k < 5000
        total *= k; sizes.append((len(vs), k))
    from collections import Counter
    print(W, "fixed by the table:", n - len(free), "rows; independent pieces (rows in it, ways):", dict(Counter(sizes)), "| sets with this table:", total, flush=True)
