"""plans.py DIR : every plan of part ends for Grandsire Triples: every group G of relabellings of the bells 2-7, up to renaming them, whose copies of a lead are true to each other.
A complete part has 360/|G| leads and one row of every orbit of G. For each plan a file for plans.cpp:
  n states rows : order of G, orbits of lead heads, orbits of rows; then the table of G (g*h: first h, then g), the types of its elements;
  for each state: the partner z of x (S(x) = B(z): a pair of bobs can become a pair of singles, or the other way) as state and element, and the other four leads of the Q-set;
  then the arcs: from, to, element, call (0 plain, 1 bob, 2 single), its 14 row orbits."""
import collections, itertools, os, sys
def step(r, places):
    r = list(r); i = 0
    while i < 7:
        if i + 1 in places: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return tuple(r)
WORK = [(3,), (1,)] + [(7,), (1,)] * 5; END = [[(7,), (1,)], [(3,), (1,)], [(3,), (1, 2, 3)]]
def lead(h, c):
    r = h; out = [h]
    for x in WORK + END[c]: r = step(r, x); out.append(r)
    return out[:-1], out[-1]
mul = lambda g, r: tuple(g[x] for x in r); E = tuple(range(7))
def inverse(g):
    h = [0] * 7
    for i, x in enumerate(g): h[x] = i
    return tuple(h)
def closure(gens):
    G = {E}; todo = [E]
    for x in todo:
        for g in gens:
            y = mul(g, x)
            if y not in G: G.add(y); todo.append(y)
    return frozenset(G)
def ctype(g):
    seen = set(); t = []
    for i in range(7):
        k = 0
        while i not in seen: seen.add(i); i = g[i]; k += 1
        if k > 1: t.append(k)
    return '+'.join(map(str, sorted(t, reverse=True))) or 'rounds'
S6 = [(0,) + p for p in itertools.permutations(range(1, 7))]; INV = {u: inverse(u) for u in S6}
def subgroups():
    "one of every class: grown by one generator at a time from one group of every class found so far"
    seen = {}; todo = [closure([])]; found = [todo[0]]; seen[todo[0]] = 1
    for G in todo:
        gens = small(G); tried = set()
        for g in S6:
            if g in G or g in tried: continue
            H = closure(gens + [g]); tried |= H - G if len(H) == 2 * len(G) else {g}
            if H in seen: continue
            for u in S6: seen[frozenset(mul(mul(u, h), INV[u]) for h in H)] = 1
            todo.append(H); found.append(H)
    return found
def small(G):
    gens = []; H = closure([])
    for g in sorted(G):
        if g not in H: gens.append(g); H = closure(gens)
    return gens
if __name__ == '__main__':
    D = sys.argv[1]; groups = sorted(subgroups(), key=lambda G: (len(G), sorted(map(ctype, G)))); print('classes of groups', len(groups)); assert len(groups) == 56; k = 0
    T = (0, 2, 1, 3, 4, 5, 6); B = {h: lead(h, 1)[1] for h in S6}; P = {h: lead(h, 0)[1] for h in S6}; S = {h: lead(h, 2)[1] for h in S6}; backB = {v: h for h, v in B.items()}
    body = {(h, c): lead(h, c)[0] for h in S6 for c in range(3)}
    for G in groups:
        L = sorted(G); num = {g: i for i, g in enumerate(L)}; st = {}; reps = []; ro = {}; good = True
        def state(h):
            if h not in st:
                for g in L: st[mul(g, h)] = (len(reps), num[g])
                reps.append(h)
            return st[h]
        for h in S6: state(h)
        for r in {x for v in body.values() for x in v}:
            if r not in ro:
                n = ro.setdefault('n', 0); ro['n'] += 1
                for g in L: ro[mul(g, r)] = n
        R = ro.pop('n'); arcs = []
        for i, h in enumerate(reps):
            for c in range(3):
                rows = [ro[r] for r in body[h, c]]
                if len(set(rows)) == 14: arcs.append((i, *st[(P, B, S)[c][h]], c, *rows))
        kinds = collections.Counter(map(ctype, L)); text = ', '.join(f'{v} x {t}' for t, v in sorted(kinds.items())); cover = {x for a in arcs for x in a[4:]}
        if len(cover) < R: print(f'{len(G):3} parts: false to each other | {text}'); continue
        k += 1; name = f'{len(G):03}.{k:02}'; print(f'{len(G):3} parts: plan {name}, {360 // len(G)} leads | {text}')
        with open(f'{D}/{name}.txt', 'w') as f:
            print(len(L), len(reps), R, len(arcs), file=f)
            for g in L: print(*(num[mul(g, h)] for h in L), file=f)
            print(*map(ctype, L), file=f)
            for h in reps:
                z = backB[S[h]]; assert S[z] == B[h]; q = []; y = backB[P[h]]
                while y != h: q += st[y]; y = backB[P[y]]
                print(*st[z], *q, file=f); assert len(q) == 8
            for a in arcs: print(*a, file=f)
