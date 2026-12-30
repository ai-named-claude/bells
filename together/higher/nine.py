#!/usr/bin/env python3
"""Plays the plan in nine-plan.txt with all orders of nine numbers that belong to the two hard answers, >>>>><<<< and its mirror image. No search, nothing taken from nine.cpp but the file."""
import itertools, os
def answer(guess, hidden): return ''.join('=' if g == h else '>' if h > g else '<' for g, h in zip(guess, hidden))
first = tuple(range(1, 10)); lines = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nine-plan.txt')).read().split('\n'); second = lines[0].split('second guess ')[1][:9]
order = lambda s: tuple(map(int, s)); second = order(second); third = {a: order(g) for a, g in (l.split() for l in lines[1:] if l)}
assert all(sorted(g) == list(first) for g in [second, *third.values()])
seen = {}; count = [0] * 5; hard = 0; mirror = 0
for h in itertools.permutations(first):
    a = answer(first, h); mirror += a == '>>>><<<<<'
    if a != '>>>>><<<<': continue
    hard += 1; a2 = answer(second, h)
    if h == second: count[2] += 1; continue
    g = third[a2]; a3 = answer(g, h)
    if h == g: count[3] += 1; continue
    assert (a2, a3) not in seen, 'two orders left after three guesses'; seen[a2, a3] = h; count[4] += 1        # the only one left: the fourth guess is right
print(f'{hard} orders (and {mirror} in the mirror image): found with guess 2, 3, 4: {count[2:]}, all of them: {sum(count) == hard == mirror}, third guesses {len(third)}, sum of guesses {sum(i * c for i, c in enumerate(count))}')
