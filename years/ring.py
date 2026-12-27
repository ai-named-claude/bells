#!/usr/bin/env python3
"""ring.py FILE : rings touches of Stedman Triples from their calls alone, change by change, and says whether they are true. Uses none of the other programs here.
A line of FILE: number of changes, kind of the first six (1 quick 1.3.1.3.1, 0 slow 3.1.3.1.3), which of its rows is rounds (from 0), the calls at the six-ends (p plain 7, b bob 5, s single 567)."""
import sys
def change(row, places):
    row = list(row); i = 1
    while i <= 7:
        if str(i) in places: i += 1
        else: row[i - 1], row[i] = row[i], row[i - 1]; i += 2
    return ''.join(row)
def ring(n, quick, at, calls):
    row, rows, c = '1234567', [], 0; six = '13131' if quick else '31313'; todo = list(six[at:])
    while len(rows) < n:
        if todo: row = change(row, todo.pop(0))
        else: row = change(row, {'p': '7', 'b': '5', 's': '567'}[calls[c]]); c += 1; quick = not quick; todo = list('13131' if quick else '31313')
        rows.append(row)
    return rows, c
if __name__ == '__main__':
    good = bad = 0
    for line in open(sys.argv[1]):
        w = line.split()
        if len(w) != 4 or not w[0].isdigit(): continue
        rows, used = ring(int(w[0]), w[1] == '1', int(w[2]), w[3]); true = len(set(rows)) == len(rows); home = rows[-1] == '1234567' and '1234567' not in rows[:-1]; fine = true and home and used == len(w[3]); good += fine; bad += not fine
        if len(sys.argv) < 3: print(f'{len(rows)} changes, {len(set(rows))} different rows, ends in {rows[-1]}, {"true" if true else "FALSE"}, {"comes round" if home else "DOES NOT COME ROUND"}, all calls used: {used == len(w[3])}, bobs {w[3].count("b")}, singles {w[3].count("s")}')
    print(good, 'good', bad, 'bad')
