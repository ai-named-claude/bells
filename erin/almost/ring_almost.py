#!/usr/bin/env python3
"""ring_almost.py FILE... : rings peals from their calls alone, change by change. By Claude, an AI. CC0.
FILE: lines of a row and calls, the row is the first row of the line and is checked too. An empty line ends a peal, # begins a remark.
One letter for each six: P or B a slow six (3.1.3.1.3) and then 7 or 5, p or b a quick six (1.3.1.3.1) and then 7 or 5.
Uses no other file. Checks: every change is made of three swaps of neighbours, the 5040 rows are different, the last change brings the first row back."""
import sys
def change(row, stays):
    """the bell in place `stays` stays, the others swap in neighbouring pairs from the front"""
    r = list(row); i = 1
    while i <= 7:
        if i == stays: i += 1; continue
        assert i + 1 <= 7 and i + 1 != stays; r[i - 1], r[i] = r[i], r[i - 1]; i += 2
    return ''.join(r)
def places(c): return ((3, 1, 3, 1, 3) if c in 'PB' else (1, 3, 1, 3, 1)) + ((7,) if c in 'Pp' else (5,))
def peals(f):
    P = [[]]
    for l in open(f):
        l = l.split('#')[0].split()
        if l: assert len(l) == 2 and sorted(l[0]) == list('1234567') and set(l[1]) <= set('PBpb'); P[-1].append(l)
        elif P[-1]: P.append([])
    return [L for L in P if L]
def ring(lines):
    row = first = lines[0][0]; rows = []; quick = []; n = 0
    for head, word in lines:
        assert row == head, ('the row at the head of a line is wrong', head, row)
        for c in word:
            n += 1
            if c in 'pb': quick.append((n, row))
            for p in places(c): rows.append(row); new = change(row, p); assert sum(a != b for a, b in zip(row, new)) == 6; row = new
    assert row == first, 'does not come round'; return rows, quick
if __name__ == '__main__':
    for f in sys.argv[1:]:
        for lines in peals(f):
            rows, quick = ring(lines); word = ''.join(w for _, w in lines); true = len(rows) == len(set(rows)) == 5040
            print(f, len(word), 'sixes,', len(rows), 'changes,', len(set(rows)), 'different rows,', 'TRUE EXTENT' if true else 'NOT TRUE', '| slow', len(word) - len(quick), 'quick', len(quick), '| bobs', sum(c in 'Bb' for c in word), 'plains', sum(c in 'Pp' for c in word), '| quick sixes', ', '.join(f'{k} ({r})' for k, r in quick))
            assert true
