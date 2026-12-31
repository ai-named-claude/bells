"""other_sym.py DIR : DIR/other.cnf and DIR/same.cnf with a renaming of order 2, 3 or 5 on top that keeps the omitted system (one of each class)."""
import sys
from ten import *
from ten_sym import mul, inv, order
M = kinds()[12][0]; H = [r for r in EVEN6 if rename(r, M) == M]; assert len(H) == 60; todo = {r for r in H if order(r) > 1}
while todo:
    r = min(todo); G = [tuple(SIX)]
    while (q := mul(r, G[-1])) != G[0]: G.append(q)
    for h in H:
        for g in G[1:]: todo.discard(mul(mul(h, g), inv(h)))
    s = r + (7,)
    for f in ('other', 'same'):
        # "same" speaks of one row: with the symmetry the row moves along; every other row of the sixty is then a case of its own, so the renaming is conjugated instead
        L = open(f'{sys.argv[1]}/{f}.cnf').read().split('\n', 1); C = []
        for i, h in enumerate(H if f == 'same' else [tuple(SIX)]):
            t = mul(mul(h, r), inv(h)) + (7,); C = []
            for p in STARTS:
                q = tuple(t[x - 1] for x in p)
                if q != p: C.append(f'{-NUM[p]} {NUM[q]} 0\n')
            if f == 'same' and any(t == done for done in ()): continue
            name = f'{sys.argv[1]}/{f}-{len(G)}' + (f'-{i}' if f == 'same' else '')
            if f == 'same': 
                key = (len(G), t)
                if key in globals().setdefault('SEEN', set()): continue
                SEEN.add(key)
            n = int(L[0].split()[3]) + len(C); open(name + '.cnf', 'w').write(f'p cnf 2520 {n}\n' + L[1] + ''.join(C))
