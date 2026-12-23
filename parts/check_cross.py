"""check_cross.py ERIN-DIR EXAMPLES-DIR : counts crossings in real, rung solutions, pair by pair, with no algebra at all.
1. the 60 kinds of weak solutions of Erin (kinds60.txt): every pair must cross a multiple of 4 times.  2. Stedman's bobs-only peal: there other values must occur, or the count shows nothing.
3. the exact peals of Plain Bob Triples and Grandsire Triples found by parts_sat (through check_examples.txt, one per line: name, calls of one part, n)."""
import collections, itertools, sys
sys.path.insert(0, sys.argv[1])


def change(r, places):
    r = list(r); i = 0
    while i < len(r):
        if i + 1 in places: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return ''.join(r)


def crossed(r, places):
    i = 0
    while i < len(r):
        if i + 1 in places: i += 1
        else: yield ''.join(sorted(r[i] + r[i + 1])); i += 2


def six(start, notation, C, rows):
    r = start
    for p in notation: rows.append(r); C.update(crossed(r, p)); r = change(r, p)
    return r


def show(C, bells): return dict(sorted(collections.Counter(C[a + b] for a, b in itertools.combinations(bells, 2)).items()))


vals = collections.Counter(); n = 0
for line in open(sys.argv[1] + '/kinds60.txt'):
    if line[0] == '#' or not line.strip(): continue
    C = collections.Counter(); rows = []
    for e in line.split(): six(e[:7], [{3}, {1}, {3}, {1}, {3}, {7} if e[7] == 'p' else {5}], C, rows)
    assert len(rows) == 5040 == len(set(rows)); n += 1; vals.update(C[a + b] for a, b in itertools.combinations('1234567', 2))
print('Erin,', n, 'kinds: values of the', sum(vals.values()), 'pairs:', dict(sorted(vals.items())), '| all multiples of 4:', all(v % 4 == 0 for v in vals))
C = collections.Counter(); rows = []
for line in open(sys.argv[1] + '/stedman-peal.txt'):
    if not line.strip() or not line[0].isdigit(): continue
    s, c = line.split(); six(s[:7], ([{1}, {3}, {1}, {3}, {1}] if s[7] == 'q' else [{3}, {1}, {3}, {1}, {3}]) + [{7} if c == 'p' else {5}], C, rows)
assert len(rows) == 5040 == len(set(rows)); print("Stedman's peal: ", show(C, '1234567'))
LEAD = {'Plain Bob Triples': ([{7}, {1}] * 6 + [{7}], {'p': [{1, 2, 7}], 'b': [{1, 4, 7}], 's': [{1, 2, 3, 4, 7}]}), 'Grandsire Triples': ([{3}, {1}] + [{7}, {1}] * 5, {'p': [{7}, {1}], 'b': [{3}, {1}], 's': [{3}, {1, 2, 3}]})}
for line in open(sys.argv[2]):
    name, calls, times = line.rstrip('\n').split('|'); lead, end = LEAD[name]; C = collections.Counter(); rows = []; r = '1234567'
    for c in calls * int(times): r = six(r, lead + end[c], C, rows)
    assert r == '1234567' and len(rows) == 5040 == len(set(rows)); s = calls.count('s') * int(times); two = sum(C[a + b] % 4 == 2 for a, b in itertools.combinations('234567', 2)); odd = sum(C[a + b] % 2 for a, b in itertools.combinations('234567', 2))
    print(f'{name} {times} parts, {calls.count("b") * int(times)} bobs, {s} singles; crossings without the treble: {show(C, "234567")}; pairs with 2 modulo 4: {two}, odd: {odd}; singles = 2 * pairs modulo 4: {s % 4 == 2 * two % 4}')
