"""qjoin.py PLAN SECONDS : joins all copies of a block to one peal where bobs for singles alone don't suffice: five plain leads of a Q-set may become bobs (or five bobs plain leads) as well. Few changes wanted.
Blocks are found by the search of blocks24.py for the group of the plan. Hill climbing with random restarts."""
import collections, itertools, random, sys, time
from join import check, group, lead, rename
from recount import PLANS
def blocks(G, L):
    heads = ['1' + ''.join(p) for p in itertools.permutations('234567')]; low = {}
    def rep(r):
        if r not in low:
            m = min(rename(g, r) for g in G)
            for g in G: low[rename(g, r)] = m
        return low[r]
    out = []
    for start in sorted({rep(h) for h in heads}):
        def go(h, have, path):
            if len(path) == L:
                if rep(h) == start: out.append((start, path))
                return
            for c in 'pbs':
                rows = lead(h, c); s = {rep(r) for r in [h] + rows[:-1]}
                if len(s) == 14 and not s & have: go(rows[-1], have | s, path + c)
        go(start, frozenset(), '')
    return out
def rounds(call, N):
    seen = set(); k = 0
    for x in call:
        if x in seen: continue
        k += 1
        while x not in seen: seen.add(x); x = N[x, call[x]]
    return k
if __name__ == '__main__':
    G = group(PLANS[sys.argv[1]]); L = 360 // len(G); B = blocks(G, L); print('blocks', len(B) // L); stop = time.time() + float(sys.argv[2]); best = None; rnd = random.Random(5); done = set()
    while time.time() < stop:
        start, part = rnd.choice(B); call = {}; h = start
        for c in part:
            for g in G: call[rename(g, h)] = c
            h = lead(h, c)[-1]
        N = {(x, c): lead(x, c)[-1] for x in call for c in 'pbs'}; into = {N[x, 'b']: x for x in call}; moves = []
        for x in call:
            z = into.get(N[x, 's'])
            if z and x < z and call[x] == call[z] != 'p': moves.append(((x, z), 'bs' if call[x] == 'b' else 'sb'))
            q = [x]; y = into.get(N[x, 'p'])
            while y and y != x and len(q) < 6: q.append(y); y = into.get(N[y, 'p'])
            if y == x and len(q) == 5 and x == min(q):
                if all(call[v] == 'p' for v in q): moves.append((tuple(q), 'pb'))
                elif all(call[v] == 'b' for v in q): moves.append((tuple(q), 'bp'))
        now = dict(call); k = rounds(now, N); used = []; first = k
        while k > 1:
            rnd.shuffle(moves); gain = None
            for leads, (old, new) in moves:
                if now[leads[0]] != old or any(now[v] != old for v in leads): continue
                for v in leads: now[v] = new
                k2 = rounds(now, N)
                if k2 < k and (gain is None or k - k2 > gain[0]): gain = (k - k2, leads, old, new)
                for v in leads: now[v] = old
                if gain and gain[0] == 4: break
            if gain is None: break
            for v in gain[1]: now[v] = gain[3]
            k -= gain[0]; used.append(gain[2] + gain[3])
        n = sum(call[x] != now[x] for x in call)
        if k == 1 and (best is None or n < best[0]):
            h = '1234567' if '1234567' in now else start; s = ''; h0 = h
            while True:
                s += now[h]; h = N[h, now[h]]
                if h == h0: break
            best = (n, start, part, first, collections.Counter(used), s); print(n, 'calls changed;', part, 'round blocks', first, dict(best[4]), 'true' if h0 == '1234567' and check(s) else 'starts not from rounds', collections.Counter(s), flush=True)
