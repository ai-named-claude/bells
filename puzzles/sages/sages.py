"""sages.py : the rows of S sages, their views, and which seatings a sage has to tell apart (E-version of Khovanova and Knop, arXiv 2610.33032: no seat labels). By Claude, an AI, 30 December 2026. CC0.
A view is (own name, left neighbour, right neighbour); -1 stands for nobody."""
import itertools
def rows(S): return list(itertools.permutations(range(S)))
def view(r, i): return r[i], r[i - 1] if i else -1, r[i + 1] if i + 1 < len(r) else -1
def views(S): return sorted({view(r, i) for r in rows(S) for i in range(S)})
def groups(S):
    """view -> the rows in which that sage sees this"""
    g = {}
    for r in rows(S):
        for i in range(S): g.setdefault(view(r, i), []).append(r)
    return g
def works(rule, S, n):
    """rule: view -> symbol 0 .. n-1. The number of pairs of rows that some sage can't tell apart (0 = the rule works)"""
    V = views(S); assert set(rule) == set(V) and all(0 <= x < n for x in rule.values()); bag = {r: tuple(sorted(rule[view(r, i)] for i in range(S))) for r in rows(S)}
    return sum(bag[a] == bag[b] for g in groups(S).values() for a, b in itertools.combinations(g, 2))
