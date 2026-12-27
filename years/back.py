"""back.py : covers with a symmetry that may also run backwards. A state read backwards is the six rung from its last row to its first; a call is the same both ways. Symmetries: rename the bells by g, and perhaps read backwards.
  python3 back.py write GROUP SEED LOST OUT.cnf     GROUP: name in lost.py; a renaming to go with the reading backwards is chosen by SEED among those that keep the group; LOST sixes stay out
  python3 back.py read GROUP SEED LOST ANSWER       checks it and prints the rounds
"""
import sys, random
from collections import Counter
from stedman import *
from lost import groups, mul, I7
REV = [num[q[5], S[v][1]] for v, q in enumerate(ROWS)]; assert all(REV[REV[v]] == v and six[REV[v]] == six[v] for v in range(10080))
assert all(nx[REV[w]][c] == REV[v] for v in range(10080) for c, w in enumerate(nx[v]))
def ren(g): return [num[tuple(g[x - 1] + 1 for x in r), k] for r, k in S]
def inv(g):
    r = [0] * 7
    for x, y in enumerate(g): r[y] = x
    return tuple(r)
def build(name, seed, lost, sizes=None):
    G = groups()[name][2]; rnd = random.Random(seed); gs = set(G)
    while True:
        t = list(range(7)); rnd.shuffle(t); t = tuple(t)
        if mul(t, t) in gs and {mul(mul(t, h), inv(t)) for h in G} == gs: break
    par = list(range(10080 * 4 + 840)); E = lambda v, c: 10080 + 3 * v + c; U = lambda x: 40320 + x         # variables that must be equal are joined
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    def join(a, b):
        a, b = f(a), f(b)
        if a != b: par[max(a, b)] = min(a, b)
    for g in G:
        m = ren(g)
        for v in range(10080):
            join(v, m[v]); join(U(six[v]), U(six[m[v]]))
            for c in range(3): join(E(v, c), E(m[v], c))
    m = ren(t)
    for v in range(10080):
        join(v, m[REV[v]]); join(U(six[v]), U(six[m[v]]))
        for c, w in enumerate(nx[v]): join(E(v, c), E(m[REV[w]], c))
    bysix = [[] for _ in range(840)]
    for v in range(10080): bysix[six[v]].append(v)
    cl = set()
    def one(a):              # exactly one of a; a variable that comes twice can't be true
        n = Counter(f(x) for x in a); cl.add(tuple(sorted(x + 1 for x in n))); q = sorted(n)
        for x in q:
            if n[x] > 1: cl.add((-x - 1,))
        for i, x in enumerate(q):
            for y in q[:i]: cl.add((-y - 1, -x - 1))
    for x in range(840): one(bysix[x] + [U(x)])
    for v in range(10080):
        for a in ([E(v, c) for c in range(3)], [E(pv[v][c], c) for c in range(3)]):
            n = Counter(f(x) for x in a); X = f(v) + 1; cl.add((-X,) + tuple(sorted(x + 1 for x in n))); q = sorted(n)
            for x in q:
                cl.add((-x - 1, X))
                if n[x] > 1: cl.add((-x - 1,))
            for i, x in enumerate(q):
                for y in q[:i]: cl.add((-y - 1, -x - 1))
    size = Counter(f(U(x)) for x in range(840)); nv = 10080 * 4 + 840; us = sorted(size)
    # exactly 'lost' sixes stay out, counted with the sizes of their orbits
    prev = {0: None}
    for u in us:
        cur = {0: None}
        for a in range(1, lost + 2):
            # cur[a]: at least a (a = lost+1: too many)
            src = [prev.get(a)] ; b = max(0, a - size[u]); 
            if prev.get(a) is None and b not in prev: continue
            nv += 1; cur[a] = nv; p = prev.get(a)
            cl.add(tuple(x for x in (-nv, u + 1, p) if x)); q = prev.get(b) if b else None
            if b: cl.add(tuple(x for x in (-nv, q, p) if x)); cl.add((nv, -q, -(u + 1)))
            else: cl.add((nv, -(u + 1)))
            if p: cl.add((nv, -p))
        prev = cur
    if lost: cl.add((prev[lost],))
    if lost + 1 in prev: cl.add((-prev[lost + 1],))
    return G, t, f, cl, nv, len(us), size
if __name__ == '__main__':
    what, name, seed, lost, fn = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    G, t, f, cl, nv, orbits, size = build(name, seed, lost)
    if what == 'write':
        cl = sorted(cl); vs = sorted({abs(x) for c in cl for x in c}); no = {x: n + 1 for n, x in enumerate(vs)}; random.Random(seed).shuffle(cl)
        with open(fn, 'w') as o: o.write(f'p cnf {len(vs)} {len(cl)}\n' + ''.join(' '.join(str(no[abs(x)] * (1 if x > 0 else -1)) for x in c) + ' 0\n' for c in cl))
        print(name, seed, 'backwards with', t, 'orbits of sixes', orbits, dict(Counter(size.values())))
    else:
        vs = sorted({abs(x) for c in cl for x in c}); on = {vs[int(x) - 1] - 1 for l in open(fn) if l[0] == 'v' for x in l.split()[1:] if int(x) > 0}
        st = {six[v]: (v, c) for v in range(10080) for c in range(3) if f(10080 + 3 * v + c) in on}
        assert len(st) == 840 - lost and sum(f(10080 + 3 * v + c) in on for v in range(10080) for c in range(3)) == 840 - lost and all(st[six[nx[v][c]]][0] == nx[v][c] for v, c in st.values())
        seen = set(); L = []
        for v, c in st.values():
            n = 0
            while v not in seen: seen.add(v); n += 1; v = nx[v][st[six[v]][1]]
            if n: L.append(n)
        print(name, seed, 'cover without', lost, 'sixes: rounds', dict(Counter(L)), 'calls', dict(Counter('pbs'[c] for v, c in st.values())))
        with open(fn + '.cover', 'w') as o: o.write(' '.join(f'{v}:{c}' for x, (v, c) in sorted(st.items())))
