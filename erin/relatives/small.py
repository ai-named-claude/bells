"""small.py BELLS > problems : all proper problems of Erin's form on 5, 6 (or 7) bells, one of each class (see relcount.py). For each a line "d P", then a line for each ring: six numbers, start = 3 * six + turn."""
import collections, itertools, sys
n = int(sys.argv[1]); EV = [p for p in itertools.permutations(range(n)) if not sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n)) % 2]; IX = {p: i for i, p in enumerate(EV)}; TURN = (1, 2, 0) + tuple(range(3, n))
mul = lambda r, p: tuple(r[i] for i in p)
def inv(p):
    q = [0] * n
    for i, v in enumerate(p): q[v] = i
    return tuple(q)
def problem(d, P):
    m = len(EV); plain = [IX[mul(r, P)] for r in EV]; dn = [IX[mul(r, d)] for r in EV]; tn = [IX[mul(r, TURN)] for r in EV]; num, six = [None] * m, 0
    for a in range(m):
        if num[a] is None: num[a], num[tn[a]], num[tn[tn[a]]] = 3 * six, 3 * six + 1, 3 * six + 2; six += 1
    ring, seen = [], set()
    for a in range(m):
        if a in seen: continue
        b, e = dn[a], dn[dn[a]]; seen |= {a, b, e}; ring.append([num[x] for x in (a, b, e, plain[a], plain[b], plain[e])])
    where = collections.defaultdict(set)
    for t, r in enumerate(ring):
        for x in r: where[x // 3].add(t)
    todo, got = [0], {0}
    while todo:
        a = todo.pop()
        for x in (plain[a], dn[a], tn[a]):
            if x not in got: got.add(x); todo.append(x)
    return ring if len(got) == m and all(len(v) == 6 for v in where.values()) else None
D = []
for a in itertools.combinations(range(n), 3):
    for s in ((1, 2, 0), (2, 0, 1)):
        d = list(range(n))
        for i in range(3): d[a[i]] = a[s[i]]
        D.append(tuple(d))
swap = lambda i: tuple(range(i)) + (i + 1, i) + tuple(range(i + 2, n)); gens = [swap(0), swap(1)] + [swap(i) for i in range(3, n - 1)]
def near(x):
    d, P = x; B = mul(inv(d), P)
    for g in gens: yield tuple(mul(mul(inv(g), d), g)), tuple(mul(mul(inv(g), P), g))
    yield inv(d), B
    yield mul(inv(P), B), inv(P)
seen = set(); k = 0
for d in D:
    for P in EV:
        if (d, P) in seen: continue
        todo = [(d, P)]; seen.add((d, P)); k += 1
        while todo:
            for y in near(todo.pop()):
                if y not in seen: seen.add(y); todo.append(y)
        r = problem(d, P)
        if r: print('problem', ''.join(str(v + 1) for v in d), ''.join(str(v + 1) for v in P), len(r)); [print(*t) for t in r]
print(n, 'bells: classes', k, file=sys.stderr)
