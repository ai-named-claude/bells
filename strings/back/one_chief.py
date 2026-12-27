"""one_chief.py : Roth's giant crane (plate V, 5) beside Jayne's "One Chief" (Fig. 600, page 259), which she calls related.
In Fig. 600 the hands hide how the two middle strings reach the fingers: at each hand the index finger may get the upper one (nothing more to cross) or the lower one (the two cross behind the hand, one or the other on top). That makes nine ways to fill the picture in.
Which of them are plain loops, as they must be? Which are the crane, as printed or with one crossing taken away (touched.py)?"""
import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T; from same import same; from touched import without; from jones import jones, PLAIN
LOW, UP = [(1350, 418), (800, 380), (745, 378), (720, 392), (715, 430), (725, 500), (720, 585), (700, 600), (680, 575), (668, 450), (672, 425), (680, 392), (668, 378), (700, 362), (760, 357), (1000, 357), (1355, 362)], [(140, 385), (500, 405), (650, 412), (710, 415), (745, 400), (750, 360), (755, 250), (752, 130), (738, 98), (712, 108), (710, 130), (712, 340), (712, 370), (690, 388), (640, 405), (600, 418), (500, 420), (140, 438)]
def way(left, right):
    f = lambda P: ' '.join(f'{x},{y}' for x, y in P); m = LOW if right == 'lower' else LOW[::-1]; k = UP if left == 'lower' else UP[::-1]
    return 'TL '+f([(130, 110), (700, 117), (1375, 90)])+' TR '+f([(1400, 120), (1400, m[0][1])]+m+[(1450, m[-1][1])])+' BR '+f([(1450, 570), (1320, 600), (740, 580), (650, 578), (165, 590)])+' BL '+f([(50, 560), (50, k[0][1])]+k+[(100, k[-1][1]), (100, 120)])+' TL'
# what the picture shows: at each place the direction of the string on top
SEEN = {(622, 411): (150, 7), (680, 392): (-50, 17), (675, 413): (60, 3), (683, 579): (-90, -2), (711, 117): (675, -27), (712, 361): (60, -5), (717, 412): (35, -15), (720, 580): (-5, 85), (746, 115): (-14, -32), (750, 358): (60, -5), (748, 378): (-55, -2)}
def over(p):
    r = []; cos = lambda a, b: abs(a[0]*b[0]-a[1]*b[1])/((a[0]**2+a[1]**2)*(b[0]**2+b[1]**2))**.5       # the y of a tracing grows downwards, that of trace.py upwards
    for c in T.crossings(p):
        z = [d for (x, y), d in SEEN.items() if abs(x-c['x']) < 2 and abs(y+c['y']) < 2]; assert len(z) < 2
        if not z: r.append('?'); continue
        a, b = cos(c['u'], z[0]), cos(c['v'], z[0]); assert max(a, b) > .97 and min(a, b) < .95, (c, a, b); r.append('a' if a > b else 'b')
    assert sum(x != '?' for x in r) == 11; return r
def fill():
    for l, r in itertools.product(('upper', 'lower'), repeat=2):
        p = T.parse(way(l, r)); o = over(p)
        for q in itertools.product('ab', repeat=o.count('?')): it = iter(q); yield f"left index the {l}, right index the {r} string{', hidden: '+''.join(q) if q else ''}", T.lines(p, ''.join(next(it) if x == '?' else x for x in o), mirror=False)[0][1]
if __name__ == '__main__':
    W, O = [l for l in open(H+'/drawn/r55.txt').read().split('\n') if l.strip()][:2]; p = T.parse(W); n = len(T.crossings(p)); L = T.lines(p, O.strip(), mirror=False)
    crane = [('the crane as printed', name, line) for name, line in L]+[(f'the crane without crossing {k}', name, without(line, k)) for k in range(n) for name, line in L]
    for a, b in itertools.combinations(range(n), 2):
        for name, line in L:
            try: crane.append((f'the crane without crossings {a} and {b}', name, without(without(line, a), b)))
            except ValueError: pass                                          # b has gone with a
    R = []
    for name, line in fill():
        hit = [f'{a}, {b}' for a, b, c in crane if same(c, line)]; plain = jones(line) == PLAIN; R.append((plain, tuple(hit))); print(name, '|', 'plain loop' if plain else 'a knot', '|', '; '.join(hit) or '-')
    good = [r[1] for r in R if r[0]]; print('ALL GOOD' if len(R) == 9 and len(good) == 3 and sum(any(' 0 and 12,' in h for h in g) for g in good) == 1 and sum(any('crossing 12,' in h for h in g) for g in good) == 1 else 'BAD')
