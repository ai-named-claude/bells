"""Dudeney's crowded chessboard with a free mixture: the most men on N by N, if no man attacks another of his own kind.
  crowded.py N [WORKERS [KISSAT]]    goes down from the greatest number that splits.cpp allows until the solver finds a board; needs ./splits (g++ -O3 -std=c++20) and the solver Kissat
Every split of a number by kind and colour of square is one question to the solver.  A board that it finds is checked here by rules of its own."""
import itertools, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
N = int(sys.argv[1]); WORK = int(sys.argv[2]) if len(sys.argv) > 2 else 2; KISSAT = sys.argv[3] if len(sys.argv) > 3 else 'kissat'; LIMIT = int(os.environ.get('LIMIT', 600))
C = list(itertools.product(range(N), repeat=2))
def cnf(want):
    cl = []; nv = [0]
    def var(): nv[0] += 1; return nv[0]
    V = [{c: var() for c in C} for _ in range(4)]; Q, R, B, K = V            # queens, rooks, bishops, knights
    def one(xs):                                                             # at most one
        if len(xs) <= 5: cl.extend([-a, -b] for a, b in itertools.combinations(xs, 2))
        else: t = var(); one(xs[:3]+[t]); one([-t]+xs[3:])
    def counter(xs, k):                                                      # c[j-1] true: at least j of xs
        if len(xs) == 1: return [xs[0]]
        m = len(xs)//2; a, b = counter(xs[:m], k), counter(xs[m:], k); n = min(len(a)+len(b), k+1); r = [var() for _ in range(n)]
        for i in range(len(a)+1):
            for j in range(len(b)+1):
                if i+j >= 1: cl.append(([-a[i-1]] if i else [])+([-b[j-1]] if j else [])+[r[min(i+j, n)-1]])
                if i+j < n: cl.append(([a[i]] if i < len(a) else [])+([b[j]] if j < len(b) else [])+[-r[i+j]])
        return r
    for c in C: one([v[c] for v in V])
    for i in range(N):
        for l in ([(i, x) for x in range(N)], [(y, i) for y in range(N)]): one([Q[c] for c in l]); one([R[c] for c in l])
    for d in range(2*N-1):
        for l in ([c for c in C if sum(c) == d], [c for c in C if c[1]-c[0] == d-N+1]): one([Q[c] for c in l]); one([B[c] for c in l])
    for y, x in C:
        for dy, dx in ((1, 2), (2, 1), (1, -2), (2, -1)):
            if (y+dy, x+dx) in K: cl.append([-K[y, x], -K[y+dy, x+dx]])
    for k, w in enumerate(want):
        if w:
            xs = [V[k//2][c] for c in C if sum(c) % 2 == k % 2]
            if len(xs) < w: cl.append([])
            else: cl.append([counter(xs, w)[w-1]])
    return f'p cnf {nv[0]} {len(cl)}\n'+''.join(' '.join(map(str, c+[0]))+'\n' for c in cl)
def attacks(p, a, b):
    dy, dx = abs(a[0]-b[0]), abs(a[1]-b[1]); return {'Q': dy*dx == 0 or dy == dx, 'R': dy*dx == 0, 'B': dy == dx, 'N': dy*dx == 2}[p]
def solve(want):
    with tempfile.NamedTemporaryFile('w', suffix='.cnf') as f:
        f.write(cnf(want)); f.flush(); r = subprocess.run([KISSAT, '-q', f'--time={LIMIT}', f.name], capture_output=True, text=True)
    if r.returncode == 20: return want, False
    if r.returncode != 10: return want, None
    g = {}
    for x in (int(t) for l in r.stdout.splitlines() if l[:1] == 'v' for t in l.split()[1:]):
        if 0 < x <= 4*len(C): k, s = divmod(x-1, len(C)); assert C[s] not in g; g[C[s]] = 'QRBN'[k]
    assert not any(p == q and attacks(p, a, b) for (a, p), (b, q) in itertools.combinations(g.items(), 2)) and len(g) >= sum(want)
    return want, '\n'.join(' '.join(g.get((y, x), '.') for x in range(N)) for y in range(N))
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); top = int(subprocess.run([here+'/splits', str(N)], capture_output=True, text=True, check=True).stdout); T = top; t0 = time.time()
    while True:
        S = [tuple(map(int, l.split())) for l in subprocess.run([here+'/splits', str(N), str(T)], capture_output=True, text=True, check=True).stdout.splitlines()]
        with ThreadPoolExecutor(WORK) as ex: R = list(ex.map(solve, S))
        yes = [(w, b) for w, b in R if b]; dunno = sum(b is None for _, b in R)
        print(f'{N} by {N}, {T} men: {len(S)} splits, {len(R)-len(yes)-dunno} impossible, {len(yes)} possible, {dunno} undecided ({time.time()-t0:.0f} s)', flush=True)
        if yes:
            mix = {}
            for w, b in yes: mix.setdefault((w[0]+w[1], w[2]+w[3], w[4]+w[5], w[6]+w[7]), b)
            for m, b in sorted(mix.items()): print('%d queens, %d rooks, %d bishops, %d knights' % m)
            print(b); break
        T -= 1
