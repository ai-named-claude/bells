"""ring.py FILE : rings a half Erin, half Stedman peal from its calls, without anything from the search. The file has a line "PARTEND START ..." and lines "ERIN calls" and "STEDMAN calls".
One letter for each six end: P plain (7), B bob (5), S single (567); the last letter is small: this call is rung in the last part only, in the other parts the other one (bob for single, single for bob). By Claude, an AI. CC0."""
import sys, re
def change(row, place):
    r = list(row); i = 0
    while i < 6:
        if str(i + 1) in place: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return ''.join(r)
assert change('1234567', '3') == '2135476' and change('1234567', '1') == '1325476' and change('1234567', '7') == '2143657' and change('1234567', '5') == '2143576' and change('1234567', '567') == '2143567'
CALL = {'P': '7', 'B': '5', 'S': '567'}; SIX = {'slow': '31313', 'quick': '13131'}
def ring(erin, sted, start, parts):
    """all rows from the first (rounds) on, the row after the last change, the part ends, the halfway row"""
    row = '1234567'; rows = []; ends = []; half = None
    for calls, kinds in ((erin, ['slow'] * len(erin)), (sted, [('quick', 'slow')[(i + (start == 's')) % 2] for i in range(len(sted))])):
        for p in range(parts):
            for i, (c, k) in enumerate(zip(calls, kinds)):
                rows.append(row)
                for x in SIX[k]: row = change(row, x); rows.append(row)
                if c in 'bs': c = {'b': 'B', 's': 'S'}[c] if p == parts - 1 else {'b': 'S', 's': 'B'}[c]
                row = change(row, CALL[c])
            ends.append(row)
        if half is None: half = row
    return rows, row, ends, half
if __name__ == '__main__':
    t = open(sys.argv[1]).read(); e = re.search(r'ERIN ([PBS]+[bs])\b', t).group(1); s = re.search(r'STEDMAN ([PBS]+[bs])\b', t).group(1); st = re.search(r'\b[1-7]{7} ([qs]) ', t).group(1); n = 420 // len(e)
    rows, last, ends, half = ring(e, s, st, n); assert len(e) == len(s)
    print(n, 'parts in each half,', len(e), 'sixes a part; Stedman starts', {'q': 'quick', 's': 'slow'}[st]); print('part ends', ' '.join(ends[:n]), '|', ' '.join(ends[n:])); print('halfway row', half, '; after the last change', last)
    all_ = e[:-1] * n + s[:-1] * n; ee = [x for w in (e, s) for x in ([{'b': 'S', 's': 'B'}[w[-1]]] * (n - 1) + [w[-1].upper()])]; print('calls: bobs', all_.count('B') + ee.count('B'), 'singles', all_.count('S') + ee.count('S'), '; in a part, Erin', e.count('B'), 'bobs', e.count('S'), 'singles, Stedman', s.count('B'), s.count('S'), 'without the last call')
    ok = len(rows) == 5040 == len(set(rows)) and last == '1234567' and half == '1234576'; print(len(rows), 'rows,', len(set(rows)), 'different:', 'TRUE EXTENT' if ok else 'FALSE'); sys.exit(not ok)
