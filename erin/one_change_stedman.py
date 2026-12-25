"""one_change_stedman.py : checks, sentence by sentence, the reason in ONE.md (one-change.md) why Stedman Triples with plain sixes and bobs has no peal with exactly one irregular change.
Every statement about 'a six' is tried on all 2520 even rows, quick and slow, plain and bob. By Claude, an AI, 25 December 2026."""
import itertools, collections
def ch(r, places):                                              # one change, given by the places that are made
    r = list(r); i = 1
    while i <= 7:
        if i in places: i += 1; continue
        r[i-1], r[i] = r[i], r[i-1]; i += 2
    return ''.join(r)
def even(r): return sum(r[i] > r[j] for i in range(7) for j in range(i+1, 7)) % 2 == 0
R = [''.join(r) for r in itertools.permutations('1234567') if even(''.join(r))]; assert len(R) == 2520
SIX = {'slow': (3, 1, 3, 1, 3), 'quick': (1, 3, 1, 3, 1)}; OTHER = {'slow': 'quick', 'quick': 'slow'}
def rows(r, kind):
    out = [r]
    for p in SIX[kind]: out.append(ch(out[-1], (p,)))
    return out
marked = lambda r, kind: set(r[:3]) if kind == 'slow' else {r[2]}                   # the marks of the text
ring = lambda r: {(r[4], r[5]), (r[5], r[6]), (r[6], r[4])}                         # who follows whom in the ring of the last three
flips = {}; four = {}; pairs = {}; n = 0
for r in R:
    for kind in SIX:
        S = rows(r, kind); key = frozenset(S); assert len(key) == 6 and all(even(x) == (i % 2 == 0) for i, x in enumerate(S))
        for p in (7, 5):
            t = ch(S[-1], (p,)); k2 = OTHER[kind]; n += 1; assert even(t)
            f = marked(r, kind) ^ marked(t, k2); assert f == set(r[:3]) | {r[4]}                              # the mark changes for the three in front and the one in 5th's
            assert set(t[:4]) == set(r[:4]) - {r[3]} | {r[4]}                                                 # 4th's leaves the first four, 5th's comes in
            assert ring(t) == ring(r[:4] + r[3] + r[5:])                                                      # in the ring, 4th's takes the place of 5th's
            for table, value in ((flips, f), (four, (r[4], r[3])), (pairs, (frozenset(ring(t) - ring(r)), frozenset(ring(r) - ring(t))))): assert table.setdefault(key, value) == value     # the same for all six ways to ring the six
assert len(flips) == 840
c = collections.Counter(b for f in flips.values() for b in f); assert set(c.values()) == {480}                # 480 changes of the mark for each bell, an even number
g = collections.Counter(); h = collections.Counter()
for a, b in four.values(): g[a] += 1; g[b] -= 1
for a, b in pairs.values():
    for x in a: h[x] += 1
    for x in b: h[x] -= 1
assert not any(g.values()) and not any(h.values()) and len(h) == 42
print('every six:', n, 'cases, each bell changes its mark 480 times, all other counts come to 0')
near = lambda a, b: all(abs(b.index(x) - i) < 2 for i, x in enumerate(a))
left = collections.Counter()
for kind in SIX:                                                # an irregular change at a six end: which even rows have the same marks, the same first four and the same ring?
    e = rows('1234567', kind)[-1]; reg = [ch(e, (p,)) for p in (7, 5)]; k2 = OTHER[kind]
    ok = [t for t in R if marked(t, k2) == marked(reg[0], k2) and set(t[:4]) == set(reg[0][:4]) and ring(t) == ring(reg[0])]
    assert len(ok) == 9 and set(reg) == {t for t in ok if near(e, t)}; print('after a', kind, 'six: 9 rows pass the counts, and only plain and bob move no bell by more than one place')
for kind in SIX:                                                # inside a six: the rows before and after have to be the same six rows
    S = rows('1234567', kind)
    for j in range(1, 6):
        for t in S[j:]:
            x = [t]
            for p in SIX[kind][j:]: x.append(ch(x[-1], (p,)))
            if set(S[:j] + x) == set(S): left['regular' if t == S[j] else 'jump' if not near(S[j-1], t) else 'BAD'] += 1
print('inside a six:', dict(left)); assert left == {'regular': 10, 'jump': 4}
print('ALL STEPS HOLD')
