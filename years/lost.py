"""lost.py : rounds that together use every six once except a few, and that stay the same when the bells are renamed by a group G. The sixes that are left out are whole orbits, so |G| times ORBITS of them.
  python3 lost.py groups                              the groups that act freely on the sixes, found by chance, one of each sort
  python3 lost.py write NAME ORBITS SEED OUT.cnf      formula (NAME from the list)
  python3 lost.py read NAME ORBITS SEED ANSWER        -> {six: (state, call)}, checked
A renaming fixes no six unless it is a 3-cycle or three swaps; so G must not hold such a renaming."""
import sys, random
from collections import Counter
from stedman import *
I7 = tuple(range(7)); mul = lambda a, b: tuple(a[x] for x in b)          # first b, then a (bells 0..6)
def cyc(a):
    seen, t = set(), []
    for x in range(7):
        n = 0
        while x not in seen: seen.add(x); x = a[x]; n += 1
        if n > 1: t.append(n)
    return tuple(sorted(t, reverse=True))
BAD = {(3,), (2, 2, 2)}
def span(gens, most=200):
    G = {I7}; new = [I7]
    while new:
        h = new.pop()
        for q in gens:
            r = mul(q, h)
            if r not in G:
                if cyc(r) in BAD or len(G) > most: return None
                G.add(r); new.append(r)
    return sorted(G)
def groups(tries=60000):
    rnd = random.Random(7); out = {}
    for _ in range(tries):
        gens = []
        for _ in range(rnd.choice((1, 2, 2, 3))): a = list(range(7)); rnd.shuffle(a); a = tuple(a); gens.append(a)
        if rnd.random() < .7: gens = [g for g in (powr(g, rnd.choice((1, 2, 3))) for g in gens)]
        G = span(gens)
        if G and len(G) > 1:
            orb = Counter(); seen = set()
            for x in range(7):
                if x not in seen: o = {g[x] for g in G}; seen |= o; orb[len(o)] += 1
            key = (len(G), tuple(sorted(Counter(cyc(g) for g in G if g != I7).items())), tuple(sorted(orb.items())))
            out.setdefault(key, (gens, G))
    names = {}
    for key in sorted(out): n = f'{key[0]}{"abcdefghijklmnop"[sum(1 for m in names if m[:-1] == str(key[0]))]}'; names[n] = (key, *out[key])
    return names
def powr(a, n):
    r = I7
    for _ in range(n): r = mul(a, r)
    return r
def quotient(G):
    rep = [None] * 10080
    for v in range(10080):
        if rep[v] is None:
            r, k = S[v]
            for h in G: w = num[tuple(h[x - 1] + 1 for x in r), k]; assert rep[w] is None; rep[w] = v
    reps = [v for v in range(10080) if rep[v] == v]; find = {}
    for v in range(10080): find.setdefault(six[v], set()).add(rep[v])
    O = sorted({tuple(sorted(s)) for s in find.values()}); assert sum(map(len, O)) == len(reps) and all(len(o) == 12 for o in O); return rep, reps, O
def write(G, orbits, seed, out):
    rep, reps, O = quotient(G); rnd = random.Random(seed); no = {v: n + 1 for n, v in enumerate(reps)}; N = len(reps); E = lambda v, c: N + 1 + 3 * (no[v] - 1) + c; cl = []; nv = 4 * N
    def one(a): cl.append(a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    U = []
    for o in O: nv += 1; U.append(nv); one([no[v] for v in o] + [nv])
    inn = {v: [] for v in reps}
    for v in reps:
        for c in range(3): inn[rep[nx[v][c]]].append(E(v, c))
    for v in reps:
        for a in ([E(v, c) for c in range(3)], inn[v]): cl.append([-no[v]] + a); cl.extend([-e, no[v]] for e in a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    if orbits == 0: cl += [[-u] for u in U]
    elif orbits == 1: one(U)
    else:
        prev = {}
        for x in U:
            cur = {}
            for a in range(1, min(orbits + 1, len(prev) + 1) + 1):
                nv += 1; cur[a] = nv; p, q = prev.get(a), prev.get(a - 1); cl.append([-nv, x] + ([p] if p else []))
                if a > 1: cl.append([-nv, q] + ([p] if p else [])); cl.append([nv, -q, -x])
                else: cl.append([nv, -x])
                if p: cl.append([nv, -p])
            prev = cur
        cl.append([prev[orbits]])
        if orbits + 1 in prev: cl.append([-prev[orbits + 1]])
    ren = list(range(1, nv + 1)); rnd.shuffle(ren); cl = [[ren[abs(x) - 1] * (1 if x > 0 else -1) for x in c] for c in cl]; rnd.shuffle(cl)
    with open(out, 'w') as f: f.write(f'p cnf {nv} {len(cl)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl))
    return nv
def read(G, orbits, seed, f, nv):
    rep, reps, O = quotient(G); N = len(reps); ren = list(range(1, nv + 1)); random.Random(seed).shuffle(ren); back = {r: n for n, r in enumerate(ren)}
    on = {back[int(x)] for l in open(f) if l[0] == 'v' for x in l.split()[1:] if int(x) > 0}; out = {}
    for e in on:
        if N <= e < 4 * N:
            v, c = reps[(e - N) // 3], (e - N) % 3
            for h in G: w = num[tuple(h[x - 1] + 1 for x in S[v][0]), S[v][1]]; assert six[w] not in out; out[six[w]] = (w, c)
    assert len(out) == 840 - orbits * len(G) and all(out[six[nx[v][c]]][0] == nx[v][c] for v, c in out.values()); return out
if __name__ == '__main__':
    N = groups()
    if sys.argv[1] == 'groups':
        for n, (key, gens, G) in N.items(): print(n, 'kinds', ' '.join('+'.join(map(str, t)) + ':' + str(z) for t, z in key[1]), ' orbits of bells', dict(key[2]))
    elif sys.argv[1] == 'write': print(write(N[sys.argv[2]][2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]))
