#!/usr/bin/env python3
"""flat.py OUT : touches of Stedman Triples from rounds to rounds as a system of cut hexagons, without directions, for touch.cpp and tie.cpp.
A six is six rows in a ring (3rd's and 1st's place made in turn). It can be cut in 6 ways, each leaves two ends (row, kind of six), or be left out. The six of rounds has two arms:
from rounds the rows on one side up to the first six-end, and on the other side back to the last one. A call joins two ends of different kinds; ends fall into groups of 12 (two of them have 13).
OUT: line 1: sixes ways ends groups; per way: six end end changes (-1 -1 0: left out); per end: group, place in the group, partners by plain, bob, single; then per end: row and kind (1 quick)"""
import sys
CALL = ('7', '5', '567'); IN = {'q': '13131', 's': '31313'}; other = {'q': 's', 's': 'q'}
def change(row, places):
    row = list(row); i = 1
    while i <= 7:
        if str(i) in places: i += 1
        else: row[i - 1], row[i] = row[i], row[i - 1]; i += 2
    return ''.join(row)
def build():
    num = {}; todo = []; six = {}; ways = []
    def end(r, k):
        if (r, k) not in num: num[r, k] = len(todo); todo.append((r, k))
        return num[r, k]
    end('1234567', 'q'); J = []; seen = set(); i = 0
    while i < len(todo):
        r, k = todo[i]; rows = [r]
        for c in IN[k]: rows.append(change(rows[-1], c))
        q = six.setdefault(min(rows), len(six)); e = end(rows[-1], k)
        if q and (min(i, e), k) not in seen: seen.add((min(i, e), k)); ways.append((q, i, e, 6))
        J.append([end(change(r, c), other[k]) for c in CALL]); i += 1
    assert len(six) == 840 and len(todo) == 10080 and all(i in J[f] for i in range(10080) for f in J[i])
    ways += [(q, -1, -1, 0) for q in range(1, 840)]; R = '1234567'
    def arm(c, a):                                                              # from rounds, first change c, a changes: the end there
        x = R
        for _ in range(a): x = change(x, c); last = c; c = '4'[:0] + ('1' if c == '3' else '3')
        return num[x, 'q' if last == '1' else 's']
    home = [(num[R, 'q'], num[R, 's'], 1)] + [(num[R, k], arm(c, b), 1 + b) for k in 'qs' for c in '13' for b in range(1, 6)] + [(arm('1', a), arm('3', b), 1 + a + b) for a in range(1, 5) for b in range(1, 6 - a)]
    home += [(num[R, 'q'], 10080, 1), (num[R, 's'], 10081, 1)]                 # rounds as the last row of a six and as the first row of one of the same kind: this end is used twice, so it gets a double
    ways += [(0, x, y, n) for x, y, n in home]; ways.sort(key=lambda w: w[0]); g = [-1] * 10080; at = [0] * 10080; ng = 0
    for i in range(10080):
        if g[i] >= 0: continue
        t = [i]; g[i] = ng
        for u in t:
            at[u] = t.index(u)
            for f in J[u]:
                if g[f] < 0: g[f] = ng; t.append(f)
        assert len(t) == 12; ng += 1
    for k in 'qs': e = num[R, k]; todo.append(todo[e]); J.append(J[e]); g.append(g[e]); at.append(12)
    assert g[10080] != g[10081]
    return ways, J, g, at, ng, todo
if __name__ == '__main__':
    ways, J, g, at, ng, todo = build()
    with open(sys.argv[1], 'w') as o:
        print(840, len(ways), len(todo), ng, file=o)
        for w in ways: print(*w, file=o)
        for i in range(len(todo)): print(g[i], at[i], *J[i], file=o)
        for r, k in todo: print(r, int(k == 'q'), file=o)
    print('ways', len(ways), 'of the six of rounds', sum(w[0] == 0 for w in ways), 'groups', ng)
