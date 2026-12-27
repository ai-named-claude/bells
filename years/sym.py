"""sym.py write GROUP SEED OUT.cnf / read GROUP SEED ANSWER : rounds that together use every six once and stay the same when the bells are renamed by a group. Only one state of each orbit is asked for.
GROUP: 5, 7, 20, 21, 60 (its size). read gives {six: (state, call)}."""
import sys, random
from stedman import *
GEN = {5: ['2345167'], 7: ['2345671'], 20: ['2345167', '1352467'], 21: ['2345671', '1357246'], 60: ['2345167', '6534217']}
def group(g, seed):
    rnd = random.Random(seed); z = list(range(1, 8)); rnd.shuffle(z); gens = []
    for s in GEN[g]:
        a = [int(x) - 1 for x in s]; b = [0] * 7
        for x in range(7): b[z[x] - 1] = z[a[x]]
        gens.append(tuple(b))
    G = {HOME}; new = [HOME]
    while new:
        h = new.pop()
        for q in gens:
            r = tuple(q[x - 1] for x in h)
            if r not in G: G.add(r); new.append(r)
    assert len(G) == g, len(G); return sorted(G)
def orbits(g, seed):
    G = group(g, seed); rep = [None] * 10080
    for v in range(10080):
        if rep[v] is None:
            r, k = S[v]
            for h in G:
                w = num[tuple(h[x - 1] for x in r), k]; assert rep[w] is None; rep[w] = v
    reps = [v for v in range(10080) if rep[v] == v]
    return G, rep, reps
def write(g, seed, out):
    G, rep, reps = orbits(g, seed); rnd = random.Random(seed + 1000); no = {v: n + 1 for n, v in enumerate(reps)}; N = len(reps); E = lambda v, c: N + 1 + 3 * (no[v] - 1) + c; cl = []
    # orbits of sixes: two states belong together if some of their images are in the same six
    find = {}
    for v in range(10080): find.setdefault(six[v], set()).add(rep[v])
    groups = {frozenset(s) for s in find.values()}; assert sum(map(len, groups)) == N, 'the group does not act freely on the sixes'
    def one(a): cl.append(a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    for s in sorted(map(sorted, groups)): one([no[v] for v in s])
    inn = {v: [] for v in reps}
    for v in reps:
        for c in range(3): inn[rep[nx[v][c]]].append(E(v, c))
    for v in reps:
        for a in ([E(v, c) for c in range(3)], inn[v]): cl.append([-no[v]] + a); cl.extend([-e, no[v]] for e in a); cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    ren = list(range(1, 4 * N + 1)); rnd.shuffle(ren); cl2 = [[(ren[abs(x) - 1]) * (1 if x > 0 else -1) for x in c] for c in cl]; rnd.shuffle(cl2)
    with open(out, 'w') as f: f.write(f'p cnf {4 * N} {len(cl2)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl2))
def read(g, seed, f):
    G, rep, reps = orbits(g, seed); rnd = random.Random(seed + 1000); N = len(reps); ren = list(range(1, 4 * N + 1)); rnd.shuffle(ren); back = {r: n for n, r in enumerate(ren)}
    on = {back[int(x)] for l in open(f) if l[0] == 'v' for x in l.split()[1:] if int(x) > 0}; out = {}
    for e in on:
        if e >= N:
            v, c = reps[(e - N) // 3], (e - N) % 3
            for h in G: w = num[tuple(h[x - 1] for x in S[v][0]), S[v][1]]; assert six[w] not in out; out[six[w]] = (w, c)
    assert len(out) == 840 and all(out[six[nx[v][c]]][0] == nx[v][c] for v, c in out.values()); return out
if __name__ == '__main__':
    if sys.argv[1] == 'write': write(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
