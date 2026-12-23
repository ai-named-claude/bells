"""blocks24.py : all blocks of 15 leads for Grandsire Triples whose 24 copies under the in-course part ends xxxx67 and xxxx76 are true to each other, and where they can be joined.
Found here again by a plain search over lead heads (no file of plans.py). For every block: its part end, and every pair of places (i, j) where bobs can become singles (or back) in part g and part g c."""
import sys
from join import END, group, lead, rename
G = group(['1342567', '1354267', '1324576']); assert len(G) == 24
import itertools
heads = ['1' + ''.join(p) for p in itertools.permutations('234567')]; orbit = {}
for h in heads:
    for g in G: orbit.setdefault(rename(g, h), min(rename(k, h) for k in G))
rows = {}
def rowset(h, c):
    if (h, c) not in rows: rows[h, c] = {min(rename(g, r) for g in G) for r in [h] + lead(h, c)[:-1]}
    return rows[h, c]
def search(start):
    out = []; path = []
    def go(h, have):
        if len(path) == 15:
            if orbit[h] == orbit[start]: out.append((''.join(path), h))
            return
        for c in 'pbs':
            r = rowset(h, c)
            if len(r) == 14 and not r & have: path.append(c); go(lead(h, c)[-1], have | r); path.pop()
    go(start, frozenset()); return out
def inverse(g): return ''.join(str(g.index(str(i)) + 1) for i in range(1, 8))
def between(a, b): return rename(b, inverse(a))                        # the relabelling g with g a = b
if __name__ == '__main__':
    start = sys.argv[1] if len(sys.argv) > 1 else '1234567'; into = {lead(h, 'b')[-1]: h for h in heads}; best = search(start); print('blocks from', start, ':', len(best))
    for calls, end in best:
        hs = [start]
        for c in calls: hs.append(lead(hs[-1], c)[-1])
        place = {orbit[h]: i for i, h in enumerate(hs[:-1])}; e = between(start, end); same = []; other = []
        for i, c in enumerate(calls):
            if c == 'p': continue
            z = into[lead(hs[i], 's')[-1]]; j = place.get(orbit[z])
            if j is None or calls[j] != c: continue
            (same if i == j else other).append((i + 1, j + 1, between(hs[j], z)))
        size = len(group([e] + [c for _, _, c in same])); both = len(group([e] + [c for _, _, c in same + other])); print(calls, 'part end', e, '| same place:', same, 'reach', size, '| all:', len(same) + len(other), 'reach', both)
