"""ringout.py [FILE...] : rings peals of Grandsire Triples from their calls (one letter for each lead), row by row from the place notation. Shares no code with the searches.
Lead: 3 1 7 1 7 1 7 1 7 1 7 1 7 1. At the end of it: p = 7 1, b (bob) = 3 1, s (single) = 3 123, h (Holt's single for a bob) = 3 14567, q (Holt's single for a plain lead) = 7 14567."""
import re, sys
END = {'p': ['7', '1'], 'b': ['3', '1'], 's': ['3', '123'], 'h': ['3', '14567'], 'q': ['7', '14567']}
def ring(calls):
    r = '1234567'; rows = []
    for c in calls:
        for x in ['3', '1'] + ['7', '1'] * 5 + END[c]:
            l = list(r); i = 0
            while i < 7:
                if str(i + 1) in x: i += 1
                else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
            r = ''.join(l); rows.append(r)
    return rows
def report(calls):
    rows = ring(calls); out = sum(sum(r[a] > r[b] for a in range(7) for b in range(a + 1, 7)) % 2 for r in rows[13::14]); n = calls.count; holt = n('h') + n('q')
    return f'{len(rows)} changes, {len(set(rows))} different rows, ends in {rows[-1]}: ' + ('TRUE PEAL' if len(rows) == 5040 == len(set(rows)) and rows[-1] == '1234567' else 'not a peal') + f'; {n("b")} bobs, {n("s")} singles, ' + (f'{holt} of Holt\'s singles, ' if holt else '') + f'{n("p")} plain leads, {len(calls) - n("p")} calls; lead heads out of course {out}'
if __name__ == '__main__':
    print('control, bobs only in every lead:', report('b' * 3)); print('control, a false one:', report('p' * 360))
    for f in sys.argv[1:]:
        for m in re.findall(r'[pbshq]{360}', open(f).read()): print(f.split('/')[-1], report(m))
