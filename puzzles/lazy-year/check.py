#!/usr/bin/env python3
"""Checks what moves.cpp says, by another road and without its hashes.
  python3 check.py tree  POS MERGE        every join of the spanning forest is looked at with one's own eyes: the pieces that differ are split into k composites,
                                          each of which is the same rigid figure before and after
  python3 check.py moves POS MERGE K I/N  for every position outside the greatest component (share I of N): really lift one (or two) composites, put them back in every
                                          way that fits, and see that no step leads out of the component
"""
import itertools, os, sys
NAMES = os.environ.get('PIECES', 'LNPUVYZR')      # PIECES=1234567: another puzzle, out of any.cpp
ID = {}
for y in range(7):
    for x in range(6 if y < 2 else 7 if y < 6 else 3): ID[y, x] = len(ID)
CELL = {k: c for c, k in ID.items()}
assert len(ID) == 43
TURNS = [lambda y, x: (y, x), lambda y, x: (x, -y), lambda y, x: (-y, -x), lambda y, x: (-x, y), lambda y, x: (y, -x), lambda y, x: (x, y), lambda y, x: (-y, x), lambda y, x: (-x, -y)]

def read(pos, merge):
    X = [l.strip() for l in open(pos)]
    assert len(X) == len(set(X)) and (len(X) == 59787 or 'PIECES' in os.environ), len(X)
    M = [tuple(map(int, l.split())) for l in open(merge)]
    return X, M

def pieces(s):
    d = {n: [] for n in NAMES}
    for i, c in enumerate(s):
        if c != '.': d[c].append(CELL[i])
    return d

def shape_ok(d):
    for n, c in d.items():
        assert len(c) == (6 if n == 'R' else 5) or 'PIECES' in os.environ

def figure(d, S, t):
    """the figure of the pieces S, turned by t and shifted to the corner: a list of (square, piece)"""
    q = [(TURNS[t](y, x), n) for n in S for y, x in d[n]]
    a = min(p[0][0] for p in q); b = min(p[0][1] for p in q)
    return frozenset(((y - a, x - b), n) for (y, x), n in q)

def joined(d, S):
    S = list(S); seen = {S[0]}; todo = [S[0]]
    while todo:
        n = todo.pop()
        for m in S:
            if m not in seen and any(abs(a - c) + abs(b - e) == 1 for a, b in d[n] for c, e in d[m]): seen.add(m); todo.append(m)
    return len(seen) == len(S)

def splits(S, k):
    """all ways to split the list S into exactly k non-empty sets"""
    if k == 1:
        if S: yield [S]
        return
    if len(S) < k: return
    first, rest = S[0], S[1:]
    for r in range(len(rest) + 1):
        for more in itertools.combinations(rest, r):
            left = [n for n in rest if n not in more]
            for s in splits(left, k - 1): yield [[first, *more]] + s

def least(d, e, limit=8):
    """the least number of composites that turn d into e (0 if the same)"""
    diff = [n for n in NAMES if set(d[n]) != set(e[n])]
    if not diff: return 0
    same = [n for n in NAMES if n not in diff]
    for k in range(1, limit + 1):
        for extra in range(len(same) + 1):          # a piece that lies still may be lifted too, if it glues others together
            for more in itertools.combinations(same, extra):
                for parts in splits(diff + list(more), k):
                    if all(joined(d, S) and any(figure(d, S, 0) == figure(e, S, t) for t in range(8)) for S in parts): return k
    return None

def tree(X, M):
    up = list(range(len(X)))
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    tally = {}
    for k, i, j in M:
        d, e = pieces(X[i]), pieces(X[j]); shape_ok(d); shape_ok(e)
        got = least(d, e, k)
        assert got is not None and got <= k, (k, i, j, got)
        tally[k, got] = tally.get((k, got), 0) + 1
        a, b = root(i), root(j); assert a != b; up[a] = b
    print('joins', len(M), 'looked at; (joined in round k, composites needed): count', dict(sorted(tally.items())), '; components left', len({root(i) for i in range(len(X))}))

def components(X, M, K):
    up = list(range(len(X)))
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for k, i, j in M:
        if k <= K: up[root(i)] = root(j)
    return [root(i) for i in range(len(X))]

def places(d, S):
    """every way to lay the composite S somewhere on the board: a tuple of (piece, squares) and the mask"""
    out = {}
    for t in range(8):
        f = figure(d, S, t); h = max(y for (y, x), n in f); w = max(x for (y, x), n in f)
        for a in range(7 - h):
            for b in range(7 - w):
                m = 0; bits = {n: 0 for n in S}
                for (y, x), n in f:
                    k = ID.get((y + a, x + b))
                    if k is None: break
                    m |= 1 << k; bits[n] |= 1 << k
                else: out[tuple(sorted(bits.items()))] = m
    return list(out.items())

def moves(X, M, K, share):
    i0, n0 = map(int, share.split('/')); comp = components(X, M, K); size = {}
    for c in comp: size[c] = size.get(c, 0) + 1
    big = max(size, key=size.get); number = {s: i for i, s in enumerate(X)}
    key = {}
    for i, s in enumerate(X):
        d = pieces(s); key[tuple(sorted((n, sum(1 << ID[c] for c in d[n])) for n in NAMES))] = i
    out = [i for i in range(len(X)) if comp[i] != big]; mine = out[i0::n0]; steps = 0; reached = {}
    for i in mine:
        d = pieces(X[i]); B = {n: sum(1 << ID[c] for c in d[n]) for n in NAMES}; near = set(); P = {}
        for r in range(1, len(NAMES) + 1):
            for S in itertools.combinations(NAMES, r):
                if joined(d, S): P[S] = places(d, S)
        sets = list(P)
        for A in sets:
            still = sum(B[n] for n in NAMES if n not in A)
            for la, ma in P[A]:
                if not ma & still: near.add(tuple(sorted([(n, B[n]) for n in NAMES if n not in A] + list(la))))
        if K >= 2:
            for a, A in enumerate(sets):
                for C in sets[a+1:]:
                    if set(A) & set(C): continue
                    still = sum(B[n] for n in NAMES if n not in A and n not in C); rest = [(n, B[n]) for n in NAMES if n not in A and n not in C]
                    QC = [(l, m) for l, m in P[C] if not m & still]
                    for la, ma in P[A]:
                        if ma & still: continue
                        for lc, mc in QC:
                            if not ma & mc: near.add(tuple(sorted(rest + list(la) + list(lc))))
        near = {key[q] for q in near}; near.discard(i); steps += len(near)      # key[...] fails if a position were missing from the list
        assert all(comp[j] == comp[i] for j in near), i
        reached[i] = near
    print('K', K, 'share', share, 'positions', len(mine), 'of', len(out), 'outside; steps', steps, '; none leads out of its component')
    import json; json.dump({str(i): sorted(v) for i, v in reached.items()}, open(sys.argv[3] + f'.near{K}.{i0}', 'w'))

if __name__ == '__main__':
    X, M = read(sys.argv[2], sys.argv[3])
    if sys.argv[1] == 'tree': tree(X, M)
    else: moves(X, M, int(sys.argv[4]), sys.argv[5])
