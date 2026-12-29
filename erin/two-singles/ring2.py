"""Rings peals of Erin Triples with two singles from the output of fewest.cpp: python3 ring2.py V FILE [show]
Each line: bobs, then 840 times start+call (s: the six before a single). Follows the calls row by row from the place notation, checks 5040 rows, rounds, two singles, and counts different callings (circular words; the same peal begun elsewhere, or with other names for the bells, counts once)."""
import sys
def ch(r, p):
    r = list(r); i = 1
    while i <= 7:
        if i in p: i += 1
        else: r[i-1], r[i] = r[i], r[i-1]; i += 2
    return ''.join(r)
def last(r):
    for p in (3, 1, 3, 1, 3): r = ch(r, (p,))
    return r
seen = {}; both = {}; n = 0
for l in open(sys.argv[2]):
    w = l.split(); b = int(w[0]); call = {x[:7]: x[7] for x in w[1:]}; assert len(call) == 840; by = {last(s): s for s in call}
    into = {ch(last(s), (7,) if c == 'p' else (5,)): s for s, c in call.items() if c != 's'}
    # begin with the six after a single: its first row is 1234567
    r = '1234567'; rows = set(); word = ''; fw = True
    for k in range(840):
        x = r
        for p in (3, 1, 3, 1, 3, None):
            assert x not in rows; rows.add(x); x = ch(x, (p,)) if p else x
        # x = last row; forwards the call is that of the start r, backwards the call that led into the six
        if fw: c = call[r]
        else: s = by[r]; c = call[into[s]] if s in into else 's'
        word += c; r = ch(x, {'p': (7,), 'b': (5,), 's': (5, 6, 7)}[c]); fw ^= c == 's'
    assert r == '1234567' and len(rows) == 5040 and word.count('s') == 2 and word.count('b') == b, (r, len(rows), word.count('s'), word.count('b')); n += 1
    rot = lambda q: min(q[i+1:] + q[:i+1] for i in range(840) if q[i] == 's'); f, g = rot(word), rot(word[::-1]); seen.setdefault(f, word); both.setdefault(min(f, g), word)
print(sys.argv[1], 'lines', n, 'all true with two singles;', len(seen), 'different callings,', len(both), 'if a calling and its reverse count as one')
if len(sys.argv) > 3: q = min(both); print('\n'.join(' '.join(q[i:i+10] for i in range(j, min(j+60, 840), 10)).upper() for j in range(0, 840, 60)))
