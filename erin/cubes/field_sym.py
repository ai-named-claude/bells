"""field_sym.py KINDS : the numbers n(ring) = how many starts of a solution stand in each of the 840 rings. For every known solution: how large is the group (of the 5040 relabellings, odd ones with reading backwards) that keeps these numbers, and how large the one that keeps the solution itself?
The first group can be much larger: then the solution is unsymmetric, but it fills a symmetric pattern of numbers."""
import sys, os, itertools, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import rings
ALLROWS = sorted({x for o, i in rings for x in o}); num = {s: k for k, s in enumerate(ALLROWS)}
outs = {frozenset(num[x] for x in o): r for r, (o, i) in enumerate(rings)}; ins = {frozenset(num[x] for x in i): r for r, (o, i) in enumerate(rings)}
odd = lambda g: sum(g[i] > g[j] for i in range(7) for j in range(i + 1, 7)) % 2
def last(s): return s[0] + s[2] + s[1] + s[4] + s[3] + s[6] + s[5]
def maps():
    """for every g: (g, odd, map of the starts, map of the rings)"""
    for g in itertools.permutations('1234567'):
        t = str.maketrans('1234567', ''.join(g)); z = odd(g); m = [num[last(s.translate(t)) if z else s.translate(t)] for s in ALLROWS]
        yield ''.join(g), z, m, [(ins if z else outs)[frozenset(m[num[x]] for x in o)] for o, i in rings]
def cycles(g):
    seen = set(); c = []
    for a in '1234567':
        n = 0
        while a not in seen: seen.add(a); a = g[int(a) - 1]; n += 1
        if n: c.append(n)
    return ''.join(map(str, sorted(c, reverse=True)))
def orbits(gs):
    p = {b: b for b in '1234567'}
    def f(a):
        while p[a] != a: a = p[a]
        return a
    for g in gs:
        for a, b in zip('1234567', g): p[f(a)] = f(b)
    return ''.join(map(str, sorted(collections.Counter(map(f, '1234567')).values(), reverse=True)))
if __name__ == '__main__':
    K = [set(num[x] for x in l.split()) for l in open(sys.argv[1])]; F = []; same = [[] for _ in K]; self_ = [0] * len(K)
    for S in K:
        n = [sum(num[x] in S for x in o) for o, i in rings]; assert n == [sum(num[x] in S for x in i) for o, i in rings]; F.append(n)
    first = None
    for g, z, m, r in maps():
        if first is None: assert m == list(range(2520)) and r == list(range(840)); first = 1
        for k, n in enumerate(F):
            if all(n[r[x]] == n[x] for x in range(840)):
                same[k].append((g, z)); self_[k] += all(m[s] in K[k] for s in K[k])
    for k, G in enumerate(same, 1):
        print('kind %2d: numbers kept by %4d (%3d backwards), bells in classes %s, solution itself by %3d' % (k, len(G), sum(z for g, z in G), orbits([g for g, z in G]), self_[k - 1]), ' '.join('%s:%d' % x for x in sorted(collections.Counter(cycles(g) for g, z in G).items())))
