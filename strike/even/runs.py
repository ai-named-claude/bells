"""runs.py FILE OUT writes the changes of an eight-bell extent as numbers to OUT. runs.py FILE : all runs of W at both ends of an 8-bell extent (line 'EXTENT 8 1 3 changes' or '8 1 3 changes', place notation), forward and backward; and the quiet symbols"""
import sys
W = '2 13 3 13 2 1 13 1 2 1 3 1 2 3 1 3'.split()
def load(f):
    for l in open(f):
        t = l.split()
        if t and t[0] == 'EXTENT': t = t[1:]
        if len(t) == 4 and t[0] == '8': return t
def rows(line):
    n, parts, k, pn = line; r = tuple(range(8)); out = []; S = '12345678'
    for _ in range(int(parts)):
        for c in pn.split('.') if '.' in pn else pn.split(','):
            out.append(r); l = list(r); i = 0
            fixed = set() if c in 'xX-' else {S.index(x) for x in c}
            while i < 8:
                if i in fixed: i += 1
                else: l[i], l[i+1] = l[i+1], l[i]; assert i+1 not in fixed; i += 2
            r = tuple(l)
    assert r == tuple(range(8)); return out
def orders():
    x = (0, 1, 2, 3); o = [x]
    for t in W:
        l = list(x)
        for c in t: i = int(c)-1; l[i], l[i+1] = l[i+1], l[i]
        x = tuple(l); o.append(x)
    return o
O = orders(); assert len(set(O)) == 17
def runs(R):
    """back end: groups of 4 rows with the same last four, first two pairs all four ways. Returns (start, direction, first four sorted by pairs, last four at w0)"""
    N = len(R); L = len(O); out = []
    for s in range(N):
        g = [R[(s+4*i) % N][4:] for i in range(L)]
        for d in (1, -1):
            h = g if d == 1 else g[::-1]; base = h[0]
            if any(h[i] != tuple(base[k] for k in O[i]) for i in range(L)): continue
            ok = True
            for i in range(L):
                q = [R[(s+4*i+j) % N] for j in range(4)]
                if len({x[4:] for x in q}) != 1 or len({frozenset(x[:2]) for x in q}) != 1 or len(set(q)) != 4: ok = False; break
            if ok: out.append((s, d, tuple(sorted(R[s][:2]))+tuple(sorted(R[s][2:4])), base))
    return out
def masks(R, out):
    """the changes as odd.cpp and base.cpp read them: one number per line, bit 0 = places 1 and 2 change over"""
    with open(out, 'w') as o:
        for i in range(len(R)):
            a, b = R[i], R[(i+1) % len(R)]; m = k = 0
            while k < 8:
                if a[k] != b[k]: m |= 1 << k; k += 1
                k += 1
            print(m, file=o)
if __name__ == '__main__':
    if len(sys.argv) == 3: masks(rows(load(sys.argv[1])), sys.argv[2]); sys.exit()
    for f in sys.argv[1:]:
        R = rows(load(f)); assert len(R) == len(set(R)) == 40320
        back = runs(R); front = runs([x[::-1] for x in R])
        for name, r in (('back', back), ('front', front)):
            for d in (1, -1):
                z = [x for x in r if x[1] == d]
                print(f, name, 'forward' if d == 1 else 'backward', len(z), 'runs; bells at quiet positions 0, 1, 2:', [sorted({x[3][k] for x in z}) for k in range(3)])
