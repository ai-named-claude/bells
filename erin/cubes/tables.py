"""tables.py KINDS : for each known solution the 70 tables. At a table X (three seated bells in cyclic order) a bell u has just left and v sits down next; n(u, v) = how many starts the ring (X; u, v) carries.
So n is a 4 x 4 matrix with an empty diagonal, and all rows and columns add up to 3. Prints how many tables have which matrix, up to renaming the four bells."""
import collections, itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import rows, rings, even
def canon3(t): i = t.index(min(t)); return t[i:] + t[:i]
where = []
for o, i in rings:
    s = o[0]; X = canon3(s[3] + s[5] + s[6]); u = s[4]; v = s[1]                 # after the six s the table is d f g, e has left, and the next to sit down is b
    assert all(canon3(x[3] + x[5] + x[6]) == X and x[4] == u and x[1] == v for x in o); where.append((X, u, v))
assert len(set(where)) == 840
def form(m, four):
    best = None
    for p in itertools.permutations(four): t = tuple(tuple(m.get((a, b), 0) for b in p) for a in p); best = t if best is None or t < best else best
    return best
if __name__ == '__main__':
    names = {}; ex = {}
    for k, l in enumerate(open(sys.argv[1]), 1):
        S = set(l.split()); M = {}
        for (o, i), (X, u, v) in zip(rings, where): M.setdefault(X, {})[(u, v)] = sum(x in S for x in o)
        c = collections.Counter()
        for X, m in M.items():
            four = [b for b in '1234567' if b not in X]; assert all(sum(m[(a, b)] for b in four if b != a) == 3 == sum(m[(b, a)] for b in four if b != a) for a in four); f = form(m, four)
            if f not in names: names[f] = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklm'[len(names)]
            c[names[f]] += 1
        print(k, ' '.join('%s%d' % x for x in sorted(c.items())), end=' | ')
    print()
    for f, n in names.items(): print(n, ' / '.join(''.join(map(str, r)) for r in f), 'empty', sum(r.count(0) for r in f) - 4)
