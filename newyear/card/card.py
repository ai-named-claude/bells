#!/usr/bin/env python3
"""card.py OUT.html [SIZE] : the New Year's night of the tower as a clock. One turn of the spiral is an hour, twelve is at the top. Each of the seven bells is a line; the lines cross where the bells change places.
Inside the old year, 2026 changes, muffled, so in moonlight; at the top the twelve strokes; then the new year, 2027 changes, in colours. Times and rows are those of tower.js."""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); from check import ring
size = int(sys.argv[2]) if len(sys.argv) > 2 else 1600
T = {}
for l in open(os.path.dirname(H) + '/touches.txt'):
    w = l.split()
    if w and w[0] in ('2026', '2027'): T[int(w[0])] = ring(int(w[0]), int(w[1]), w[2])
assert [len(T[y]) for y in (2026, 2027)] == [2027, 2028]
ROW = 60 / 28; ROUNDS = '1234567'
old = [ROUNDS] * 9 + T[2026] + [ROUNDS] * 6; new = [ROUNDS] * 9 + T[2027] + [ROUNDS] * 5          # ten rounds before (rounds itself is the first entry of ring), then rounds after, as in tower.js
start = {'old': -20 - len(old) * ROW, 'new': 48}
C = size / 2; LANE = size * .0097; PITCH = size * .0915; R0 = size * .347                       # R0: the middle of the band at midnight
def at(t, place):                                               # t seconds from midnight; the band goes outwards by PITCH each hour
    a = 2 * math.pi * t / 3600; r = R0 + PITCH * t / 3600 + (place - 3) * LANE
    return C + r * math.sin(a), C - r * math.cos(a)
def line(rows, t0, bell):
    p = [at(t0 + i * ROW, r.index(bell)) for i, r in enumerate(rows)]
    return 'M' + 'L'.join('%.2f %.2f' % q for q in p)
NIGHT = ['#8fa3c8', '#7f93ba', '#7186ae', '#6479a1', '#596d94', '#4f6288', '#c3cfe6']
DAY = ['#ffd75e', '#ff9f45', '#ff6f61', '#f0569b', '#a86bf0', '#4f9dff', '#3fd6b4']
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{size * .0194:.1f} {-size * .023:.1f} {size} {size}"><rect x="-10%" y="-10%" width="120%" height="120%" fill="#0b1022"/>']
for b in '7654321': o.append(f'<path d="{line(old, start["old"], b)}" fill="none" stroke="{NIGHT[int(b) - 1]}" stroke-width="{size * .0011:.2f}" stroke-linejoin="round" opacity=".85"/>')
for b in '7654321': o.append(f'<path d="{line(new, start["new"], b)}" fill="none" stroke="{DAY[int(b) - 1]}" stroke-width="{size * .0013:.2f}" stroke-linejoin="round"/>')
# the clock: sixty minutes, the fives longer
for m in range(60):
    a = math.pi * m / 30; r1 = size * .196; r2 = size * (.180 if m % 5 == 0 else .190)
    o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="#dfe6f5" stroke-width="%.2f" stroke-linecap="round" opacity="%s"/>' % (C + r1 * math.sin(a), C - r1 * math.cos(a), C + r2 * math.sin(a), C - r2 * math.cos(a), size * (.0022 if m % 5 == 0 else .0011), .75 if m % 5 == 0 else .4))
# midnight: twelve strokes from 0 to 33 seconds, a star with twelve rays in the gap
x, y = at(14, 3)
for k in range(12):
    a = math.pi * k / 6; r = size * (.021 if k % 3 == 0 else .014)
    o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="#ffe9a8" stroke-width="%.2f" stroke-linecap="round"/>' % (x + size * .004 * math.sin(a), y - size * .004 * math.cos(a), x + r * math.sin(a), y - r * math.cos(a), size * .0016))
o.append(f'<text x="{C}" y="{C + size * .022:.1f}" text-anchor="middle" font-family="DejaVu Serif, Georgia, serif" font-size="{size * .092:.1f}" letter-spacing="{size * .004:.1f}" fill="#fff4d6">2027</text>')
o.append(f'<text x="{C}" y="{C + size * .068:.1f}" text-anchor="middle" font-family="DejaVu Serif, Georgia, serif" font-size="{size * .0235:.1f}" letter-spacing="{size * .0018:.1f}" fill="#c3cfe6">happy new year</text>')
o.append('</svg>'); open(sys.argv[1], 'w').write('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#0b1022}svg{display:block}</style>' + ''.join(o))
