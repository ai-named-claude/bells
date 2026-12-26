"""nearly.py N EMPTY [SECONDS] : N by N board, five kinds, no man attacks another of his own kind, at most EMPTY squares without a man: is there a board?  (Kissat; the answer is checked)"""
import itertools, subprocess, sys
n, e = int(sys.argv[1]), int(sys.argv[2]); sec = sys.argv[3] if len(sys.argv) > 3 else '600'; kinds = 'QRBNK'
def fight(k, a, b):
    y, x = abs(a[0]-b[0]), abs(a[1]-b[1]); return {'Q': y*x == 0 or y == x, 'R': y*x == 0, 'B': y == x, 'N': y*x == 2, 'K': y < 2 and x < 2}[k]
C = list(itertools.product(range(n), repeat=2)); v = {(k, c): i+1 for i, (k, c) in enumerate(itertools.product(kinds, C))}; nv = len(v); cl = [[-v[k, a], -v[k, b]] for a, b in itertools.combinations(C, 2) for k in kinds if fight(k, a, b)]; E = []
for c in C: nv += 1; E.append(nv); cl.append([v[k, c] for k in kinds]+[nv])
prev = None                                  # at most e empty squares: s[i][j]: more than j among the first i+1
for i, x in enumerate(E):
    if e == 0: cl.append([-x]); continue
    cur = [nv+j+1 for j in range(e)]; nv += e; cl.append([-x, cur[0]])
    if i:
        cl += [[-prev[j], cur[j]] for j in range(e)]+[[-x, -prev[j-1], cur[j]] for j in range(1, e)]+[[-x, -prev[e-1]]]
    prev = cur
f = f'near{n}_{e}.cnf'; open(f, 'w').write(f'p cnf {nv} {len(cl)}\n'+''.join(' '.join(map(str, c+[0]))+'\n' for c in cl)); r = subprocess.run(['kissat', '-q', '--time='+sec, f], capture_output=True, text=True)
if r.returncode != 10: print(n, 'by', n, 'with', n*n-e, 'men:', {20: 'impossible', 0: 'time out'}[r.returncode], flush=True)
else:
    s = {int(t) for l in r.stdout.splitlines() if l[:1] == 'v' for t in l.split()[1:]}; b = {c: next((k for k in kinds if v[k, c] in s), '.') for c in C}; assert sum(k != '.' for k in b.values()) >= n*n-e and not any(b[c] == b[d] != '.' and fight(b[c], c, d) for c, d in itertools.combinations(C, 2))
    print(n, 'by', n, 'with', sum(k != '.' for k in b.values()), 'men:', *[''.join(b[y, x] for x in range(n)) for y in range(n)], *[k+str(sum(q == k for q in b.values())) for k in kinds], flush=True)
