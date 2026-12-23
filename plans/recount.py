"""recount.py FILE : counts the complete parts of a plan once more, from its group alone (the elements are worked out from the plan's part ends here again), with sets of rows instead of numbers.
Every block is met once from each of its leads, so the number of blocks is the number of finds from all starts, divided by the leads of a part."""
import itertools, sys
from join import group, lead, rename
def count(gens):
    G = group(gens); L = 360 // len(G); heads = ['1' + ''.join(p) for p in itertools.permutations('234567')]; low = {}
    def rep(r):
        if r not in low:
            m = min(rename(g, r) for g in G)
            for g in G: low[rename(g, r)] = m
        return low[r]
    arcs = {}
    for h in sorted({rep(h) for h in heads}):
        arcs[h] = []
        for c in 'pbs':
            rows = lead(h, c); s = {rep(r) for r in [h] + rows[:-1]}
            if len(s) == 14: arcs[h].append((rep(rows[-1]), s))
    total = 0
    for start in arcs:
        def go(h, have, n):
            if n == L: return h == start
            return sum(go(t, have | s, n + 1) for t, s in arcs[h] if not s & have)
        total += go(start, frozenset(), 0)
    assert total % L == 0; return len(G), L, total // L
PLANS = {'018.23': ['1342567', '1234675', '1324567'], '018.24': ['1342567', '1234675', '1324657'], '020.25': ['1345627', '1524637'], '024.26': ['1342567', '1324567', '1354267'], '024.27': ['1342567', '1324576', '1354267'], '024.28': None,
         '036.29': ['1342567', '1324567', '1234675', '1234657'], '036.30': ['1342567', '1234675', '1567243'], '060.31': ['1345627', '1342567'], '120.33': ['1345627', '1324567']}
if __name__ == '__main__':
    k = sys.argv[1]; print(k, *count(PLANS[k]), flush=True)
