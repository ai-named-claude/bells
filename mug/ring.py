"""ring.py [FILE] : rings the touches of touches.txt row by row and counts how often every row comes. Shares no code with the programs that found them. MUG Minor is 34.12.34.-.34.12.34 with 16 at the division end."""
import collections, sys
SWAPS = {'34': (1, 5), '12': (3, 5), '-': (1, 3, 5), '16': (2, 4), '14': (2, 5), '1456': (2,), '36': (1, 4), '1236': (4,)}                          # swap the bells in places i and i+1
END = {'.': '16', 'B': '14', 'S': '1456', 'F': '36', 'T': '1236'}; DIVISION = ('34', '12', '34', '-', '34', '12', '34')
def step(row, pn):
    row = list(row)
    for i in SWAPS[pn]: row[i-1], row[i] = row[i], row[i-1]
    return ''.join(row)
def ring(n, start, calls):
    """n rows from rounds, which is row number `start` of a division; then the next row and its number in its division"""
    row = '123456'; at = start; out = []; calls = iter(calls)
    for _ in range(n): out.append(row); row = step(row, DIVISION[at-1] if at < 8 else END[next(calls)]); at = at % 8+1
    return out, row, at
if __name__ == '__main__':
    for line in open(sys.argv[1] if len(sys.argv) > 1 else 'touches.txt'):
        if line[0] == '#': continue
        name, parts, start, text = line.split(); n, parts, start = int(name), int(parts), int(start); rows, last, at = ring(n, start, text*parts); assert last == '123456'
        seen = collections.Counter(rows); lo = min(seen.values()) if len(seen) == 720 else 0; assert max(seen.values()) <= lo+1                          # true: every row n or n+1 times
        ends = [rows[n//parts*k] for k in range(1, parts)]; assert '123456' not in ends; times = collections.Counter(seen.values())
        print(n, 'rows, true |', ', '.join(f'{m} rows {k} times' for k, m in sorted(times.items())), f'| from row {start} to row {at} of a division |', f'{parts} parts, part ends '+' '.join(ends) if parts > 1 else 'one part', '|', ', '.join(f'{text.count(c)} x {END[c]}' for c in 'BSFT' if c in text), 'in a part' if parts > 1 else '')
