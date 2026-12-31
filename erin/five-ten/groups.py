"""Which renamings of the bells leave a count table of Erin Triples unchanged? For every table and every bell: the even renamings
that keep the table and the bell, and how they move the other six. Data: first-four-counts.tsv of github.com/ianmccul/erin-triples (34 tables)."""
import sys, itertools
def sign(p): return (-1) ** sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p)))
def load(f):
    L = [l.rstrip('\n').split('\t') for l in open(f)]; H = L[0][1:]; assert len(L) == 841 and len(H) == 34
    T = {int(h.split()[1]): {} for h in H}
    for l in L[1:]:
        k = tuple(int(c) - 1 for c in l[0])
        for h, x in zip(H, l[1:]): T[int(h.split()[1])][k] = int(x)
    assert all(sum(t.values()) == 840 for t in T.values()); return T
def group(t):
    "all renamings p (a tuple, bell i becomes p[i]) with t unchanged; built up bell by bell"
    good = []
    keys = list(t)
    for p in itertools.permutations(range(7)):
        if all(t[p[a], p[b], p[c], p[d]] == t[a, b, c, d] for a, b, c, d in keys): good.append(p)
    return good
def orbits(G, X):
    X = set(X); out = []
    while X: o = {g[min(X)] for g in G}; out.append(sorted(x + 1 for x in o)); X -= o
    return out
if __name__ == '__main__':
    T = load(sys.argv[1])
    for k, t in T.items():
        G = group(t); E = [g for g in G if sign(g) == 1]; line = f'table {k:2}: {len(G):3} renamings, {len(E):3} even; orbits {orbits(G, range(7))}'
        print(line)
        if k in (4, 6, 7, 27, 30):
            for b in range(7):
                S = [g for g in E if g[b] == b]
                print(f'    bell {b + 1} fixed: {len(S)} even, orbits on the others {orbits(S, set(range(7)) - {b})}')
