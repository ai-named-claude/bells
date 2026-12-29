"""nine.py PLAN PAIRS OUT : rings a plan of glue9.cpp on nine bells, in one or more round blocks. PAIRS: as for glue9_in.py. OUT: number of blocks; for each block a line with its first row (9 bells, 0 to 8), a line with its changes (bit k-1 = swap k),
and a line with the places (number of the row in the block) where a quiet stretch at the LEFT end begins. Checks all rows once and D = 6 in every block."""
import sys, ast
from arrange import kinds, sites, pairs, step
from join9 import JOINS
def rings(plan, spec):
    P = ast.literal_eval(open(plan).read()); B = kinds(spec); sp = {q: k+1 for k, q in enumerate(pairs(spec))}; assert len(P['names']) == 36
    right = [sites(K) for K in B]; left = [sites(K, True) for K in B]; course = {}
    for q, m in P['names'].items():
        assert sorted(m+q) == list(range(9))
        for k, b in enumerate(B[sp.get(q, 0)]): course[q, k] = ([tuple(m[c] for c in x) for x, u in b], [u for x, u in b])
    entry = {}; away = set()
    for front, beta, d, kind in P['joins']:
        for f, five, js, zf, zfive in JOINS[kind]:
            q = tuple(sorted(beta[x] for x in five[3:])); _, k, i = right[sp.get(q, 0)][d[q]]; assert course[q, k][0][i] == front+tuple(beta[x] for x in five[:3])
            z = tuple(sorted(beta[x] for x in zfive[3:])); _, k2, i2 = right[sp.get(z, 0)][d[z]]; rows, ch = course[z, k2]; n = len(rows); start = r = front+tuple(beta[x] for x in five)
            for m in js: r = step(r, m)
            assert r[:7] == rows[(i2+23) % n] and set(r[7:]) == set(z) and ((q, k), i) not in entry; entry[(q, k), i] = (start, js, r, ((z, k2), (i2+23) % n)); away |= {((q, k), (i+t) % len(course[q, k][0])) for t in range(-2, 26)}
    Lset = {(q, k): {i for _, kk, i in left[c] if kk == k} for q, c in sp.items() for k in range(len(B[c]))}; done = set(); out = []
    for b0 in sorted(course):                       # every block of a course that no ring has visited yet starts a new ring
        if b0 in done: continue
        n = len(course[b0][0]); i0 = next(i for i in range(n) if (b0, i) not in away); b, i = b0, i0; r0 = r = course[b][0][i]+b[0]; first = (b, i); ch9 = []; marks = []
        def go(m):
            nonlocal r; ch9.append(m); r = step(r, m)
        while True:
            done.add(b)
            if i in Lset.get(b, ()): marks.append(len(ch9))
            if (b, i) in entry:
                start, js, end, nxt = entry[b, i]; assert r == start
                for m in js: go(m)
                assert r == end; b, i = nxt
            else: go(128)
            rows, ch = course[b]; n = len(rows); m = ch[i]; i = (i+1) % n; t = step(r, m); want = entry[b, i][0] if (b, i) in entry else r0 if (b, i) == first else t
            if t != want: m |= 128; assert step(r, m) == want
            go(m)
            if (b, i) == first: break
        assert r == r0; out.append((r0, ch9, marks))
    return out
def check(R, D=6):
    seen = set()
    for r, ch, marks in R:
        r0 = r; n = len(ch); last = [-99]*10
        for i in range(n+20):
            m = ch[i % n]; assert m and m < 256 and not m & m << 1
            if i < n: assert r not in seen; seen.add(r); r = step(r, m)
            if i == n-1: assert r == r0
            for k in range(1, 9):
                if m >> k-1 & 1: assert i-last[k-1] >= D and i-last[k+1] >= D; last[k] = i
    assert len(seen) == 362880; return True
if __name__ == '__main__':
    R = rings(sys.argv[1], sys.argv[2]); check(R)
    with open(sys.argv[3], 'w') as f:
        print(len(R), file=f)
        for r, ch, marks in R: print(*r, file=f); print(*ch, file=f); print(*marks, file=f)
    print(len(R), 'round blocks,', [len(c) for r, c, m in R], 'rows, all 362880 once, any 6 changes fit; stretches at the left end:', [len(m) for r, c, m in R])
