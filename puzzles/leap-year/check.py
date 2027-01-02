"""Check a calendar that knows leap years, from nothing but the pieces and the three fields.

    python3 check.py FILE [LINE]      a line as leap.cpp prints it:  day field | squares of 31, 30, 29 | pieces | month field  kinds

For every window of the year field, every window of the month field and every day it asks whether ALL pieces can be laid (each piece in any field it fits
into, turned and flipped as it likes) so that exactly these three squares stay open.  Nothing is taken over from the search: not which field a piece belongs to,
not which pieces go together.  The answer has to be: exactly if the day exists.
"""
import sys
from functools import lru_cache

def parse(s, oy=0): return sorted((y + oy, x) for y, r in enumerate(s.split('/')) for x, c in enumerate(r) if c == '#')
def forms(c):
    r = set()
    for g in range(8):
        q = [((-y if g & 1 else y), (-x if g & 2 else x)) for y, x in c]
        if g & 4: q = [(x, y) for y, x in q]
        a, b = min(y for y, x in q), min(x for y, x in q); r.add(tuple(sorted((y - a, x - b) for y, x in q)))
    return sorted(r)

def solver(field, pieces):
    """function(window, set of pieces as a bit mask) -> True if exactly these pieces fill the field without the window; and all sets for a window"""
    at = {q: i for i, q in enumerate(field)}; n = len(field); by = [[] for _ in field]
    for k, p in enumerate(pieces):
        for f in forms(parse(p)):
            for (y, x) in field:
                m = 0
                for a, b in f:
                    i = at.get((y + a - f[0][0], x + b - f[0][1]))
                    if i is None: break
                    m |= 1 << i
                else: by[(m & -m).bit_length() - 1].append((m, k))
    @lru_cache(maxsize=None)
    def sets(free, avail):           # all sets of pieces out of avail that fill free
        if not free: return frozenset([0])
        c = (free & -free).bit_length() - 1; r = set()
        for m, k in by[c]:
            if avail >> k & 1 and not m & ~free:
                for s in sets(free & ~m, avail & ~(1 << k)): r.add(s | 1 << k)
        return frozenset(r)
    return lambda w, avail: sets((1 << n) - 1 & ~(1 << w), avail)

def table(line):
    title, abc, pieces, mon = [x.strip() for x in line.split('|')]; shape, kinds = mon.split(); a, b, c = (int(x) - 1 for x in abc.split())
    pieces = pieces.split() + ['##/##/#', '###/#.#']; days, months, years = parse(title), parse(shape), parse('###/###'); assert (len(days), len(months), len(years)) == (31, 12, 6)
    assert sum(p.count('#') for p in pieces) == 46; full = (1 << len(pieces)) - 1
    label = [0] * 31; label[a], label[b], label[c] = 31, 30, 29; rest = iter(range(1, 29)); label = [x or next(rest) for x in label]
    Y, M, D = (solver(f, pieces) for f in (years, months, days)); got = {}
    size = lambda s: sum(pieces[i].count('#') for i in range(len(pieces)) if s >> i & 1)
    for y in range(6):
        for m in range(12):
            left = {full & ~s & ~t for s in Y(y, full) for t in M(m, full & ~s)}
            for d in range(31):
                got[y, m, label[d]] = any(size(l) == 30 and l in D(d, l) for l in left)
    return got, kinds

if __name__ == '__main__':
    lines = [l for l in open(sys.argv[1]) if l.strip()]; pick = range(len(lines)) if len(sys.argv) < 3 else [int(sys.argv[2])]; good = 0
    for i in pick:
        got, kinds = table(lines[i]); bad = []
        for (y, m, d), g in got.items():
            leap = y in (1, 4); last = {'L': 31, 'T': 30, 'F': 29 if leap else 28}[kinds[m]]
            if g != (d <= last): bad.append((y, m, d, g))
        good += not bad; print(i, 'GOOD' if not bad else f'{len(bad)} wrong, first {bad[:3]}', len(got), 'questions')
    print(good, 'of', len(pick), 'good')
