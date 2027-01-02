"""The 32 islands: what they are, each described by where the little words stand."""
from collections import Counter, defaultdict
from tables import A, B, ALL
ALL = sorted(ALL); IN = set(ALL); assert len(ALL) == 3312
def island(x):
    S = {x}; q = [x]
    while q:
        u = q.pop()
        for i in range(7):
            v = u[:i] + u[i+1] + u[i] + u[i+2:]
            if v in IN and v not in S: S.add(v); q.append(v)
    return S
L = []; seen = set()
for x in ALL:
    if x not in seen: I = island(x); seen |= I; L.append(I)
L.sort(key=lambda I: (-len(I), min(I))); assert len(L) == 32 and sum(map(len, L)) == 3312
def what(x):
    a, b = sorted((x.index('t'), x.index('S'))); little = lambda s: ''.join(sorted(c for c in s if c in 'Tsq')); return 'tibi first' if x[a] == 't' else 'sidera first', little(x[:a]), little(x[a+1:b]), little(x[b+1:])
if __name__ == '__main__':
    little = lambda c: c in 'Tsq'; T = defaultdict(list)
    for I in L:
        if all(little(x[6]) and little(x[7]) for x in I): k = 'two little words'
        elif all(little(x[7]) and not little(x[6]) for x in I): k = 'bi of tibi and a little word'
        else: k = 'a long word, always the same one'; assert len({x[7] for x in I}) == 1 and x[7] in 'dVc'
        first = {what(x)[0] for x in I}; assert len(first) == 1; w = {what(x) for x in I}; turned = sum(x in B for x in I)
        T[k, first.pop(), 'dotes or caelo' if I and min(I)[7] in 'dc' else 'Virgo' if min(I)[7] == 'V' else '', len(I), turned, len(w)].append(sorted(w))
    for k, v in sorted(T.items(), key=lambda z: (z[0][0], -z[0][3])): print(len(v), 'islands of', k[3], '| last bar:', k[0], k[2], '|', k[1], '| with Virgo tibi as long short short long:', k[4], '| ways to divide the little words in one island:', k[5])
    print('all', sum(len(v) * k[3] for k, v in T.items()), 'in', sum(len(v) for v in T.values()))
    # can a little word pass sidera?  can it pass tibi, and when?
    past = Counter()
    for x in ALL:
        for i in range(7):
            y = x[:i] + x[i+1] + x[i] + x[i+2:]
            if y in IN:
                u = {x[i], x[i+1]}
                if u & set('Tsq') and u & set('tS'): past['tibi' if 't' in u else 'sidera', x in B, y in B] += 1
                if x[7] in 'dVc' and i == 6: past['last long word moves'] += 1
    print('a little word passes (word, turned before, turned after):', dict(past))
