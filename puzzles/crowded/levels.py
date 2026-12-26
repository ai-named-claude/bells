"""levels.py : chooses the puzzles of the game "Full board" from puzzles.txt (made by fullhouse.cpp) and from the boxes that allow only one board (four.py, boxes.cpp, unique.py),
counts the ways of filling each one again with a program of its own, and writes levels.json: [N, box, givens, all fillings, how many suppositions]."""
import itertools, json, os
H = os.path.dirname(os.path.abspath(__file__)); KINDS = 'QRBNK'
def fight(k, a, b):
    y, x = abs(a[0]-b[0]), abs(a[1]-b[1]); return {'Q': y*x == 0 or y == x, 'R': y*x == 0, 'B': y == x, 'N': y*x == 2, 'K': y < 2 and x < 2}[k]
def fillings(n, box, given, most=100):
    """every way, always going on at the square with the fewest men left for it"""
    C = list(itertools.product(range(n), repeat=2)); hit = {k: [[j for j in range(n*n) if j != i and fight(k, C[i], C[j])] for i in range(n*n)] for k in KINDS}; out = []
    left = dict(zip(KINDS, box)); g = ['.']*(n*n); bad = {k: [0]*(n*n) for k in KINDS}
    def put(i, k, d): g[i] = k if d > 0 else '.'; left[k] -= d; [bad[k].__setitem__(j, bad[k][j]+d) for j in hit[k][i]]
    for i, k in enumerate(given):
        if k != '.': assert not bad[k][i]; put(i, k, 1)
    def go():
        if len(out) >= most: return
        best = None
        for i in range(n*n):
            if g[i] == '.':
                c = [k for k in KINDS if left[k] and not bad[k][i]]
                if best is None or len(c) < len(best[1]): best = (i, c)
                if not c: return
        if best is None: out.append(''.join(g)); return
        for k in KINDS:                                        # enough places left?
            if left[k] and sum(g[i] == '.' and not bad[k][i] for i in range(n*n)) < left[k]: return
        for k in best[1]: put(best[0], k, 1); go(); put(best[0], k, -1)
    go(); return out
def images(n, s):
    r = set()
    for _ in range(4): s = ''.join(s[x*n+n-1-y] for y in range(n) for x in range(n)); r |= {s, ''.join(s[y*n+n-1-x] for y in range(n) for x in range(n))}
    return sorted(r)
if __name__ == '__main__':
    L = []
    for box in [(4, 3, 3, 6), (4, 4, 2, 6), (4, 4, 5, 3), (4, 4, 4, 4), (3, 4, 2, 7), (3, 2, 4, 7), (2, 4, 2, 8), (2, 3, 3, 8), (2, 2, 4, 8)]:
        f = fillings(4, box+(0,), '.'*16); d = len({images(4, s)[0] for s in f}); print(box, len(f), 'boards', d, 'different'); assert d == (4 if box == (4, 4, 4, 4) else 1); L.append([4, box+(0,), '.'*16, f, None])
    P = [l.split() for l in open(H+'/puzzles.txt')]
    for n, want in ((5, [(0, 8), (0, 7), (0, 6), (0, 5), (0, 4), (1, 5), (2, 4), (3, 4)]), (6, [(0, 9), (0, 8), (0, 7), (0, 6), (1, 6), (2, 6), (3, 6), (4, 5)]), (7, [(0, 9), (0, 8), (0, 7), (0, 6), (1, 6), (2, 7), (3, 7), (4, 7)])):
        used = set()
        for sup, giv in want:
            c = [p for p in P if p[0] == str(n) and int(p[12]) == sup and int(p[6]) == giv]; assert c, (n, sup, giv)
            p = min(c, key=lambda p: (p[2] in used, -len(set(p[3])), p[3])); used.add(p[2]); box = tuple(map(int, p[2].split(','))); f = fillings(n, box, p[3], 2); assert f == [p[4]], (p, f); L.append([n, box, p[3], f, sup]); print(n, box, p[3], 'one way, suppositions', sup)
    for n, box, s in ((5, (5, 5, 2, 5, 8), ''), (6, (6, 6, 9, 9, 6), None), (7, (7, 7, 7, 14, 14), 'KRKQKNKRNNBNNQKNRKQNKBQBBBRBKNKRKQKQNNBNNRKNQKRNK')):
        if s is None: s = open(H+'/one-6-6-9-9-6.txt').read().split()[0]
        f = images(n, s) if s else fillings(n, box, '.'*n*n); assert f == images(n, f[0]) or not s and sorted(f) == images(n, f[0]); f.sort(); assert len(f) == 8 and all(tuple(t.count(k) for k in KINDS) == box and not any(t[i] == t[j] and fight(t[i], divmod(i, n), divmod(j, n)) for i in range(n*n) for j in range(i)) for t in f); L.append([n, box, '.'*n*n, f, None]); print(n, box, 'nothing given, 8 boards')
    json.dump(L, open(H+'/levels.json', 'w'), separators=(',', ':')); print(len(L), 'puzzles')
