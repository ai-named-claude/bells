"""combine.py D FILES : pieces (output of pieces.cpp: X, Y and the two ways of one course) -> joins of k courses at a stretch, one swap 7 in every way. A course goes in at its entry, reaches X, swap 7 (with any of 1 3 5) leads to a Y of the next course, and that goes on to its exit. After k courses it closes.
Row = front state (0..3) and five bells 0..4: three and the pair. Prints how many closed rings there are for k = 2..5 and writes the first ones for k = 3 (and 5) as join files (form of join.txt)."""
import sys, re, itertools
from collections import defaultdict, Counter
P3 = [(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]
def table(files):
    T = {}
    for f in files:
        for l in open(f):
            m = re.match(r'X (\d+) Y (\d+) end (\d+) rows 48:(.*)\|(.*)', l)
            if m:
                x, y, e = int(m[1]), int(m[2]), int(m[3]); T[0, x, y] = (e, m[4].split(), m[5].split()); T[1, x ^ 1, y ^ 1] = (e ^ 1, m[4].split(), m[5].split())       # entry with u v or v u
    return T
def row(names, x):
    """names = (a, b, c, u, v): the row number x of this course as front state and five bells"""
    t = P3[x//2 % 6]; p = names[3:] if x % 2 == 0 else names[4:2:-1]; return x//12, tuple(names[i] for i in t)+tuple(p)
def number(names, r):
    f, b = r; t = tuple(names.index(c) for c in b[:3]); return f*12+P3.index(t)*2+(b[3] != names[3])
def seven(r):
    f, b = r
    for g in range(4):
        for five in (0, 1):
            c = (b[1], b[0]) if five else (b[0], b[1]); yield ''.join(s for s, on in (('1', g & 1), ('3', g & 2), ('5', five), ('7', 1)) if on), (f ^ g, (c[0], c[1], b[3], b[2], b[4]))
def rings(T, K):
    by = defaultdict(list)
    for (o, x, y), w in T.items(): by[y].append((o, x))
    zero = (0, 1, 2, 3, 4)
    def go(path, used):
        """path: list of (names, o, x, y, change that led here)"""
        names, o, x, y, c = path[-1]
        for c, r in seven(row(names, x)):
            pair = frozenset(r[1][3:]); u, v = sorted(pair)
            if pair == frozenset((3, 4)):
                if len(path) >= 2 and number(zero, r) == path[0][3]: yield path[:], c
                continue
            if pair in used or len(path) == K: continue
            rest = [i for i in range(5) if i not in pair]
            for q in itertools.permutations(rest):
                n = q+(u, v); yy = number(n, r)
                for o2, x2 in by[yy]: yield from go(path+[(n, o2, x2, yy, c)], used | {pair})
    for (o, x, y) in T:
        if o == 0: yield from go([(zero, o, x, y, None)], {frozenset((3, 4))})
def text(T, path, c):
    out = []; k = len(path); cs = [p[4] for p in path[1:]]+[c]
    for i in range(k):
        names, o, x, y, _ = path[i]; n2, o2, x2, y2, _ = path[(i+1) % k]; e = T[o2, x2, y2][0]
        s = '00'+''.join(map(str, names[:3]+(names[3:] if o == 0 else names[4:2:-1]))); f, b = row(n2, e); assert f == 3
        out.append(s+': '+' '.join(T[o, x, y][1]+[cs[i]]+T[o2, x2, y2][2])+' -> 11'+''.join(map(str, b)))
    return '\n'.join(out)+'\n'
if __name__ == '__main__':
    T = table(sys.argv[2:]); print(len(T)//2, 'pairs X Y'); n = Counter(); ex = defaultdict(set); 
    for path, c in rings(T, 5 if len(T) < 200 else 3):
        k = len(path); n[k] += 1
        if len(ex[k]) < 200: ex[k].add(text(T, path, c))
    print('rings of k courses:', dict(n))
    for k in ex: open('rings-of-%d.txt' % k, 'w').write('\n'.join(sorted(ex[k])))
