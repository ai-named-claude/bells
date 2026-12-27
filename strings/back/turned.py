"""turned.py : drawings that can't be a plain loop as they stand (loop_check.py). Which crossings, turned over, would mend them? The fewest that do it, as targets for tree.cpp.
turned.py FIGURE [list]: with "list" only the places are told."""
import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T; from loop_check import plain
f = sys.argv[1]; way, over = [l for l in open(f'{H}/drawn/{f}.txt').read().split('\n') if l.strip()][:2]; over = over.strip(); p = T.parse(way); X = T.crossings(p)
sure = [i for i, x in enumerate(over) if x != '?']; found = {}
for r in range(1, 5):
    for q in itertools.product('ab', repeat=over.count('?')):
        it = iter(q); o = ''.join(next(it) if x == '?' else x for x in over)
        for c in itertools.combinations(sure, r):
            z = ''.join(('b' if x == 'a' else 'a') if i in c else x for i, x in enumerate(o)); L = T.lines(p, z)
            if plain(dict(L)[L[0][0]]): found.setdefault(c, []).append((''.join(q), L))
    if found: break
if sys.argv[2:]: print(f, len(X), 'crossings; plain with', r, 'turned:', len(found), 'ways:', '; '.join(' and '.join(f"{i} at {X[i]['x']:.0f},{-X[i]['y']:.0f}" for i in c)+(' (hidden: '+' or '.join(q for q, _ in v)+')' if '?' in over else '') for c, v in found.items()))
else:
    for c, v in found.items():
        for q, L in v:
            for name, line in L: print(f"{f}t{'+'.join(map(str, c))}{' '+q if q else ''} {name}\t{line}")
