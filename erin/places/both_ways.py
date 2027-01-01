"""The rule for a conductor when a block may begin with an odd row as well: which blocks does one picture give, and in how many ways do they make up the whole extent?
python3 both_ways.py"""
from itertools import permutations, combinations
from collections import Counter
import nim
PIC = {frozenset(l) for l in ((1, 2, 3), (1, 4, 5), (1, 6, 7), (2, 4, 6), (2, 5, 7), (3, 4, 7), (3, 5, 6))}; odd = lambda q: sum(a > b for a, b in combinations(q, 2)) % 2
call = lambda r: 5 if frozenset((r[0], r[3], r[6])) in PIC else 7; to = lambda r: nim.change(nim.six(r)[-1], call(r)); name = lambda r: frozenset(nim.six(r)); R = list(permutations(range(1, 8)))
blocks = []                                                       # (begins with odd rows?, its sixes, calls)
for p in (0, 1):
    g = {r for r in R if odd(r) == p}
    while (h := {to(r) for r in g}) != g: g = h
    while g:
        s = min(g); w = []; n = []
        while s in g: g.discard(s); n.append(name(s)); w.append("bp"[call(s) == 7]); s = to(s)
        assert len(set(n)) == len(n); blocks.append((p, frozenset(n), min("".join(w[i:] + w[:i]) for i in range(len(w)))))
print("blocks:", dict(Counter((("even", "odd")[p], w) for p, _, w in blocks)))
ALL = sorted({name(r) for r in R}, key=min); by = {s: [b for b in range(len(blocks)) if s in blocks[b][1]] for s in ALL}; assert len(ALL) == 840
found = []; 
def cover(left, chosen):                                          # exact cover, always the six with the fewest blocks left; stops at 200000
    if len(found) >= 200000: return
    if not left: found.append(tuple(chosen)); return
    best = min(left, key=lambda s: sum(blocks[b][1] <= left for b in by[s]))
    for b in by[best]:
        if blocks[b][1] <= left: cover(left - blocks[b][1], chosen + [b])
import sys; sys.setrecursionlimit(5000)
twins = {(i, j) for i in range(len(blocks)) for j in range(i) if blocks[i][1] == blocks[j][1]}; print("pairs of blocks with the same sixes:", len(twins), dict(Counter((blocks[i][2], blocks[j][2]) for i, j in twins)))
# what is left when twins count as one
once = [b for b in range(len(blocks)) if not any(b == i for i, _ in twins)]; by = {s: [b for b in once if s in blocks[b][1]] for s in ALL}; cover(frozenset(ALL), []); print("ways to make the extent, a block and its twin counted as one:", len(found), "| each:", [dict(Counter((("even", "odd")[blocks[b][0]], blocks[b][2]) for b in f)) for f in found[:6]])
