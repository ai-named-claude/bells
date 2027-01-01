"""Attempt 30: complete sets S for which S, m(S), m^2(S) tile the 2520 even rows, m(r) = u.r.v of order 3 without fixed rows (u renames, v rearranges the places).
python3 tiles.py WORKERS SECONDS OUT PART PARTS [TYPES]      TYPES like 30,60,06,36,63 (bells moved by u, places moved by v). needs kissat"""
import both as B, sys, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
BASE, _ = B.base(); typ = lambda k: 0 if k == B.ONE else 3 if sum(k[i] == i for i in range(7)) == 4 else 6
U = {0: B.ONE, 3: (1, 2, 0, 3, 4, 5, 6), 6: (1, 2, 0, 4, 5, 3, 6)}              # one renaming of each type: each is the same as its inverse up to an even renaming
def questions():
    """v up to its inverse (with u for u^-1, which an even renaming undoes) and up to reading backwards (v -> W v W)"""
    V = [k for k in B.ALL if k == B.ONE or B.order(k) == 3]; out = []
    for a in (3, 6, 0):
        done = set()
        for v in V:
            if v in done or typ(v) == a or (a, v) == (0, (1, 2, 0, 3, 4, 5, 6)): continue
            if a == 0 and typ(v) == 3: continue                                  # attempt 29
            x = {v, B.inv(v)}; x |= {B.mul(B.mul(B.W, y), B.W) for y in x}; done |= x; out.append((a, v))
    return out
def second(a, v):
    u = U[a]; cl = []; done = set()
    for r in B.ROWS:
        if r in done: continue
        x = [r]
        for _ in (1, 2): x.append(tuple(u[x[-1][i]] for i in v))
        assert len(set(x)) == 3 and tuple(u[x[-1][i]] for i in v) == r; done |= set(x); n = [B.NUM[y] + 1 for y in x]
        cl.append(tuple(n)); cl += [(-n[0], -n[1]), (-n[0], -n[2]), (-n[1], -n[2])]
    assert len(cl) == 3360
    # 1234567 may be given: the renaming (1 2 3) commutes with all three u, so it keeps the question, and it leads the three ways of the six of 1234567 into each other
    h = (1, 2, 0, 3, 4, 5, 6); assert B.mul(h, u) == B.mul(u, h) and set(B.sixrows(h)) == set(B.sixrows(B.ONE))
    return [(B.NUM[B.ONE] + 1,)] + cl
def ask(q):
    a, v = q; cl = BASE + second(a, v); t0 = time.time()
    r = subprocess.run(["kissat", "-q", f"--time={LIM}"], input=f"p cnf 2520 {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl), capture_output=True, text=True); more = ""
    if r.returncode == 10:
        x = {int(t) for l in r.stdout.splitlines() if l[0] == "v" for t in l[1:].split()}; S = {y for i, y in enumerate(B.ROWS) if i + 1 in x}; more = f"blocks {B.check(S, B.ONE, B.ONE)}"
        m = lambda r: tuple(U[a][r[i]] for i in v); assert len(S | {m(r) for r in S} | {m(m(r)) for r in S}) == 2520
        print(" ".join(B.word(y) for y in sorted(S)), file=open(OUT + ".sets", "a"), flush=True)
    return a, typ(v), B.word(v), {10: "SET", 20: "none", 0: "open"}.get(r.returncode, r.returncode), f"{time.time() - t0:.1f}", more
if __name__ == "__main__":
    sys.setrecursionlimit(5000); WK, LIM, OUT, PART, PARTS = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    Q = questions(); 
    if PART == 0: print(len(Q), "questions", dict(Counter(f"{a}{typ(v)}" for a, v in Q)), flush=True)
    if len(sys.argv) > 6: Q = [q for q in Q if f"{q[0]}{typ(q[1])}" in sys.argv[6].split(",")]
    res = Counter()
    with open(OUT, "w") as F, ThreadPoolExecutor(WK) as ex:
        for a in ex.map(ask, Q[PART::PARTS]): print(*a, file=F, flush=True); res[f"{a[0]}{a[1]}", a[3]] += 1; a[3] == "SET" and print(*a, flush=True)
    print(dict(res), flush=True)
