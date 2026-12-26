"""build.py : candles.html from page.html, with the numbers worked out here: how many times n candles can measure, and which of them only if one is blown out."""
import os
from times import explore
H = os.path.dirname(os.path.abspath(__file__)); known = {8: (473, 623), 9: (1044, 1395), 10: (2284, 3101), 11: (5011, 6835)}      # ropes: OEIS A283075; candles: term.cpp
rows = []; blow = {}
for n in range(1, 8):
    a, b = explore(n, False)[0], explore(n, True)[0]; assert a <= b; rows.append((n, len(a), len(b)))
    if n < 6: blow[n] = sorted(b - a)
rows += [(n, *v) for n, v in known.items()]
t = open(H + '/page.html', encoding='utf-8').read(); assert t.count('/*TABLE*/') == t.count('/*BLOW*/') == 1
t = t.replace('/*TABLE*/', ''.join('<tr><td>%d</td><td>%d</td><td>%d</td></tr>' % r for r in rows)).replace('/*BLOW*/', str(blow))
open(H + '/candles.html', 'w', encoding='utf-8').write(t); print(rows, blow)
