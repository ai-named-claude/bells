#!/usr/bin/env python3
"""The 41 regular Surprise Minor methods as butterflies: every plain course (120 changes) bent into a ring, the lead end of
the pivot bell at the top (2nds place) or at the bottom (6ths place). Angle = time, distance from the middle = place in the row. Thick line = pivot bell.
usage: draw.py OUT.svg [NAME ...]     without names: all 41, and Plain Bob Minor"""
import math, sys, html
import methods as M

COL = {'Norwich': '#1f5fbf', 'Cambridge': '#b3541e', 'Carlisle': '#2f7d4f', 'London': '#7a3b8f', '': '#444444'}
PAPER, THIN, INK = '#fbf6ea', '#cfc8b6', '#3a352b'
BOB = ['', '16', '', '16', '', '16', '', '16', '', '16', '', '12']

def smooth(pts):
    n = len(pts); d = 'M%.2f %.2f' % pts[0]
    for i in range(n):
        p0, p1, p2, p3 = (pts[(i+k-1) % n] for k in range(4))
        d += 'C%.2f %.2f %.2f %.2f %.2f %.2f' % (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6,
                                                p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6, *p2)
    return d+'Z'

def places(lead):
    rs = M.course(lead)[:-1]
    return {b: [r.index(b) for r in rs] for b in range(1, 7)}

def pivot(lead, pos):
    """the bell whose line is its own mirror image about the lead end; found by looking, not assumed"""
    m = len(pos[1])
    good = [b for b in range(2, 7) if all(pos[b][-1-k] == pos[b][k] for k in range(m))]
    assert len(good) == 1, good
    return good[0]

def butterfly(lead, cx, cy, R, colour, r0=.24, W=.046, w=.011):
    pos = places(lead); m = len(pos[1]); p = pivot(lead, pos); out = []
    def curve(b):
        pts = []
        for i, q in enumerate(pos[b]):
            a = 2*math.pi*(i+.5)/m + (-1 if lead[-1] == '12' else 1)*math.pi/2; r = R*(r0+(1-r0)*q/5)
            pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
        return smooth(pts)
    for b in range(1, 7):
        if b != p:
            out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f"/>' % (curve(b), THIN, w*R))
    c = curve(p)
    out.append('<path d="%s" fill="%s" fill-opacity=".10" stroke="none"/>' % (c, colour))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>' % (c, PAPER, (W+.03)*R))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>' % (c, colour, W*R))
    return out, p

def short(lead):
    """the usual way to write it: half a lead, then the lead end; x for the cross change"""
    s = ''.join('x' if not c else c+'.' for c in lead[:len(lead)//2])
    return s.replace('.x', 'x').rstrip('.')+' '+lead[-1]

def main(out, names):
    lib = M.load(); todo = []
    for n in names or sorted(M.TABLE):
        todo.append((n, lib[n.replace(' ', '').lower()], M.TABLE[n][2]))
    if not names: todo.insert(0, ('Plain Bob', BOB, ''))
    cols = 6 if not names else min(4, len(todo)); cell = 200; lab = 34; top = 120 if not names else 10
    rows = -(-len(todo)//cols); W = cols*cell+60; H = top+rows*(cell+lab)+(60 if not names else 10)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="serif">' % (W, H, W, H),
         '<rect width="100%%" height="100%%" fill="%s"/>' % PAPER]
    def text(x, y, s, size, extra=''):
        o.append('<text x="%.1f" y="%.1f" font-size="%.1f" fill="%s" text-anchor="middle" %s>%s</text>' % (x, y, size, INK, extra, html.escape(s)))
    if not names:
        text(W/2, 52, 'Forty-one Surprises and a Plain Bob', 32)
        text(W/2, 82, 'Six bells ring a method until it comes round. Bend the time into a ring, follow one bell, and there is a butterfly.', 15, 'font-style="italic"')
    pivots = {}
    for k, (n, lead, above) in enumerate(todo):
        x = 30+cell*(k % cols+.5); y = top+(cell+lab)*(k//cols)+cell/2
        paths, p = butterfly(lead, x, y, cell*.45, COL[above]); o += paths; pivots.setdefault((lead[-1], p), []).append(n)
        text(x, y+cell/2+10, n, 14)
        text(x, y+cell/2+23, short(lead), 7.6)
    if not names:
        y = H-30
        spans = ''.join('<tspan font-weight="bold" fill="%s">%s</tspan>%s' % (COL[c], c, t) for c, t in
                        (('Norwich', ', '), ('Cambridge', ', '), ('Carlisle', ' or '), ('London', '.')))
        o.append('<text x="%.1f" y="%.1f" font-size="13" fill="%s" text-anchor="middle">Colour: above the treble, on the outer part of the wings, a method works like %s</text>' % (W/2, y, INK, spans))
    open(out, 'w').write('\n'.join(o+['</svg>']))
    print(len(todo), 'drawn;', {k: len(v) for k, v in pivots.items()})

if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
