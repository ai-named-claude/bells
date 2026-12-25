"""The back of a grown design, stitch by stitch, for 200 designs made by chance.   python3 back.py
Every closed thread of D has a companion on the back of the grown design: the middle third of each stitch, and at each corner Q
(d = the direction in which the thread arrives, e = the one in which it leaves)
  to the right (always by 120 degrees): one stitch from 3Q-d to 3Q+e, and besides a small triangle 3Q, 3Q+d, 3Q-e
  to the left (always by 60 degrees): four stitches 3Q-d, 3Q-e, 3Q, 3Q+d, 3Q+e
Every empty point gets a star with 12 stitches. Nothing else is there."""
import random
from collections import Counter
from grow import E, AT, FROM, add, out, grown
neg = lambda d: tuple(-x for x in d)
turn = lambda d: (-d[1], -d[2], -d[0])                               # by 60 degrees to the left
def gap(p, way):
    """the gap that begins at p, in the direction of its street"""
    for f in 'abc':
        if p[AT[f]] % 2 and not p[FROM[f]] % 2: return add(p, E[f], 1 if way(f, p[AT[f]]) else -1)
def pieces(p, way):
    """what belongs to the old point p: (kind, list of points)"""
    q = tuple(3*x for x in p); o = out(p, way)
    if not o:
        r = [(1, 0, -1)]; [r.append(turn(r[-1])) for _ in range(5)]
        yield 'star', [add(q, v) for i in range(6) for v in (r[i], add(r[i], r[(i+1) % 6]))]+[add(q, r[0])]; return
    e = tuple(y-x for x, y in zip(p, o[1])); yield 'middle', [add(q, e), add(q, e, 2)]
    d = next(d for f in 'abc' for d in (E[f], neg(E[f])) if (s := out(add(p, d, -1), way)) and s[1] == p)
    if e == neg(turn(d)): yield 'right', [add(q, d, -1), add(q, e)]; yield 'triangle', [q, add(q, d), add(q, e, -1), q]
    else: assert e == turn(d), (d, e); yield 'left', [add(q, d, -1), add(q, e, -1), q, add(q, d), add(q, e)]
if __name__ == '__main__':
    rnd = random.Random(8); bad = 0; R = 9; r = 3*R-6; all_ = Counter()
    for trial in range(200):
        bits = {}; way = lambda f, x: bits.setdefault((f, x), rnd.random() < .5); g = grown(way)
        back = {(p, gap(p, g)) for a in range(-r, r+1) for b in range(-r, r+1) for p in [(a, b, -a-b)] if abs(a+b) <= r and gap(p, g)}; made = {}
        for a in range(-R, R+1):
            for b in range(-R, R+1):
                if abs(a+b) > R: continue
                for k, L in pieces((a, b, -a-b), way):
                    for e in zip(L, L[1:]): assert e not in made; made[e] = k
        bad += any(e not in made for e in back) or any(e not in back for e in made if max(map(abs, e[0])) <= r); all_.update(made[e] for e in back)
    print('200 random designs grown, backs stitch for stitch as said:', bad == 0, dict(all_))
    # lengths: a closed thread with m stitches has a companion with 4m-6 (clockwise) or 4m+6 (anticlockwise)
    seen = Counter()
    for trial in range(200):
        bits = {}; way = lambda f, x: bits.setdefault((f, x), rnd.random() < .5); g = grown(way); done = set()
        for a in range(-7, 8):
            for b in range(-7, 8):
                s = p = (a, b, -a-b); L = [p]
                if s in done or not out(p, way): continue
                while len(L) < 400:
                    p = out(p, way)[1]
                    if p == s: break
                    L.append(p)
                if len(L) == 400: continue
                done |= set(L); m = len(L); xy = [(2*u+v, v) for u, v, _ in L]; area = sum(xy[i-1][0]*xy[i][1]-xy[i][0]*xy[i-1][1] for i in range(m)); e = tuple(y-x for x, y in zip(L[0], L[1])); q = z = add(tuple(3*x for x in L[0]), e); n = 0
                while True:
                    z = gap(z, g); n += 1
                    if z == q: break
                assert n == 4*m-(6 if area < 0 else -6), (m, n); seen['clockwise' if area < 0 else 'anticlockwise', m] += 1
    print('companions have 4m-6 or 4m+6 stitches:', sum(seen.values()), 'closed threads,', len(seen), 'kinds of length and direction, longest', max(m for _, m in seen))
