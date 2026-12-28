"""ring.py : rings the extents in extents.txt row by row. Checks that every row comes once and rounds at the end, and then really strikes out every block of up to k rows and looks whether what is left still has legal changes only. Plain Python, a few seconds."""
from math import factorial
def ring(row, places):
    row = list(row); i = 0; n = len(row)
    while i < n:
        if str(i+1) in places: i += 1
        else: assert i+1 < n and str(i+2) not in places; row[i], row[i+1] = row[i+1], row[i]; i += 2
    return ''.join(row)
legal = lambda a, b: a != b and all(abs(i-b.index(c)) <= 1 for i, c in enumerate(a))
for line in open('extents.txt'):
    if line[0] == '#': continue
    n, parts, k, word = line.split(); n, parts, k = int(n), int(parts), int(k); word = word.split('.'); row = '1234567890'[:n]; rows = []
    for c in word*parts: rows.append(row); row = ring(row, c if c != 'x' else '')
    N = len(rows); assert N == factorial(n) == len(set(rows)) and row == rows[0]
    bad = [sum(not legal(rows[i], rows[(i+s+1) % N]) for i in range(N)) for s in range(k+2)]          # s rows struck out after row i
    assert not any(bad[:k+1]); print(f'{n} bells, {parts} parts of {N//parts} rows: {N} rows, each once, back to rounds. Strike out any {k} rows in a row or fewer: always legal ({N*k} cases tried). With {k+1} rows it fails at {bad[k+1]} of {N} places')
