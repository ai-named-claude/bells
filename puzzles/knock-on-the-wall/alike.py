"""alike.py : what a library of hexagons without gaps, in which all galleries are alike, allows at all. By Claude, an AI. CC0.
All doors stand at the same angle A (1, 2, 3 for 60, 120, 180 degrees), stairs are behind a door on every floor, every gallery has at least one door with stairs.
  python3 alike.py A R differ   is there a piece of such a library, all galleries at most R from the middle, in which the middle one has other doors on floor 1 than on floor 0?
  python3 alike.py A R both     the same, in which the galleries in all three directions that the doors of the middle one can take (A = 2) are of its own kind, and so for one of these neighbours?
  python3 alike.py A R any      the control: is there such a piece at all?
  python3 alike.py A W H SEEDS walk   repeating libraries, W x H galleries and two plans, a few things laid down by chance: how many neighbours can be reached at all, by walking?
What reaches over the edge of the piece is free, which can only make a yes easier: "none" holds for every library."""
import sys, itertools, subprocess, tempfile, os
from library import D
go = lambda c, d: (c[0] + D[d][0], c[1] + D[d][1]); edge = lambda c, d: (c, d) if d < 3 else (go(c, d), d - 3); far = lambda c: max(abs(c[0]), abs(c[1]), abs(c[0] + c[1]))
def solve(A, R, what):
    num = itertools.count(1); V = {}; cl = []
    def v(*k):
        if k not in V: V[k] = next(num)
        return V[k]
    for c in [(x, y) for x in range(-R, R + 1) for y in range(-R, R + 1) if far((x, y)) <= R]:
        s = [v('S', edge(c, d)) for d in range(6)]; cl.append(s)
        for f in (0, 1):
            w = [v(f, edge(c, d)) for d in range(6)]; cl += [[-a, b] for a, b in zip(s, w)] + [w[:i] + w[i + 1:] for i in range(6)] + [[-a, -b] for (i, a), (j, b) in itertools.combinations(enumerate(w), 2) if min(j - i, 6 - j + i) != A]
            # with every angle but A forbidden, three doors are possible only for A = 2, so:
            cl += [[-a, -b, -g] for a, b, g in itertools.combinations(w, 3)]
    o = (0, 0)
    if what == 'differ': cl += [[v(0, edge(o, 0))], [-v(1, edge(o, 0))]]
    if what == 'both':                                                   # the middle one has even doors; the three galleries there, and the three round the one in direction 0, have odd and even doors to match
        assert A == 2; even = lambda c, p: cl.append([v(0, edge(c, d)) for d in range(6) if d % 2 == p])
        even(o, 0); [even(go(o, d), 1) for d in (0, 2, 4)]; [even(go(go(o, 0), d), 0) for d in (1, 3, 5)]
    with tempfile.NamedTemporaryFile('w', suffix='.cnf', delete=False) as h: n = next(num) - 1; h.write(f'p cnf {n} {len(cl)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl))
    r = subprocess.run(['kissat', '-q', '--time=40', h.name], capture_output=True, text=True).stdout; os.unlink(h.name)
    return 'none' if 's UNSAT' in r else 'yes' if 's SAT' in r else 'no answer'
def walk(A, W, H, seeds):
    import random; from collections import Counter; from library import Library
    cell = lambda c: (c[0] % W, c[1] % H); C = [(x, y) for x in range(W) for y in range(H)]; E = [(c, d) for c in C for d in range(3)]; nm = lambda c, d: (lambda e: (cell(e[0]), e[1]))(edge(c, d)); count = Counter(); built = 0
    for seed in range(seeds):
        rnd = random.Random(seed); S = {e: i + 1 for i, e in enumerate(E)}; F = {(f, e): (f + 1) * len(E) + i + 1 for f in (0, 1) for i, e in enumerate(E)}; cl = [[rnd.choice((1, -1)) * rnd.choice(list(F.values()))] for _ in range(seed % 4)]
        for c in C:
            s = [S[nm(c, d)] for d in range(6)]; cl.append(s)
            for f in (0, 1): w = [F[f, nm(c, d)] for d in range(6)]; cl += [[-a, b] for a, b in zip(s, w)] + [w[:i] + w[i + 1:] for i in range(6)] + [[-a, -b, -g] for a, b, g in itertools.combinations(w, 3)] + [[-a, -b] for (i, a), (j, b) in itertools.combinations(enumerate(w), 2) if min(j - i, 6 - j + i) != A]
        rnd.shuffle(cl)
        with tempfile.NamedTemporaryFile('w', suffix='.cnf', delete=False) as h: h.write(f'p cnf {3 * len(E)} {len(cl)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl))
        r = subprocess.run(['kissat', '-q', '--time=10', f'--seed={seed}', h.name], capture_output=True, text=True).stdout; os.unlink(h.name)
        if 's SAT' not in r: continue
        T = {int(x) for l in r.split('\n') if l.startswith('v') for x in l.split()[1:]}; L = Library(lambda z, c: tuple(d for d in range(6) if F[z % 2, nm(c, d)] in T), lambda c: tuple(d for d in range(6) if S[nm(c, d)] in T)); L.check([(x, y) for x in range(W) for y in range(H)], (0, 1)); built += 1
        for c in C:
            for z in (0, 1): k = L.knocks(z, c, 12); count[sum(x is None for x in k), tuple(sorted(x for x in k if x))] += 1
    return f'{built} libraries; (neighbours not reached within 12, ways to the others): ' + str(sorted(count.items()))
if __name__ == '__main__' and sys.argv[-1] == 'walk': print(*sys.argv[1:], ':', walk(*map(int, sys.argv[1:5])), flush=True)
elif __name__ == '__main__': print(*sys.argv[1:], ':', solve(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]), flush=True)
