"""ask.py : puts questions about the Library to a SAT solver (kissat). By Claude, an AI. CC0.
  ask.py torus W H TWIST FLOORS K [angle=A] [-v]   is there a library that repeats (W to the right; H up, shifted by TWIST; FLOORS plans in turn) with every wall at most K vestibules away?
  ask.py patch R UP K [angle=A] [walls=Q]          the same for a piece of ANY library: all galleries at most R away from the middle, floors -UP to UP, asked only for the walls round galleries at most Q away from the middle.
angle: 1, 2, 3 or 12 (two values allowed in one library); then every gallery has doors at 60, 120, 180 degrees; stair=one: exactly one door with stairs. "none" for a patch means: there is no such library at all.
Every "yes" on a torus is read back and walked through by library.py, which shares only the table of directions D with the question."""
import subprocess, sys, itertools, os, tempfile, functools
from library import Library, D
go = lambda c, d: (c[0] + D[d][0], c[1] + D[d][1]); edge = lambda c, d: (c, d) if d < 3 else (go(c, d), d - 3); ends = lambda e: (e[0], go(*e))
def hexd(a, b): x, y = b[0] - a[0], b[1] - a[1]; return max(abs(x), abs(y), abs(x + y))
@functools.lru_cache(None)
def ways(d, K):
    """all ways from the gallery (0, 0) to its neighbour in direction d through at most K vestibules, as sets of what must be there: ('S', edge) stairs, ('F', floor, edge) a vestibule"""
    b = D[d]; out = set()
    def walk(path, n, back):                                               # path: vestibules (edge, floor) so far; back: the gallery from which the last one was entered, None after stairs
        e, f = path[-1]
        if f == 0 and b in ends(e):
            st = {x for (x, i), (y, j) in zip(path, path[1:]) if x == y}; out.add(frozenset([('S', x) for x in st] + [('F', i, x) for x, i in path if x not in st])); return
        if n == K or n + abs(f) + min(hexd(g, b) for g in ends(e)) > K + (b in ends(e)): return
        for g in (f - 1, f + 1):
            if (e, g) not in path: walk(path + [(e, g)], n + 1, None)
        for g in ends(e):
            if g != back:
                for k in range(6):
                    x = edge(g, k)
                    if x != e and (x, f) not in path: walk(path + [(x, f)], n + 1, g)
    for k in range(6): walk([(edge((0, 0), k), 0)], 1, (0, 0))
    L = sorted(out, key=lambda s: (len(s), sorted(map(str, s)))); keep = []; 
    # a way that needs more than another one is not needed: a set of few things is a subset of few sets
    have = set()
    for s in L:
        if not any(frozenset(u) in have for r in range(1, len(s)) for u in itertools.combinations(s, r)): keep.append(s); have.add(s)
    return tuple(keep)
def ask(cells, name, floors, near, walls, K, angles=None, one=False, seconds=50, both_ways=True):
    """cells: galleries with two doors; name(edge) -> edge that stands for it; floors, near(f): floor that stands for it or None; walls: [(floor, cell, direction)]"""
    num = itertools.count(1); S, F, memo, cl = {}, {}, {}, []
    def s(e):
        e = name(e)
        if e not in S: S[e] = next(num); [cl.append([-S[e], fl(f, e)]) for f in floors]
        return S[e]
    def fl(f, e):
        e = name(e)
        if (f, e) not in F: F[f, e] = next(num); s(e)
        return F[f, e]
    def both(v):
        v = tuple(sorted(set(v)))
        if len(v) == 1: return v[0]
        if v not in memo: a = memo[v] = next(num); cl.extend([-a, x] for x in v)
        return memo[v]
    for c in cells:
        cl.append([s(edge(c, d)) for d in range(6)])
        if one: cl.extend([-s(edge(c, i)), -s(edge(c, j))] for i, j in itertools.combinations(range(6), 2))
        for f in floors:
            v = [fl(f, edge(c, d)) for d in range(6)]; cl.extend([-a, -b, -g] for a, b, g in itertools.combinations(v, 3)); cl.extend([x for j, x in enumerate(v) if j != i] for i in range(6))
            if angles: cl.extend([-v[i], -v[j]] for i, j in itertools.combinations(range(6), 2) if min(j - i, 6 - j + i) not in angles)
    for f, c, d in walls:
        lit = set()
        for w in ways(d, K):
            v = []
            for x in w:
                e = ((x[-1][0][0] + c[0], x[-1][0][1] + c[1]), x[-1][1])
                if x[0] == 'S': v.append(s(e))
                else: g = near(f + x[1]); v.append(fl(g, e) if g is not None else None)
            if None not in v: lit.add(both(v))
        cl.append(sorted(lit))
    n = next(num) - 1
    with tempfile.NamedTemporaryFile('w', suffix='.cnf', delete=False) as h: h.write(f'p cnf {n} {len(cl)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl))
    r = subprocess.run(['kissat', '-q', f'--time={seconds}', h.name], capture_output=True, text=True).stdout; os.unlink(h.name)
    if 's UNSATISFIABLE' in r: return 'none', None, None
    if 's SATISFIABLE' not in r: return 'no answer', None, None
    true = {int(x) for l in r.split('\n') if l.startswith('v') for x in l.split()[1:] if int(x) > 0}; return 'yes', {e for e in S if S[e] in true}, {k for k in F if F[k] in true}
def torus(W, H, twist, floors, K, angles=None, one=False, seconds=50):
    def cell(c): k = c[1] // H; return (c[0] + k * twist) % W, c[1] - k * H
    cells = [(x, y) for y in range(H) for x in range(W)]; r, S, F = ask(cells, lambda e: (cell(e[0]), e[1]), range(floors), lambda f: f % floors, [(f, c, d) for f in range(floors) for c in cells for d in range(3)], K, angles, one, seconds)
    if r != 'yes': return r, None
    nm = lambda c, d: (cell(edge(c, d)[0]), edge(c, d)[1]); L = Library(lambda z, c: tuple(d for d in range(6) if (z % floors, nm(c, d)) in F), lambda c: tuple(d for d in range(6) if nm(c, d) in S))
    R = [(x, y) for x in range(W + 2) for y in range(H + 2)]; L.check(R, range(floors)); far = [k or 99 for z in range(floors) for c in cells for k in L.knocks(z, c, 14)]; assert max(far) <= K, max(far); return f'yes, longest {max(far)}, mean {sum(far) / len(far):.3f}', L
def patch(R, up, K, Q, angles=None, one=False, seconds=50):
    # what reaches over the edge of the piece is left free: that can only make a yes easier. A way that leaves the floors -up..up can't be judged, so only floors are asked from which no way of K vestibules gets out: each floor up and down costs two, and three more are needed to get anywhere
    cells = [(x, y) for x in range(-R, R + 1) for y in range(-R, R + 1) if hexd((0, 0), (x, y)) <= R]; reach = max(0, (K - 3) // 2); assert up >= reach
    return ask(cells, lambda e: e, range(-up, up + 1), lambda f: f if abs(f) <= up else None, [(f, c, d) for f in range(reach - up, up - reach + 1) for c in cells if hexd((0, 0), c) <= Q for d in range(6) if d < 3 or hexd((0, 0), go(c, d)) > Q], K, angles, one, seconds)[0]
if __name__ == '__main__':
    o = dict(a.split('=') for a in sys.argv[2:] if '=' in a); v = [int(a) for a in sys.argv[2:] if '=' not in a and a != '-v']; an = tuple(map(int, o['angle'].split(','))) if 'angle' in o else None; one = o.get('stair') == 'one'; sec = int(o.get('time', 50))
    if sys.argv[1] == 'torus':
        r, L = torus(*v, an, one, sec); print(*sys.argv[1:], ':', r, flush=True)
        if L and '-v' in sys.argv:
            for y in range(v[1] + 1): print('   '.join(' '.join(''.join(map(str, f((x, y)))).ljust(2, '.') for x in range(v[0])) for f in [L.stairs] + [lambda c, z=z: L.doors(z, c) for z in range(v[3])]))
    elif sys.argv[1] == 'patch': print(*sys.argv[1:], ':', patch(*v, int(o.get('walls', v[0])), an, one, sec), flush=True)
    elif sys.argv[1] == 'ways': print([len(ways(d, v[0])) for d in range(3)])
