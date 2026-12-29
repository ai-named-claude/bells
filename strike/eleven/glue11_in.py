"""glue11_in.py ONE THREE PAIRS OUT : input for glue11.cpp. ONE: an arrangement on nine bells in one block, THREE: one in several (files of nine.py). PAIRS = "9,10 7,8": the courses that ring THREE."""
import sys
from arrange import step
from join9 import PATTERN
view = lambda R: (R[6], R[5], R[4], R[3], R[2], R[1], R[0], R[7], R[8])
def load(f):
    L = open(f).read().split('\n'); out = []
    for b in range(int(L[0])): out.append((tuple(map(int, L[3*b+1].split())), list(map(int, L[3*b+2].split())), list(map(int, L[3*b+3].split()))))
    return out
def sites(A):
    """all quiet stretches of an arrangement: (row at the entry, block, place)"""
    out = []
    for b, (r, ch, marks) in enumerate(A):
        M = set(marks)
        for i, m in enumerate(ch):
            if i in M: out.append((r, b, i))
            r = step(r, m)
        assert r == A[b][0]
    return out
if __name__ == '__main__':
    K = [load(f) for f in sys.argv[1:3]]; assert len(K[0]) == 1
    with open(sys.argv[4], 'w') as o:
        print(2, file=o)
        for A in K:
            S = sites(A); print(len(S), len(A), file=o); assert {b for r, b, i in S} == set(range(len(A)))
            for r, b, i in S: print(*view(r), b, file=o)
        P = [tuple(map(int, x.split(','))) for x in sys.argv[3].split()]; print(len(P), file=o)
        for p in P: print(*p, 1, file=o)
        print(len(PATTERN), file=o)
        for p in PATTERN:
            for q, nm in p.items(): print(*sorted(q), *nm, file=o)
