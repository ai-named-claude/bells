"""one_change.py : why a peal of Erin Triples, plain and bobs, cannot have exactly one irregular change. Checks the steps of ONE.md from the place notation.

1. The four regular changes are odd, so the irregular one is odd too (else the product of all 5040 is no round), and all six-starts stay even. Of the 21 changes (sets of swaps of neighbours,
   the empty one included) this leaves ten: the six single swaps and the four triple changes. Below all 21 are tried.
2. Points: 0, 1, 2, 3 in 3rd's, 1st's, 2nd's, 4th's at the start of a six, 0 in 5th's to 7th's. One six later, plain or bob, a bell in front has one point more, the bell in 4th's three fewer,
   the others the same. So the gain belongs to the six and not to the start. All 2520 even starts, both calls.
3. The same for "one point in the first four places": +1 for the bell in 5th's, -1 for the bell in 4th's. Over all 840 sixes both sums are 0 for every bell.
4. After the six 1234567 (all others are this one with other names): which rows, of all 5040, give every bell the regular gain? And which of them does a change reach?
5. Inside the six 1234567: rows 1 to j, then rows j+1 to 6 of a six with any of the 5040 starts. When is that exactly the rows of one six? And which of these are changes?"""
import itertools, collections
def change(r, p):
    l = list(r); i = 0
    while i < 7:
        if i + 1 == p: i += 1
        else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
    return ''.join(l)
def rows(s):
    o = [s]
    for p in (3, 1, 3, 1, 3): o.append(change(o[-1], p))
    return o
def even(s): return sum(s[i] > s[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
V = {0: 1, 1: 2, 2: 0, 3: 3, 4: 0, 5: 0, 6: 0}
val = lambda s, b: V[s.index(b)]
four = lambda s, b: int(s.index(b) < 4)
ALL = [''.join(p) for p in itertools.permutations('1234567')]; S = [s for s in ALL if even(s)]; assert len(S) == 2520
six = lambda s: s[3:]
D = {}
for s in S:
    end = rows(s)[-1]
    for c in (7, 5):
        t = change(end, c); assert even(t)
        for b in '1234567':
            i = s.index(b); d = (val(t, b) - val(s, b), four(t, b) - four(s, b))
            assert d == ((1, 0) if i < 3 else (-3, -1) if i == 3 else (0, 1) if i == 4 else (0, 0))
            assert D.setdefault((six(s), b), d) == d
assert len(D) == 840 * 7
for b in '1234567': assert sum(D[f, b][0] for f in {six(s) for s in S}) == 0 == sum(D[f, b][1] for f in {six(s) for s in S})
print('2, 3: right for all 2520 starts, both calls, all bells')
def possible_change(a, b):
    """can the row b follow a: every bell stays or moves one place"""
    return all(abs(a.index(x) - b.index(x)) <= 1 for x in a)
CH = [c for n in range(4) for c in itertools.combinations(range(6), n) if all(y - x > 1 for x, y in zip(c, c[1:]))]; assert len(CH) == 21
def make(r, c):
    l = list(r)
    for i in c: l[i], l[i + 1] = l[i + 1], l[i]
    return ''.join(l)
for p in (1, 3, 5, 7): assert even(change('1234567', p)) is False
print('1: the regular changes are odd; of the 21 changes', sum(not even(make('1234567', c)) for c in CH), 'are odd')
s = '1234567'; end = rows(s)[-1]
ok = [t for t in ALL if all((val(t, b) - val(s, b), four(t, b) - four(s, b)) == D[six(s), b] for b in '1234567')]; assert len(ok) == 6 and all(t[:4] == ok[0][:4] for t in ok)
for t in ok: print('4: after', end, 'the points allow', t, 'even' if even(t) else 'odd ', 'a change' if possible_change(end, t) else 'no change', {change(end, 7): 'plain', change(end, 5): 'bob'}.get(t, ''))
assert {t for t in ok if even(t) and possible_change(end, t)} == {change(end, 7), change(end, 5)} == {make(end, c) for c in CH if make(end, c) in ok and even(make(end, c))}
for j in range(1, 6):
    for t in ALL:
        if set(rows(s)[:j] + rows(t)[j:]) == set(rows(s)):
            usual = rows(t)[j] == rows(s)[j]; print('5: after row', j, 'to', rows(t)[j], 'usual' if usual else 'unusual', 'a change' if possible_change(rows(s)[j-1], rows(t)[j]) else 'no change'); assert usual or not possible_change(rows(s)[j-1], rows(t)[j])
print('ALL STEPS HOLD')
