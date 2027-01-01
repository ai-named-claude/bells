"""Control for attempt 30: for which maps m(r) = u.r.v of order 3 do S, m(S), m^2(S) tile the 2520 even rows, S one of the 60 known sets?
python3 tiles_control.py K60FILE WORKERS"""
import both as B, sys
from multiprocessing import Pool
from collections import Counter, defaultdict
def typ(k): return 0 if k == B.ONE else 3 if sum(k[i] == i for i in range(7)) == 4 else 6
TH = [B.ONE] + [k for k in B.ALL if B.order(k) == 3]
# (u, v) and (u^2, v^2) are the same map turned the other way: take one of the two
MAPS = [(u, v) for u in TH for v in TH if (u, v) != (B.ONE, B.ONE) and (u, v) <= (B.mul(u, u), B.mul(v, v)) and typ(u) != typ(v)]
def ask(job):
    n, s = job; S = set(s); out = Counter(); ex = defaultdict(set)
    for u, v in MAPS:
        for r in s:                                                  # no row of S may have its image in S; then the two images do not meet S, and 840 x 3 = 2520
            if tuple(u[r[i]] for i in v) in S: break
        else: out[typ(u), typ(v)] += 1; ex[typ(u), typ(v)].add(B.word(v))
    return n, dict(out), {k: sorted(v)[:12] for k, v in ex.items() if k != (0, 3)}
if __name__ == "__main__":
    sets = [[tuple(int(c) - 1 for c in w[:7]) for w in l.split()] for l in open(sys.argv[1]) if len(l.split()) == 840]; print(len(sets), "sets,", len(MAPS), "maps", dict(Counter((typ(u), typ(v)) for u, v in MAPS)))
    with Pool(int(sys.argv[2])) as P:
        for a in P.imap(ask, list(enumerate(sets, 1)), chunksize=1): print(*a, flush=True)
