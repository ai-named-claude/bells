"""eleven.py kind12-order5.ans kind12-order3.ans [DIR] : takes the two solutions of kind 12 (one with a renaming of order 5, one of order 3), turns the 120 rows
with bell 7 in sixths by all 60 even renamings that keep the omitted pentagon system, and counts the versions. Then writes two formulas
that assume no table, only that the five pairings of the system are absent:
DIR/same.cnf     one of the rows on which all versions agree is missing (the 60 renamings move each of these rows to each other, so one is enough)
DIR/other.cnf    the 120 rows are none of the versions found"""
import sys
from collections import Counter
from ten import *
M = kinds()[12][0]; assert M in SYSTEMS; H = [r + (7,) for r in EVEN6 if rename(r, M) == M]; assert len(H) == 60
def turn(r, S): return frozenset(tuple(r[x - 1] for x in p) for p in S)
if __name__ == '__main__':
    V = []
    for f in sys.argv[1:3]:
        S = read(f); ring(S); R = frozenset(p for p in S if p[5] == 7); assert len(R) == 120; o = {turn(r, R) for r in H}; print(f, len(o), 'versions'); V.append(o)
    A = V[0] | V[1]; same = frozenset.intersection(*A); print(len(A), 'versions together, they agree on', len(same), 'rows')
    print('common rows of two versions:', dict(Counter(len(a & b) for a in A for b in A if a != b)))
    x = min(same); assert len({turn(r, [x]) for r in H}) == 60 and {tuple(r[y - 1] for y in x) for r in H} == set(same)
    if len(sys.argv) < 4: sys.exit()
    C = formula(M, all_there=False); write(C + [[-NUM[x]]], sys.argv[3] + '/same.cnf')
    write(C + [[-NUM[p] for p in sorted(v - same)] for v in A], sys.argv[3] + '/other.cnf')
