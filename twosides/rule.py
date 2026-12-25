"""Which pairs of patterns (front, back) can one thread sew in two-sided cross-stitch? The rule, compared with blind.cpp.   python3 rule.py n m band FILE
Kotzig 1968: a closed thread exists exactly if all stitches hang together and at every hole there are as many front stitches as back stitches."""
import sys
def hole(x, y, n, m, band): return ((x-n, m-y, 1) if band else (x-n, y, 0)) if x >= n else (x, y, 0)
def closed(F, B, n, m, band):
    ex, up = {}, {}
    def find(v):
        while up.setdefault(v, v) != v: v = up[v]
        return v
    for side, P in ((0, F), (1, B)):
        for y in range(m):
            for x in range(n):
                if P >> (x+n*y) & 1:
                    for d in (0, 1):
                        (a, b, f), (p, q, g) = hole(x, y+d, n, m, band), hole(x+1, y+1-d, n, m, band)
                        for v, s in (((a, b), side ^ f), ((p, q), side ^ g)): ex[v] = ex.get(v, 0)+(1 if s == 0 else -1)
                        up[find((a, b))] = find((p, q))
    return bool(ex) and not any(ex.values()) and len({find(v) for v in ex}) == 1
if __name__ == '__main__':
    n, m, band, most = map(int, sys.argv[1:5]); got = {}
    for l in open(sys.argv[5]): f, b, w = l.split(); got[int(f), int(b)] = w
    N = n*m; ok = want = 0; diff = []; opens = [p for p, w in got.items() if w == 'open']
    for F in range(1 << N):
        for B in range(1 << N):
            c = bin(F).count('1')+bin(B).count('1')
            if not 0 < c <= most: continue
            r = closed(F, B, n, m, band); want += r; ok += r == (got.get((F, B)) == 'closed'); diff += [(F, B)] if r != (got.get((F, B)) == 'closed') else []
    show = lambda P: '/'.join(''.join('#' if P >> (x+n*y) & 1 else '.' for x in range(n)) for y in reversed(range(m)))
    print(f"n={n} m={m} {'Moebius' if band else 'loop'}: rule and blind search agree in {ok} pairs, differ in {len(diff)}; closed threads {want}, alike on both sides {sum(a == b for (a, b), w in got.items() if w == 'closed')}; only open: {len(opens)}")
    for a, b in [p for p, w in got.items() if p[0] != p[1]][:4]: print('   unlike:', show(a), '|', show(b), got[a, b])
