#!/usr/bin/env python3
"""toset.py SYSTEM TOUCHES > SETS : touches as ring.py reads them, turned into lines of touch.cpp ("changes 0 way way ...")"""
import sys; sys.path.insert(0, sys.path[0]); from flat import change, IN
f = open(sys.argv[1]); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; f = f.read().split('\n')[ne:]; NO = {}; first = {}; six = {}; out = {}
for i in range(10080): r, k = f[i].split(); NO[r, int(k)] = i
way = {}
for i, w in enumerate(W):
    first.setdefault(w[0], i); way[frozenset(w[1:3]) if w[1] >= 0 else ('out', w[0])] = i
def end(r, k): return NO[r, int(k)]
for l in open(sys.argv[2]):
    n, k, a, calls = l.split(); n, quick, a = int(n), k == '1', int(a); st = [None] * nq; r = '1234567'; six_ = IN['q' if quick else 's']
    for c in six_[a:]: r = change(r, c)
    begin = end(r, quick); r_left = n - (5 - a)
    for i, c in enumerate(calls):
        r = change(r, {'p': '7', 'b': '5', 's': '567'}[c]); quick = not quick; e = end(r, quick); r_left -= 1
        if i == len(calls) - 1: break
        for x in IN['q' if quick else 's']: r = change(r, x)
        r_left -= 5; w = way[frozenset((e, end(r, quick)))]; assert st[W[w][0]] is None; st[W[w][0]] = w - first[W[w][0]]
    x = r
    for t in IN['q' if quick else 's'][:r_left]: x = change(x, t)
    assert x == '1234567' and 0 <= r_left < 6, (n, x, r_left); h = {begin, e}
    if len(h) == 1: h = {begin, 10080 if f[10080].split()[1] == str(int(quick)) else 10081}
    w = way[frozenset(h)]; assert W[w][0] == 0; st[0] = w - first[0]
    for q in range(nq):
        if st[q] is None: st[q] = way['out', q] - first[q]
    assert sum(W[first[q] + st[q]][3] for q in range(nq)) == n, n; print(n, 0, *st)
