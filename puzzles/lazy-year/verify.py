#!/usr/bin/env python3
"""Looks at the two tables year.txt and islands.txt with nothing but Python and check.py.
  python3 verify.py [N]    N: how many of the 863 configurations on islands are tried out by really lifting pieces (every 863/N-th; 863 = all, about a quarter of an hour)
"""
import itertools, sys
import check as C
LN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; N = int(sys.argv[1]) if len(sys.argv) > 1 else 24
def norm(c): return tuple(sorted((y - min(a for a, _ in c), x - min(b for _, b in c)) for y, x in c))
DRAWN = dict(L='####|#', N='###|..##', P='###|##', U='###|#.#', V='###|#|#', Y='####|.#', Z='##|.#|.##', R='###|###')
FORMS = {n: {norm([t(y, x) for y, r in enumerate(d.split('|')) for x, h in enumerate(r) if h == '#']) for t in C.TURNS} for n, d in DRAWN.items()}
def legal(s): return len(s) == 43 and s.count('.') == 2 and all(norm(c) in FORMS[n] for n, c in C.pieces(s).items())
def date(s):
    a, b = [i for i, c in enumerate(s) if c == '.']
    return (a + 1, b - 11) if a < 12 <= b and b - 11 <= LN[a] else None
# the year
Y = [l.split() for l in open('year.txt') if l[0] != '#']; days = [(m + 1, d) for m in range(12) for d in range(1, LN[m] + 1)]
assert [date(s) for _, s, _ in Y] == days and all(legal(s) for _, s, _ in Y)
lifted = lambda a, b: sum(C.pieces(a)[n] != C.pieces(b)[n] for n in C.NAMES)
total = lambda Z: sum(lifted(a[1], b[1]) for a, b in zip(Z, Z[1:] + Z[:1]))
print('the year: ordinary', total([y for y in Y if y[0] != '02-29']), 'leap', total(Y))
# the islands
I = {}; out = {}
for l in open('islands.txt'):
    if l[0] != '#':
        f = l.split(); I.setdefault(int(f[0]), []).append(f[2]); assert legal(f[2])
        if len(f) > 4: out[int(f[0])] = (f[2], f[5], len(f) > 6)
where = {s: n for n, q in I.items() for s in q}; assert len(I) == len(out) == 319 and len(where) == sum(map(len, I.values())) == 863
bad = [n for n, (a, b, lonely) in out.items() if not legal(b) or C.least(C.pieces(a), C.pieces(b), 3) != 3 or (where.get(b) is not None) != lonely or where.get(b) == n]
print('ways out with three composites', len(out) - len(bad), 'of 319, of these onto another island', sum(v[2] for v in out.values()))
def neighbours(s):
    d = C.pieces(s); B = {n: sum(1 << C.ID[c] for c in d[n]) for n in C.NAMES}; P = {S: C.places(d, S) for r in range(1, 9) for S in itertools.combinations(C.NAMES, r) if C.joined(d, S)}; near = set()
    def put(still, *sets):
        near.add(''.join(next((n for n, m in [*still, *itertools.chain(*sets)] if m >> i & 1), '.') for i in range(43)))
    for A, QA in P.items():
        st = [(n, B[n]) for n in C.NAMES if n not in A]; m = sum(b for _, b in st)
        for l, k in QA:
            if not k & m: put(st, l)
    for (A, QA), (E, QE) in itertools.combinations(P.items(), 2):
        if set(A) & set(E): continue
        st = [(n, B[n]) for n in C.NAMES if n not in A and n not in E]; m = sum(b for _, b in st); QE = [(l, k) for l, k in QE if not k & m]
        for l, k in QA:
            if not k & m:
                for l2, k2 in QE:
                    if not k & k2: put(st, l, l2)
    return near - {s}
L = sorted(where); L = [L[i * len(L) // N] for i in range(N)]; steps = gone = 0
for s in L: z = neighbours(s); steps += len(z); gone += sum(where.get(x) != where[s] for x in z)
print('lifted by hand', N, 'of 863 configurations: steps', steps, 'of these off the island', gone)
