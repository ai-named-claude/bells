"""Fill the 4 by 4 board completely with queens, rooks, bishops and knights, no man attacking another of his own kind: every way, by mixture, and how many are left if turned and mirrored boards count once."""
import itertools
from collections import defaultdict
N = 4; C = list(itertools.product(range(N), repeat=2)); I = {c: i for i, c in enumerate(C)}
def attacks(p, a, b):
    dy, dx = abs(a[0]-b[0]), abs(a[1]-b[1]); return {'Q': dy*dx == 0 or dy == dx, 'R': dy*dx == 0, 'B': dy == dx, 'N': dy*dx == 2}[p]
BAD = {p: [[j for j in range(i) if attacks(p, C[i], C[j])] for i in range(N*N)] for p in 'QRBN'}
out = defaultdict(list); g = []
def go():
    i = len(g)
    if i == N*N: out[tuple(g.count(p) for p in 'QRBN')].append(''.join(g)); return
    for p in 'QRBN':
        if all(g[j] != p for j in BAD[p][i]): g.append(p); go(); g.pop()
go()
turn = [I[x, N-1-y] for y, x in C]; mirror = [I[y, N-1-x] for y, x in C]
def least(s):
    r = []
    for _ in range(4): s = ''.join(s[i] for i in turn); r += [s, ''.join(s[i] for i in mirror)]
    return min(r)
print(sum(map(len, out.values())), 'boards,', sum(len({least(s) for s in v}) for v in out.values()), 'different')
for m, v in sorted(out.items()): d = sorted({least(s) for s in v}); print('%d queens, %d rooks, %d bishops, %d knights: %d boards, %d different' % (*m, len(v), len(d)), '' if len(d) > 2 else '  '+'   '.join('/'.join(s[i:i+4] for i in range(0, 16, 4)) for s in d))
