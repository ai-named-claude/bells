"""A second ringing, written new and from the definitions only: permutations as tuples of positions, no strings, no code of ring.py. By Claude, an AI. CC0."""
import re, sys
t = open(sys.argv[1]).read(); E, S = re.search(r'ERIN (\S+)', t)[1], re.search(r'STEDMAN (\S+)', t)[1]
# changes on seven places as position maps: new[i] = old[m[i]]
TH = {'1st': (0, 2, 1, 4, 3, 6, 5), '3rd': (1, 0, 2, 4, 3, 6, 5), 'P': (1, 0, 3, 2, 5, 4, 6), 'B': (1, 0, 3, 2, 4, 6, 5), 'S': (1, 0, 3, 2, 4, 5, 6)}
def ap(r, m): return tuple(r[i] for i in m)
SLOW, QUICK = ['3rd', '1st'] * 3, ['1st', '3rd'] * 3
PARTS = 420 // len(E); assert len(E) == len(S) and PARTS * len(E) == 420
row = tuple(range(1, 8)); seen = {row: 0}; seq = [row]; ends = []; calls = []
start_slow = re.search(r'\d{7} ([qs])', t)[1] == 's'
for half, w in (('E', E), ('S', S)):
    for part in range(PARTS):
        for i, c in enumerate(w):
            slow = half == 'E' or (i % 2 == 0) == start_slow
            for m in (SLOW if slow else QUICK)[:5]: row = ap(row, TH[m]); seq.append(row)
            if c.islower(): c = c.upper() if part == PARTS - 1 else {'b': 'S', 's': 'B'}[c]
            calls.append((half, c)); row = ap(row, TH[c]); seq.append(row)
        ends.append(''.join(map(str, row)))
assert seq[-1] == (1, 2, 3, 4, 5, 6, 7); body = seq[:-1]
print(len(body), 'rows, different', len(set(body)), '| rows of the Erin half', len(set(body[:2520])), 'Stedman half', len(set(body[2520:])), '| halfway', ''.join(map(str, body[2520])))
print('part ends', ends)
from collections import Counter
print(Counter(calls)); print('each change moves a bell one place at most:', all(max(abs(a.index(b) - c.index(b)) for b in range(1, 8)) <= 1 for a, c in zip(seq, seq[1:])))
