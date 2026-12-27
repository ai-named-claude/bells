"""moves.py : can one diagram be changed into the other by moves that a string allows? If the two ways meet, that is a proof that the figures are the same.
The moves: what same.py takes away (loops and overlaps that come undone by themselves), and a piece of string that lies on top of everything it meets (or below everything) is lifted and laid along a shorter way. The fingers hold the ends; nothing goes round the outside of a hand.
  simplest(LINE) : the diagram with as few crossings as these moves find;  equal(LINE, LINE) : True if both come to the same one"""
import collections, random, sys
sys.path.insert(0, (__file__.rpartition('/')[0] or '.')); from same import read, reduce, ends
def turn(c):                                                                 # begin at the first left finger, number the crossings as they come
    best = None
    for d in (c, [x if x[0] != 'e' else ('e', x[2], x[1]) for x in reversed(c)]):
        k = min((i for i, x in enumerate(d) if x[0] == 'e'), key=lambda i: d[i][1:]); e = d[k:]+d[:k]
        if best is None or e[0][1:] < best[0][1:]: best = e
    num = {}; return tuple(x if x[0] == 'e' else (x[0], num.setdefault(x[1], len(num)), x[2]) for x in best)
def slots(x): return (0, 2) if x[0] == 'u' else (1, 3) if x[2] == '-' else (3, 1)      # in, out; 0 to 3 against the clock round the crossing, the lower string goes from 0 to 2
def relay(c, i, m, strict=True):
    "the m tokens from place i on, all over or all under, along the shortest way; None if that is no gain"
    n = len(c); run = [c[(i+k) % n] for k in range(m)]; kind = run[0][0]; ids = {x[1] for x in run}
    d = [c[(i+m+k) % n] for k in range(n-m)]; d = [x for x in d if x[0] == 'e' or x[1] not in ids]      # what is left: begins behind the piece, ends before it
    M = {}; N = len(d)                                                       # half edges: (vertex, slot) -> (vertex, slot); crossings ('x', id), ends of the string at a finger ('p', name), the two cut ends
    pts = sorted((p for x in d if x[0] == 'e' for p in x[1:]), key=lambda p: (p[0],)+(p[1:] if p[0] == 0 else tuple(-q for q in p[1:])))    # with the clock: left hand upwards, right hand downwards
    for a, b in zip(pts, pts[1:]+pts[:1]): M[('p', a), 1] = (('p', b), 2); M[('p', b), 2] = (('p', a), 1)
    inn = lambda x: (('p', x[1]), 0) if x[0] == 'e' else (('x', x[1]), slots(x)[0]); out = lambda x: (('p', x[2]), 0) if x[0] == 'e' else (('x', x[1]), slots(x)[1])
    E = []
    for k in range(N-1): a, b = out(d[k]), inn(d[k+1]); M[a] = b; M[b] = a; E.append((k, a, b))
    a, b = out(d[-1]), inn(d[0]); S, Z = (('s',), 0), (('z',), 0); M[a] = S; M[S] = a; M[b] = Z; M[Z] = b; E += [(-1, S, a), (-2, Z, b)]
    deg = lambda v: {'x': 4, 'p': 3}.get(v[0], 1); face = {}; nf = 0
    for h in M:
        if h in face: continue
        g = h
        while g not in face: face[g] = nf; v, s = M[g]; g = (v, (s-1) % deg(v))
        nf += 1
    adj = collections.defaultdict(list)
    for k, a, b in E:
        if k >= 0: adj[face[a]].append((face[b], k, True)); adj[face[b]].append((face[a], k, False))      # the face to the left of the edge, the one to the right
    A, B = face[S], face[Z]; prev = {A: None}; Q = collections.deque([A])
    while Q and B not in prev:
        f = Q.popleft()
        for g, k, lr in random.sample(adj[f], len(adj[f])):
            if g not in prev: prev[g] = (f, k, lr); Q.append(g)
    if B not in prev: return None
    path = []; f = B
    while prev[f]: g, k, lr = prev[f]; path.append((k, lr)); f = g
    path.reverse()
    if len(path) > m or strict and len(path) == m: return None
    top = max([x[1] for x in d if x[0] != 'e'], default=-1)+1; add = {}; new = []
    for j, (k, lr) in enumerate(path):
        s = '+' if lr == (kind == 'o') else '-'; add[k] = ('u' if kind == 'o' else 'o', top+j, s); new.append((kind, top+j, s))
    r = []
    for k, x in enumerate(d): r.append(x); r += [add[k]] if k in add else []
    return r+new
def runs(c):
    n = len(c)
    for i in range(n):
        if c[i][0] == 'e' or c[i-1][0] == c[i][0]: continue
        m = 1
        while c[(i+m) % n][0] == c[i][0]: m += 1
        yield i, m
def simplest(line, tries=400, seed=1, check=None):
    random.seed(seed); c = reduce(ends(read(line))) if isinstance(line, str) else list(line); size = lambda c: sum(x[0] == 'o' for x in c); best = {turn(c)}; low = size(c); idle = 0
    while idle < tries:
        idle += 1; R = list(runs(c)); random.shuffle(R); d = None
        for i, m in R:
            d = relay(c, i, m)
            if d: break
        if not d:                                                            # no gain anywhere: a piece of the same length another way
            i, m = random.choice(R); k = random.randrange(m); m = random.randint(1, m-k); d = relay(c, (i+k) % len(c), m, False)
        if not d: continue
        c = reduce(d)
        if check: check(c)
        if size(c) < low: low = size(c); best = set(); idle = 0
        if size(c) == low and turn(c) not in best: best.add(turn(c)); idle = 0
    return low, best
def equal(a, b, tries=400):
    (x, A), (y, B) = simplest(a, tries), simplest(b, tries, 2); return x == y and bool(A & B), x, y, len(A), len(B)
if __name__ == '__main__':                                                   # the two tomahawks: the figure as lines.cpp writes it, and Roth's drawing
    from sheets import drawn
    recipe, line = open((__file__.rpartition('/')[0] or '.')+'/tomahawks.txt').read().strip().split('\t'); d = drawn('r118'); size = lambda l: sum(t[0] == 'o' for t in l.split())
    import re; k = random.Random(5).choice([t[1:-1] for t in d.split() if t[0] == 'o']); w = ' '.join(t if t[0] == 'e' or t[1:-1] != k else ('u' if t[0] == 'o' else 'o')+k+('-' if t[-1] == '+' else '+') for t in d.split())
    for name, x, want in (('the drawing', d, True), ('the drawing with one crossing turned', w, False)):
        r = equal(line, x); print(recipe, '|', size(line), 'crossings;', name, size(x), '-> both simplified to', r[1], 'and', r[2], '->', 'the same: proved' if r[0] else 'they do not meet'); assert r[0] == want
    print('ALL GOOD')
