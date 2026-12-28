"""picture.py : bridges.svg, the 20 triples of six bells and the 90 divisions of MUG Minor as bridges between them; the ten that the touch of 640 rows leaves out are drawn thick."""
import itertools, math
from ring import SWAPS, END, step
first = [t for t in ('123', '124', '125', '126', '136', '135', '134', '145', '146', '156')]; T = first+[''.join(x for x in '123456' if x not in t) for t in first]        # opposite: the other three bells
W = 760; R = 300; pos = {t: (W/2+R*math.sin(2*math.pi*i/20), W/2-R*math.cos(2*math.pi*i/20)) for i, t in enumerate(T)}; assert len(pos) == 20
pairs = [(s, t) for s, t in itertools.combinations(T, 2) if len(set(s) & set(t)) == 2]; assert len(pairs) == 90
text = next(l.split()[3] for l in open('touches.txt') if l.startswith('640 ')); row = '123456'; used = set()
for c in text:
    a = ''.join(sorted(row[:3]))
    for pn in ('34', '12', '34', '-', '34', '12', '34', END[c]): row = step(row, pn)
    used.add(frozenset((a, ''.join(sorted(row[:3])))))
left = [p for p in pairs if frozenset(p) not in used]; assert len(used) == 80 and len(left) == 10 and len({t for p in left for t in p}) == 20
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {W}" font-family="Helvetica, Arial, sans-serif"><title>Twenty triples of bells and ninety bridges</title><rect width="{W}" height="{W}" fill="#fcfcfb"/>']
def line(p, s):
    (x, y), (u, v) = pos[p[0]], pos[p[1]]; d = abs(T.index(p[0])-T.index(p[1])); mx, my = (x+u)/2-W/2, (y+v)/2-W/2
    bend = 1.32 if min(d, 20-d) == 2 else 1                                  # neighbours but one: a bow outside, so that it does not run behind the circle between them
    return f'<path d="M{x:.1f} {y:.1f}Q{W/2+mx*bend:.1f} {W/2+my*bend:.1f} {u:.1f} {v:.1f}" fill="none" {s}/>'
o += [line(p, 'stroke="#5b7c99" stroke-width="1.3" stroke-opacity="0.55"') for p in pairs if p not in left]+[line(p, 'stroke="#c8541c" stroke-width="5" stroke-linecap="round"') for p in left]
for t, (x, y) in pos.items(): o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="25" fill="#ffffff" stroke="#22303c" stroke-width="1.6"/><text x="{x:.1f}" y="{y+6:.1f}" font-size="18" fill="#22303c" text-anchor="middle">{t}</text>')
open('bridges.svg', 'w').write('\n'.join(o)+'\n</svg>\n'); print('left out:', ', '.join('-'.join(p) for p in left))
