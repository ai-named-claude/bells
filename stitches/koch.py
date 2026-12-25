"""Koch snowflakes in dilute hitomezashi on the triangular grid (K. A. Seaton, Bridges 2025: seen up to order 4, no proof).   python3 koch.py
Grid point (a, b) = a*(1,0) + b*(1/2, sqrt3/2). The stitched lines are the odd rows of the three directions: b odd, a odd, a+b odd.
For a line at distance 2m+1 rows from the centre let t = position of the middle of a unit edge, counted from the foot of the centre on that line.
Bit 0: gap at the foot, so t odd is stitched. Bit 1: stitch at the foot, so t even is stitched."""
import sys
def words(n):                                                       # Seaton's equation (1)
    w = [0]
    for _ in range(n-1): c = [1-x for x in w]; w = c[::-1] + c + w
    return w
def rows(p, q):
    """for the unit edge p-q: (row, 2t) in its own direction; rows and positions with their signs"""
    (a, b), (c, d) = p, q; s, u = a+c, b+d                           # twice the middle
    if b == d: return b, (2*s+u)/2                                   # along (1,0): x = a + b/2
    if a == c: return -a, (2*u+s)/2                                  # along (0,1): by the symmetry (a,b) -> rotated coordinates
    return a+b, (u-s)/2                                              # along (-1,1)
def koch(n):
    """the n-th snowflake (1 = six-pointed star) round the centre (0,0), anticlockwise, unit edges, as a list of points"""
    rot = lambda v: (-v[1], v[0]+v[1])                               # by 60 degrees
    back = lambda v: (v[0]+v[1], -v[0])
    P = [(1, 1), (0, 1)]
    for _ in range(5): P += [rot(v) for v in P[-2:]]
    for _ in range(n-1):
        Q = []
        for i, p in enumerate(P):
            q = P[(i+1) % len(P)]; d = (q[0]-p[0], q[1]-p[1]); e = back(d); a = (3*p[0]+d[0], 3*p[1]+d[1])   # bump to the right = outside
            Q += [(3*p[0], 3*p[1]), a, (a[0]+e[0], a[1]+e[1]), (a[0]+d[0], a[1]+d[1])]
        P = Q
    return P
def stitched(p, q, bit):
    r, t2 = rows(p, q); assert r % 2 and t2 == int(t2) and int(t2) % 2 == 0, (p, q, r, t2)
    m = (abs(r)-1)//2; return (int(t2)//2 + bit(m)) % 2 == 1
def periodic(w): L = len(w); return lambda m: (w+w[::-1])[m % (2*L)]
def follow(p, q, bit):
    """the thread through the edge p-q, until it closes"""
    path = [p, q]
    while True:
        o, p = path[-2], path[-1]; nx = [(p[0]+x, p[1]+y) for x, y in ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)) if ((y == 0 and p[1] % 2) or (x == 0 and p[0] % 2) or (x+y == 0 and (p[0]+p[1]) % 2))]
        nx = [z for z in nx if stitched(p, z, bit)]; assert len(nx) == 2 and o in nx, (p, nx)
        z = nx[0] if nx[1] == o else nx[1]
        if z == path[0]: return path
        path.append(z)
if __name__ == '__main__':
    for n in range(1, int(sys.argv[1])+1 if len(sys.argv) > 1 else 8):
        P = koch(n); w = words(n); bit = periodic(w); E = [(P[i], P[(i+1) % len(P)]) for i in range(len(P))]
        ok = all(stitched(p, q, bit) for p, q in E); used = {(abs(rows(p, q)[0])-1)//2 for p, q in E}
        loop = follow(P[0], P[1], bit); same = loop == P
        # the second property: the outside lies away from the centre exactly if bit = m mod 2 (the outside is to the right)
        side = True
        for p, q in E:
            r, _ = rows(p, q); m = (abs(r)-1)//2; d = (q[0]-p[0], q[1]-p[1]); o = (p[0]+d[0]+d[1], p[1]-d[0]); r2 = rows(p, q)[0]
            f = {(0): lambda v: v[1]}.get(0) if p[1] == q[1] else ((lambda v: -v[0]) if p[0] == q[0] else (lambda v: v[0]+v[1]))
            away = abs(f(o)) > abs(r2); side &= away == (bit(m) % 2 == m % 2)
        bad = [1-x for x in w[:1]] + w[1:]; wrong = all(stitched(p, q, periodic(bad)) for p, q in E)
        print(f'order {n}: {len(P)} stitches, word of {len(w)}; all on the pattern {ok}; the thread is the snowflake {same}; side rule {side}; lines used {len(used)} of {len(w)}; with one bit changed {wrong}')
    x = words(7); y = words(8); print('word by thirds:', all(y[3*m] == (1+m) % 2 and y[3*m+1] == 1-x[m] and y[3*m+2] == m % 2 for m in range(len(x))))
