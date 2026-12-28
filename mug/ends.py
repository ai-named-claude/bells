"""ends.py : MUG Minor, calls 14, 1456, 36, 1236 at the division ends, but the touch may begin and end anywhere in a division (it comes round as soon as rounds appears again after the last whole division).
How many rows can there be at most with no row twice, and how few in a true peal of at least 5000 (every row n or n+1 times)? A bound from counting, for every way to begin and to end.
Rounds is row i of the first division and row j of the last. Between them lies a walk over whole divisions, from the island where the first ends to the island where the last begins. Each island is entered as often as left."""
import itertools
from bridges import DIVISION, change, pairs, island, rows
R = tuple('123456')
def head(i):
    """the first row of the division whose row number i (1 to 8) is rounds"""
    r = R
    for p in reversed(DIVISION[:i-1]): r = change(r, p)
    return r
ALL = [frozenset(t) for t in itertools.combinations('123456', 3)]; E0 = pairs(R); INSIDE = rows(head(1)); most = {}; least = {}
for i in range(1, 9):
    for j in range(1, 9):
        a, b = rows(head(i)), rows(head(j)); assert a[i-1] == b[j-1] == R and set(a) == set(b) == set(INSIDE)
        part = a[i-1:]+b[:j-1]; t1, t2 = island(change(a[-1], '16')), island(b[0]); e0 = {island(a[0]), t1}; assert t2 in e0 and len(e0) == 2
        extra = [part.count(r) for r in INSIDE]
        for n in (0, 6, 7):
            for m in range(0, n+2):                                          # the division of rounds is rung m times as a whole, every other one n or n+1 times
                if not all(n <= m+x <= n+1 for x in extra) and n: continue
                if n == 0 and any(m+x > 1 for x in extra): continue
                # islands where the number of the others rung once more must be odd. Every island: 8 others of its bridges at the ends of e0, 9 elsewhere
                odd = 0
                for t in ALL:
                    known = n*(8 if t in e0 else 9)+(m if t in e0 else 0)
                    need = (t == t1)+(t == t2)                              # one end more at the first and at the last island
                    odd += (known+need) % 2
                assert odd % 2 == 0
                if n == 0:                                                   # most: each island uses at most 8 or 9 of the others, with the right parity
                    top = 0
                    for t in ALL:
                        k = 8 if t in e0 else 9; need = ((m if t in e0 else 0)+(t == t1)+(t == t2)) % 2
                        top += k if k % 2 == need else k-1
                    total = 8*(m+top//2)+len(part); most[total] = (i, j, m)
                else:
                    low = 8*(89*n+m+odd//2)+len(part); high = 0
                    for t in ALL:
                        k = 8 if t in e0 else 9; need = (n*k+(m if t in e0 else 0)+(t == t1)+(t == t2)) % 2
                        high += k if k % 2 == need else k-1
                    high = 8*(89*n+m+high//2)+len(part)
                    if n == 6: assert high < 5000
                    else: least.setdefault(low, []).append((i, j))
print('no row twice: at most', max(most), 'rows, for example rounds as row %d of the first division and row %d of the last' % most[max(most)][:2])
print('true peal: at least', min(least), 'rows, with rounds as row %d and row %d' % least[min(least)][0], '| all:', sorted(least)[:5], least[min(least)])
