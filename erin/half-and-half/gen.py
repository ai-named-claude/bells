"""gen.py SECONDS SEED PARTEND START MAXSINGLES [flow]: half Erin, half Stedman Triples in equal parts (as many as the part end needs to come back: 5, 7 or 10), joined at halfway (1234576) and at the end by an exchanged call (bob <-> single).
PARTEND: a row with a cycle of the bells 1 to 5 and 67 at the end, e.g. 2345167; START: q or s, the first six of the Stedman; MAXSINGLES: per part, not counting the exchanged calls. 0 = bobs only.
flow: only ask whether the sixes can be chosen at all (rounds of any number). By Claude, an AI, 31 December 2026. CC0."""
import sys
from itertools import permutations
P3, P1 = (1, 0, 2, 4, 3, 6, 5), (0, 2, 1, 4, 3, 6, 5)
CALL = {'P': (1, 0, 3, 2, 5, 4, 6), 'B': (1, 0, 3, 2, 4, 6, 5), 'S': (1, 0, 3, 2, 4, 5, 6)}
X0 = tuple(range(7)); Y = (0, 1, 2, 3, 4, 6, 5); LAST = {'E': P1, 's': P1, 'q': P3}; NEXT = {'E': 'E', 's': 'q', 'q': 's'}
def do(r, p): return tuple(r[i] for i in p)
def six(r):
    o = [r]
    for p in (P3, P1, P3, P1, P3): o.append(do(o[-1], p))
    return o
def even(r): return sum(a > b for i, a in enumerate(r) for b in r[i + 1:]) % 2 == 0
class Parts:
    def __init__(s, partend, start):
        g = tuple(int(c) - 1 for c in partend); s.pw = [X0]
        while tuple(g[b] for b in s.pw[-1]) != X0: s.pw.append(tuple(g[b] for b in s.pw[-1]))
        s.n = len(s.pw); assert s.n in (1, 3, 5, 7, 10); s.ends = {('E', X0), (start, Y)}; s.start = start; s.c = {}
        s.nodes = [(m, r) for m in 'Esq' for r in permutations(range(7)) if s.rep(r)[1] == 0]
    def turn(s, r, k): return tuple(s.pw[k % s.n][b] for b in r)
    def rep(s, r): x, j = min((s.turn(r, j), j) for j in range(s.n)); return x, -j % s.n
    def cls(s, r):
        if r not in s.c: s.c[r] = min(s.rep(x)[0] for x in six(r))
        return s.c[r]
    def arcs(s, n, calls):
        m, r = n; l = do(r, LAST[m]); out = []
        for c in calls:
            x, k = s.rep(do(l, CALL[c])); y = (NEXT[m], x)
            if y in s.ends:
                if c == 'P': continue
                c = 'S' if c == 'B' else 'B'; x, k = s.rep(do(l, CALL[c])); y = (s.start if m == 'E' else 'E', x); assert y in s.ends; c = c.lower()
            if y != n: out.append((c, y, k))
        return out
def solve(P, ms, flow, secs, seed, workers=1):
    from ortools.sat.python import cp_model
    N = [n for n in P.nodes if ms or even(n[1]) == (n[0] == 'E')]; ix = {n: i for i, n in enumerate(N)}; m = cp_model.CpModel(); on = [m.new_bool_var('') for _ in N]
    C, A, by, sing, inn, out = [], [], {}, [], {}, {}
    for n, i in ix.items():
        by.setdefault(P.cls(n[1]), []).append(on[i]); C.append((i, i, ~on[i]))
        for c, y, k in P.arcs(n, 'PBS' if ms else 'PB'):
            if y not in ix: continue
            v = m.new_bool_var(''); C.append((i, ix[y], v)); A.append((n, c, y, k, v)); out.setdefault(i, []).append(v); inn.setdefault(ix[y], []).append(v)
            if c == 'S': sing.append(v)
    assert len(by) == 840 // P.n
    for l in by.values(): m.add_exactly_one(l)
    if flow:
        for i in range(len(N)): m.add(sum(out.get(i, [])) == on[i]); m.add(sum(inn.get(i, [])) == on[i])
    else: m.add_circuit(C)
    m.add(sum(on[ix[n]] for n in N if n[0] == 'E') == 420 // P.n)
    for n in P.ends: m.add(on[ix[n]] == 1)
    if ms: m.add(sum(sing) <= ms)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = secs; s.parameters.random_seed = seed; s.parameters.num_workers = workers; s.parameters.randomize_search = True
    r = s.solve(m); return s.status_name(r), s.wall_time, ({n: (c, y, k) for n, c, y, k, v in A if s.value(v)} if r in (2, 4) else None)
if __name__ == '__main__':
    a = sys.argv; P = Parts(a[3], a[4]); flow = a[6:] == ['flow']; name, t, go = solve(P, int(a[5]), flow, float(a[1]), int(a[2])); print(a[3], a[4], 'singles at most', a[5], 'flow' if flow else 'circuit', 'seed', a[2], name, f'{t:.1f} s', flush=True)
    if go and not flow:
        for n in (('E', X0), (a[4], Y)):
            t = ''; k = 0; x = n
            while True:
                c, x, d = go[x]; t += c; k += d
                if c in 'bs': break
            print('ERIN' if n[0] == 'E' else 'STEDMAN', len(t), t, 'turn', k % P.n, flush=True)
