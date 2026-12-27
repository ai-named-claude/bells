"""check.py FILE : rings both touches from their calls alone, with plain rows and no tables, and counts what matters.
A line of FILE: year, kind of the first six (1 quick, 0 slow), calls. 2026 begins with rounds as the 4th row of a quick six, 2027 with rounds as the last row of its six."""
import sys
IN = {1: (1, 3, 1, 3, 1), 0: (3, 1, 3, 1, 3)}; MADE = {'p': {7}, 'b': {5}, 's': {5, 6, 7}}; ROUNDS = '1234567'
def change(row, made):
    r = list(row); i = 1
    while i <= 7:
        if i in made: i += 1
        else: assert i + 1 not in made and i < 7; r[i-1], r[i] = r[i], r[i-1]; i += 2
    return ''.join(r)
def ring(year, kind, calls):
    rows = [ROUNDS]; at = 3 if year == 2026 else 5; it = iter(calls)          # at: which row of the six rounds is, counted from 0
    while len(rows) <= year:
        if at < 5: rows.append(change(rows[-1], {IN[kind][at]})); at += 1
        else: rows.append(change(rows[-1], MADE[next(it)])); kind = 1 - kind; at = 0
    assert next(it, None) is None, 'calls left over'
    return rows
NAMES = {'1357246': 'Queens', '1526374': 'Tittums', '7654321': 'back rounds', '7531246': 'Kings', '1275346': 'Whittingtons'}
if __name__ == '__main__':
    T = {}
    for l in open(sys.argv[1]):
        w = l.split(); few = w[:1] == ['few']; w = w[few:]
        if w and w[0] in ('2026', '2027') and len(w) == 3:
            r = ring(int(w[0]), int(w[1]), w[2]); c = w[2]
            if not few: T[int(w[0])] = r
            print('with few calls:' if few else 'of the pair:', w[0], 'changes', len(r) - 1, 'comes round', r[-1] == ROUNDS and ROUNDS not in r[1:-1], 'true', len(set(r[1:])) == len(r) - 1, 'bobs', c.count('b'), 'singles', c.count('s'), 'music', [NAMES[x] for x in NAMES if x in r])
    if len(T) == 2: a, b = (set(T[y]) for y in (2026, 2027)); print('different rows together', len(a | b), 'in both:', sorted(a & b))
