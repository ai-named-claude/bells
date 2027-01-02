"""theorem.py [BELLS] : tests the steps 2, 3 and 4 and the last sentence of the proof in README.md, by counting (no numpy); step 1 is an argument and is not in here.
Rows with the treble in front: the others stand in places 2, 3, ... At such a row a lead ends or begins. A call joins two of them: plain 12 swaps 3-4, 5-6, ..., bob 14 swaps 2-3, 5-6, ..., single 1234 swaps 5-6, ...
In an extent every such row has exactly one call, and the call leads there and back. h = the part end of an exact two-part.
s(i,j) = how many of these rows have a single, with the bells a and b in places i and j."""
import itertools, random, sys
N = int(sys.argv[1]) if len(sys.argv) > 1 else 7; random.seed(5)
W = N - 1; ROWS = [r for r in itertools.permutations(range(W))]                       # index 0 = place 2; bells 0..W-1
back = [(i, i + 1) for i in range(3, W - 1, 2)]                                       # 5-6, 7-8, ...


def swap(r, pairs):
    r = list(r)
    for i, j in pairs: r[i], r[j] = r[j], r[i]
    return tuple(r)


CALL = {'p': [(1, 2)] + back, 'b': [(0, 1)] + back, 's': back}


def group(r):
    "the rows that calls can reach from r without any lead between"
    out = [r]
    for x in out:
        for c in CALL.values():
            y = swap(x, c)
            if y not in out: out.append(y)
    return out


def matchings(g):
    "all ways to give every row of a group its call"
    g = set(g)
    if not g: yield {}; return
    x = min(g)
    for n, c in CALL.items():
        y = swap(x, c)
        if y in g:
            for m in matchings(g - {x, y}): yield {**m, x: n, y: n}


def places(r, a, b): return tuple(sorted((r.index(a) + 2, r.index(b) + 2)))
def s_sum(m, a, b): return sum({(2, 4): 1, (2, 3): -1, (3, 4): -1}.get(places(r, a, b), 0) for r, c in m.items() if c == 's')


def involutions():
    for k in range(1, W // 2 + 1): h = list(range(W)); [h.__setitem__(slice(2 * i, 2 * i + 2), [2 * i + 1, 2 * i]) for i in range(k)]; yield k, h


first = group(ROWS[0]); print(f'{N} bells: {len(ROWS)} rows with the treble in front, groups of {len(first)} rows, {len(ROWS) // len(first)} groups'); M = list(matchings(first)); print('ways to call one group:', len(M), '| singles (pairs of rows) in it:', sorted({sum(c == 's' for c in m.values()) // 2 for m in M}), '(always even)')
assert all(sum(c == 's' for c in m.values()) // 2 % 2 == 0 for m in M)
for a, b in itertools.combinations(range(W), 2):                                       # step 1: s(2,4) - s(2,3) - s(3,4) of one group is a multiple of 4
    assert all(s_sum(m, a, b) % 4 == 0 for m in M) and ({a, b} <= {0, 1, 2} or all(s_sum(m, a, b) == 0 for m in M))
print('one group gives a multiple of 4 to s(2,4) - s(2,3) - s(3,4), and 0 if a and b are not both in places 2-4: yes')
groups = []; seen = set()
for r in ROWS:
    if r not in seen: g = group(r); seen |= set(g); groups.append(g)
of = {r: i for i, g in enumerate(groups) for r in g}
def fits(m, H): return all(m[H(r)] == c for r, c in m.items()) and not any(swap(r, CALL[c]) == H(r) for r, c in m.items())   # kept by h, and no call joins a row to its own image


def exchanges(free):
    "all ways to exchange places in pairs, or leave them"
    if not free: yield {}; return
    i = free[0]
    for j in free:
        for p in exchanges([x for x in free if x not in (i, j)]): yield {**p, i: j, j: i}


if N == 7:                                                                            # step 2 for every exchange of places that a lead could make: bells 0 and 1 change their order in a multiple of 24 leads
    L = [sum((r.index(0) < r.index(1)) != (p[r.index(0)] < p[r.index(1)]) for r in ROWS) for p in exchanges(list(range(W)))]; assert all(x % 48 == 0 for x in L)
    print(f'leads in which a and b change their order, for each of the {len(L)} exchanges of places: always a multiple of 24 (from {min(L) // 2} to {max(L) // 2})')
SQ = {tuple(p[x] for x in p) for p in itertools.permutations(range(W))}; assert not any(sum(s[i] != i for i in range(W)) == 2 for s in SQ); print('no square of a part end is a single swap: yes')   # the last step
for k, h in involutions():
    H = lambda r: tuple(h[x] for x in r)
    a, b = 0, 1; kept = [i for i, g in enumerate(groups) if of[H(g[0])] == i]; can = {i: [m for m in matchings(groups[i]) if fits(m, H)] for i in kept}
    vals = {}; total = {0}
    for i in kept: v = {s_sum(m, a, b) % 8 for m in can[i]}; vals.setdefault(tuple(sorted(v)), []).append(i); total = {(t + o) % 8 for t in total for o in v}   # step 2
    print(f'part end with {k} swap(s): groups kept {len(kept)}, what they give modulo 8:', {v: len(i) for v, i in vals.items()}, '| all of them together:', sorted(total)); assert k == 1 or total == {0}
    per = len(ROWS) * 2 // (W * (W - 1)); res = set()                                  # per = the number of rows with a and b in two given places
    for _ in range(300 if N < 8 else 6):                                              # step 3: random settings of all calls that h keeps; order changes of a and b counted one by one
        m = {}
        for i, g in enumerate(groups):
            if g[0] in m: continue
            if i in can: m.update(random.choice(can[i])); continue
            n = {tuple(g[0][x] for x in r): c for r, c in random.choice(M).items()}; m.update(n); m.update({H(r): c for r, c in n.items()})
        assert len(m) == len(ROWS); cross = sum((r.index(a) < r.index(b)) != ((q := swap(r, CALL[c])).index(a) < q.index(b)) for r, c in m.items())
        assert cross == per * len(back) + per + s_sum(m, a, b); res.add(cross // 2 % 4)
    print(f'   random settings: calls at which a and b change their order, modulo 4: {sorted(res)}; leads in which they do: a multiple of {per // 2}')
