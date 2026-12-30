#!/usr/bin/env python3
"""build.py : page.html + fold.js + page.js + the two lists -> labyrinths.html"""
import os
H = os.path.dirname(os.path.abspath(__file__)) + '/'; read = lambda f: open(H + f, encoding='utf-8').read()
js = read('fold.js') + read('page.js')
for a, f, n in (('TURNLIST', 'turns-112.txt', 112), ('BOTHLIST', 'two-best.txt', 2)): l = read(f).split(); assert len(l) == n and js.count(a) == 1; js = js.replace(a, ' '.join(l))
t = read('page.html'); assert t.count('SCRIPT') == 1; t = t.replace('SCRIPT', js); open(H + 'labyrinths.html', 'w', encoding='utf-8').write(t); print('labyrinths.html', len(t))
