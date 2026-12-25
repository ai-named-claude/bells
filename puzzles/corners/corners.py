"""corners.py : "Eight corners", a puzzle. Colour the twelve edges of a cube with three colours; the number at a corner says how many different colours meet there.
Lists, by going through all 88,574 colourings (3^12, up to renaming the colours):
 1. all patterns of eight numbers with exactly one solution, up to turning and mirroring the cube;
 2. all patterns with some corners left blank that have exactly one solution and need every number that is left ("sparse").
Difficulty: a solver that reasons one corner at a time (see grade()); what it cannot do needs a supposition.
corners.py -w FILE writes them as JSON for the page."""
import collections, itertools, json, sys
E = [(a, a | 1 << k) for k in range(3) for a in range(8) if not a >> k & 1]; AT = [[i for i, e in enumerate(E) if c in e] for c in range(8)]
def classes(p=(), m=0):
    if len(p) == 12: yield p; return
    for c in range(min(m + 1, 3)): yield from classes(p + (c,), max(m, c + 1))
P = list(classes()); NUM = [tuple(len({p[i] for i in AT[c]}) for c in range(8)) for p in P]
SYM = [[sum(((c >> q[k] & 1) ^ (f >> k & 1)) << k for k in range(3)) for c in range(8)] for q in itertools.permutations(range(3)) for f in range(8)]
canon = lambda v: min(tuple(v[s[c]] for c in range(8)) for s in SYM)
full = collections.defaultdict(list)
for i, v in enumerate(NUM): full[v].append(i)
def table():
    """for every pattern with blanks (0): number of solutions (counted up to 2) and one of them"""
    T = {v: (min(len(x), 2), x[0]) for v, x in full.items()}
    for c in range(8):                      # blank out one corner after the other
        for v, (n, i) in list(T.items()):
            if v[c]:
                w = v[:c] + (0,) + v[c + 1:]; m, j = T.get(w, (0, i)); T[w] = (min(m + n, 2), j)
    return T
T = table()
def unique(v): return T.get(v, (0, 0))[0] == 1
def minimal(v): return unique(v) and not any(v[c] and unique(v[:c] + (0,) + v[c + 1:]) for c in range(8))
def grade(v):
    """Pairs of edges are known to be equal, different, or not known. Rules: 1 = all three equal, 3 = all different, 2 = exactly two equal; equal and different are carried on; with three colours an edge that differs from two different ones equals the third.
    Returns (rounds of simple steps, suppositions needed)."""
    def close(eq, ne):
        ch = True; rounds = 0
        while ch:
            ch = False; rounds += 1
            def add(S, a, b):
                nonlocal ch
                if (a, b) not in S: S.add((a, b)); S.add((b, a)); ch = True
            for c in range(8):
                t = AT[c]; pr = [(t[0], t[1], t[2]), (t[0], t[2], t[1]), (t[1], t[2], t[0])]
                if v[c] == 1:
                    for a, b, _ in pr: add(eq, a, b)
                if v[c] == 3:
                    for a, b, _ in pr: add(ne, a, b)
                if v[c] == 2:
                    for a, b, x in pr:
                        if (a, b) in eq: add(ne, a, x); add(ne, b, x)
                    d = [(a, b) for a, b, _ in pr if (a, b) in ne]
                    if len(d) == 2: a, b = next((a, b) for a, b, _ in pr if (a, b) not in ne); add(eq, a, b)
                    if len(d) == 3: return None
            for a, b in list(eq):
                for x in range(12):
                    if x not in (a, b):
                        if (b, x) in eq: add(eq, a, x)
                        if (b, x) in ne: add(ne, a, x)
            for a in range(12):              # three colours: four edges can't be all different; x differs from a, b; a differs from b; y too: x = y
                for b in range(a):
                    if (a, b) in ne:
                        z = [x for x in range(12) if (x, a) in ne and (x, b) in ne]
                        for x, y in itertools.combinations(z, 2): add(eq, x, y)
            if eq & ne: return None
        return rounds
    def solve(eq, ne, depth):
        r = close(eq, ne)
        if r is None: return None
        if len(eq) + len(ne) == 132: return r, 0
        if depth == 0: return 'open'
        best = None                          # one supposition: a pair equal or different; one of the two must fail
        for a in range(12):
            for b in range(a):
                if (a, b) in eq or (a, b) in ne: continue
                for S in (0, 1):
                    e, n = set(eq), set(ne); (e if S else n).update({(a, b), (b, a)})
                    if close(e, n) is None:
                        (ne if S else eq).update({(a, b), (b, a)}); q = solve(eq, ne, depth - 1); return (r + q[0], q[1] + 1) if isinstance(q, tuple) else q
        return 'open'
    return solve(set(), set(), 12)
if __name__ == '__main__':
    A = sorted({canon(v) for v in full if unique(v)}); B = sorted({canon(v) for v in T if minimal(v)})
    print(len(P), 'colourings up to renaming;', len(full), 'patterns of eight numbers;', sum(unique(v) for v in full), 'have one solution,', len(A), 'up to turning and mirroring')
    print('sparse patterns:', len(B), 'by how many numbers are left:', dict(sorted(collections.Counter(sum(x > 0 for x in v) for v in B).items())))
    gA = {v: grade(v) for v in A}; gB = {v: grade(v) for v in B}
    print('full, by suppositions:', collections.Counter(g[1] if isinstance(g, tuple) else g for g in gA.values())); print('sparse:', collections.Counter((sum(x > 0 for x in v), g[1] if isinstance(g, tuple) else g) for v, g in gB.items()))
    for v in sorted(B, key=lambda v: sum(x > 0 for x in v))[:12]: print(v, gB[v], P[T[v][1]])
