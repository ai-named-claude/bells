"""A ring of all 3312 verses.  3280 steps are exchanges of two neighbours, and in the other 32 only three words that stand side by side change their order.  Writes ring.txt.
1. The 32 islands are put in a ring of their own.  From island to island: the first and the third of three words change places, or, exactly twice, one of the three words goes past the other two.
2. Each island is walked through by exchanges of neighbours, from the verse of arrival to the verse of departure, every verse once (Posa's rotations).
Draws by chance with a fixed seed, so the result is always the same."""
import os, random
from collections import defaultdict
from islands import L
from tables import ALL
little = lambda c: c in 'Tsq'; two_little = lambda x: little(x[6]) and little(x[7]); AT = {x: k for k, I in enumerate(L) for x in I}; side = [two_little(min(I)) for I in L]
def swap(x, i, j): l = list(x); l[i], l[j] = l[j], l[i]; return ''.join(l)
E = defaultdict(list)                                                                       # (island, island, 'outer' or 'past') -> [(from, to)]
for x in sorted(ALL):
    for i in range(6):
        a, b, c = x[i:i+3]
        for kind, t in (('outer', c + b + a), ('past', b + c + a), ('past', c + a + b)):
            y = x[:i] + t + x[i+3:]
            if y in ALL and AT[y] != AT[x] and (kind == 'outer' or two_little(x) != two_little(y)): E[AT[x], AT[y], kind].append((x, y))
G = {a: {b for (c, b, _) in E if c == a} for a in range(32)}
def island_ring(rnd, limit=3000):
    "a ring of the islands that goes over to the verses with two little words at the end once, and comes back once"
    n = [0]
    def go(path, used, cross):
        n[0] += 1; u = path[-1]
        if n[0] > limit: return None
        if len(path) == 32: return path if path[0] in G[u] and cross + (side[u] != side[path[0]]) == 2 else None
        if any(v not in used and sum(b not in used or b in (u, path[0]) for b in G[v]) < 2 for v in range(32)): return None
        c = sorted(b for b in G[u] if b not in used and cross + (side[b] != side[u]) <= 2); rnd.shuffle(c); c.sort(key=lambda b: len(G[b] - used))
        for b in c:
            r = go(path + [b], used | {b}, cross + (side[b] != side[u]))
            if r: return r
        return None
    s = rnd.randrange(32); return go([s], {s}, 0)
def walk(I, a, b, rnd, tries=40, limit=20000):
    "a way through all verses of I from a to b by exchanges of neighbours"
    G = {x: [y for i in range(7) for y in [swap(x, i, i + 1)] if y in I] for x in sorted(I)}; n = len(G)
    for _ in range(tries):
        path = [a]; pos = {a: 0}
        for _ in range(limit):
            u = path[-1]; free = [v for v in G[u] if v not in pos and (v != b or len(path) == n - 1)]
            if free: v = min(free, key=lambda v: (sum(w not in pos for w in G[v]), rnd.random())); pos[v] = len(path); path.append(v); continue
            if len(path) == n: return path
            back = [v for v in G[u] if v in pos and pos[v] < len(path) - 2]
            if not back: break
            i = pos[rnd.choice(back)]; path[i+1:] = path[i+1:][::-1]
            for j in range(i + 1, len(path)): pos[path[j]] = j
    return None
odd = lambda x: sum(x[i] > x[j] for i in range(8) for j in range(i + 1, 8)) % 2
if __name__ == '__main__':
    rnd = random.Random(1615); T = None
    while not T: T = island_ring(rnd)
    print('the islands in a ring, by size:', [len(L[a]) for a in T])
    def ways(i): a, b = T[i], T[(i + 1) % 32]; return E.get((a, b, 'outer')) or E[a, b, 'past']
    while True:
        J = [rnd.choice(ways(i)) for i in range(32)]                                     # J[i] leads from T[i] to T[i+1]
        for _ in range(4000):                                                                # an exchange of neighbours changes odd to even, and every island has an even number of verses: arrival and departure must differ in that
            bad = [i for i in range(32) if odd(J[i-1][1]) == odd(J[i][0])]
            if not bad: break
            i = rnd.choice(bad) - rnd.randrange(2); J[i] = rnd.choice(ways(i % 32))
        if bad: continue
        out = []
        for i in range(32):
            p = walk(L[T[i]], J[i-1][1], J[i][0], rnd)
            if not p: break
            out += p
        else: break
    assert sorted(out) == sorted(ALL); k = out.index('TtsdVqSc'); out = out[k:] + out[:k]
    with open(os.path.dirname(os.path.abspath(__file__)) + '/ring.txt', 'w') as f: f.write('\n'.join(out) + '\n')
    print('ring.txt written:', len(out), 'verses')
