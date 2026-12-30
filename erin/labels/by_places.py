#!/usr/bin/env python3
"""by_places.py : five and seven parts of Erin and Stedman Triples (bobs only) with labels modulo n, read at the six ends as Philip Saddleton does.
At a six end let w x y z be the bells in 4, 5, 6, 7. Number the bells that the part end moves 0 .. n-1 so that it adds 1 to each; with n = 5 two bells stay and get no number.
reading = the average, modulo n, of the numbered bells in 4, 6, 7.        label of the six = average of those in 5, 6, 7 minus average of those in 4, 6, 7."""
import itertools
from all_labellings import ring, change, ROWS
def average(bells, n):
    b = [x for x in bells if x < n]; assert b
    return sum(b) * pow(len(b), -1, n) % n
SLOW, QUICK = (3, 1, 3, 1, 3), (1, 3, 1, 3, 1)
for n in (5, 7):
    up = lambda r: tuple((x + 1) % n if x < n else x for x in r)
    for name, ways in (('Erin', [SLOW]), ('Stedman and every mixture of slow and quick', [SLOW, QUICK])):
        tried = 0; label = {}
        for start in ROWS:                                      # every even row, seen as the first row of a six
            for w1 in ways:
                end = ring(start, w1)                           # the six end
                w, x, y, z = end[3:]
                here = average((w, y, z), n)
                assert average([up(end)[i] for i in (3, 5, 6)], n) == (here + 1) % n
                l = (average((x, y, z), n) - here) % n
                assert label.setdefault(start[3:], l) == l
                for call in (7, 5):
                    for w2 in ways:
                        nxt = ring(change(end, (call,)), w2); tried += 1
                        assert {nxt[3], nxt[5], nxt[6]} == {x, y, z}
                        assert average([nxt[i] for i in (3, 5, 6)], n) == (here + l) % n
        assert len(label) == 840
        for (d, e, f, g), l in label.items(): assert (l + label[e, d, f, g]) % n == 0
        fam = {min(tuple((b + k) % n if b < n else b for b in s) for k in range(n)): l for s, l in label.items()}; assert len(fam) == 840 // n
        count = [list(fam.values()).count(v) for v in range(n)]
        print(f'{n} parts, {name}: {tried} steps tried; the {len(fam)} sixes of one part have the labels 0..{n-1} so often: {count}; sum {sum(fam.values()) % n} modulo {n}')
