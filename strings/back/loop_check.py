"""loop_check.py : without the fingers every string figure is a plain loop. Is that so for the traced drawings? If not, a crossing is read or drawn wrongly.
The Alexander polynomial at three places t modulo a prime must be plus or minus a power of t. With every single crossing turned it says how many readings are plain loops too: these faults it can't see.
The Jones polynomial (jones.py), worked out another way, has to agree every time."""
import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T; from same import read; from jones import jones, PLAIN
P = 2147483647; PLACES = (1234567, 7654321, 99991)
def plain(line):
    c = [x for x in read(line) if x[0] != 'e']; n = len(c)//2
    if n < 3: return True
    k = next(i for i, x in enumerate(c) if x[0] == 'u'); c = c[k+1:]+c[:k+1]; arc = 0; X = {}
    for x in c:
        d = X.setdefault(x[1], {'s': x[2]})
        if x[0] == 'o': d['o'] = arc
        else: d['i'] = arc; arc = (arc+1) % n; d['u'] = arc
    for t in PLACES:
        M = []
        for d in X.values():
            r = [0]*n; a, b = (d['i'], d['u']) if d['s'] == '+' else (d['u'], d['i']); r[d['o']] += 1-t; r[a] += t; r[b] -= 1; M.append([v % P for v in r[:-1]])
        M = M[:-1]; det = 1; m = n-1
        for i in range(m):
            p = next((j for j in range(i, m) if M[j][i]), None)
            if p is None: return False
            if p != i: M[i], M[p] = M[p], M[i]; det = -det
            det = det*M[i][i] % P; v = pow(M[i][i], P-2, P)
            for j in range(i+1, m):
                f = M[j][i]*v % P
                if f: M[j] = [(x-f*y) % P for x, y in zip(M[j], M[i])]
        if not any((det-s*pow(t, e, P)) % P == 0 for e in range(-2*n, 2*n+1) for s in (1, -1)): return False
    return True
if __name__ == '__main__':
    bad = 0
    for f in sorted(x[:-4] for x in os.listdir(H+'/drawn') if x[0] == 'r'):
        way, over = [l for l in open(f'{H}/drawn/{f}.txt').read().split('\n') if l.strip()][:2]; over = over.strip(); p = T.parse(way); R = []
        for q in itertools.product('ab', repeat=over.count('?')):
            it = iter(q); o = ''.join(next(it) if x == '?' else x for x in over); g = lambda o: plain(dict(T.lines(p, o))[[n for n, _ in T.lines(p, o)][0]])
            line = dict(T.lines(p, o))[T.lines(p, o)[0][0]]; assert plain(line) == (jones(line) == PLAIN), 'the two methods differ'
            R.append((''.join(q), g(o), sum(g(o[:i]+('b' if o[i] == 'a' else 'a')+o[i+1:]) for i in range(len(o))), len(o)))
        good = any(r[1] for r in R); bad += not good; print(f, 'plain loop' if good else 'NOT A PLAIN LOOP', '; '.join(f"{r[0]+' ' if r[0] else ''}{'yes' if r[1] else 'no'} (with one crossing turned {r[2]} of {r[3]})" for r in R))
    print('not plain:', bad)
