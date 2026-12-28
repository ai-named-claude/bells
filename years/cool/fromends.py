#!/usr/bin/env python3
"""fromends.py SYSTEM FILE... > SETS : sets written by ../shift2.py (the ends of each six) as lines for touch.cpp, tie.cpp and weave.cpp"""
import sys
f = open(sys.argv[1]); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; f = f.read().split('\n')[ne:]; NO = {}; first = {}
for i in range(10080): r, k = f[i].split(); NO[r + 'sq'[int(k)]] = i
for i in (10080, 10081): r, k = f[i].split(); NO[r + 'tT'[int(k)]] = i
way = {}; out = {}
for i, w in enumerate(W):
    first.setdefault(w[0], i)
    if w[1] >= 0: way[frozenset(w[1:3])] = i
    else: out[w[0]] = i
for x in sys.argv[2:]:
    n, *E = open(x).read().split(); st = {}
    for e in E: a, b = e.split('-'); w = way[frozenset((NO[a], NO[b]))]; assert W[w][0] not in st; st[W[w][0]] = w - first[W[w][0]]
    for q in range(nq):
        if q not in st: st[q] = out[q] - first[q]
    assert sum(W[first[q] + st[q]][3] for q in range(nq)) == int(n), n; print(n, 0, *(st[q] for q in range(nq)))
