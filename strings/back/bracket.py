"""bracket.py : the Kauffman bracket of a figure held by its fingers, from the same lines as same.py. The string is cut at every finger; the result is one value for every way in which the ends can be joined inside without crossing, made free of twists by the writhe.
Values modulo a prime at two fixed places A. A stronger number than the key of tangle.hpp: it sees mirror images. Different values prove two figures different."""
import random, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from same import read, reduce, ends
P = (1 << 61)-1; PLACES = [random.Random(k).randrange(2, P-1) for k in (1, 2)]
def bracket(line, A):
    c = ends(reduce(read(line))); n = len(c); B = pow(A, P-2, P); loop = (-A*A-B*B) % P; X = {}; w = 0
    # edge i lies before pass i; a finger ends one string and begins the next
    into = lambda i: ('x', i); out = lambda i: ('x', (i+1) % n); glue = []
    for i, x in enumerate(c):
        if x[0] == 'e': glue += [(into(i), ('end', x[1])), (out(i), ('end', x[2]))]
        else: X.setdefault(x[1], {})[x[0]] = i; X[x[1]]['s'] = x[2]
    C = []
    for k, d in X.items():
        ui, uo, oi, oo = into(d['u']), out(d['u']), into(d['o']), out(d['o']); w += 1 if d['s'] == '+' else -1; C.append((ui, oo, uo, oi) if d['s'] == '+' else (ui, oi, uo, oo))
    state = {frozenset(frozenset(g) for g in glue): 1}; todo = C; open_ = {x for g in glue for x in g if x[0] == 'x'}
    # joining two ends: an edge end already in the state is used up, a new one is added
    def join(m, a, b):
        m = dict(m); f = 1
        def other(x): return m.pop(x, None)
        if a == b: return m, loop
        ma = other(a)
        if ma == b: m.pop(b); return m, loop
        if ma is not None: m.pop(ma)
        mb = other(b)
        if mb is not None: m.pop(mb)
        p, q = (a if ma is None else ma), (b if mb is None else mb); m[p] = q; m[q] = p; return m, f
    S = {}
    m0 = {}
    for a, b in glue: m0, _ = join(m0, a, b)
    S[tuple(sorted(m0.items()))] = 1; seen = {x for x in m0 if x[0] == 'x'}; todo = list(C)
    while todo:
        x = min(todo, key=lambda q: sum(-1 if e in seen else 1 for e in q)); todo.remove(x); a, b, c_, d = x
        for e in x: seen ^= {e}
        T = {}
        for m, v in S.items():
            for (p, q), (r, s), g in (((a, b), (c_, d), A), ((a, d), (b, c_), B)):
                y, f1 = join(dict(m), p, q); y, f2 = join(y, r, s); k = tuple(sorted(y.items())); T[k] = (T.get(k, 0)+v*g % P*f1 % P*f2) % P
        S = {k: v for k, v in T.items() if v}
    tw = pow(-pow(A, 3, P) % P, (-w) % (P-1), P); r = {}
    for m, v in S.items(): r[tuple(sorted({tuple(sorted((a[1], b[1]))) for a, b in m}))] = v*tw % P
    return tuple(sorted(r.items()))
def code(line): return tuple(bracket(line, A) for A in PLACES)
