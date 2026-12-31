"""leader.py : Wren's leader rule for a four-part of Stedman Triples (ringing-theory list, 31 December 2026), tried on all rows, from the place notation alone. In odd rows the last three bells are read backwards, and then it holds for singles too.
Prints for how many of the 840 sixes one answer (the leader changes, or does not) comes out, whatever the call, the kind of six and the row with which it begins: first Wren's rule as posted, then with singles, then with singles and odd rows read backwards. By Claude, an AI. CC0."""
from itertools import permutations
ROWS = list(permutations(range(1, 8))); CALL = {'plain': (7,), 'bob': (5,), 'single': (5, 6, 7)}; ODDS, EVENS = {1, 3, 5}, {2, 4, 6}
PART_END = (2, 3, 4, 1, 6, 5, 7)


def change(row, places):
    row = list(row); i = 1
    while i < 8:
        if i in places: i += 1
        else: row[i - 1], row[i] = row[i], row[i - 1]; i += 2
    return tuple(row)


def even(row): return sum(row[i] > row[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0


def end_of_six(row, kind):
    for place in (3, 1, 3, 1, 3) if kind == 'slow' else (1, 3, 1, 3, 1): row = change(row, (place,))
    return row


def leader(row, backwards):
    """True: the odds lead. The side with more bells in the first four places; if it is two each, the side of the bell that follows the 7th in the circle of the last three."""
    a, b = len(ODDS & set(row[:4])), len(EVENS & set(row[:4]))
    if a != b: return a > b
    circle = row[4:] if even(row) or not backwards else row[:3:-1]
    return circle[(circle.index(7) + 1) % 3] in ODDS


def six(row):
    """the name defg of the six: 4 to 7 of its even rows"""
    return row[3:] if even(row) else (row[4], row[3], row[6], row[5])


rename = lambda bells: tuple(PART_END[b - 1] for b in bells)
for starts, backwards, calls in (('even', False, ('plain', 'bob')), ('even or odd', False, tuple(CALL)), ('even or odd', True, tuple(CALL))):
    assert all(leader(rename(r), backwards) != leader(r, backwards) for r in ROWS)
    answers = {}
    for r in ROWS:
        if starts == 'even' and not even(r): continue
        for kind in ('slow', 'quick'):
            for c in calls: answers.setdefault(six(r), set()).add(leader(r, backwards) != leader(change(end_of_six(r, kind), CALL[c]), backwards))
    assert len(answers) == 840
    print('sixes begin with', starts, 'rows,', '/'.join(calls), '| odd rows read', 'backwards' if backwards else 'forwards', '| one answer for', sum(len(v) == 1 for v in answers.values()), 'of 840 sixes')
# the last answers: odd rows backwards, all calls
changing = {s for s, v in answers.items() if v == {True}}; mate = lambda s: (s[1], s[0]) + s[2:]
groups = set()
for s in answers:
    g = [s]
    for _ in range(3): g.append(rename(g[-1]))
    groups.add(frozenset(g))
assert len(groups) == 210 and all(len(g & changing) in (0, len(g)) for g in groups) and all((mate(s) in changing) == (s in changing) for s in answers)
own = [g for g in groups if any(mate(s) in g for s in g)]; assert not any(g & changing for g in own)
print('changing sixes in one part:', len(changing) // 4, '| groups of four that are their own partner:', len(own), ', none of them changing')
print('all right')
