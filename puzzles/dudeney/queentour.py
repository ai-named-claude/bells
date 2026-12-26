"""Queen's tours in few straight lines as logic problems (Dudeney 328, 332).
python3 queentour.py N LINES closed|open START [END]   START/END: square like d1 (from White's side), '-' = free.   Writes CNF; see queentour_read.py"""
import sys, itertools
N, L, kind, a = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]; b = sys.argv[5] if len(sys.argv) > 5 else '-'
def cell(s): return None if s == '-' else (int(s[1])-1)*N + 'abcdefgh'.index(s[0])
cl = []; nv = 0
def var():
    global nv; nv += 1; return nv
D = [(0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)]
def one(xs, exact=True):
    if exact: cl.append(list(xs))
    xs = list(xs)
    while len(xs) > 4:               # at most one, with helpers
        h = var(); g, xs = xs[:3], xs[3:]
        for i, j in itertools.combinations(g + [h], 2): cl.append([-i, -j])
        xs = xs + [-h]
    for i, j in itertools.combinations(xs, 2): cl.append([-i, -j])
P = [[var() for _ in range(N*N)] for _ in range(L+1)]        # standing on the square after t lines
Q = [[var() for _ in D] for _ in range(L)]                    # direction of line t
C = [[var() for _ in range(N*N)] for _ in range(L)]           # square touched by line t
for t in range(L+1): one(P[t])
for t in range(L): one(Q[t])
def ray(c, d):
    y, x = divmod(c, N); r = []
    while True:
        y += d[0]; x += d[1]
        if not (0 <= y < N and 0 <= x < N): return r
        r.append(y*N+x)
for t in range(L):
    for c in range(N*N):
        for k, d in enumerate(D):
            r = ray(c, d)
            cl.append([-P[t][c], -Q[t][k]] + [P[t+1][e] for e in r])          # ends somewhere further on
            # touched squares lie on the ray, and up to the stopping place only
            for i, e in enumerate(r):
                # e touched -> the end is e or later:   P[t+1] in r[i:]
                if i: cl.append([-P[t][c], -Q[t][k], -C[t][e]] + [P[t+1][f] for f in r[i:]])
    for e in range(N*N):
        # touched e -> the line lies on a queen's line through e: direction and start fit
        for k, d in enumerate(D):
            back = ray(e, (-d[0], -d[1]))
            cl.append([-C[t][e], -Q[t][k], P[t][e]] + [P[t][c] for c in back])
        cl.append([-C[t][e], -P[t][e]] + [Q[t][k] for k in range(8)])
for e in range(N*N): cl.append([C[t][e] for t in range(L)])
for t in range(L-1):                                          # two lines following each other are not in one direction
    for k in range(8): cl.append([-Q[t][k], -Q[t+1][k]])
if kind == 'closed':
    for c in range(N*N): cl.append([-P[0][c], P[L][c]]); cl.append([P[0][c], -P[L][c]])
    for k in range(8): cl.append([-Q[L-1][k], -Q[0][k]])
if cell(a) is not None: cl.append([P[0][cell(a)]])
if cell(b) is not None: cl.append([P[L][cell(b)]])
print('p cnf', nv, len(cl))
for c in cl: print(*c, 0)
