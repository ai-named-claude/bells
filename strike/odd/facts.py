"""facts.py FILES : tests the statements of the proof (README.md) on real ringing. FILES: lines of chance.cpp (number of bells, D, changes), rung by chance with no row twice and any D changes in a row without two swaps that differ by exactly 1.
Checks Lemma 1, Lemma 2, the sets, the visits, Lemma 3 and Lemma 4 on every piece, and prints how often each of them came up. What came up 0 times has not been tested."""
import sys
from collections import Counter
NAMES = ['pieces of ringing', 'rows', 'Lemma 1: a swap after its neighbour', 'Lemma 2: bridges', 'simple visits', 'passing visits', 'Lemma 3a: rows in several visits', 'Lemma 3a: rows of passing visits in only one of the two bridges', 'rows left out by passing visits', 'Lemma 4: left-out rows rung elsewhere, high', 'Lemma 4: left-out rows rung elsewhere, low', 'Lemma 4 with nothing to spare']

def check(n, D, ch):
    path = [tuple(range(n))]
    for c in ch:
        r = list(path[-1])
        for i in c: r[i-1], r[i] = r[i], r[i-1]
        path.append(tuple(r))
    m = (n-3)//2; s = 2**m-D; assert n % 2 and 4*D > 3*2**m, 'the proof needs D > 3/4 of 2^m'
    for t in range(len(ch)):                                     # the rule itself, once more
        w = set().union(*ch[t:t+D]); assert not any(i+1 in w for i in w)
    assert len(set(path)) == len(path); seen = Counter({'pieces of ringing': 1, 'rows': len(path)}); use = {}
    for t, c in enumerate(ch):                                   # Lemma 1
        for x in c:                                              # x = i' in this change; the last earlier change with a neighbour of x, if x was not used since
            nb = [(use[y], y) for y in (x-1, x+1) if y in use]
            if nb and use.get(x, -1) < max(nb)[0]: seen['Lemma 1: a swap after its neighbour'] += 1; assert all(min(x, y) % 2 == 1 for u, y in nb if u == max(nb)[0])
        for x in c: use[x] = t
    o = [2*(m-j)+1 for j in range(m+1)]                          # pairs {o, o+1}, j = 0..m
    T = [frozenset([o[i]+1 for i in range(j)]+[o[i] for i in range(j, m+1)]) for j in range(m+2)]
    q = [T[j]-{o[j]} for j in range(m+1)]; assert all(q[j] == T[j] & T[j+1] for j in range(m+1))
    pair = {}
    for j in range(m+1): pair[o[j]] = (j, 0); pair[o[j]+1] = (j, 1)
    def coset(r, t):
        r = list(r)
        for i in t:
            if r[i-1] > r[i]: r[i-1], r[i] = r[i], r[i-1]
        return tuple(r)
    # which swap of each pair was used last, and when; path[t] is the row before change t
    last = [None]*(m+1); when = [None]*(m+1); B = []
    for t, c in enumerate(ch):
        for i in sorted(c):
            j, e = pair[i]
            if last[j] is not None and last[j] != e: B.append((j, e, when[j]+1, t))            # bridge: rows path[when+1 .. t]
        for i in c: j, e = pair[i]; last[j] = e; when[j] = t
    B = [b for b in B if b[2] > 2*D]                             # the very beginning is not in the middle of an extent
    for j, e, a, b in B:
        R = path[a:b+1]; assert D <= len(R) <= 2**m; assert len({coset(r, q[j]) for r in R}) == 1; seen['Lemma 2: bridges'] += 1
        for t in range(a, b-D+2): assert set().union(*ch[t:t+D-1]) == q[j]                      # any D-1 changes inside use all of q_j
    V = []
    for (j, e, a, b), (j2, e2, a2, b2) in zip(B, B[1:]):
        k = j+e; assert b < b2 and a < a2; assert k == j2+1-e2                                  # T_k holds between them
        assert set().union(*ch[a:b2]) <= T[k]; R = path[a:b2+1]; K = coset(R[0], T[k]); assert all(coset(r, T[k]) == K for r in R)
        if j == j2: seen['simple visits'] += 1; assert b < a2; assert coset(path[a], q[j]) != coset(path[a2], q[j]); assert len(R) >= 2*D
        else: seen['passing visits'] += 1; assert abs(j-j2) == 1 and a2 <= b; assert len(R) > 2**m
        V.append((k, K, a, b2, j != j2))
    assert len({(k, K) for k, K, *_ in V}) == len(V)             # no coset has two visits
    types = {}; home = {(k, K): (a, b) for k, K, a, b, x in V}
    for k, K, a, b, x in V:
        for t in range(a, b+1): types.setdefault(path[t], []).append(k)
    for l in types.values(): assert l in (list(range(l[0], l[-1]+1)), list(range(l[0], l[-1]-1, -1))); seen['Lemma 3a: rows in several visits'] += len(l) > 1
    # the rows that a mixed visit leaves out, as far as they are rung elsewhere
    sw = lambda r, i: tuple(r[i] if p == i-1 else r[i-1] if p == i else r[p] for p in range(n))
    span = lambda r, t: [r] if not t else [x for y in span(r, t[1:]) for x in (y, sw(y, t[0]))]
    bridge = {}; [bridge.setdefault((j, coset(path[a], q[j])), set(path[a:b+1])) for j, e, a, b in B]
    for (k, K, a, b, mixed) in V:
        if not mixed: continue                                   # now a passing visit
        e, od = o[k-1]+1, o[k]; inside = set(path[a:b+1]); H1 = [H for (j, H) in bridge if j == k-1 and coset(H, T[k]) == K]; H2 = [H for (j, H) in bridge if j == k and coset(H, T[k]) == K]; assert len(H1) == len(H2) == 1
        B1, B2 = bridge[k-1, H1[0]], bridge[k, H2[0]]; assert B1 | B2 == inside
        Y = [r for r in span(K, sorted(T[k])) if coset(r, q[k-1]) != H1[0] and coset(r, q[k]) != H2[0]]; assert len(Y) == 2**(m-1) and not inside & set(Y); seen['rows left out by passing visits'] += len(Y)
        for x in inside:                                         # Lemma 3 (a), second sentence
            if x not in B2: assert max(types[x]) <= k; seen['Lemma 3a: rows of passing visits in only one of the two bridges'] += 1
            if x not in B1: assert min(types[x]) >= k; seen['Lemma 3a: rows of passing visits in only one of the two bridges'] += 1
        for y in Y:
            if y not in types: continue
            hi = min(types[y]) > k; assert hi or max(types[y]) < k; seen['Lemma 4: left-out rows rung elsewhere, '+('high' if hi else 'low')] += 1
            group = [i for i in T[k] if (i % 2 == 0 and i > e if hi else i % 2 == 1 and i < od)]
            miss = [z for z in (sw(y2, e if hi else od) for y2 in span(y, group)) if z not in (B1 if hi else B2)]; assert len(miss) >= len(span(y, group))-s; seen['Lemma 4 with nothing to spare'] += len(miss) == len(span(y, group))-s
    return seen

if __name__ == '__main__':
    total = {}
    for f in sys.argv[1:]:
        for l in open(f):
            w = [int(x) for x in l.split()]; n, D = w[:2]; ch = [{k+1 for k in range(n-1) if c >> k & 1} for c in w[2:]]
            if len(ch) >= 4*D: total.setdefault((n, D), Counter()).update(check(n, D, ch))
    for (n, D), c in sorted(total.items()):
        print(f'{n} bells, D = {D}: no statement failed.'); assert set(c) <= set(NAMES), set(c)-set(NAMES)
        for k in NAMES: print(f'    {c[k]:8d}  {k}'+('   <- not tested' if not c[k] else ''))
