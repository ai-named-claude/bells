"""Complete sets that are complete in a second way, without any symmetry given.
threes: S complete, and for a second three F of places also exactly one row of S in each class "same bells in the same places outside F" (34 questions).
        Needed if S.k is to be complete for a k that leads {1,2,3} to F.
keep:   S and S.k complete, k keeps the front three in front (143 maps, 1325476 = reading backwards is always true).
Any set can be renamed so that 1234567 is one of its starts, so that row is given. F and F read backwards are one question.
python3 twice.py threes|keep WORKERS SECONDS OUTDIR [SEED [NAMES,WITH,COMMAS]]      needs kissat"""
import both as B, sys, subprocess, time, os
from itertools import combinations
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
BASE, _ = B.base(); ODD = [r for r in B.ALL if B.par(r)]; IP = B.inv(B.PLAIN)
def second(F):
    cl = []; a, b, c = F
    for r in B.ROWS:
        x = list(r); x[a], x[b], x[c] = r[b], r[c], r[a]; y = list(r); y[a], y[b], y[c] = r[c], r[a], r[b]; v = [B.NUM[t] + 1 for t in (r, tuple(x), tuple(y))]
        if v[0] == min(v): cl.append(tuple(v)); cl += [(-i, -j) for i, j in combinations(v, 2)]
    assert len(cl) == 3360
    return cl
def moved(k):
    """the clauses of completeness for S.k, in the variables of S. A renaming by a fixed t makes S.k even where k is odd: clauses are only about places, so any t will do"""
    t = B.ONE if B.par(k) == 0 else (1, 0, 2, 3, 4, 5, 6); ik = B.inv(k); m = [0] * 2521
    for i, r in enumerate(B.ROWS): m[i + 1] = B.NUM[B.mul(B.mul(t, r), ik)] + 1      # variable "row r is in t.S.k"  =  variable t^-1.r.k^-1 of S; t = t^-1
    assert sorted(m) == list(range(2521))
    return [tuple(m[l] if l > 0 else -m[-l] for l in c) for c in BASE]
def ask(job):
    name, cl = job[0], [(B.NUM[B.ONE] + 1,)] + BASE + (second(job[1]) if MODE == "threes" else moved(job[1])); t0 = time.time()
    text = f"p cnf 2520 {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
    r = subprocess.run(["kissat", "-q", f"--time={LIM}", f"--seed={SEED}"], input=text, capture_output=True, text=True); more = ""
    if r.returncode == 10:
        v = {int(x) for l in r.stdout.splitlines() if l[0] == "v" for x in l[1:].split()}; S = {x for i, x in enumerate(B.ROWS) if i + 1 in v}; more = f"blocks {B.check(S, B.ONE, B.ONE)}"
        if MODE == "threes": assert len({tuple(r[i] for i in range(7) if i not in job[1]) for r in S}) == 840
        else: B.check({tuple((B.ONE if B.par(job[1]) == 0 else (1,0,2,3,4,5,6))[r[i]] for i in job[1]) for r in S}, B.ONE, B.ONE)
        print(" ".join(B.word(x) for x in sorted(S)), file=open(f"{OUT}/{MODE}-{name}-{SEED}.txt", "w"))
    return name, {10: "SET", 20: "none", 0: "open"}.get(r.returncode, r.returncode), f"{time.time() - t0:.1f}", more
if __name__ == "__main__":
    sys.setrecursionlimit(5000); MODE, W, LIM, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 0; os.makedirs(OUT, exist_ok=True)
    if MODE == "threes": jobs = [("".join(str(i + 1) for i in F), F) for F in combinations(range(7), 3) if F != (0, 1, 2) and F <= tuple(sorted(B.W[i] for i in F))]
    else: jobs = [(B.word(k), k) for k in B.ALL if k != B.ONE and set(k[:3]) == {0, 1, 2}]
    res = Counter()
    if MODE == "keep":                                              # k and k^-1, and both read backwards, are one question
        seen = set(); js = []
        for n, k in jobs:
            if k in seen: continue
            o = {k, B.inv(k)}; o |= {B.mul(B.mul(B.W, x), B.W) for x in o}; o |= {B.mul(B.W, x) for x in o} | {B.mul(x, B.W) for x in o}; seen |= o; js.append((n, k))
        jobs = js
    if len(sys.argv) > 6: jobs = [j for j in jobs if j[0] in sys.argv[6].split(",")]
    print(MODE, len(jobs), "questions", flush=True)
    with open(f"{OUT}/{MODE}-answers-{SEED}-{LIM}.txt", "w") as F, ThreadPoolExecutor(W) as ex:
        for a in ex.map(ask, jobs): print(*a, file=F, flush=True); res[a[1]] += 1; (a[1] != "none") and print(" ", *a, flush=True)
    print(dict(res))
