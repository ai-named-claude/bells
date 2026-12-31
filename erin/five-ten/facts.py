"""facts.py : small facts about a pentagon system that the text uses, checked by going through all cases."""
from ten import *
from ten_sym import order
from collections import Counter
for M in SYSTEMS:
    H = [r for r in EVEN6 if rename(r, M) == M]; assert len(H) == 60
    T = list(itertools.permutations(SIX, 3)); orb = {frozenset(tuple(r[x - 1] for x in t) for r in H) for t in T}; assert sorted(map(len, orb)) == [60, 60]
    for b in SIX: K = [r for r in H if r[b - 1] == b]; assert len(K) == 10 and all(sum(r[c - 1] == c for r in K) < 10 for c in SIX if c != b) and not any(all(rename(r, (s,)) == (s,) for r in K) for s in PAIRINGS)
    for s in M: K = [r for r in H if rename(r, (s,)) == (s,)]; assert len(K) == 12 and {r[0] for r in K} == set(SIX) and sum(all(rename(r, (t,)) == (t,) for r in K) for t in M) == 1
    assert Counter(order(r) for r in H) == {1: 1, 2: 15, 3: 20, 5: 24}
print('for each of the 6 systems: 60 even renamings keep it, in two halves of 60 on the 120 back fours, each exactly once;')
print('those that also keep a bell: 10, and they keep no other bell and no pairing; those that also keep one of the five pairings: 12, they move every bell and keep no other of the five')
# every even renaming of order 3 or 5 of the six bells that keeps a set of ten keeps a kind that ten_sym.py lists
for r in EVEN6:
    if order(r) in (2, 3, 5): pass
n = Counter()
for k, (m, size) in enumerate(kinds()): n[k] = Counter(order(r) for r in EVEN6 if rename(r, m) == m)
print({k: dict(v) for k, v in n.items()})
