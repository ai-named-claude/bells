#!/usr/bin/env python3
"""exclude.py [PROCESSES] : which lengths from 5000 to 5040 changes can't be had in Stedman Triples with the usual bobs and singles? Needs nothing but Python; takes some minutes.

A touch is rung from rounds to rounds with no row twice; rounds may be any row of a six, at the beginning and at the end. A touch this long rings nearly every one of the 840 sixes. So for each length and each beginning and
end it is tried which few sixes could stay out, under two laws that no choice of calls can break:
 1. HALLS. A hall is: which four bells are in the first four places, and whether their order is even or odd. The six rows of a six belong to two halls in turn, so a six leads from one hall to another one, and a call never leads out
    of the hall. So a touch goes through every hall as often in as out.
 2. BELLS. A bell comes to the front three places from places 4-5, goes back to 4-5, and stays in front for one six or for five. So for each bell, 2 x (its sixes in front) - (its sixes in 4-5) grows by 0 or 8 each time.
Both laws are checked here for every state and every call before they are used. The sets of sixes are tried completely."""
import sys
from itertools import permutations
from multiprocessing import Pool
QUICK, SLOW, HOME = (1, 3, 1, 3, 1), (3, 1, 3, 1, 3), (1, 2, 3, 4, 5, 6, 7)
SWAP = {1: (1, 3, 5), 3: (0, 3, 5), 7: (0, 2, 4), 5: (0, 2, 5), 567: (0, 2)}                   # place notation: which pairs change; plain 7, bob 5, single 567
def change(r, n):
    r = list(r)
    for i in SWAP[n]: r[i], r[i + 1] = r[i + 1], r[i]
    return tuple(r)
def six(first, kind):
    q = [first]
    for n in kind: q.append(change(q[-1], n))
    return q
def hall(r): return frozenset(r[:4]), sum(r[a] > r[b] for a in range(4) for b in range(a + 1, 4)) % 2
def weight(r): return tuple(2 if r.index(z) < 3 else -1 if r.index(z) < 5 else 0 for z in HOME)
# every way to ring a six: (first row, kind) -> its rows
STATE = {(r, k): six(r, k) for r in permutations(HOME) for k in (QUICK, SLOW)}
SIX = {}                                                                                        # set of rows -> number
for q in STATE.values(): SIX.setdefault(frozenset(q), len(SIX))
NEXT = {s: [(change(q[5], n), SLOW if s[1] is QUICK else QUICK) for n in (7, 5, 567)] for s, q in STATE.items()}
assert len(STATE) == 10080 and len(SIX) == 840
N = {s: SIX[frozenset(q)] for s, q in STATE.items()}
HALLS, WEIGHT = [None] * 840, [None] * 840
for s, q in STATE.items():
    h = [hall(r) for r in q]; assert h[0] == h[2] == h[4] and h[1] == h[3] == h[5] and h[0] != h[1]
    assert HALLS[N[s]] in (None, frozenset(h)); HALLS[N[s]] = frozenset(h); w = weight(q[0]); assert all(weight(r) == w for r in q); WEIGHT[N[s]] = w
    assert all(hall(t[0]) == h[5] for t in NEXT[s])                                              # law 1
# law 2 as a number for each state: LEVEL(next state) = LEVEL(state) + weight of the next six, modulo 8
start = next(iter(STATE)); LEVEL = {start: (0,) * 7}; todo = [start]
for s in todo:
    for t in NEXT[s]:
        l = tuple((a + b) % 8 for a, b in zip(LEVEL[s], WEIGHT[N[t]]))
        if t not in LEVEL: LEVEL[t] = l; todo.append(t)
        assert LEVEL[t] == l
assert len(LEVEL) == 10080
# one key for each six: 70 halls (one bit each, added without carrying), 7 bells (three bits each, modulo 8). Sums of keys are kept as pairs of numbers
HNO = {h: i for i, h in enumerate(sorted({h for e in HALLS for h in e}, key=lambda h: (sorted(h[0]), h[1])))}; assert len(HNO) == 70
def pack(w): return sum((x % 8) << (4 * i) for i, x in enumerate(w))
MASK = 0x7777777
KEY = [(sum(1 << HNO[h] for h in HALLS[x]), pack(WEIGHT[x])) for x in range(840)]
FIRST = N[HOME, QUICK]
def ends(n):
    """all ways to begin and end a touch of n changes: rounds is row i of its first six, row j of its last one (the same six); how many sixes stay out; what they must add up to"""
    out = {}
    for k in (QUICK, SLOW):
        for k2 in (QUICK, SLOW):
            for i in range(6):
                for j in range(6):
                    a = next(s for s in STATE if s[1] is k and N[s] == FIRST and STATE[s][i] == HOME); b = next(s for s in STATE if s[1] is k2 and N[s] == FIRST and STATE[s][j] == HOME)
                    rest = n - (5 - i) - (j + 1)
                    if rest < 0 or rest % 6: continue
                    whole = rest // 6                                                             # whole sixes between the first and the last
                    if (whole + 1) % 2 != (k is not k2): continue                                 # quick and slow take turns
                    r = STATE[a][i + 1:] + STATE[b][:j]
                    if len(set(r)) < len(r) or whole > 839: continue
                    h = 0
                    if hall(STATE[a][5]) == hall(b[0]):
                        for g in HALLS[FIRST]: h ^= 1 << HNO[g]                                   # goes out and comes back by the same end: the two halls of the first six lose an odd number
                    w = [(sum(WEIGHT[x][z] for x in range(840)) - LEVEL[b][z] + LEVEL[a][z]) % 8 for z in range(7)]
                    out.setdefault((839 - whole, h, pack(w)), []).append((('quick', 'slow')[k is SLOW], i, ('quick', 'slow')[k2 is SLOW], j))
    return out
OTHERS = [x for x in range(840) if x != FIRST]; PAIRS = {}
def minus(a, b): return a[0] ^ b[0], (a[1] + 0x8888888 - b[1]) & MASK
def plus(a, b): return a[0] ^ b[0], (a[1] + b[1]) & MASK
def fill():
    if not PAIRS:
        for i, x in enumerate(OTHERS):
            for y in OTHERS[:i]: PAIRS.setdefault(plus(KEY[x], KEY[y]), (y, x))
def find(job):
    """a set of 'lost' sixes that adds up to 'need', or None. A sum of pairs may have been met with several pairs, so a hit is followed up in full"""
    lost, need, part, parts = job; fill(); L = OTHERS
    if lost == 0: return () if need == (0, 0) else None
    if lost == 1: return next(((x,) for x in L if KEY[x] == need), None)
    if lost == 2: return PAIRS.get(need)
    def pairs(k): return [(y, x) for i, x in enumerate(L) for y in L[:i] if plus(KEY[x], KEY[y]) == k]
    def rest(done, need, left):
        if left == 2:
            if need in PAIRS:
                for p in pairs(need):
                    if not set(p) & set(done): return done + p
            return None
        for i in range(part, len(L), parts) if not done else range(L.index(done[-1])):            # the sixes that are not in the last pair, in falling order
            r = rest(done + (L[i],), minus(need, KEY[L[i]]), left - 1)
            if r: return r
        return None
    return rest((), need, lost)
if __name__ == '__main__':
    P = int((sys.argv + ['8'])[1]); no = []; first = int((sys.argv + ['', '5000'])[-1]) if len(sys.argv) > 2 else 5000
    print('both laws hold for all 10080 ways to ring a six and all three calls', flush=True)
    with Pool(P) as pool:
        known = {}
        for n in range(5040, first - 1, -1):
            found = None
            for (lost, h, w), names in sorted(ends(n).items()):
                key = (lost, h, w)
                if key not in known: known[key] = next((r for r in pool.imap_unordered(find, [(lost, (h, w), p, 4 * P) for p in range(4 * P)] if lost > 2 else [(lost, (h, w), 0, 1)]) if r is not None), None)
                if known[key] is not None: found = (lost, known[key], names[0]); break
            if found is None: no.append(n)
            print(n, 'impossible' if found is None else f'not excluded: {found[0]} sixes out {found[1]}, first six {found[2][0]} with rounds as row {found[2][1] + 1}, last six {found[2][2]} with rounds as row {found[2][3] + 1}', flush=True)
    print(len(no), 'lengths are impossible:', *sorted(no))
