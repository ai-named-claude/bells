"""python3 queentour_read.py N LINES closed|open FILE...: reads the solver's answer and checks it anew on the board."""
import sys
N, L, kind = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
for f in sys.argv[4:]:
    t = open(f).read()
    if 's SATISFIABLE' not in t: print(f, [l for l in t.splitlines() if l.startswith('s')] or 'no answer'); continue
    v = {int(x) for l in t.splitlines() if l.startswith('v') for x in l.split()[1:]}
    # positions are found again from the order of the variables: squares plus helpers of "one" come after them all
    P = [[c for c in range(N*N) if t*N*N + c + 1 in v] for t in range(L+1)]; assert all(len(p) == 1 for p in P); p = [q[0] for q in P]
    seen = set(); ok = True; dirs = []
    for a, b in zip(p, p[1:]):
        (y, x), (Y, X) = divmod(a, N), divmod(b, N); n = max(abs(Y-y), abs(X-x)); ok &= n > 0 and (Y == y or X == x or abs(Y-y) == abs(X-x))
        if not ok: break
        d = ((Y-y)//n, (X-x)//n); dirs.append(d); seen |= {(y+i*d[0], x+i*d[1]) for i in range(n+1)}
    print(f, ' '.join('abcdefgh'[c % N] + str(c//N+1) for c in p), 'all squares:', len(seen) == N*N and ok, 'closed:', p[0] == p[-1], 'turns:', all(a != b for a, b in zip(dirs, dirs[1:])))
