"""Two singles, from nothing: python3 blind.py V SECONDS KINDS OUT [GROUPS]   (KINDS: 15,19,2 from the list of 60, whose shares of patterns set the weights, one after the other)
The search of ../gpu.py for complete sets, with the starts of the four sixes at the singles given: u, uX are used but nothing leads into them, v, v' are used but they lead nowhere (they lead into the singles).
V: the start of the six before the second single. OUT gets the 840 starts of every set found."""
import array, sys, time, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, H+'/random-search']
import gpu, tune
V, SECS, KINDS, OUT = sys.argv[1], float(sys.argv[2]), [int(k) for k in sys.argv[3].split(',')], sys.argv[4]; GROUPS = int(sys.argv[5]) if len(sys.argv) > 5 else 256
bo = lambda s: s[2]+s[0]+s[4]+s[1]+s[3]+s[5]+s[6]; X = lambda u: u[1]+u[0]+u[3]+u[2]+u[4:]
one = OUT+'.map'; full = gpu.tables
import itertools
ev = [''.join(p) for p in itertools.permutations('1234567') if not sum(p[i] > p[j] for i in range(7) for j in range(i+1, 7)) % 2]
open(one, 'w').write(''.join(f'{r} {i}\n' for i, r in enumerate(ev)))
pb = {bo(s): s for s in ev}; U, W = X('1234567'), pb[X(bo(V))]; GIVEN = {'1234567': (1, 0), U: (1, 0)}      # (as an end that leaves, as a start that is entered)
for x in (V, W): GIVEN[x] = (0, 1) if x not in GIVEN else (0, 0)
assert len({x[3:] for x in GIVEN}) == len(GIVEN), 'two starts in one six'


def tables(path):
    rows, cl, six, ring, tab, gen, fixed = full(path); assert len(six) == 840 and len(ring) == 840; ZERO, ONE = 2520, 2521; O, I = {}, {}; dead6 = {x[3:] for x in GIVEN}
    for r, k in zip(rows, cl):
        if r[3:] in dead6: a, b = GIVEN.get(r, (0, 0)); O[k] = ONE if a else ZERO; I[k] = ONE if b else ZERO
    six = [k for k in six if k[0] not in O]; assert len(six) == 840 - len(GIVEN)
    ring = [[O.get(x, x) for x in r[:3]] + [I.get(x, x) for x in r[3:]] for r in ring]
    swap = lambda r: [r[3], r[5], r[4], r[0], r[2], r[1]]; at = {}
    for r in ring:
        for i in range(3):
            o, n = r[i:3] + r[:i], r[3+i:] + r[3:3+i]; at.setdefault(('o', r[i]), []).append(o + n); w = swap(r); at.setdefault(('i', w[i]), []).append(w[i:3] + w[:i] + w[3+i:] + w[3:3+i])
    tab = []
    for k in six:
        for x in k: (p,), (q,) = at['o', x], at['i', x]; q = swap(q); assert p[0] == x and q[3] == x; tab += p[1:] + q[:3] + q[4:]
    return rows, cl + [ZERO, ONE], six, ring, tab, [0] * 37 * len(six), [ONE]


def good(L):
    """each six once; at each joint of three as many ends as starts, and if it is one and one, a plain or a bob leads from the one to the other"""
    S = set(L); pl = lambda s: s[2]+s[0]+s[4]+s[1]+s[6]+s[3]+s[5]
    if len(L) != 840 or len({x[3:] for x in L}) != 840: return False
    n = {}; one = {}
    for s in ev:
        a = pb[pl(s)]; r = min(s, a, pb[pl(a)])
        if s in S and s not in (V, W): n[r] = n.get(r, 0) + 1; one.setdefault(r, ([], []))[0].append(s)
        b = pb[s]; a = pb[pl(b)]; r = min(b, a, pb[pl(a)])
        if s in S and s not in ('1234567', U): n[r] = n.get(r, 0) - 1; one.setdefault(r, ([], []))[1].append(s)
    return not any(n.values()) and all(len(o) != 1 or i[0] in (pl(o[0]), bo(o[0])) for o, i in one.values())


if __name__ == '__main__':
    K = [l.split() for l in open(next(f for f in (H+'/cubes/kinds.txt', H+'/k60.txt') if os.path.exists(f)))]; P = [tune.profile(*(lambda t: (t[0], t[3]))(full(one)), ' '.join(l)) for l in K]
    gpu.LIMIT_OWN = float(os.environ.get('OWN', 3)); gpu.tables = tables; t = tune.Tuner(one, GROUPS); out = open(OUT, 'w'); found = set(); tot = 0; ALL = 0.0
    c = t.c; ID = [k for k in range(2520)]
    for k in KINDS:
        stop = gpu.halt()
        if stop: sys.exit(f'{V} NOT SEARCHED from kind {k} on, stopped: {stop}')
        T, best = t.tune(P[k-1], 2.2); t0 = time.time(); temps = [T * (.86 + .2 * i / 5) for i in range(6)]; c.heat(temps); moves = 200; hits = new = 0; total = 0; low = 99
        while time.time() - t0 < SECS:
            t1 = time.time()
            while time.time() - t1 < .4: t2 = time.time(); c.run(moves); d = time.time() - t2; total += moves; moves = max(20, min(100000, int(moves * min(2, .02 / d))))
            done = c.look(); it = [(i // 32, i % 32) for i, w in enumerate(done) if w]; s = c.read(c.sum, 32 * GROUPS); low = min(low, min(s) / 32)
            for a in range(0, len(it), 256):
                for (g, l), w in zip(it[a:a+256], c.take(it[a:a+256])):
                    for b in range(32):
                        if done[g*32+l] >> b & 1:
                            L = sorted([r for r, q in zip(c.rows, range(2520)) if w[q] >> b & 1 and r[3:] not in {x[3:] for x in GIVEN}] + list(GIVEN)); assert good(L), 'a false set'; hits += 1; q = ' '.join(L)
                            if q not in found: found.add(q); new += 1; out.write(q + '\n')
            if it: c.renew(done); out.flush()
        tot += hits; ALL += total * GROUPS * 1024; print(V, 'kind', k, 'moves %.1e' % (total * GROUPS * 1024), 'sets', hits, 'new', new, 'lowest mean cost of 32 searches %.1f' % low, flush=True)
    print(V, 'DONE, all', len(KINDS), 'settings; moves %.2e' % ALL, 'sets', tot, 'different', len(found))
