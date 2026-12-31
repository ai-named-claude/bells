"""known.py KINDS60 : control for ten.py. All 60 known kinds of full sets (../kinds60.txt) must satisfy the formula, whatever the bell in sixths and the end;
a set with one start exchanged must not. And with ten pairings or fewer the missing ones are a pentagon system or everything else than one."""
import sys, random
from ten import *
def turned(S): return [last(p) for p in S]      # the rows before the calls: the starts of the same blocks rung backwards
def to7(S, x):
    "an even renaming that makes x the 7"
    r = list(range(1, 8)); r[x - 1], r[6] = 7, x
    if x != 7: i, j = [i for i in range(7) if i not in (x - 1, 6)][:2]; r[i], r[j] = r[j], r[i]
    assert even(r); return [tuple(r[y - 1] for y in p) for p in S]
def holds(C, S):
    on = {NUM[p] for p in S}; return all(any((l > 0) == (abs(l) in on) for l in c) for c in C)
if __name__ == '__main__':
    C = base(); L = [l.split() for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; sets = [[tuple(map(int, w[:7])) for w in l] for l in L]; assert len(sets) == 60 and all(len(set(s)) == 840 for s in sets)
    n = bad = 0; few = {}; rng = random.Random(1)
    for S in sets:
        for R in (S, turned(S)):
            assert all(even(p) for p in R) or not any(even(p) for p in R)
            if not even(R[0]): R = [tuple({1: 2, 2: 1}.get(x, x) for x in p) for p in R]
            assert holds(C, R); n += 1; T = set(R); p = rng.choice(R); T.remove(p); T.add((p[1], p[2], p[0]) + p[3:]); bad += not holds(C, T)
            for x in range(1, 8):
                P = {pairing(p) for p in to7(R, x) if p[5] == 7}; miss = tuple(s for s in PAIRINGS if s not in P)
                if len(P) <= 10: assert len(P) in (5, 10) and (miss in SYSTEMS or tuple(sorted(P)) in SYSTEMS); few[len(P)] = few.get(len(P), 0) + 1
    print(n, 'sets hold,', bad, 'of', n, 'with one start turned are refused; cases with 5 and 10 pairings:', few)
