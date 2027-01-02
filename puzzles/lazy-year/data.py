#!/usr/bin/env python3
"""Everything the page needs, out of pos.txt, g1.bin, g2.bin, g3.bin and plan.8 (folder as argument): writes data.json and islands.txt
year   the laziest year: one string of 43 letters a day (366, 29 February is the detour)
walks  for every night a solution of today and the least number of single steps to tomorrow (28 February twice)
isles  the 319 islands of steps with one or two sets, each with the exit that moves the fewest pieces
"""
import collections, hashlib, itertools, json, sys
import check as C
D = sys.argv[1]; X = [l.strip() for l in open(D + '/pos.txt')]; N = len(X); assert N == 59787
NAMES = 'LNPUVYZR'; LN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def graph(k):
    w = memoryview(open(f'{D}/g{k}.bin', 'rb').read()).cast('I'); G = []; p = 0
    for _ in range(N): n = w[p]; G.append(w[p+1:p+1+n]); p += 1 + n
    assert p == len(w); return G
def date(s):
    e = [i for i, c in enumerate(s) if c == '.']
    return (e[0] + 1, e[1] - 11) if e[0] < 12 <= e[1] and e[1] - 11 <= LN[e[0]] else None
def parts(G):
    c = [-1] * N; out = []
    for s in range(N):
        if c[s] < 0:
            c[s] = len(out); q = [s]
            for a in q:
                for b in G[a]:
                    if c[b] < 0: c[b] = c[s]; q.append(b)
            out.append(q)
    return c, out
days = [(m + 1, d) for m in range(12) for d in range(1, LN[m] + 1)]; by = {d: [] for d in days}
for i, s in enumerate(X):
    if date(s): by[date(s)].append(i)
year = {}
for l in open(D + '/plan.8'): k, s, c = l.split(); year[k] = s; assert date(s) == tuple(map(int, k.split('-')))
assert len(year) == 366
G = graph(1); c, o = parts(G); big = max(range(len(o)), key=lambda i: len(o[i]))
walks = {}; par = collections.Counter()
pairs = [(days[k], days[(k + 1) % 366]) for k in range(366)] + [((2, 28), (3, 1))]
for a, b in pairs:
    dist = {i: 0 for i in by[b] if c[i] == big}; q = list(dist)
    for i in q:
        for j in G[i]:
            if j not in dist: dist[j] = dist[i] + 1; q.append(j)
    start = [i for i in by[a] if c[i] == big]
    best = min(start, key=lambda i: (abs(dist[i] - 5) + (0.5 if dist[i] > 5 else 0), hashlib.sha256(X[i].encode()).hexdigest()))
    walks['%02d-%02d>%02d-%02d' % (a + b)] = [X[best], dist[best]]; par[dist[best]] += 1
print('walks', len(walks), 'steps needed', sorted(par.items()))
G = graph(2); c, o = parts(G); big = max(range(len(o)), key=lambda i: len(o[i])); G3 = graph(3)
def moved(a, b): return [n for n in NAMES if [i for i in range(43) if X[a][i] == n] != [i for i in range(43) if X[b][i] == n]]
def sets(a, b):   # the fewest sets, each connected and the same rigid figure in both
    d, e = C.pieces(X[a]), C.pieces(X[b]); diff = [n for n in NAMES if set(d[n]) != set(e[n])]; same = [n for n in NAMES if n not in diff]
    for k in (1, 2, 3):
        for x in range(len(same) + 1):
            for more in itertools.combinations(same, x):
                for p in C.splits(diff + list(more), k):
                    if all(C.joined(d, S) and any(C.figure(d, S, 0) == C.figure(e, S, t) for t in range(8)) for S in p): return [''.join(S) for S in p]
isles = []; how = collections.Counter()
for n, q in enumerate(o):
    if n == big: continue
    ways = [(len(moved(i, j)), i, j) for i in q for j in G3[i] if c[j] == big]; lonely = not ways
    if lonely: ways = [(len(moved(i, j)), i, j) for i in q for j in G3[i] if c[j] != n]
    w = min(ways); isles.append(dict(at=[X[i] for i in sorted(q)], out=[sorted(q).index(w[1]), X[w[2]]], moved=w[0], lonely=lonely, sets=sets(w[1], w[2]))); assert len(isles[-1]['sets']) == 3; how[w[0]] += 1
isles.sort(key=lambda e: (len(e['at']), not e['lonely'], e['at'])); print('islands', len(isles), 'positions', sum(len(e['at']) for e in isles), 'pieces that change place on the way out', sorted(how.items()), 'lonely', [e['at'] for e in isles if e['lonely']])
json.dump(dict(year=year, walks=walks, isles=isles), open('data.json', 'w'), separators=(',', ':'))
with open('islands.txt', 'w') as f:
    f.write('# A-Puzzle-A-Day: the 319 islands. A position belongs here if steps with one or two composites never lead to the one great component (58924 of 59787 positions).\n# One line: island, number of positions, the position (squares row by row, 6 6 7 7 7 7 3; "." = window; R = the rectangle), the date it shows or -, and behind > the nearest position outside that three composites reach.\n')
    M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    for n, e in enumerate(isles, 1):
        for k, s in enumerate(e['at']):
            d = date(s); f.write(f"{n} {len(e['at'])} {s} {M[d[0]-1] + str(d[1]) if d else '-'}" + (f" > {e['out'][1]}" + (' (another island)' if e['lonely'] else '') if k == e['out'][0] else '') + '\n')
