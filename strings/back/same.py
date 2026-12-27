"""same.py : are two diagrams the same, crossing by crossing? Lines as gauss.js and trace.py write them. Only two things are allowed before the comparison, both plainly possible with a string: a loop that crosses only itself is opened (Reidemeister 1), and a string that only lies over another one is drawn off it (Reidemeister 2).
Then every pass, over or under, with its sign, and every finger loop must follow in the same order. That is a proof; the keys are not."""
import re
def read(line):
    out = []
    for t in line.split():
        if t[0] == 'e': a, b = map(int, t[1:].split('>')); out.append(('e', a, b))
        else: out.append((t[0], int(t[1:-1]), t[-1]))
    return out
def reduce(c):
    more = True
    while more:
        more = False; n = len(c)
        for i in range(n):                                              # 1: a crossing directly followed by itself
            a, b = c[i], c[(i+1) % n]
            if a[0] != 'e' and b[0] != 'e' and a[1] == b[1]: c = [x for x in c if x[0] == 'e' or x[1] != a[1]]; more = True; break
        if more: continue
        at = {(x[0], x[1]): i for i, x in enumerate(c) if x[0] != 'e'}
        for i in range(n):                                              # 2: two neighbours, both over, whose other passes are neighbours too, both under
            a, b = c[i], c[(i+1) % n]
            if a[0] != 'o' or b[0] != 'o' or a[1] == b[1]: continue
            j, k = at['u', a[1]], at['u', b[1]]
            if (j-k) % n in (1, n-1) and a[2] != b[2]: c = [x for x in c if x[0] == 'e' or x[1] not in (a[1], b[1])]; more = True; break
    return c
def ends(c):                                                            # fingers by their place only: near to far on each hand
    f = sorted({(s-256)//4*4 for x in c if x[0] == 'e' for s in x[1:]}); r = {}
    for h in (0, 1):
        for i, g in enumerate([g for g in f if g//20 == h]): r[g] = (h, i)
    return [x if x[0] != 'e' else ('e',)+tuple(r[(s-256)//4*4]+((s-256) % 4,) for s in x[1:]) for x in c]
def form(line):
    c = ends(reduce(read(line))); best = None
    flip = [x if x[0] != 'e' else ('e', x[2], x[1]) for x in reversed(c)]
    for d in (c, flip):
        i = next(i for i, x in enumerate(d) if x[0] == 'e' and x[1][:2] == (0, 0) or x[0] == 'e' and x[2][:2] == (0, 0)); e = d[i:]+d[:i]
        if e[0][1][2] % 2: continue                                      # begin at the lowest left finger, from its near to its far string
        num = {}; out = []
        for x in e: out.append(x if x[0] == 'e' else (x[0], num.setdefault(x[1], len(num)), x[2]))
        best = tuple(out)
    return best
def same(a, b): return form(a) == form(b)
def crossings(line): return sum(x[0] == 'o' for x in reduce(read(line)))
