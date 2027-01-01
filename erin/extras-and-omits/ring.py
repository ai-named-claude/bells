"""ring.py : rings the extent of extent.txt from rounds, and then tries every way to give the 20 parts a letter A, O, X or B.
A = the part as it stands. O = its two bobs in the line OMIT are plains. X = the two plains in the line EXTRA are bobs. B = both.
S and L: the line SHORT names two plains i and j. S has a single at i and goes straight on after j. L has a single at j, rings the sixes from i to j once more, with the plain at j this time, and goes on.
By Claude, an AI, 1 January 2027. CC0."""
import collections, itertools, os, re
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extent.txt')).read(); field = lambda k: re.search(rf'(?m)^{k} (.+)$', T).group(1)
A = field('PART').replace(' ', ''); omit, extra, (i, j) = ([int(x) - 1 for x in field(k).split()] for k in ('OMIT', 'EXTRA', 'SHORT')); ORDER = field('ORDER')
def change(row, place):
    r = list(row); k = 0
    while k < 6:
        if str(k + 1) in place: k += 1
        else: r[k], r[k + 1] = r[k + 1], r[k]; k += 2
    return ''.join(r)
assert change('1234567', '3') == '2135476' and change('1234567', '5') == '2143576' and change('1234567', '567') == '2143567'
CALL = {'P': '7', 'B': '5', 'S': '567'}
def ring(calls, row):
    out = []
    for c in calls:
        for x in (CALL[c], '3', '1', '3', '1', '3'): row = change(row, x); out.append(row)
    return out
def put(calls, places, old, new):
    assert all(calls[k] == old for k in places); return ''.join(new if k in places else c for k, c in enumerate(calls))
assert A[i] == A[j] == 'P'
W = {'A': A, 'O': put(A, omit, 'B', 'P'), 'X': put(A, extra, 'P', 'B'), 'S': A[:i] + 'S' + A[j + 1:], 'L': A[:j] + 'S' + A[i + 1:j] + 'P' + A[j + 1:]}; W['B'] = put(W['O'], extra, 'P', 'B')
if __name__ == '__main__':
    calls = ''.join(W[p] for p in ORDER); rows = ring(calls, '1234567'); ends = []; r = '1234567'
    for p in ORDER: r = ring(W[p], r)[-1]; ends.append(r)
    print(len(rows), 'rows,', len(set(rows)), 'different, the last one', rows[-1]); print(calls.count('B'), 'bobs,', calls.count('S'), 'singles,', calls.count('P'), 'plains; sixes in A, S, L:', len(A), len(W['S']), len(W['L']))
    print('part ends:', ' '.join(p + ' ' + e for p, e in zip(ORDER, ends))); assert len(rows) == len(set(rows)) == 5040 and rows[-1] == '1234567'
    # every true choice of letters A, O, X, B for the 20 parts
    heads = sorted(set(ends)); assert len(heads) == 20; P = {(h, p): ring(W[p], h) for h in heads for p in 'AOXB'}; S = {k: frozenset(v) for k, v in P.items()}; assert all(len(v) == 252 for v in S.values())
    need = collections.defaultdict(list)
    for k, v in S.items():
        for x in v: need[x].append(k)
    assert len(need) == 5040; found = collections.Counter(); example = {}
    def go(used, chosen):
        h = next((h for h in heads if h not in chosen), None)
        if h is None:
            seen = set(); n = 0; words = []
            for s in heads:
                if s in seen: continue
                n += 1; w = ''; x = s
                while x not in seen: seen.add(x); w += chosen[x]; x = P[x, chosen[x]][-1]
                words.append(w)
            found[n] += 1
            if n == 2: example.setdefault(tuple(sorted(min(w[k:] + w[:k] for k in range(len(w))) for w in words)), 0); example[tuple(sorted(min(w[k:] + w[:k] for k in range(len(w))) for w in words))] += 1
            return
        for p in 'AOXB':
            if not S[h, p] & used: go(used | S[h, p], {**chosen, h: p})
    go(frozenset(), {}); print('true choices of A, O, X, B:', sum(found.values()), '; number of rounds:', dict(sorted(found.items())))
    for w, n in sorted(example.items(), key=lambda t: (sum(c != 'A' for c in ''.join(t[0])), t))[:4]: print('  two rounds:', ' + '.join(w), 'in', n, 'ways')
