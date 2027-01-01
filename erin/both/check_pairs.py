"""The questions of both.py and inverse.py again: other clauses (place_maps.py, with a variable for each call), another solver (CaDiCaL), equalities instead of merged variables.
python3 check_pairs.py WORKERS SECONDS PART PARTS OUT      PARTS > 1: only every PARTS-th question, for running side by side"""
import sys, os, subprocess, time
from itertools import permutations
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
A = sys.argv; sys.argv = ["x", "er", "1", "60"]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "places"))
import place_maps as P
st, num, arcs, sixes, nv, cl = P.problem(False); BODY = "".join(" ".join(map(str, c)) + " 0\n" for c in cl); n = len(st); ROWS = [r for r, _ in st]
odd = lambda p: sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2
def order(k):
    p, o = k, 1
    while p != tuple(range(7)): p = tuple(p[i] for i in k); o += 1
    return o
ALL = list(permutations(range(7))); word = lambda k: "".join(str(i + 1) for i in k)
def cycles(k):
    left, out = set(k), []
    while left:
        s = min(left); c = 0
        while s in left: left.discard(s); s = k[s]; c += 1
        out.append(c)
    return tuple(sorted(out))
def questions():
    """k: one generator for each subgroup of prime order; g: one renaming for each type of cycles, for order 7 g and g^-1 (they differ under even renamings)"""
    G = {}
    for g in ALL:
        if order(g) in (2, 3, 5, 7): G.setdefault((order(g), odd(g)), {}).setdefault(cycles(g), g)
    done = set(); out = []
    for k in ALL:
        o = order(k)
        if o not in (2, 3, 5, 7) or k in done: continue
        p = k
        while p != tuple(range(7)): done.add(p); p = tuple(p[i] for i in k)
        for g in G[o, odd(k)].values():
            out.append((g, k, 1))
            if o == 7: out.append((tuple(g.index(i) for i in range(7)), k, 1))
    e = tuple(range(7)); t = (1, 0, 2, 3, 4, 5, 6); return out + [(e, e, -1), (t, t, -1)]
def ask(q):
    g, k, s = q; u = []
    for i, r in enumerate(ROWS):
        x = r if s == 1 else tuple(r.index(j + 1) + 1 for j in range(7)); y = tuple(g[x[i] - 1] + 1 for i in k); u.append(f"-{i+1} {num[y, 0] + 1} 0\n")
    r = subprocess.run(["cadical", "-q", "-t", A[2]], input=f"p cnf {nv} {len(cl) + n}\n" + BODY + "".join(u), capture_output=True, text=True)
    return q, {10: "SET", 20: "none"}.get(r.returncode, "open")
if __name__ == "__main__":
    t0 = time.time(); Q = questions(); print(len(Q), "questions", flush=True); res = Counter()
    with open(A[5], "w") as F, ThreadPoolExecutor(int(A[1])) as ex:
        for (g, k, s), a in ex.map(ask, Q[int(A[3])::int(A[4])]):
            res[a] += 1; print(order(g), "odd" if odd(g) else "even", word(g), word(k), "inverse" if s < 0 else "", a, file=F, flush=True)
            if a != "none": print(" ", a, word(g), word(k), flush=True)
    print(dict(res), f"{time.time() - t0:.0f} s")
