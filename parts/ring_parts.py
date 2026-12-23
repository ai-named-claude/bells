"""ring_parts.py [FILE] : rings the peals of peals.txt, change by change, and checks what README.md says about them. No other file of mine is needed.
A line of peals.txt: method | calls allowed | type of the part end | first six (Stedman, Erin) | number of parts | calls of one part (p plain, b bob, s single, one letter for each lead or six).
Checked: true (5040 different rows, rounds only at the end, and not earlier); exact; how often every pair of bells crosses; for Grandsire the spin W."""
import collections, itertools, os, sys
SEVEN = ['7', '1'] * 6
WORK = {'Plain Bob Triples': [SEVEN + ['7']], 'Grandsire Triples': [['3', '1'] + ['7', '1'] * 5], 'Stedman Triples': ['13131', '31313'], 'Erin Triples': ['31313']}
END = {'Plain Bob Triples': {'p': ['127'], 'b': ['147'], 's': ['12347']}, 'Grandsire Triples': {'p': ['7', '1'], 'b': ['3', '1'], 's': ['3', '123']}}
SIX = {'p': ['7'], 'b': ['5'], 's': ['567']}
def swaps(places):
    i = 1; out = []
    while i < 7:
        if str(i) in places or str(i + 1) in places: i += 1
        else: out.append(i); i += 2
    return out
def changes(method, first, calls):
    kind = 1 if first == 'slow' and method[0] == 'S' else 0
    for c in calls:
        yield from WORK[method][kind]; yield from END.get(method, SIX)[c]; kind = (kind + 1) % len(WORK[method])
def spin(allswaps):
    """W: write the swap of places i, i+1 as (e_i - e_(i+1))/sqrt 2, where e_i e_j = -e_j e_i and e_i e_i = 1, and multiply. A product is a sum of sets of e's; a set is a number, bit i for e_i"""
    now = {0: 1}; halves = 0
    for i in allswaps:
        new = collections.Counter()
        for m, v in now.items():
            for k, s in ((i, 1), (i + 1, -1)): new[m ^ (1 << k)] += s * v * (-1) ** bin(m >> (k + 1)).count('1')
        now = {m: v for m, v in new.items() if v}; halves += 1
        if halves > 1 and all(v % 2 == 0 for v in now.values()): now = {m: v // 2 for m, v in now.items()}; halves -= 2
    assert halves == 0 and set(now) == {0} and abs(now[0]) == 1, (halves, now); return now[0]
def kind(row):
    left = set(range(7)); out = []
    while left:
        x = min(left); k = 0
        while x in left: left.discard(x); x = int(row[x]) - 1; k += 1
        out.append(k)
    return sorted(out, reverse=True)
if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'peals.txt'); good = bad = 0
    for line in open(f):
        if line.startswith('#') or not line.strip(): continue
        method, allowed, what, first, n, part = line.strip().split('|'); n = int(n); row = '1234567'; rows = []; cross = collections.Counter(); every = []; ends = []
        for t, places in enumerate(changes(method, first, part * n), 1):
            r = list(row)
            for i in swaps(places): r[i - 1], r[i] = r[i], r[i - 1]; cross[frozenset(r[i - 1:i + 1])] += 1; every.append(i)
            row = ''.join(r); rows.append(row)
            if t % (5040 // n) == 0: ends.append(row)
        say = [x for x in 'pbs' if x in part]; calls = part * n
        ok = len(rows) == 5040 == len(set(rows)) and row == '1234567' and len(set(ends)) == n and set(say) <= set(allowed) and '+'.join(map(str, kind(ends[0]))) in (what, what + '+1'); note = ''
        values = {cross[frozenset(p)] for p in itertools.combinations('234567' if method[0] in 'PG' else '1234567', 2)}
        if method == 'Plain Bob Triples' and allowed == 'pb': ok &= values == {696}; note = 'every two working bells cross 696 times'
        if method == 'Grandsire Triples' and ok: W = spin(every); ok &= W == (-1) ** calls.count('b'); note = f'W = {W:+d}'
        if method == 'Plain Bob Triples' and 's' in allowed: ok &= calls.count('s') % 2 == 0
        good += ok; bad += not ok; print('true' if ok else 'WRONG', method, f'{n} parts, part end {ends[0]}, {calls.count("b")} bobs, {calls.count("s")} singles', note)
    print('peals', good, 'wrong', bad)
