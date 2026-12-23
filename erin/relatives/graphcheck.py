"""graphcheck.py : the game LLL / RR on the dodecahedron, without any group: a graph drawn in the plane, left and right taken from the drawing. Counts closed tours that stop in each of the 20 towns once; Hamilton's own game (L / R, 30 circuits known) as a control."""
import math, itertools, collections
# the dodecahedron in the plane: outer pentagon a0..a4, b0..b4 behind it, c0..c4, inner pentagon d0..d4
pos = {}
for i in range(5):
    w = math.pi / 2 + 2 * math.pi * i / 5
    for n, r, s in (('a', 4, 0), ('b', 3, 0), ('c', 2.4, math.pi / 5), ('d', 1.2, math.pi / 5)): pos[n + str(i)] = (r * math.cos(w + s), r * math.sin(w + s))
E = [e for i in range(5) for e in ((f'a{i}', f'a{(i+1)%5}'), (f'a{i}', f'b{i}'), (f'b{i}', f'c{i}'), (f'b{i}', f'c{(i-1)%5}'), (f'c{i}', f'd{i}'), (f'd{i}', f'd{(i+1)%5}'))]
N = collections.defaultdict(list)
for a, b in E: N[a].append(b); N[b].append(a)
assert len(E) == 30 and all(len(v) == 3 for v in N.values())
def turn(a, b):
    """came from a to b: (left, right)"""
    ax, ay = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]; w0 = math.atan2(ay, ax)
    o = sorted(((math.atan2(pos[c][1] - pos[b][1], pos[c][0] - pos[b][0]) - w0) % (2 * math.pi), c) for c in N[b] if c != a); return o[1][1], o[0][1]   # looking from b back to a and turning against the clock, the right hand road comes first
def move(s, w):
    for x in w: a, b = s; s = (b, turn(a, b)[x == 'R'])
    return s
def tours(p, b, s0=('b0', 'a0')):
    out, path = [], []
    def go(s, seen):
        if len(path) == 20:
            if s == s0: out.append(''.join(path))
            return
        if s[1] in seen: return
        for c, w in (('p', p), ('b', b)): path.append(c); go(move(s, w), seen | {s[1]}); path.pop()
    go(s0, frozenset()); return out
if __name__ == '__main__':
    for k in range(5): assert move(('a0', 'a1'), 'L' * 5) == ('a0', 'a1') and move(('b0', 'a0'), 'R' * 5) == ('b0', 'a0')                      # five times left goes round a pentagon
    canon = lambda w: min(w[i:] + w[:i] for i in range(len(w)))
    for name, p, b in (('Hamilton', 'L', 'R'), ('LLL or RR', 'LLL', 'RR'), ('LL or RR', 'LL', 'RR'), ('LL or RRR', 'LL', 'RRR'), ('LLL or RRR', 'LLL', 'RRR')):
        t = tours(p, b); print(name, len(t), 'tours from one start, round words', sorted({canon(x) for x in t}))
