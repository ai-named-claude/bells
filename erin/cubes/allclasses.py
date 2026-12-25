"""allclasses.py OUT [LIST...] : all classes of subgroups of S7, completely: from every class found, one more generator from every double coset. Prints how many, writes NAME=GENS, and names those that the lists do not have."""
import itertools, sys, collections
S7 = [bytes(p) for p in itertools.permutations(range(7))]; e = bytes(range(7)); mul = lambda a, b: bytes([a[i] for i in b])
def inv(a):
    r = [0] * 7
    for i, x in enumerate(a): r[x] = i
    return bytes(r)
INV = {a: inv(a) for a in S7}
def typ(g):
    s, t = 0, []
    for a in range(7):
        n = 0
        while not s >> a & 1: s |= 1 << a; a = g[a]; n += 1
        if n: t.append(n)
    return ''.join(map(str, sorted(t, reverse=True)))
TY = {a: typ(a) for a in S7}
def gen(gs):
    G = {e}; todo = [e]
    while todo:
        x = todo.pop()
        for g in gs:
            y = mul(x, g)
            if y not in G: G.add(y); todo.append(y)
    return frozenset(G)
def orbits(gs):
    p = list(range(7))
    def f(a):
        while p[a] != a: a = p[a]
        return a
    for g in gs:
        for a in range(7): p[f(a)] = f(g[a])
    return ''.join(map(str, sorted(collections.Counter(map(f, range(7))).values(), reverse=True)))
def inva(G, gs): return len(G), orbits(gs), tuple(sorted(collections.Counter(TY[x] for x in G).items()))
def conj(gs, H): return any(all(mul(mul(h, g), INV[h]) in H for g in gs) for h in S7)
reps = collections.defaultdict(list); first = ((), frozenset([e])); todo = [first]; seenset = set(); n = 1
while todo:
    gs, G = todo.pop(0); done = set(G)
    for g in S7:
        if g in done: continue
        for x in G:
            xg = mul(x, g)
            for y in (G if len(G) < 60 else [e]): done.add(mul(xg, y))
        ng = gs + (g,); H = gen(ng)
        if H in seenset: continue
        seenset.add(H); k = inva(H, ng)
        if any(conj(a, H) for a, _ in reps[k]): continue
        reps[k].append((ng, H)); todo.append((ng, H)); n += 1
print('classes of subgroups, with the trivial one:', n)
allc = [(k, gs, H) for k, v in reps.items() for gs, H in v]
def have(H, k, L): return next((nm for nm, a, kk in L if kk == k and conj(a, H)), None)
L = []
for f in sys.argv[2:]:
    for l in open(f):
        nm, g = l.strip().split('='); a = tuple(bytes(int(c) - 1 for c in w) for w in g.split('+')); L.append((nm, a, inva(gen(a), a)))
out = open(sys.argv[1], 'w'); miss = []
def small(H, gs): # two generators if possible
    els = sorted(H)
    import random; r = random.Random(1)
    for _ in range(400):
        a = [r.choice(els) for _ in range(2)]
        if len(gen(a)) == len(H): return a
    return list(gs)
for k, gs, H in sorted(allc, key=lambda x: x[0]):
    nm = have(H, k, L); t = 't' if any(TY[x] == '31111' for x in H) else ''
    if nm is None: nm = 'n%d_%s%s%d' % (k[0], k[1], t, len(miss)); miss.append(nm)
    out.write(nm + '=' + '+'.join(''.join(str(x + 1) for x in g) for g in small(H, gs)) + '\n')
print('not in the lists:', miss)
