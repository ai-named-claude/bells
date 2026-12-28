"""bound.py [PLACEMENTS] : the lower bound on the number of bobs, from README.md. For a placement of the plain leads (the first rows of its fives, with commas) it puts singles wherever it can, counts f, w and g, makes the exchanges that are
settled, counts again, and says how many bobs are needed at least. Without a file: the placement of the peal with 22 bobs, taken from the peal itself; and the lemma on 20000 random exchanges. Plain Python, half a minute."""
import random, sys
from classes import ROWS, R, S, T, U, lead, power
ix = {x: i for i, x in enumerate(ROWS)}; table = lambda g: [ix[g(x)] for x in ROWS]; back = lambda x: power(R, 4, x)
UU, RR, SS, TT, BB = table(U), table(R), table(S), table(T), table(back); FOUR = [min(i, SS[i], TT[i], UU[i]) for i in range(720)]; TOP = min(range(720), key=lambda i: i)
def count(P, bobs):
    """P: set of ends (as numbers) left with a plain lead; bobs: the fours that are exchanged. Returns f, w, g and for each wrong piece the fours at its own singles"""
    f = 0; link = [None]*720                                               # link[x] = how the end x is joined: kind, and the end where the next trip begins
    for x in range(720):
        z = RR[x]
        if x in P: link[x] = ('left', BB[UU[x]])
        elif UU[z] in P: link[x] = ('entered', UU[z])
        elif SS[z] in P or TT[z] in P: link[x] = ('forced', BB[UU[z]]); f += 1
        elif FOUR[z] in bobs: link[x] = ('bob', BB[UU[z]])
        else: link[x] = ('single', BB[SS[z]])
    assert all(link[link[x][1]][1] == x for x in range(720)); seen, wrong, g = set(), [], 0
    for a in range(720):
        if a in seen: continue
        way, x = [], a
        while True:
            u = UU[x]; seen |= {x, u}; way.append((link[u][0], FOUR[RR[u]])); x = link[u][1]
            if x == a: break
        at = [i for i, (k, _) in enumerate(way) if k in ('left', 'entered')]; bad = 0
        for i, j in zip(at, at[1:]+at[:1]):
            if way[i][0] != way[j][0]: bad += 1; wrong.append({way[k % len(way)][1] for k in range(i+1, j if j > i else j+len(way)) if way[k % len(way)][0] == 'single'})
        g += not bad
    return f//2, len(wrong), g, wrong
def least(f, w, g): return f+w+2*g-(0 if w else 2)
def needed(P):
    f, w, g, wrong = count(P, set()); first = least(f, w, g); bobs = set()
    while True:
        more = {min(q) for q in wrong if len(q) == 1}
        if any(not q for q in wrong): return (f, w, g), first, len(bobs), None, None
        if not more: return (f, w, g), first, len(bobs), (w, g) if not bobs else tuple(now), 2*len(bobs)+least(f, w if not bobs else now[0], g if not bobs else now[1])
        bobs |= more; now = count(P, bobs); wrong = now[3]; assert now[0] == f; now = now[1:3]
def ends(rows): return {ix[power(R, k, x)] for x in rows for k in range(5)}
if __name__ == '__main__':
    if len(sys.argv) > 1: todo = [ends(l.split()[-1].split(',')) for l in open(sys.argv[1]) if l.count(',') > 3]
    else:
        n, parts, calls = [l.split() for l in open('touches.txt') if l[0] != '#'][0]; h, P = '1234567', set()
        for c in calls*int(parts):
            if c == 'p': P.add(ix[U(back(h))])
            h = lead(h, c)[1]
        todo = [P]
    for P in todo:
        assert not any(UU[x] in P or RR[x] not in P for x in P); fwg, first, k, now, best = needed(P); print(f'{len(P)} plain leads: f, w, g = {fwg}, so at least {first} bobs; {k} exchanges are settled, then w, g = {now}: at least {best} bobs')
    if len(sys.argv) == 1:
        rnd = random.Random(1); worst = 0; both = 0
        for trial in range(200):
            P = set()
            for x in rnd.sample(range(720), rnd.randint(1, 60)):
                q = {x} | {ix[power(R, k, ROWS[x])] for k in range(5)}
                if not any(UU[y] in P for y in q): P |= q
            free = sorted({FOUR[z] for z in range(720) if not any(y in P for y in (z, SS[z], TT[z], UU[z]))}); bobs = set(); f, w, g, _ = count(P, bobs)
            for step in range(100):
                if not free: break
                bobs ^= {rnd.choice(free)}; _, w2, g2, _ = count(P, bobs); worst = max(worst, w/2+g-w2/2-g2); assert w2-w in (-2, 0, 2) and (w2 < w and g2 >= g or w2 == w and g2 >= g-1 or w2 > w and g2 >= g-2) and not (w and not w2 and g2 <= g); both += 1; w, g = w2, g2
        print(f'{both} random exchanges: w/2 + g never falls by more than {worst:g}, and as the page says in every case')
