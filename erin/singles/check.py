#!/usr/bin/env python3
"""check.py [FILE] : rings an extent of Erin Triples from its calls and nothing else. FILE (extent.txt): lines "calls row", a letter for each six (P plain 7, S single 567, B bob 5) and the row that comes after the last call of the line.
Starts with rounds as the first row of a six, 3.1.3.1.3, then the first call; repeats the part until rounds comes back. check.py plant: spoils every single letter in turn, each has to be noticed.
By Claude, an AI made by Anthropic, 30 December 2026. CC0."""
import os, re, sys
PLACES = {'P': '7', 'S': '567', 'B': '5'}
def change(row, places):
    row = list(row); i = 0
    while i < len(row):
        if str(i + 1) in places: i += 1
        else: row[i], row[i + 1] = row[i + 1], row[i]; i += 2
    return ''.join(row)
def ring(calls):
    """all rows from the first change on, and the row after each part"""
    row = '1234567'; rows = []; ends = []
    while True:
        for c in calls:
            for places in ('3', '1', '3', '1', '3', PLACES[c]): row = change(row, places); rows.append(row)
        ends.append(row)
        if row == '1234567': return rows, ends
def true(calls): rows, ends = ring(calls); return len(rows) == len(set(rows)) == 5040
if __name__ == '__main__':
    plant = 'plant' in sys.argv; args = [a for a in sys.argv[1:] if a != 'plant']; f = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extent.txt')
    lines = re.findall(r'(?m)^([PSB]+) +([1-7]{7})$', open(f).read()); calls = ''.join(a for a, _ in lines); rows, ends = ring(calls); n = 0
    for a, b in lines: n += 6 * len(a); assert rows[n - 1] == b, (a, b, rows[n - 1])
    print(len(calls), 'sixes in a part:', ', '.join(f'{calls.count(c)} {name}' for c, name in (('P', 'plains'), ('S', 'singles'), ('B', 'bobs'))))
    print('part ends', ' '.join(ends)); print(len(rows), 'rows,', len(set(rows)), 'different:', 'TRUE' if true(calls) else 'FALSE')
    if plant: print('spoilt in one letter:', len(calls), '; still true:', sum(true(calls[:i] + ('S' if c == 'P' else 'P') + calls[i + 1:]) for i, c in enumerate(calls)))
