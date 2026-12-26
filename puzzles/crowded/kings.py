"""kings.py [KINDS] : can every square of an N by N board get a man, so that no man attacks another of his own kind?  Asked of two solvers for N = 4 to 10.  (Kissat and CaDiCaL)"""
import itertools, subprocess, sys
kinds = sys.argv[1] if len(sys.argv) > 1 else 'QRBNK'
def fight(k, a, b):
    y, x = abs(a[0]-b[0]), abs(a[1]-b[1]); return {'Q': y*x == 0 or y == x, 'R': y*x == 0, 'B': y == x, 'N': y*x == 2, 'K': y < 2 and x < 2}[k]
for n in range(4, 11):
    C = list(itertools.product(range(n), repeat=2)); v = {(k, c): i+1 for i, (k, c) in enumerate(itertools.product(kinds, C))}
    cl = [[v[k, c] for k in kinds] for c in C]+[[-v[k, a], -v[k, b]] for a, b in itertools.combinations(C, 2) for k in kinds if fight(k, a, b)]
    open(f'full{n}.cnf', 'w').write(f'p cnf {len(v)} {len(cl)}\n'+''.join(' '.join(map(str, c+[0]))+'\n' for c in cl)); said = []
    for p in (['kissat', '-q'], ['cadical', '-q']):
        r = subprocess.run(p+[f'full{n}.cnf'], capture_output=True, text=True); assert r.returncode in (10, 20); said.append(r.returncode)
        if r.returncode == 10:
            s = {int(t) for l in r.stdout.splitlines() if l[:1] == 'v' for t in l.split()[1:]}; b = {c: [k for k in kinds if v[k, c] in s] for c in C}
            assert all(b.values()) and not any(k in b[d] and fight(k, c, d) for c, d in itertools.combinations(C, 2) for k in b[c])
    assert len(set(said)) == 1; print(n, 'by', n, 'can be filled' if said[0] == 10 else 'cannot be filled', flush=True)
