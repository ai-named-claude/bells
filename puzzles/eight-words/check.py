"""The numbers of the README, from ring.txt, book-1617.txt and tables.py."""
import os
from collections import Counter, defaultdict
from tables import A, B, ALL
H = os.path.dirname(os.path.abspath(__file__)); little = lambda c: c in 'Tsq'; two = lambda x: little(x[6]) and little(x[7])
def swap(x, i, j): l = list(x); l[i], l[j] = l[j], l[i]; return ''.join(l)
# the book
LET = dict(Tot='T', tibi='t', sunt='s', dotes='d', Virgo='V', quot='q', sidera='S', caelo='c')
book = [''.join(LET[w] for w in l.split()[2:]) for l in open(H + '/book-1617.txt')]; at = defaultdict(list)
for n, x in enumerate(book): at[x].append(n + 1)
print('book:', len(book), 'lines, hexameters', sum(x in ALL for x in book), 'different', len(at), 'repeated', [v for v in at.values() if len(v) > 1], 'pages', len({l.split()[1] for l in open(H + '/book-1617.txt')}))
def between(x, a, b): i, j = sorted((x.index(a), x.index(b))); return set(x[i+1:j])
rule = [x for x in ALL if not between(x, 'q', 'S') & set('Ttd')]; assert set(book) <= set(rule)
print('no tot, tibi, dotes between quot and sidera:', len(rule), 'of them in the book', len(set(book)), 'not', len(set(rule) - set(book)))
# pieces
def pieces(far, good=ALL):
    seen = set(); out = []
    for s in good:
        if s in seen: continue
        seen.add(s); q = [s]; n = 0
        while q:
            u = q.pop(); n += 1
            for i in range(8):
                for j in range(i + 1, min(8, i + far + 1)):
                    v = swap(u, i, j)
                    if v in good and v not in seen: seen.add(v); q.append(v)
        out.append(n)
    return sorted(out, reverse=True)
for far in range(1, 8): p = pieces(far); print('two words at most', far, 'places apart:', len(p), 'pieces', dict(Counter(p)) if len(p) < 50 else '')
# several pairs of neighbours at the same time, as ringers do it
comp = {}
for s in ALL:
    if s in comp: continue
    comp[s] = s; q = [s]
    while q:
        u = q.pop()
        for i in range(7):
            v = swap(u, i, i + 1)
            if v in ALL and v not in comp: comp[v] = s; q.append(v)
def many(x, i=0):
    if i > 6: yield x, 0; return
    for y, n in many(x, i + 1): yield y, n
    for y, n in many(swap(x, i, i + 1), i + 2): yield y, n + 1
far = Counter(); alone = Counter()
for x in ALL:
    for y, n in many(x):
        if n > 1 and y in ALL:
            far[comp[x] == comp[y]] += 1
            one = [swap(x, i, i + 1) in ALL for i in range(7) if x[i] == y[i+1] and x[i+1] == y[i]]
            alone['each alone is a verse' if all(one) else 'one of them alone is a verse' if any(one) else 'none alone'] += 1
print('several pairs at once, from verse to verse:', sum(far.values()), 'within one piece:', far[True], 'from piece to piece:', far[False], dict(alone))
print('two little words at the end:', sum(map(two, ALL)), ' exchanges that change that:', sum(swap(x, i, j) in ALL and two(swap(x, i, j)) != two(x) for x in ALL for i in range(8) for j in range(i)))
# where the lengths are the usual ones only
print('usual lengths only:', len(A), 'pieces with any two words:', pieces(7, A))
# the ring
L = open(H + '/ring.txt').read().split(); assert sorted(L) == sorted(ALL) and len(L) == 3312; K = Counter()
for p, q in zip(L, L[1:] + L[:1]):
    d = [i for i in range(8) if p[i] != q[i]]
    if len(d) == 2: assert swap(p, *d) == q; K[f'two words, {d[1] - d[0] - 1} between them'] += 1
    else: K[f'one word goes past {d[-1] - d[0]} others'] += 1; u, v = p[d[0]:d[-1]+1], q[d[0]:d[-1]+1]; assert u[1:] + u[0] == v or u[-1] + u[:-1] == v; print('  other step:', p, '->', q)
print('ring:', len(L), dict(K)); print('hours at 24 beats of 0.16 s and a rest of 0.5 s:', round(3312 * (24 * .16 + .5) / 3600, 2))
