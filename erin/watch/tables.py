"""All tables of counts (how many sixes begin at each joint) that complete sets under a one-bell rule can have.
Each table found is forbidden from then on, with its images under the 360 even renamings of the other six bells, until the solver says that there is no further one.
python3 tables.py RULE SECONDS_PER_QUESTION SECONDS_IN_ALL OUT"""
import one as O, both as B, sys, time, os
sys.setrecursionlimit(5000)
W, LIM, ALL, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
AL = O.rule_allowed(W); cl = O.clauses(AL); n = 2520; E = {}; J = {}
key = lambda so: B.mul(so[0], B.PLAIN)[:4]                         # a joint is named by the front four of its followers
for so, ta in O.JT:
    k = key(so); J[k] = so; x = [O.X[s] for s in so]; e = [n + 1 + i for i in range(4)]; n += 4; E[k] = e
    for m in range(8):                                           # e[c] is true exactly when c of the three heads are used
        bits = [(m >> i) & 1 for i in range(3)]; c = sum(bits); not_here = [(-x[i] if bits[i] else x[i]) for i in range(3)]
        for d in range(4): cl.append(tuple(not_here + [e[d] if d == c else -e[d]]))
REN = [g for g in B.ROWS if g[6] == 6]; assert len(REN) == 360
def dimacs(c): return f"p cnf {n} {len(c)}\n" + "".join(" ".join(map(str, q)) + " 0\n" for q in c)
O.dimacs = dimacs; t0 = time.time(); found = 0; blocked = 0; done = set()
if len(sys.argv) > 5:
    """SEED: known sets that keep the rule for some bell, read either way, are given: their tables are forbidden from the beginning"""
    from keeps import fits
    for l in open(sys.argv[5]):
        S0 = [tuple(int(c) - 1 for c in w[:7]) for w in l.split()]
        for S in (S0, [tuple((1, 0, 2, 3, 4, 5, 6)[x] for x in B.mul(r, B.W)) for r in S0]):
            for bell in range(7):
                if not all(fits(set(S), bell, s, c) for s, c in enumerate(W) if c != "."): continue
                h = next(h for h in B.ROWS if h[bell] == 6); T = {k: 0 for k in J}
                for r in S:
                    T[B.mul(tuple(h[x] for x in r), B.PLAIN)[:4]] += 1
                im = {tuple(sorted((tuple(g[x] for x in k), c) for k, c in T.items())) for g in REN} - done; done |= im; blocked += len(im); found += bool(im)
                for t in im: cl.append(tuple(-E[k][c] for k, c in t))
    print(W, "given:", found, "tables,", blocked, "images", flush=True)
while True:
    left = ALL - (time.time() - t0)
    if left < 1: print(W, "STOPPED at the time limit:", found, "tables,", blocked, "images", f"{time.time() - t0:.0f} s", flush=True); break
    t1 = time.time(); a, S = O.solve(cl, int(min(LIM, left)) or 1, os.environ.get("SOLVER", "kissat"))
    if a != "SET": print(W, "COMPLETE" if a == "none" else "OPEN", "after", found, "tables,", blocked, "images;", f"last question {time.time() - t1:.1f} s, in all {time.time() - t0:.0f} s", flush=True); break
    found += 1; b = O.loops(S, AL); T = {k: sum(s in S for s in so) for k, so in J.items()}; assert sum(T.values()) == 840
    im = {tuple(sorted((tuple(g[x] for x in k), c) for k, c in T.items())) for g in REN}; blocked += len(im)
    for t in im: cl.append(tuple(-E[k][c] for k, c in t))
    print(" ".join(B.word(y) for y in sorted(S)), file=open(OUT, "a"), flush=True); print(W, "table", found, "images", len(im), "counts", [sum(c == i for c in T.values()) for i in range(4)], "blocks", b, f"{time.time() - t1:.1f} s", flush=True)
