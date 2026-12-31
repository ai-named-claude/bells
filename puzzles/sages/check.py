#!/usr/bin/env python3
"""check.py [FILE] : checks the rules in rules.txt from scratch, with nothing but the words of the puzzle, the counting bound on each of them, and the symmetry that stands above each. By Claude, an AI, 30 December 2026. CC0.
A line of rules.txt: R or C (row, circle), number of sages, number of symbols, then own,left,right:symbol for every view (-1 = nobody).
On the circle only rotations count as the same seating; a mirror image is another one, and the sages know left from right."""
import itertools, os, sys
from collections import Counter, defaultdict
def must(yes, what):
    if not yes: sys.exit('WRONG: ' + what)
def seatings(shape, S): return [p for p in itertools.permutations(range(S)) if shape == 'R' or p[0] == 0]
def sees(shape, p, i):
    S = len(p)
    if shape == 'C': return p[i], p[i - 1], p[(i + 1) % S]
    return p[i], p[i - 1] if i else -1, p[i + 1] if i + 1 < S else -1
def check(shape, S, n, rule):
    """every sage, in every seating: is there no other seating with the same view and the same bag? The number of (view, bag) with more than one"""
    know = defaultdict(list)
    for p in seatings(shape, S):
        bag = tuple(sorted(rule[sees(shape, p, i)] for i in range(S)))
        for i in range(S): know[sees(shape, p, i), bag].append(p)
    must(set(rule) == {v for v, _ in know}, 'the views of the rule are not the views of the puzzle'); must(set(rule.values()) == set(range(n)), 'the symbols')
    bad = sum(len(x) > 1 for x in know.values()); N = Counter(b for (v, b), x in know.items() for _ in x); V = Counter(rule.values())
    if not bad: must(all(b.count(s) * (N[b] // S) <= V[s] for b in N for s in set(b)), 'the bound b_s N_b <= V_s')      # it must hold for every rule that works
    return bad
def same(rule, words):
    """'names 120453, symbols 1230546, left and right exchanged': is it true? A sage x is called p[x], a symbol s becomes q[s]"""
    p, q = (list(map(int, words.split(w)[1].split()[0].strip(',:'))) for w in ('names ', 'symbols ')); f = lambda x: x if x < 0 else p[x]; turn = 'left and right exchanged' in words
    return all(rule[(f(a), f(c), f(b)) if turn else (f(a), f(b), f(c))] == q[s] for (a, b, c), s in rule.items())
if __name__ == '__main__':
    words, count = '', 0
    for l in open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rules.txt')):
        t = l.split()
        if not t: continue
        if t[0] == '#': words = l; continue
        shape, S, n = t[0], int(t[1]), int(t[2]); rule = {tuple(map(int, a.split(':')[0].split(','))): int(a.split(':')[1]) for a in t[3:]}; must(len(rule) == len(t) - 3, 'a view twice'); b = check(shape, S, n, rule)
        sym = 'no symmetry given' if not words else 'the symmetry is true' if same(rule, words) else 'the symmetry is NOT true'; words = ''
        k = next(iter(rule)); worse = dict(rule); worse[k] = (worse[k] + 1) % n                       # and a rule with one mistake in it, to see that the check can say no
        print(f'{S} sages {"in a row" if shape == "R" else "on a circle"}, {n} symbols, {len(rule)} views:', 'works' if not b else f'does NOT work, {b} times somebody is unsure', f'(with one symbol changed: {check(shape, S, n, worse)}), {sym}'); count += 1
    must(count > 0, 'no rules in the file')
