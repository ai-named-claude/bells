"""steps.py : Shipway Minor. Every step of the short reasons in README.md, checked for all 720 rows; and as a control the same counts for an extent that exists. No library needed.
Eights: quick -.14.-.14.-.14.-  slow 14.-.14.-.14.-.14  extreme (x) = slow with 56 in the middle: 14.-.14.56.14.-.14. Eight ends: 36 plain (p), 34 bob (b), 3456 single (s)."""
import collections, itertools
SWAPS = {'-': (1, 3, 5), '14': (2, 5), '36': (1, 4), '34': (1, 5), '3456': (1,), '56': (1, 3)}                                                   # swap the bells in places i and i+1
KIND = {'q': '-.14.-.14.-.14.-', 's': '14.-.14.-.14.-.14', 'x': '14.-.14.56.14.-.14'}; END = {'p': '36', 'b': '34', 's': '3456'}
def step(row, pn):
    row = list(row)
    for i in SWAPS[pn]: row[i-1], row[i] = row[i], row[i-1]
    return ''.join(row)
def eight(row, kind):
    out = [row]
    for pn in KIND[kind].split('.'): out.append(step(out[-1], pn))
    return out
def odd(row): return sum(a > b for a, b in itertools.combinations(row, 2)) % 2
ROWS = [''.join(r) for r in itertools.permutations('123456')]
if __name__ == '__main__':
    # 1. a quick and a slow eight from anywhere: the same 90 sets of eight rows
    Q, S = ({frozenset(eight(r, k)) for r in ROWS} for k in 'qs'); assert Q == S and len(Q) == 90 and sum(map(len, Q)) == 720; of = {r: b for b in Q for r in b}
    # 2. from the first to the last row a slow eight changes odd into even, a quick eight and an extreme do not; of the ends only the single does
    assert {k: {odd(eight(r, k)[0]) ^ odd(eight(r, k)[-1]) for r in ROWS} for k in 'qsx'} == {'q': {0}, 's': {1}, 'x': {0}} and {c: {odd(r) ^ odd(step(r, END[c])) for r in ROWS} for c in 'pbs'} == {'p': {0}, 'b': {0}, 's': {1}}
    # 3. an extreme has four rows of one set and four of another; whichever extreme has the other four rows of the first set has the other four of the second as well
    X = {frozenset(eight(r, 'x')) for r in ROWS}; meets = collections.defaultdict(set)
    for x in X:
        n = collections.Counter(of[r] for r in x); assert sorted(n.values()) == [4, 4]
        for b in n: meets[b].add(x)
    for x in X:
        a, b = {of[r] for r in x}; assert {y for y in meets[a] | meets[b] if not y & x} == {(a | b)-x}
    # 4. where a bell goes from the first row of an eight to the first row of the next
    way = collections.defaultdict(set)
    for k in 'qs':
        for c in 'pbs':
            n = step(eight('123456', k)[-1], END[c])
            for i in range(6): way[k, i+1, c].add(n.index('123456'[i])+1)
    path = [('s', 4), ('q', 3), ('s', 1), ('q', 1), ('s', 2), ('q', 2), ('s', 3)]
    for (k, i), (m, j) in zip(path, path[1:]): assert all(way[k, i, c] == {j} for c in 'pbs') and m != k
        # without bobs: after 3rd in a slow eight a bell comes to 4th in a quick eight, perhaps after some time behind, and from there to 4th in a slow eight, perhaps after some time behind. So it is in front in exactly eight eights in every round
    go = {s: set.union(*(way[s[0], s[1], c] for c in 'ps')) for s in itertools.product('qs', range(1, 7))}
    assert (go['s', 3], go['q', 5], go['s', 6], go['q', 4], go['s', 5], go['q', 6]) == ({4, 5}, {6}, {4, 5}, {4, 5}, {6}, {4, 5}); print('without bobs:', {k+str(i): sorted(j) for (k, i), j in go.items()})
    # 5. an extent that exists
    part = ["  -       s -X  -    ", "  -   s s -     s -  ", "-    X- s       -    "]; calls = [l[2*k:2*k+2] for l in part for k in range(10)]*3   # Alexander Holroyd's of 2014: math.ubc.ca/~holroyd/comps/shi6.txt
    start = next(r for r in ROWS if eight(r, 'q')[4] == '123456'); row = start; n = collections.Counter(); rows = set(); front = collections.Counter()
    for i, c in enumerate(calls):                                                                                                                   # X stands in the column before its eight
        k = 'q' if i % 2 == 0 else 'x' if 'X' in calls[i-1] else 's'; e = eight(row, k); rows |= set(e); end = 's' if 's' in c else 'b' if '-' in c else 'p'; n[k] += 1; n['end '+end] += 1; row = step(e[-1], END[end])
        for b in row[:4]: front[b] += 1
    assert row == start and len(rows) == 720; print("Holroyd's extent of 2014: comes round, 720 different rows,", dict(n), '| eights in front for each bell:', set(front.values())); assert n['end s'] % 2 == 1 and n['x'] % 2 == 0
    # 6. every bell has a clock with eight hours. h[kind of eight, place at its start]. An eight in front moves it on by one, one behind leaves it. A bob or an extreme moves the clocks of the two bells behind besides, one on, one back
    h = {('s', 4): 0, ('q', 3): 1, ('s', 1): 2, ('q', 1): 3, ('s', 2): 4, ('q', 2): 5, ('s', 3): 6, ('q', 4): 7, ('q', 5): 7, ('s', 6): 7, ('s', 5): 0, ('q', 6): 0}; assert len(h) == 12; cases = 0
    for r in ROWS:
        for k in 'qsx':
            last = eight(r, k)[-1]
            for c in 'pbs':
                n = step(last, END[c]); extra = {}
                for b in r:
                    a, z = r.index(b)+1, n.index(b)+1; extra[b] = (h['q' if k != 'q' else 's', z]-h['q' if k == 'q' else 's', a]-(a <= 4)) % 8; cases += 1
                want = collections.Counter()
                if k == 'x': want[r[4]] -= 1; want[r[5]] += 1
                if c == 'b': u, v = last[4], last[5]; want[u] += -1 if k == 'q' else 1; want[v] += 1 if k == 'q' else -1
                assert all(extra[b] == want[b] % 8 for b in r)
    print(f'clocks: right in {cases} cases. 60 eights in front leave 4 hours, so each of the six bells is moved at least 4 times, at least {6*4//2} bobs and extremes')
    row = start; jump = collections.Counter(); calls2 = 0
    for i, c in enumerate(calls):
        k = 'q' if i % 2 == 0 else 'x' if 'X' in calls[i-1] else 's'; last = eight(row, k)[-1]
        if k == 'x': jump[row[4]] -= 1; jump[row[5]] += 1; calls2 += 1
        if '-' in c: jump[last[4]] += -1 if k == 'q' else 1; jump[last[5]] += 1 if k == 'q' else -1; calls2 += 1
        row = step(last, END['s' if 's' in c else 'b' if '-' in c else 'p'])
    assert all(jump[b] % 8 == 4 for b in '123456'); print("Holroyd's extent:", calls2, 'bobs and extremes, clocks moved by', dict(sorted(jump.items())))
