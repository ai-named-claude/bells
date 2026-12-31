#!/usr/bin/env python3
"""symmetric.py : which symmetries could a rule for five sages in a row with three symbols have? By Claude, an AI, 30 December 2026. CC0.
A symmetry is an exchange of names, of symbols, of left and right, or several at once, after which the rule is the same. If a rule has any symmetry, then it has one whose order is a prime number (take a power of it).
And it is enough to look at one of each class: another one of the class only gives everybody other names. The program lists the classes and says which are impossible at a glance; the others need tree.cpp or a solver."""
from collections import defaultdict
from itertools import permutations
S, n = 5, 3; rows = list(permutations(range(S)))
def sees(p): return [(p[i], p[i - 1] if i else -1, p[i + 1] if i + 1 < S else -1) for i in range(S)]
def then(a, b): return tuple(a[x] for x in b)
def order(a, q, r):
    x, y, z, k = a, q, r, 1
    while x != tuple(range(S)) or y != tuple(range(n)) or z: x, y, z, k = then(a, x), then(q, y), z ^ r, k + 1
    return k
def cycles(p):
    left, t = set(range(len(p))), []
    while left:
        i = min(left); c = 0
        while i in left: left.remove(i); i = p[i]; c += 1
        t.append(c)
    return tuple(sorted(t, reverse=True))
views = sorted({v for p in rows for v in sees(p)})
def glance(a, q, r):
    f = lambda x: x if x < 0 else a[x]; move = lambda v: (f(v[0]), f(v[2]), f(v[1])) if r else (f(v[0]), f(v[1]), f(v[2])); seat = lambda p: tuple(a[x] for x in (p[::-1] if r else p))
    still = [s for s in range(n) if q[s] == s]; fixed = [v for v in views if move(v) == v]
    if fixed and not still: return f'impossible: the view {fixed[0]} stays the same, but no symbol does'
    if len(fixed) == len(views): return f'impossible: only {len(still)} symbol could be used'
    if len(still) == n:
        for p in rows:
            if seat(p) != p and set(sees(p)) & set(sees(seat(p))): return f'impossible: {p} and {seat(p)} would have the same bag, and one sage sees the same in both'
    return 'needs a computation'
if __name__ == '__main__':
    C = defaultdict(list)
    for a in rows:
        for q in permutations(range(n)):
            for r in (0, 1):
                if order(a, q, r) in (2, 3, 5): C[cycles(a), cycles(q), r].append((a, q, r))
    if sum(map(len, C.values())) == 0: raise SystemExit('nothing')
    for k, v in sorted(C.items()): a, q, r = min(v); print(f'{"".join(map(str, a))}:{"".join(map(str, q))}{":r" if r else ""}', f'order {order(a, q, r)}, {len(v)} of this kind:', glance(a, q, r))
