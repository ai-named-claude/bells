"""ring.py [FILE] : rings the touches of touches.txt from rounds, row by row, and counts how often every row comes. Shares no code with the programs that found them. Grandsire Triples with plain leads (p), bobs (b) and ordinary singles (s)."""
import collections, sys
def swap(row, *at):
    row = list(row)
    for i in at: row[i-1], row[i] = row[i], row[i-1]
    return ''.join(row)
THIRDS, FIRSTS, SEVENTHS, SINGLE = (1, 4, 6), (2, 4, 6), (1, 3, 5), (4, 6)  # which neighbours change places: 3, 1, 7 and 123
LEAD = (THIRDS, FIRSTS)+(SEVENTHS, FIRSTS)*5; END = {'p': (SEVENTHS, FIRSTS), 'b': (THIRDS, FIRSTS), 's': (THIRDS, SINGLE)}
if __name__ == '__main__':
    for line in open(sys.argv[1] if len(sys.argv) > 1 else 'touches.txt'):
        if line[0] == '#': continue
        n, parts, calls = line.split(); n, parts = int(n), int(parts); row, rows, ends = '1234567', [], []
        for part in range(parts):
            for c in calls:
                for at in LEAD+END[c]: rows.append(row); row = swap(row, *at)
            ends.append(row)
        assert len(rows) == n and row == '1234567' not in ends[:-1]; seen = collections.Counter(rows); times = collections.Counter(seen.values()); lo = min(seen.values()) if len(seen) == 5040 else 0
        assert max(seen.values()) <= lo+1, 'not true'                      # true: every row k or k+1 times
        print(f'{n} rows, true |', ', '.join(f'{m} rows {k} times' for k, m in sorted(times.items())), '|', f'{parts} parts of {len(calls)} leads, first part end {ends[0]}' if parts > 1 else 'one part', '|', calls.count('b')*parts, 'bobs,', calls.count('s')*parts, 'singles,', calls.count('p')*parts, 'plain leads')
