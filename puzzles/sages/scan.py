"""scan.py R|C S n SECONDS THREADS MINUTES SEED [LEAST MOST] : tries many symmetry groups of the names (with one or two generators, each with an exchange of the symbols, perhaps left and right exchanged) one after the other, a short annealing run in each,
then longer ones in the groups that came nearest. It needs anneal.cpp, compiled as anneal, and it stops by the clock, so two runs are not alike. By Claude, an AI, 30 December 2026. CC0."""
import random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
shape, S, n, sec, TH, mins, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7]); least, most = (int(sys.argv[8]), int(sys.argv[9])) if len(sys.argv) > 9 else (2, 200)
rnd = random.Random(seed); I, J = tuple(range(S)), tuple(range(n)); mul = lambda a, b: (tuple(a[0][x] for x in b[0]), tuple(a[1][x] for x in b[1]), a[2] ^ b[2])
def rand():
    a, q = list(I), list(J); rnd.shuffle(a); rnd.shuffle(q); g = (tuple(a), tuple(q), rnd.random() < .5); o = [g]
    while (o[-1][0], o[-1][2]) != (I, False): o.append(mul(o[-1], g))
    k = len(o); d = rnd.choice([d for d in range(1, k + 1) if k % d == 0 and d < k or k == 1]); return o[d - 1] if d <= k else g        # a power of a random element: small orders come more often
def group(gs):
    seen = {(I, False): J}; st = [(I, J, False)]
    for x in st:
        for g in gs:
            y = mul(g, x); k = (y[0], y[2])
            if k in seen:
                if seen[k] != y[1]: return None                                                            # nobody moves, but the symbols would: impossible
            else:
                seen[k] = y[1]; st.append(y)
                if len(st) > most: return None
    return seen
def views():
    r = range(S)
    if shape == 'C': return [(x, a, b) for x in r for a in r for b in r if len({x, a, b}) == 3]
    return [(x, a, b) for x in r for a in r for b in r if len({x, a, b}) == 3] + [(x, -1, b) for x in r for b in r if x != b] + [(x, a, -1) for x in r for a in r if x != a]
V = views()
def mark(G):
    """rough name of the class: order, orbits of the views, kinds of elements"""
    f = lambda g, x: x if x < 0 else g[x]; kinds = sorted((sum(a[i] == i for i in I), sum(q[i] == i for i in J), t) for (a, t), q in G.items()); left = set(V); orb = 0
    while left:
        v = left.pop(); orb += 1
        for (a, t) in G: w = (f(a, v[0]), f(a, v[2]), f(a, v[1])) if t else tuple(f(a, x) for x in v); left.discard(w)
    return len(G), orb, tuple(kinds)
D = '0123456789abcdef'; w = lambda g: ''.join(D[x] for x in g[0]) + ':' + ''.join(D[x] for x in g[1]) + (':r' if g[2] else '')
def go(j, s=sec):
    r = subprocess.run(['./anneal', shape, str(S), str(n), str(s), '1', str(rnd.randrange(10 ** 6))] + [w(g) for g in j[1]], capture_output=True, text=True).stdout
    if 'best' not in r: return 10 ** 9, j, ''
    b = int(r.split('best ')[1].split(',')[0])
    if b == 0: open(f'FOUND-{shape}{S}{n}.txt', 'a').write(' '.join(w(g) for g in j[1]) + '\n' + r)
    return b, j, r
end = time.time() + 60 * mins; known = {}; done = []
def fresh():
    while time.time() < end - 30 * mins:                                                                     # half of the time for many groups
        gs = [rand() for _ in range(rnd.choice((1, 2, 2, 2)))]; G = group(gs)
        if G is None or not least <= len(G) <= most: continue
        m = mark(G)
        if known.get(m, 0) >= 2: continue
        known[m] = known.get(m, 0) + 1; yield m, gs
with ThreadPoolExecutor(TH) as ex:
    import itertools
    it = fresh()
    while True:
        chunk = list(itertools.islice(it, 4 * TH))
        if not chunk: break
        done += list(ex.map(go, chunk))
    done.sort(key=lambda r: (r[0], r[1][0][1])); print(len(done), 'groups tried,', len(known), 'kinds', flush=True)
    for b, j, r in done[:25]: print(b, 'order', j[0][0], 'orbits', j[0][1], [w(g) for g in j[1]], flush=True)
    s = max(sec, 60 * mins / 2 * TH / 60); again = sorted(ex.map(lambda r: go(r[1], s), [r for r in done if r[0] < 10 ** 9][:60]), key=lambda r: r[0]); print('longer runs,', round(s), 's each'); [print(b, 'order', j[0][0], 'orbits', j[0][1], [w(g) for g in j[1]]) for b, j, r in again[:25]]
