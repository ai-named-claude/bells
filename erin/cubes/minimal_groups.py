"""minimal_groups.py : which classes of subgroups of S7 (all 96, groups.txt) contain none of the classes that were searched?
Searched: order 7, order 5, a turn of three bells, the three of order 6 that contain two turns of three at once, all of order 4."""
import os, itertools
H = os.path.dirname(os.path.abspath(__file__)); P = list(itertools.permutations(range(7)))
mul = lambda a, b: tuple(b[x] for x in a)
def group(gens):
    e = tuple(range(7)); G = {e}; new = [e]
    while new:
        y = []
        for a in new:
            for g in gens:
                b = mul(a, g)
                if b not in G: G.add(b); y.append(b)
        new = y
    return frozenset(G)
def cyc(p):
    seen = set(); o = []
    for i in range(7):
        n = 0
        while i not in seen: seen.add(i); i = p[i]; n += 1
        if n: o.append(n)
    return tuple(sorted(o, reverse=True))
C = []
for l in open(os.path.join(H, 'groups.txt')):
    if '=' in l: n, g = l.split()[0].split('='); C.append((n, group([tuple(int(c) - 1 for c in s) for s in g.split('+')])))
if not any(len(G) == 1 for _, G in C): C.append(('trivial', group([])))
assert len(C) == 96, len(C)
print(len(C), 'classes; orders', sorted(len(g) for _, g in C))
def has_sub4(G):
    # a subgroup of order 4 exists exactly when 4 divides the order (Sylow)
    return len(G) % 4 == 0
left = []
for n, G in C:
    t = {cyc(p) for p in G}; why = []
    if (7,) in t: why.append('7')
    if (5, 1, 1) in t: why.append('5')
    if (3, 1, 1, 1, 1) in t: why.append('3a')
    if has_sub4(G): why.append('4')
    if (3, 3, 1) in t and len(G) % 2 == 0: why.append('6')   # needs a subgroup of order 6 with 331: checked below
    if '6' in why and why == ['6'] and len(G) != 6: why.append('CHECK')
    if not why: left.append((n, len(G), sorted(t)))
    if 'CHECK' in why: print('look at', n, len(G))
print('none of the searched ones in:'); [print(' ', x) for x in left]
print('order 4:', [n for n, G in C if len(G) == 4]); print('order 6 with 331:', [n for n, G in C if len(G) == 6 and (3, 3, 1) in {cyc(p) for p in G}])
