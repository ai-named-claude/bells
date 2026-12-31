#!/usr/bin/env python3
"""law.py [FILE...] : counts every step of the proof in README.md ("Why one or two can't be") on real peals (files as for ring_almost.py). By Claude, an AI. CC0."""
import sys, os
from collections import Counter
from ring_almost import ring, peals
def check(name, lines):
    rows, _ = ring(lines); word = ''.join(w for _, w in lines); S = [(rows[6 * i], c in 'pb') for i, c in enumerate(word)]; assert len(S) == 840 and len({(frozenset(r[:3]), r[3:]) for r, q in S}) == 840                       # every six once: a six is known by the three bells in front and the order of the other four
    for (r, q), (s, _) in zip(S, S[1:] + S[:1]): a, b, c, d, e = r[:5]; assert s[:4] == (a + b + e + c if q else c + a + e + b)      # what goes where
    n = Counter(); slow = Counter(); quick = Counter()
    for r, q in S:
        for i in range(5):
            for j in range(5):
                if i != j: k = (r[i], i + 1, r[j], j + 1); n[k] += 1; (quick if q else slow)[k] += 1
    for x in '1234567':
        for y in '1234567':
            if x == y: continue
            N = lambda i, j: n[x, i, y, j]; M = lambda i, j: n[y, i, x, j]
            assert N(1, 5) + N(2, 5) + N(3, 5) == 60 == N(1, 4) + N(2, 4) + N(3, 4)
            assert N(1, 3) + N(2, 3) + N(4, 3) == 60                                                                                # step 1
            assert N(1, 4) + N(2, 4) == M(1, 3) + M(2, 3)                                                                           # step 2
            assert N(1, 4) + N(2, 4) == slow[x, 1, y, 2] + slow[x, 3, y, 2] + quick[x, 1, y, 3] + quick[x, 2, y, 3]                 # step 3, left
            assert slow[x, 1, y, 2] == slow[x, 3, y, 1]                                                                             # step 4
            assert quick[y, 3, x, 1] + quick[y, 3, x, 2] == quick[x, 3, y, 1] + quick[x, 3, y, 2]                                   # the law
    print(name, 'quick sixes', sum(q for _, q in S), 'every step right')
if __name__ == '__main__':
    H = os.path.dirname(os.path.abspath(__file__)) + '/'
    for f in sys.argv[1:] or [H + 'three-quick.txt', H + 'two-parts.txt', H + 'three-all.txt', H + 'four-quick.txt', H + 'three-parts.txt']:
        for i, lines in enumerate(peals(f)): check(f'{os.path.basename(f)} {i + 1}', lines)
    for f in (H + '../stedman-peal.txt', H + '../../stedman/stedman-peal.txt'):                                                      # Stedman, bobs only: every second six is quick
        if not sys.argv[1:] and os.path.exists(f):
            L = [l.split() for l in open(f) if l.strip()]; check('Stedman, bobs only', [(L[0][0][:7], ''.join({'s': b.upper(), 'q': b}[a[7]] for a, b in L))]); break
    else:
        if not sys.argv[1:]: print('stedman-peal.txt not found: Stedman is not checked')
    print('all right')
