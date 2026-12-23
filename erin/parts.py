#!/usr/bin/env python3
"""parts.py : why Erin Triples and Stedman Triples, with plain and bobbed sixes only, have no exact five-part and no exact seven-part peal. Every step of the proof is tried on all 5040 rows.

n = 5 or 7. Name the n bells that the part end moves 0 .. n-1, so that it adds 1 to them (modulo n). The other bells (two if n = 5) are x and y.
f(start of a six) = the average, modulo n, of the numbered bells in the first four places. (There are 2, 3 or 4 of them, and one can divide by 2, 3 and 4 modulo 5 and modulo 7.)
 1. Going from one start to the next, f changes by an amount that belongs to the six just rung: it is the same for every way in and for plain and bob. (The first four places held a b c d and will hold a b c e, in some order.)
 2. If all numbered bells go up by 1, f goes up by 1, and the change belonging to each six stays what it is.
 3. Take one six from each family (sixes that the part end carries into each other). Their changes add up to 0.
An exact n-part peal rings in its first part one six of each family. So f is back where it was. But the second part starts with every numbered bell 1 higher. That cannot be."""
import itertools


def ring(row, places):
    row = list(row)
    for p in places:
        free = [i for i in range(7) if i != p - 1]
        for i, j in zip(free[::2], free[1::2]): row[i], row[j] = row[j], row[i]
    return row


SIXES = {'Erin': [(3, 1, 3, 1, 3)], 'Stedman': [(1, 3, 1, 3, 1), (3, 1, 3, 1, 3)]}       # Stedman: quick and slow


def f(row, n):
    b = [x for x in row[:4] if x < n]
    return sum(b) * pow(len(b), -1, n) % n


for name, kinds in SIXES.items():
    for n in (5, 7):
        up = lambda r: [(x + 1) % n if x < n else x for x in r]
        change = {}; steps = 0
        for r in itertools.permutations(range(7)):
            assert (f(up(r), n) - f(r, n)) % n == 1
            for work in kinds:
                for end in (7, 5):
                    c = (f(ring(r, work + (end,)), n) - f(r, n)) % n; steps += 1
                    assert change.setdefault(r[3:], c) == c, 'the change does not belong to the six'
        assert len(change) == 840 and all(change[tuple(up(z))] == c for z, c in change.items())
        family = {}
        for z, c in change.items():
            o = [z]
            while len(o) < n: o.append(tuple(up(o[-1])))
            assert len(set(o)) == n; family[min(o)] = c
        assert len(family) == 840 // n
        print(f'{name}, {n}-part: {steps} steps tried, {len(family)} families, the changes of one part add up to {sum(family.values()) % n} modulo {n}, needed is 1')
