"""short.py : works out the rows and calls of the short proof in README.md: five equal parts in each half with the part ends 5123467 and so on, Erin from a full slow six, Stedman from a full quick six. Uses only ring.change. By Claude, an AI. CC0."""
from itertools import permutations; from ring import change, CALL
rot = lambda r: {''.join(str((int(c) - 1 + k) % 5 + 1) if c < '6' else c for c in r) for k in range(5)}      # the five rows that differ only by the part ends
def six(head):                                                                                             # the slow six from its first row
    o = [head]
    for x in '31313': o.append(change(o[-1], x))
    return o
same = lambda a, b: bool(rot(a) & set(six(b))) or any(r in six(b) for r in rot(a))                         # is a, apart from the part ends, a row of the six that begins with b?
allrows = [''.join(p) for p in permutations('1234567')]
# 1. which two different calls lead from one row to rounds and to 1234576 (or turned by part ends)? only bob and single
home, away = rot('1234567'), rot('1234576'); pairs = {(c, d) for r in allrows for c in 'PBS' for d in 'PBS' if change(r, CALL[c]) in home and change(r, CALL[d]) in away}; print('calls that do it in turn:', sorted(pairs)); assert pairs == {('B', 'S'), ('S', 'B')}
assert 'quick slow'.split()[(420 - 1) % 2] == 'slow'                                                       # sixes 1, 3, 5, ... of the Stedman half are quick, number 420 is slow
# the rows from which a bob or a single gives rounds or 1234576
into = {(c, t): [r for r in allrows if change(r, CALL[c]) == t] for c in 'BS' for t in ('1234567', '1234576')}; print(into)
assert into == {('B', '1234567'): ['2143576'], ('S', '1234567'): ['2143567'], ('B', '1234576'): ['2143567'], ('S', '1234576'): ['2143576']}
# 2. the slow sixes that end there
U, V = [next(h for h in allrows if six(h)[-1] == e) for e in ('2143567', '2143576')]; print('sixes: U begins', U, 'V begins', V); assert not same(U, V)
# 3. before U: bob from a row of U, single from a row of V, neither is the last row there; so a plain
before = {c: next(r for r in allrows if change(r, CALL[c]) == U) for c in 'PBS'}; print('before U:', before)
assert same(before['B'], U) and before['B'] not in rot('2143567') and same(before['S'], V) and before['S'] not in rot('2143576')
# 4. after the first Erin six: bob into U, single into V, neither at their first row; so a plain
last = six('1234567')[-1]; nxt = {c: change(last, CALL[c]) for c in 'PBS'}; print('first Erin six ends', last, 'then', nxt)
assert same(nxt['B'], U) and nxt['B'] not in rot(U) and same(nxt['S'], V) and nxt['S'] not in rot(V)
# 5. both plains belong to the same six, but it would have to end in two different ways
W = nxt['P']; print('W begins', W, 'and ends', six(W)[-1], '; before U the last row is', before['P'], 'which is row', [i for i, r in enumerate(six(W)) if r in rot(before['P'])], 'of W (turned)')
assert same(before['P'], W) and six(W)[-1] not in rot(before['P']); print('all right')
