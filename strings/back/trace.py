"""trace.py : a drawn pattern -> the lines that tree.cpp compares.
   A pattern is written down as the way along its string: points "x,y" of the picture (y grows downwards) and corners "TL+" (top, middle or bottom loop of the left or right hand, + the outer, - the inner of two loops, nothing if there is only one).
   crossings(p) lists the places where the string crosses itself; the reader says for each which piece lies on top.
   lines(p, over) gives the pattern in all positions in which it can lie on the table: as drawn, turned by half a turn, turned over (two ways), and the four mirror images; with two loops on a finger both can be the upper one."""
import itertools, json, sys
HAND = {'L': 0, 'R': 1}
def parse(text):
    ways, cur, corners = [], [], []
    for w in text.split():
        if w[0] in 'TMB' and w[1] in 'LR': corners.append((w[:2], w[2:] or '.')); ways.append(cur); cur = []
        else: x, y = w.split(','); cur.append((float(x), -float(y)))
    assert ways[0] == [] and not cur, 'begin and end with a corner'; assert corners[0] == corners[-1], 'the way must come back to its first corner'
    return corners, ways[1:]                                         # ways[i] runs from corners[i] to corners[i+1]
def crossings(p):
    c, ways = p; seg = [(i, k, w[k], w[k+1]) for i, w in enumerate(ways) for k in range(len(w)-1)]; out = []
    for a, b in itertools.combinations(seg, 2):
        if a[0] == b[0] and abs(a[1]-b[1]) < 2: continue
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a[2], a[3], b[2], b[3]; d = (x2-x1)*(y4-y3)-(y2-y1)*(x4-x3)
        if abs(d) < 1e-9: continue
        s = ((x3-x1)*(y4-y3)-(y3-y1)*(x4-x3))/d; t = ((x3-x1)*(y2-y1)-(y3-y1)*(x2-x1))/d
        if 0 <= s < 1 and 0 <= t < 1: out.append(dict(x=x1+s*(x2-x1), y=y1+s*(y2-y1), a=(a[0], a[1]+s), b=(b[0], b[1]+t), u=(x2-x1, y2-y1), v=(x4-x3, y4-y3)))
    return sorted(out, key=lambda c: (round(c['x']/40), -c['y']))
def lean(v):
    x, y = v; return '-' if abs(y) < .4*abs(x) else '|' if abs(x) < .4*abs(y) else '/' if x*y > 0 else '\\'
def show(p): return [f"{i}: at {c['x']:.0f},{-c['y']:.0f}  a = way {c['a'][0]} {p[0][c['a'][0]][0]}-{p[0][c['a'][0]+1][0]} {lean(c['u'])}   b = way {c['b'][0]} {p[0][c['b'][0]][0]}-{p[0][c['b'][0]+1][0]} {lean(c['v'])}" for i, c in enumerate(crossings(p))]
def lines(p, over, mirror=True):
    """over: a string with one letter for every crossing in the order of crossings(): a or b lies on top"""
    corners, ways = p; X = crossings(p); assert len(over) == len(X), (len(over), len(X)); out = []; L = len(ways)
    two = [q for q in dict.fromkeys(c for c, _ in corners[:-1]) if len([1 for c, _ in corners[:-1] if c == q]) > 1]
    for name, sx, sy, fl in [('as drawn', 1, 1, 0), ('half turn', -1, -1, 0), ('turned over left-right', -1, 1, 1), ('turned over top-bottom', 1, -1, 1), ('mirror left-right', -1, 1, 0), ('mirror top-bottom', 1, -1, 0), ('mirror below', 1, 1, 1), ('mirror below half turn', -1, -1, 1)][:8 if mirror else 4]:
        for hi in itertools.product('+-', repeat=len(two)):          # which loop of a pair is the upper one: the outer or the inner
            ev = []                                                    # (way, place, token)
            for k, c in enumerate(X):
                aon = (over[k] == 'a') != bool(fl); cr = (c['u'][0]*c['v'][1]-c['u'][1]*c['v'][0])*sx*sy; s = '+' if (cr if aon else -cr) > 0 else '-'
                ev += [(*c['a'], ('o' if aon else 'u')+str(k)+s), (*c['b'], ('u' if aon else 'o')+str(k)+s)]
            k = len(X); at = {}
            for i, (q, lv) in enumerate(corners[1:]):                  # arrival after way i, leaving on way i+1
                y0, y1 = ways[i][-1][1]*sy, ways[(i+1) % L][0][1]*sy; up = y1 > y0; h = (q[1] == 'R') != (sx < 0); f = 2 if q[0] == 'M' else 5 if (q[0] == 'T') != (sy < 0) else 1
                top = 0 if lv == '.' else int(lv == hi[two.index(q)]); s0 = 256+20*h+(f-1)*4+2*top; ev.append((i, 1e6, f"e{s0+(not up)}>{s0+up}")); at[q, lv] = (i, up, h)
            for q, w in zip(two, hi):
                if w == '+': continue                                  # the inner one is the upper one: it crosses over the other on both sides before it reaches the finger
                (io, uo, h), (ii, ui, _) = at[q, '+'], at[q, '-']
                for side in (0, 1):                                    # 0 near, 1 far
                    s = '+' if (1 if h else -1)*(1 if side == 0 else -1)*(1 if uo == ui else -1) > 0 else '-'
                    for i, u, t in ((io, uo, 'u'), (ii, ui, 'o')): arrive = u == (side == 0); ev.append((i, 1e5, t+str(k)+s) if arrive else ((i+1) % L, -1, t+str(k)+s))
                    k += 1
            ev.sort(key=lambda e: e[:2]); out.append((name+(' '+''.join(hi) if two else ''), ' '.join(e[2] for e in ev)))
    return out
