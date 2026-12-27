"""symlost.py GROUP SEEDS LOST FOLDER : for a group of renamings and a reading backwards (back.py) the sets of LOST sixes that stay the same under both and that the two laws allow (halls.py, bells.py); one formula for each sort of them."""
import sys, random
from itertools import combinations
from collections import Counter
from stedman import *
import back
from back import *
from halls_twins import HALLS
from bells import W
def lawsum(X):
    h = Counter(g for x in X for g in HALLS[x]); return tuple(sorted(g for g, n in h.items() if n % 2)), tuple(sum(W[x][z] for x in X) % 8 for z in range(7))
if __name__ == '__main__':
    name, seeds, lost, folder = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; a, b = map(int, seeds.split('-')); seen = set()
    for seed in range(a, b + 1):
        G, t, f, cl, nv, orbits, size = build(name, seed, 0)
        O = {}
        for x in range(840): O.setdefault(f(40320 + x), []).append(x)
        sig = (len(O), tuple(sorted(Counter(map(len, O.values())).items())), cyc(t) if False else tuple(sorted(Counter(tuple(sorted(Counter(len(o) for o in O.values()).items()))).items())))
        self_ = any(f(v) == f(REV[v]) for v in range(10080))          # a state that is its own image backwards: no answer
        if self_: continue
        S1 = [(len(X), lawsum(X), X) for X in O.values()]; zero = ((), (0,) * 7); good = [[X] for n, s, X in S1 if n == lost and s == zero]
        for i, (n, s, X) in enumerate(S1):
            for n2, s2, Y in S1[:i]:
                if n + n2 == lost and lawsum(X + Y) == zero: good.append([X, Y])
        if lost // min(len(o) for o in O.values()) >= 3:
            small = [q for q in S1 if q[0] < lost]
            for p, q, r in combinations(small, 3):
                if p[0] + q[0] + r[0] == lost and lawsum(p[2] + q[2] + r[2]) == zero: good.append([p[2], q[2], r[2]])
        key = (len(O), len(good)); print(name, seed, t, 'orbits', len(O), dict(Counter(map(len, O.values()))), 'sets allowed', len(good), '(seen)' if key in seen else '', flush=True)
        if key in seen or not good: continue
        seen.add(key); rnd = random.Random(seed); rnd.shuffle(good); base = {c for c in cl}
        for n, g in enumerate(good[:int((sys.argv + ['2'])[5])]):
            out = {x for X in g for x in X}; us = {f(40320 + x) for x in range(840)}; gone = {f(40320 + x) for x in out}
            c2 = [c for c in base if not (len(c) == 1 and abs(c[0]) - 1 in us)] + [(u + 1,) if u in gone else (-u - 1,) for u in sorted(us)]
            vs = sorted({abs(x) for c in c2 for x in c}); no = {x: i + 1 for i, x in enumerate(vs)}; rnd.shuffle(c2); fn = f'{folder}/{name}.{seed}.{lost}.{n}'
            with open(fn + '.cnf', 'w') as o: o.write(f'p cnf {len(vs)} {len(c2)}\n' + ''.join(' '.join(str(no[abs(x)] * (1 if x > 0 else -1)) for x in c) + ' 0\n' for c in c2))
            open(fn + '.gone', 'w').write(' '.join(map(str, sorted(out))) + '\n')
