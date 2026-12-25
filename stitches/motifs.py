"""All closed threads near the centre, front and back, by shape.   python3 motifs.py N OUT.svg"""
import sys
from collections import Counter, defaultdict
from koch import words, periodic, rows
S = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)); TURN = {d: i for i, d in enumerate(S)}
def on(p, d): return p[1] % 2 if d[1] == 0 else p[0] % 2 if d[0] == 0 else (p[0]+p[1]) % 2
def st(p, q, bit, back):
    r, t2 = rows(p, q); return ((int(t2)//2 + bit((abs(r)-1)//2)) % 2 == 1) != back
def threads(bit, R, back):
    pts = [(a, b) for a in range(-R, R+1) for b in range(-R, R+1) if abs(a+b) <= R and (a % 2 or b % 2)]; seen, out = set(), []
    for s in pts:
        if s in seen: continue
        path = [s]; seen.add(s); d = next(d for d in S if on(s, d) and st(s, (s[0]+d[0], s[1]+d[1]), bit, back)); p = (s[0]+d[0], s[1]+d[1]); prev = s; ok = True
        while p != s:
            if max(abs(p[0]), abs(p[1]), abs(p[0]+p[1])) > R: ok = False; break
            path.append(p); seen.add(p)
            q = next(z for z in ((p[0]+x, p[1]+y) for x, y in S if on(p, (x, y))) if z != prev and st(p, z, bit, back)); prev, p = p, q
        if ok: out.append(path)
    return out
def shape(P):
    t = [TURN[(P[(i+1) % len(P)][0]-P[i][0], P[(i+1) % len(P)][1]-P[i][1])] for i in range(len(P))]; w = [(t[i]-t[i-1]) % 6 for i in range(len(t))]
    v = [(6-x) % 6 for x in w[::-1]]; best = None
    for u in (w, v):
        n = len(u); i, j, k = 0, 1, 0                                # least rotation
        while i < n and j < n and k < n:
            a, b = u[(i+k) % n], u[(j+k) % n]
            if a == b: k += 1
            else:
                if a > b: i += k+1
                else: j += k+1
                if i == j: j += 1
                k = 0
        r = u[min(i, j):]+u[:min(i, j)]; best = r if best is None or r < best else best
    return tuple(best)
def svg(T, R, f, snow):
    from math import sqrt
    h = sqrt(3)/2; xy = lambda p: (p[0]+p[1]/2, -p[1]*h); col = {}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-R*1.02} {-R*h*1.02} {2.04*R} {2.04*R*h}" style="background:#16264a">']
    pal = ['#ffffff', '#ffd98a', '#9fd6ff', '#f7a8b8', '#b9e7a9', '#d9b8ff', '#ffb56b', '#8ff0e0', '#ff8f8f', '#c7c7c7']
    for P, s in T:
        c = col.setdefault(s, pal[len(col) % len(pal)]); out.append('<path d="M'+'L'.join(f'{x:.3f} {y:.3f}' for x, y in map(xy, P))+f'Z" fill="{c}" fill-opacity=".25" stroke="{c}" stroke-width=".22" stroke-linejoin="round"/>')
    open(f, 'w').write('\n'.join(out)+'</svg>')
if __name__ == '__main__':
    n = int(sys.argv[1]); bit = periodic(words(n)); L = 3**(n-1); R = int(4.2*L)
    for back in (False, True):
        T = [(P, shape(P)) for P in threads(bit, R, back)]; C = Counter((len(s), s) for _, s in T); print('back' if back else 'front', 'threads', len(T), 'shapes', len(C), [(l, k) for (l, s), k in sorted(C.items())])
        T.sort(key=lambda x: -len(x[0])); svg(T, R, sys.argv[2]+('b' if back else 'f')+'.svg', None)
