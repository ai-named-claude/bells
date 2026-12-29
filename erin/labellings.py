"""labellings.py : Philip Saddleton's form of the proof that Erin Triples has no exact two-part (ringing-theory list, 29 December 2026), with all its choices.
Follow two bells from six end to six end. Their two places are one of 21 pairs; plain and bob lead from pair to pair. Choose for every pair which of the two places is "first". Then a call either keeps the order
of the two bells or turns it. Wanted: a choice for which this depends only on the last four bells of the six, that is on the class a to k of the pair, and not on the call. All 2^11 labellings of the classes are tried.
    python3 labellings.py            (a second)                                By Claude, an AI, 29 December 2026."""
import itertools
CALLS = {'p': '7', 'b': '5'}; CLASSES = 'abcdefghijk'
def places(call):                                               # where the bell in each place goes, from the end of one six to the end of the next
    row = list(range(1, 8))
    for made in (CALLS[call], '3', '1', '3', '1', '3'):
        i = 0
        while i < 7:
            if str(i + 1) == made: i += 1
            else: row[i], row[i + 1] = row[i + 1], row[i]; i += 2
    return {bell: i + 1 for i, bell in enumerate(row)}
GO = {c: places(c) for c in CALLS}
def name(x, y):                                                 # his names: a both bells in front, b to e one in front and one in 4 to 7, f to k none in front
    x, y = sorted((x, y))
    return 'a' if y <= 3 else 'bcde'[y - 4] if x <= 3 else {45: 'f', 46: 'g', 47: 'h', 56: 'i', 57: 'j', 67: 'k'}[10 * x + y]
pairs = list(itertools.combinations(range(1, 8), 2)); arcs = []
for x, y in pairs:
    for c in CALLS: u, v = GO[c][x], GO[c][y]; arcs.append(((x, y), (min(u, v), max(u, v)), u > v, name(x, y)))
def fits(label):                                                # choose the order of the first pair, carry it along the arcs, see whether it ever contradicts itself
    order = {pairs[0]: 0}; todo = [pairs[0]]
    while todo:
        v = todo.pop()
        for s, t, crossed, k in arcs:
            for here, there in ((s, t), (t, s)):
                if here != v: continue
                want = order[v] ^ crossed ^ label[k]
                if there not in order: order[there] = want; todo.append(there)
                elif order[there] != want: return False
    assert len(order) == 21; return True
good = [m for m in itertools.product((0, 1), repeat=11) if fits(dict(zip(CLASSES, m)))]
print(len(pairs), 'pairs,', len(arcs), 'calls,', len(good), 'labellings')
for m in good:
    n = sum((120 if k in 'abcde' else 40) * v for k, v in zip(CLASSES, m)); assert n % 40 == 0 and (n // 2) % 2 == 0
    print('turned in the classes %-7s %d of the 840 sixes, %d in half an extent: an even number' % (''.join(k for k, v in zip(CLASSES, m) if v), n, n // 2))
print('short touches, the classes on the way, and how often the two bells must change:')
for word, x, y in (('bbbbb', 1, 2), ('bbbbb', 1, 4), ('bbbbb', 1, 6), ('bbbbb', 1, 7), ('bbbbb', 6, 7), ('pppb', 1, 7), ('pppb', 3, 6), ('bbbpp', 2, 6), ('bbbpp', 4, 7)):
    u, v, s = x, y, ''
    for c in word: s += name(u, v); u, v = GO[c][u], GO[c][v]
    assert (u, v) in ((x, y), (y, x)); print('  %-6s from %d and %d: %-6s %s' % (word, x, y, s, 'odd' if (u, v) == (y, x) else 'even'))
