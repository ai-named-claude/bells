"""two_swaps.py : peals of Erin Triples with plain, bobs and exactly two irregular changes, each a single swap of two neighbours at a six end.
In all 18 pairs that the equations allow (two_changes.cpp) the first swap leads to the joint the second one left, and the other way round. So such a peal is a complete set in two
blocks, cut at two joints and joined crosswise. Takes the settings of kind 6 with two blocks, tries every pair of cuts, and rings one peal for each pair of swaps from the place notation."""
import re, os, random, collections, sys
from longwalk import after, change, Q, call, loops
def end(s):
    for p in (3, 1, 3, 1, 3): s = change(s, p)
    return s
def swap(r, k): return r[:k-1] + r[k] + r[k-1] + r[k+1:]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400; g = random.Random(1); found = collections.Counter(); example = {}; settings = 0; tried = 0
while settings < N:
    c = dict(call); tried += 1
    for q in Q:
        if g.random() < .5:
            for s in q: c[s] = 'p' if c[s] == 'b' else 'b'
    n, lab = loops(c)
    if n != 2: continue
    settings += 1; to = {s: after(s, c[s]) for s in c}; back = {t: s for s, t in to.items()}
    for s in c:
        for k in range(1, 7):
            t = swap(end(s), k)                       # s goes to t by swap k; then the one that went to t has to go where s went, by a swap as well
            if t not in back or lab[t] == lab[s]: continue
            u = back[t]
            for j in range(1, 7):
                if swap(end(u), j) == to[s]:
                    x = (k, j); found[tuple(sorted(x))] += 1
                    if tuple(sorted(x)) not in example: example[tuple(sorted(x))] = (dict(c), s, k, u, j)
print('settings with two blocks', settings, 'of', tried, 'tried; pairs of cuts by the places swapped:', {f'{a}{a+1} and {b}{b+1}': m for (a, b), m in sorted(found.items())})
for (a, b), (c, s, k, u, j) in sorted(example.items()):
    r = x = s; seen = []; irregular = 0
    while True:
        for p in (3, 1, 3, 1, 3): seen.append(r); r = change(r, p)
        seen.append(r)
        if x == s: r = swap(r, k); irregular += 1
        elif x == u: r = swap(r, j); irregular += 1
        else: r = change(r, 7 if c[x] == 'p' else 5)
        x = r
        if r == s: break
    assert len(seen) == len(set(seen)) == 5040 and irregular == 2
    print(f'swaps {a}{a+1} and {b}{b+1}: rung, 5040 different rows, round, two irregular changes')
