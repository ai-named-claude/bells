#!/usr/bin/env python3
"""weak_check.py [kinds60.txt] : rings every solution in the file from the place notation and checks it.
Each must have 840 sixes, all 5040 rows once, and each six must lead to another six of the same solution. Then the loops and the bobs are counted
and compared with the number of loops in the comment line above the solution."""
import re, sys

def change(row, place):
    r = list(row); free = [i for i in range(7) if i != place-1]
    for i, j in zip(free[::2], free[1::2]): r[i], r[j] = r[j], r[i]
    return ''.join(r)

def check(entries):
    rows = []; nxt = {}
    for e in entries:
        s, call = e[:7], e[7]; r = s
        for p in (3, 1, 3, 1, 3, {'p': 7, 'b': 5}[call]): rows.append(r); r = change(r, p)
        nxt[s] = r
    if len(entries) != 840 or len(rows) != 5040 or len(set(rows)) != 5040 or set(nxt.values()) != set(nxt): return None
    seen = set(); loops = 0
    for s in nxt:
        if s in seen: continue
        loops += 1
        while s not in seen: seen.add(s); s = nxt[s]
    return loops

def main(path):
    head = ''; good = n = 0
    for line in open(path):
        if line.startswith('#'): head = line; continue
        e = line.split()
        if not e: continue
        n += 1; loops = check(e); said = int(re.search(r'loops (\d+)', head)[1]); good += loops == said
        if loops != said: print('WRONG', head[:40], 'counted', loops)
    print(n, 'solutions,', good, 'correct, with as many loops as stated')
    return n == good

if __name__ == '__main__': sys.exit(not main(sys.argv[1] if len(sys.argv) > 1 else 'kinds60.txt'))
