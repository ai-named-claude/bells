"""fano_rule.py : kind 13 by one rule, rung from the rule alone.
A plane of seven points: seven lines of three bells, any two bells on exactly one line; the THIRD of two bells is the other bell on their line.
Rule: at the start of a six look at the bells in 5 and 7. If their third is in front (places 1 to 3), it is the one that has to go back after this six. If not, take the third of 6 and 7; if that is not in front either, the third of 4 and 6.
In Erin the bell in place 2 at the start of a six goes back after it, and plain and bob bring the same bell there. So the rule tells which call to make."""
import collections, itertools, sys
# there are 30 such planes in two classes that even relabellings do not mix; the rule works for the 15 of this class only (tried with 124 235 346 457 561 672 713 of the other: it does not close up)
LINES = [frozenset(w) for w in ('124', '135', '167', '237', '256', '346', '457')]; assert all(sum({a, b} <= l for l in LINES) == 1 for a, b in itertools.combinations('1234567', 2))
def third(a, b): return next(iter(next(l for l in LINES if a in l and b in l) - {a, b}))
def goes(r):
    for i, j in ((5, 7), (6, 7), (4, 6)):
        c = third(r[i - 1], r[j - 1])
        if c in r[:3]: return c
PL, BB = (2, 4, 1, 6, 3, 7, 5), (2, 4, 1, 5, 3, 6, 7)
def move(r, m):
    o = [''] * 7
    for b, p in zip(r, m): o[p - 1] = b
    return ''.join(o)
def six(r):
    out = [r]
    for p in (3, 1, 3, 1, 3):
        l = list(r); i = 0
        while i < 7:
            if i + 1 == p: i += 1
            else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
        r = ''.join(l); out.append(r)
    return out
def even(p): return sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
good = [''.join(p) for p in itertools.permutations('1234567') if even(p) and goes(p) == p[1]]
print('even rows that may start a six:', len(good), 'one for each six:', len({r[3:] for r in good}) == 840)
G = set(good); calls = {}; ways = collections.Counter()
for r in good: w = [c for c, m in (('p', PL), ('b', BB)) if move(r, m) in G]; ways[len(w)] += 1; calls[r] = w[0] if w else '?'
print('calls that keep the rule, at each six:', dict(ways), collections.Counter(calls.values()))
seen = set(); rows = []; L = []; words = []
for r in good:
    if r in seen: continue
    w = ''
    while r not in seen: seen.add(r); rows += six(r); w += calls[r]; r = move(r, PL if calls[r] == 'p' else BB)
    L.append(len(w)); k = min(w[i:] + w[:i] for i in range(len(w))); words.append(k)
print('rows', len(rows), 'different', len(set(rows)), 'round blocks', collections.Counter(L)); print(collections.Counter(words))
if len(sys.argv) > 1:       # is it kind 13? compare after relabelling
    K = {frozenset(l.split()) for l in [open(sys.argv[1]).read().split('\n')[12]]}; K = next(iter(K))
    ok = any(even(p) and {x.translate(str.maketrans('1234567', ''.join(p))) for x in good} == K for p in itertools.permutations('1234567')); print('the same as kind 13, relabelled:', ok)
