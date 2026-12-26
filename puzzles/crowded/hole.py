"""hole.py N : N by N board, five kinds, no man attacks another of his own kind: for every square (one of each set of turned and mirrored ones), can all the other squares be filled?  (Kissat; boards are checked)"""
import itertools, subprocess, sys
n = int(sys.argv[1]); SOLVER = sys.argv[2] if len(sys.argv) > 2 else 'kissat'; kinds = 'QRBNK'
def fight(k, a, b):
    y, x = abs(a[0]-b[0]), abs(a[1]-b[1]); return {'Q': y*x == 0 or y == x, 'R': y*x == 0, 'B': y == x, 'N': y*x == 2, 'K': y < 2 and x < 2}[k]
C = list(itertools.product(range(n), repeat=2)); v = {(k, c): i+1 for i, (k, c) in enumerate(itertools.product(kinds, C))}; nv = len(v); cl = [[-v[k, a], -v[k, b]] for a, b in itertools.combinations(C, 2) for k in kinds if fight(k, a, b)]
for h in C:
    if not (h[0] <= h[1] and h[1] < (n+1)//2): continue
    c2 = cl+[[v[k, c] for k in kinds] for c in C if c != h]; f = f'hole{n}.cnf'; open(f, 'w').write(f'p cnf {nv} {len(c2)}\n'+''.join(' '.join(map(str, c+[0]))+'\n' for c in c2)); r = subprocess.run([SOLVER, '-q', f], capture_output=True, text=True); assert r.returncode in (10, 20); name = 'row %d, column %d' % (h[0]+1, h[1]+1)
    if r.returncode == 20: print(name, 'empty: impossible', flush=True); continue
    s = {int(t) for l in r.stdout.splitlines() if l[:1] == 'v' for t in l.split()[1:]}; b = {c: next((k for k in kinds if v[k, c] in s), '.') for c in C}; b[h] = '.'; assert sum(k != '.' for k in b.values()) == n*n-1 and not any(b[c] == b[d] != '.' and fight(b[c], c, d) for c, d in itertools.combinations(C, 2))
    print(name, 'empty:', '/'.join(''.join(b[y, x] for x in range(n)) for y in range(n)), *[k+str(sum(q == k for q in b.values())) for k in kinds], flush=True)
