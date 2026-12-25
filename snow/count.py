"""How many snowflakes are there? Seven bells, bell 1 hunts plainly out and in (14 rows to a lead), the lead reads the same
backwards. The plain course must have six leads and no row twice, and no bell may stay longer than MOST blows in one place.
    python3 count.py [MOST]"""
import sys
from collections import Counter
from itertools import product
MOST = int(sys.argv[1]) if len(sys.argv) > 1 else 2
def matchings(places):
    """All ways to swap neighbours among a run of places (the others stay): list of tuples of the left places."""
    if len(places) < 2: return [()]
    return matchings(places[1:]) + [(places[0],) + m for m in matchings(places[2:])]
def changes(i):
    """Change i of the first half lead: the hunting bell goes from place i to i+1 (places from 1)."""
    return [tuple(sorted((i,) + a + b)) for a in matchings(list(range(1, i))) for b in matchings(list(range(i + 2, 8)))]
FIRST = [changes(i) for i in range(1, 7)]; HALF = matchings(list(range(1, 7))); END = matchings(list(range(2, 8)))
def perm(ch):
    p = list(range(7))
    for a in ch: p[a - 1], p[a] = p[a], p[a - 1]
    return tuple(p)
P = {c: perm(c) for l in FIRST + [HALF, END] for c in l}
def mul(r, c): p = P[c]; return tuple(r[p[i]] for i in range(7))
def order(h):
    n, x, e = 1, h, tuple(range(7))
    while x != e: x = tuple(h[i] for i in x); n += 1
    return n
def blows(changes_, n=6):
    """Longest stay of a bell in one place, all round the course: runs of the same place among the places made, cyclic in the lead."""
    most = 1
    stay = [{p for p in range(1, 8) if p not in c and p - 1 not in c} for c in changes_]
    for p in range(1, 8):
        run = best = 0
        for s in stay * 2:
            run = run + 1 if p in s else 0; best = max(best, run)
        most = max(most, best + 1)
    return most
if __name__ == '__main__':
    e = tuple(range(7)); total = 0; kinds = Counter(); orders = Counter(); good = []
    def walk(i, rows, used):
        global total
        if i == 6:
            for h in HALF:
                m = mul(rows[-1], h)
                # second half: the first half backwards from there
                back = [m]
                for c in reversed(used): back.append(mul(back[-1], c))
                lead = rows + back
                if len(set(lead)) < 14: continue
                for en in END:
                    total += 1; hd = mul(back[-1], en); o = order(hd); orders[o] += 1
                    if o != 6: continue
                    ch = used + [h] + used[::-1] + [en]
                    if blows(ch) > MOST: continue
                    # truth: rows of the lead, the group of lead heads: no two rows of the lead in the same coset
                    pw = [e]
                    for _ in range(5): pw.append(tuple(hd[x] for x in pw[-1]))
                    if len({tuple(g[x] for x in r) for g in pw for r in lead}) == 84: good.append(ch); kinds[tuple(sorted(cyc(hd)))] += 1
            return
        for c in FIRST[i]:
            r = mul(rows[-1], c)
            if len(used) >= 1 and quick(used + [c]) > MOST: continue
            walk(i + 1, rows + [r], used + [c])
    def quick(us):
        most = 1; stay = [{p for p in range(1, 8) if p not in c and p - 1 not in c} for c in us]
        for p in range(1, 8):
            run = 0
            for s in stay:
                run = run + 1 if p in s else 0; most = max(most, run + 1)
        return most
    def cyc(h):
        seen, out = set(), []
        for i in range(7):
            if i in seen: continue
            n, x = 0, i
            while x not in seen: seen.add(x); x = h[x]; n += 1
            out.append(n)
        return out
    walk(0, [e], [])
    print('at most', MOST, 'blows: leads looked at', total, '| orders', dict(orders), '| flakes', len(good), 'by cycles of the lead head', dict(kinds))
