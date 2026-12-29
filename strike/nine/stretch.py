"""stretch.py FILES : arrangements of all rows on seven bells (lines COVER ... of cover.cpp with DUMP=1), D = 3. Counts the stretches of 24 rows without swap 4 (also in the mirror and backwards) with the same start and end as the one in the extent: last three places a b c -> a c b and both front pairs exchanged."""
import sys, re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
def parse(l):
    m = re.match(r'COVER (\d+) parts, part end (\d+), order (\d+): (.*)', l); return int(m[1]), tuple(int(c)-1 for c in m[2]), int(m[3]), [int(x, 16) for x in m[4].split()]
def step(r, m):
    l = list(r)
    for k in range(6):
        if m >> k & 1: l[k], l[k+1] = l[k+1], l[k]
    return tuple(l)
def look(l):
    parts, end, order, w = parse(l); out = []; W = w*3
    for mirror in (0, 1):
        for back in (0, 1):
            Q = [sum(1 << (5-k) for k in range(6) if m >> k & 1) if mirror else m for m in (W[::-1] if back else W)]; n = len(w)
            for i in range(n, 2*n):
                if Q[i-1] & 8 and all(not Q[i+x] & 8 for x in range(23)) and Q[i+23] & 8:
                    r = tuple(range(7)); seen = {r}
                    for x in range(23): r = step(r, Q[i+x]); seen.add(r)
                    assert len(seen) == 24; out.append((mirror, back, r, tuple(Q[i-3:i]), tuple(Q[i+23:i+26]), i-n))
    return parts, order, out
if __name__ == '__main__':
    L = [(f, l) for f in sys.argv[1:] for l in open(f)]
    with ProcessPoolExecutor(16) as e: res = list(e.map(look, [l for f, l in L], chunksize=8))
    want = (1, 0, 3, 2, 4, 6, 5); c = Counter(); hits = []
    for (f, l), (parts, order, o) in zip(L, res):
        c[(parts, 'with a stretch' if o else 'without')] += 1
        for x in o:
            if x[2] == want: hits.append((parts, order, f, x)); 
    print(sorted(c.items())); print(len(hits), 'stretches with the right start and end'); 
    for h in hits[:12]: print(h)
    print(Counter(x[2] for r in res for x in r[2]).most_common(8))
