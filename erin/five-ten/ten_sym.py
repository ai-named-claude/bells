"""ten_sym.py DIR : for every kind of ten.py and every renaming of prime order that keeps it (up to those that keep it), the formula with this symmetry on top.
Writes DIR/K-RENAMING.cnf. A solution answers the question for the kind; "none" only says that there is none with this symmetry."""
import sys
from ten import *
def mul(p, q): return tuple(p[x - 1] for x in q)
def inv(p): q = [0] * 6; [q.__setitem__(x - 1, i + 1) for i, x in enumerate(p)]; return tuple(q)
def order(p): n = 1; q = p; e = tuple(SIX); [None for _ in iter(lambda: q == e, True) if [q := mul(p, q), n := n + 1]]; return n
if __name__ == '__main__':
    n = 0
    for k, (m, size) in enumerate(kinds()):
        H = [r for r in EVEN6 if rename(r, m) == m]; assert len(H) * size == 360; todo = {r for r in H if order(r) in (2, 3, 5)}
        while todo:
            r = min(todo); G = [tuple(SIX)]
            while (q := mul(r, G[-1])) != G[0]: G.append(q)
            for h in H:
                for g in G[1:]: todo.discard(mul(mul(h, g), inv(h)))
            C = formula(m); s = r + (7,)
            for p in STARTS:
                q = tuple(s[x - 1] for x in p)
                if q != p: C.append([-NUM[p], NUM[q]])
            write(C, f'{sys.argv[1]}/{k}-{"".join(map(str, r))}.cnf'); n += 1; print(k, 'group of', len(H), 'renaming', ''.join(map(str, r)), 'order', len(G))
    print(n, 'formulas')
