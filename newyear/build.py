#!/usr/bin/env python3
"""build.py : page.html + tower.js + touches.txt -> index.html. touches.txt: the pair that the page rings, and below it, marked 'few', a 2027 with few calls."""
import os
H = os.path.dirname(os.path.abspath(__file__)) + '/'
T = {}
for l in open(H + 'touches.txt'):
    w = l.split()
    if len(w) == 3 and w[0].isdigit(): T[w[0]] = (int(w[1]), w[2])
    elif len(w) == 4 and w[0] == 'few': T['few'] = (int(w[2]), w[3])
assert set(T) == {'2026', '2027', 'few'}
six = ('slow', 'quick'); groups = lambda c: ' '.join(c[i:i+10] for i in range(0, len(c), 10)); f = T['few'][1]
js = open(H + 'tower.js', encoding='utf-8').read()
for a, b in (('KINDA', T['2026'][0]), ("CALLSA", T['2026'][1]), ('KINDB', T['2027'][0]), ('CALLSB', T['2027'][1])): assert js.count(a) == 1; js = js.replace(a, str(b))
t = open(H + 'page.html', encoding='utf-8').read()
for a, b in (('KINDSIX', six[T['2027'][0]]), ('CALLTEXT', '2026: ' + groups(T['2026'][1]) + '\n\n2027: ' + groups(T['2027'][1])), ('FEWCALLS', len(f) - f.count('p')), ('BOBS', f.count('b')), ('SINGLES', '1 single' if f.count('s') == 1 else str(f.count('s')) + ' singles'), ('FEWKIND', six[T['few'][0]]), ('FEWTEXT', groups(f)), ('SCRIPT', js)):
    assert t.count(a) == 1, a; t = t.replace(a, str(b))
open(H + 'index.html', 'w', encoding='utf-8').write(t); print('index.html', len(t))
