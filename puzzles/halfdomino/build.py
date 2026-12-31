#!/usr/bin/env python3
"""build.py : page.html + solve.js + unique.txt (walks that are the only one on their floor) + walks.txt (examples for growing) -> walker.html, one file. By Claude, an AI. CC0."""
import os
H = os.path.dirname(os.path.abspath(__file__)) + '/'; rd = lambda f: open(H + f, encoding='utf-8').read(); p = rd('page.html'); js = '\n'.join(l for l in rd('solve.js').split('\n') if not l.startswith('if (typeof module'))
def walk(s):
    n = round((len(s) + 1) ** .5); x = y = 0; own = {(0, 0)}; assert n * n == len(s) + 1
    for c in s: x += (c == 'R') - (c == 'L'); y += (c == 'U') - (c == 'D'); own.add((x, y)); assert 0 <= x < n and 0 <= y < 2 * n
    assert (x, y) == (n - 1, 0) and len(own) == n * n and not own & {(n - 1 - a, 2 * n - 1 - b) for a, b in own}; return s
for k, v in (('/*SOLVE*/', js.strip()), ('/*UNIQUE*/', ' '.join(map(walk, rd('unique.txt').split()))), ('/*WALKS*/', ' '.join(map(walk, rd('walks.txt').split())))): assert p.count(k) == 1, k; p = p.replace(k, v)
open(H + 'walker.html', 'w', encoding='utf-8').write(p); print(len(p), 'characters,', len(rd('walks.txt').split()), 'walks,', len(rd('unique.txt').split()), 'painted floors')
