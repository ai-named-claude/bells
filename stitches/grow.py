"""How any dilute hitomezashi design on the triangular grid grows Koch curves.   python3 grow.py
Points (a, b, c) with a+b+c = 0; the stitched lines are a = odd, b = odd, c = odd. Every line is a one-way street:
  line b: forward = a up, c down.   line c: forward = b up, a down.   line a: forward = c up, b down.
On line b the stitches lead from points with c odd to points with a odd (line c: from a odd to b odd; line a: from b odd to c odd).
So each choice of directions is a design, and each design a choice of directions.
Growing: the line with number r (odd) becomes 3r and keeps its direction; new lines with r = 1 mod 3 run backward, those with r = 2 mod 3 forward."""
import random
from itertools import product
E = {'b': (1, 0, -1), 'c': (-1, 1, 0), 'a': (0, -1, 1)}; AT = {'a': 0, 'b': 1, 'c': 2}; FROM = {'b': 2, 'c': 0, 'a': 1}
add = lambda p, d, k=1: (p[0]+k*d[0], p[1]+k*d[1], p[2]+k*d[2])
def out(p, way):
    """the stitch that leaves the point p: (line family, next point), or None for an empty point"""
    for f in 'abc':
        if p[AT[f]] % 2 and p[FROM[f]] % 2: return f, add(p, E[f], 1 if way(f, p[AT[f]]) else -1)
def design(way, R): return {(p, out(p, way)[1]) for a in range(-R, R+1) for b in range(-R, R+1) for p in [(a, b, -a-b)] if abs(a+b) <= R and out(p, way)}
def grown(way): return lambda f, r: way(f, r//3) if r % 3 == 0 else r % 3 == 2
def koch(p, q):
    """the four stitches that take the place of p -> q in the grown design: bump on the left"""
    d = tuple(y-x for x, y in zip(p, q)); t = tuple(3*x for x in p); u = add(t, d); left = (-d[1], -d[2], -d[0]); v = add(u, left); w = add(t, d, 2); z = add(t, d, 3)
    return [(t, u), (u, v), (v, w), (w, z)]
if __name__ == '__main__':
    rnd = random.Random(5); bad = 0
    for trial in range(200):
        bits = {}; way = lambda f, r: bits.setdefault((f, r), rnd.random() < .5); R = 9; D = design(way, R); G = design(grown(way), 3*R-6)
        inn = {}; [inn.setdefault(q, []).append(p) for p, q in D]; assert all(len(v) == 1 for v in inn.values())               # never two stitches into one point: threads run one way
        made = {e: 'koch' for p, q in D for e in koch(p, q)}
        for a in range(-R, R+1):
            for b in range(-R, R+1):
                p = (a, b, -a-b)
                if max(map(abs, p)) > R: continue
                if not any(x % 2 for x in p):                                                                                   # empty point: hexagon
                    c = tuple(3*x for x in p); ring = [add(c, d) for d in ((1, 0, -1), (0, 1, -1), (-1, 1, 0), (-1, 0, 1), (0, -1, 1), (1, -1, 0))]
                    for i in range(6): e = (ring[i], ring[(i+1) % 6]); assert e not in made; made[e] = 'hexagon'
                for f in 'abc':                                                                                                  # gap: triangle
                    if p[AT[f]] % 2:
                        d = E[f] if way(f, p[AT[f]]) else tuple(-x for x in E[f]); q = add(p, d)
                        if (p, q) in D: continue
                        t = tuple(3*x for x in p); u, w = add(t, d), add(t, d, 2); left = (-d[1], -d[2], -d[0]); v = add(w, tuple(-x for x in left)) ; tri = [(u, w), (w, v), (v, u)]
                        for e in tri: assert e not in made or made[e] == 'triangle', (e, made.get(e)); made[e] = 'triangle'
        miss = [e for e in G if e not in made]; bad += bool(miss)
        inside = [e for e in made if max(map(abs, e[0])) <= 3*R-6]; bad += any(e not in G for e in inside)
    kinds = {k: sum(v == k for e, v in made.items() if e in G) for k in ('koch', 'triangle', 'hexagon')}
    print('200 random designs grown; stitch for stitch as said:', bad == 0, '| in the last one', kinds)
    # Seaton's words
    from koch import words, periodic, koch as snowflake
    way = lambda f, r: ((abs(r)-1)//2) % 2 == 0 if r > 0 else ((abs(r)-1)//2) % 2 == 1; ok = []
    for n in range(1, 8):
        bit = periodic(words(n)); ok.append(all(way(f, r) == (((bit((abs(r)-1)//2)+(abs(r)-1)//2) % 2 == 0) == (r > 0)) for f in 'abc' for r in range(-3**n*3, 3**n*3) if r % 2)); way = grown(way)
    print("equation (1) is this growing, orders 1 to 7:", all(ok))
