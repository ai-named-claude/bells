"""nofifteen.py [CELLS] : why Dudeney's frame does not hold fifteen halfpennies.  The middles of the coins lie in a rectangle 4 by 2, any two at least 1 apart.  Shows that 15 such points all have heights near 0, 1 or 2.
A second program beside nofifteen.cpp, with another way of keeping the search small; no state is dropped because another looks better, and mirror images are not used.

Sort the points by x.  If i comes before j and the heights differ by d < 1, then x_j >= x_i + sqrt(1-d^2).  So the heights alone give a lower bound for every x.  Heights go into cells of size 2/CELLS (closed ones, so
that a point on a border may choose), and for two cells the greatest possible difference counts.  Every bound is rounded down to a whole number of 1/1000, so the true x is never smaller.
First it finds, for 1, 2, 3 ... points, a lower bound for the width they need, least[n].  In a row of n points the k-th to the last are n-k+1 points, so x_k <= width - least[n-k+1]: that is what keeps it small."""
import sys
from math import isqrt
H = int(sys.argv[1]) if len(sys.argv) > 1 else 20; U = 1000; assert H % 2 == 0
R = H//2; push = [isqrt(U*U*(R*R-(d+1)**2)//(R*R)) if d+1 < R else None for d in range(H)]; near = {0, 1, R-1, R, H-2, H-1}
def search(n, width, least):
    """all sequences of n heights; the least possible x of the last point if all heights are near 0, 1, 2, and if some are not"""
    level = {((), 0): 1}; most = 0          # (points that can still push a later one, x of the last point) : 1 there is a way to it with all heights near, 2 one with a height that is not near, 3 both
    for k in range(1, n+1):
        new = {}; end = {1: None, 2: None}; limit = width-(least[n-k+1] if k > 1 else 0)
        for (pts, last), ways in level.items():
            for c in range(H):
                x = last
                for d, z in pts:
                    p = push[abs(c-d)]
                    if p is not None and z+p > x: x = z+p
                if x > limit: continue
                q = {d: z for d, z in pts if z+push[0] > x}; q[c] = x          # of two points in one cell only the later one can matter
                f = ways if c in near else 2; key = (tuple(sorted(q.items())), x); new[key] = new.get(key, 0) | f
                for g in (1, 2):
                    if f & g: end[g] = x if end[g] is None else min(end[g], x)
        level = new; most = max(most, len(level))
        if not level: return None, None, most
    return end[1], end[2], most
if __name__ == '__main__':
    room = [0, 0, 0, 0, 746, 867, 1000, 1733, 1733, 2000, 2599, 2733, 3000, 3465, 3733, 4000]      # there are arrangements of n points with this width; if a number here were too small, the program would stop with an error
    least = {}
    for n in range(1, 16):
        a, b, most = search(n, room[n], least); least[n] = min(v for v in (a, b) if v is not None)
        print(f'{n:2} points, width {room[n]}: x of the last at least {a} with all heights near 0, 1, 2; {b} with others; at most {most} states', flush=True)
    print('Fifteen points in 4 by 2:', 'all heights near 0, 1, 2' if b is None else 'other heights are not excluded with so few cells')
