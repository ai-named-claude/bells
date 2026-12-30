#!/usr/bin/env python3
"""all_labellings.py : arcs labelled 0 .. n-1 modulo n, for every part end of prime order n.
The graph S: its points are the starts of sixes (even rows), where two rows count as one if a power of the part end leads from one to the other. Choose at every point one of its n rows to be the first.
Then plain and bob lead from first row to the row number k of the next point, and k is the label of the arc.
Wanted: a choice with which all arcs out of the rows of one six carry the same label. It is a system of linear equations modulo n; all its solutions are found, and the sum of the labels over all sixes of S."""
import itertools, sys


def change(row, places):
    row = list(row); i = 0
    while i < 7:
        if i + 1 in places: i += 1
        else: row[i], row[i + 1] = row[i + 1], row[i]; i += 2
    return tuple(row)


def ring(row, notation):
    for p in notation: row = change(row, (p,))
    return row


ERIN = [(3, 1, 3, 1, 3, end) for end in (7, 5)]
STEDMAN = ERIN + [(1, 3, 1, 3, 1, end) for end in (7, 5)]


def even(row): return sum(row[i] > row[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0


ROWS = [r for r in itertools.permutations(range(7)) if even(r)]; assert len(ROWS) == 2520


def solve(rows, unknowns, n):                                   # rows: dicts {column: value, -1: right side}; n prime. Returns (solvable, rank, one solution, basis of the kernel)
    pivots = {}
    for r in rows:
        r = {c: v % n for c, v in r.items() if v % n}
        while True:
            cs = [c for c in r if c >= 0]
            if not cs: break
            c = min(cs)
            if c not in pivots:
                inv = pow(r[c], -1, n); pivots[c] = {k: v * inv % n for k, v in r.items()}; break
            f = r[c]
            for k, v in pivots[c].items():
                w = (r.get(k, 0) - f * v) % n
                if w: r[k] = w
                else: r.pop(k, None)
        else: continue
        if not [c for c in r if c >= 0] and r: return False, len(pivots), None, None
    def back(free):
        x = dict(free)
        for c in sorted(pivots, reverse=True): x[c] = (pivots[c].get(-1, 0) * (free.get(-2, 0)) - sum(v * x.get(k, 0) for k, v in pivots[c].items() if k > c)) % n
        x.pop(-2, None); return x
    frees = [c for c in range(unknowns) if c not in pivots]
    return True, len(pivots), back({-2: 1}), [back({c: 1}) for c in frees]


def study(name, words, g, n, turns=False):                    # turns: slow and quick take turns, so a point also says which of the two begins there
    power = [tuple(range(7))]
    for _ in range(n - 1): power.append(tuple(g[x] for x in power[-1]))
    assert tuple(g[x] for x in power[-1]) == power[0]
    act = lambda k, r: tuple(power[k][x] for x in r)
    point = {}; firsts = []
    for r in ROWS:
        if r in point: continue
        for k in range(n): point[act(k, r)] = (len(firsts), k)
        firsts.append(r)
    six = {}; size = 0; own = 0
    for z in itertools.permutations(range(7), 4):
        if z in six: continue
        orbit = {act(k, z) for k in range(n)}
        own += len(orbit) == 1
        for y in orbit: six[y] = size
        size += 1
    P = len(firsts); V = P * (1 + turns); eqs = []
    for v in range(V):
        r = firsts[v % P]
        for w in words:
            if turns and (w[0] == 1) != (v >= P): continue
            t, k = point[ring(r, w)]                            # label = k + f(t) - f(v)   (f: how far the choice is turned)
            if turns and v < P: t += P
            e = {}
            for c, s in ((t, 1), (v, -1), (V + six[r[3:]], -1)): e[c] = e.get(c, 0) + s
            e[-1] = -k; eqs.append(e)
    ok, rank, x, kernel = solve(eqs, V + size, n)
    line = f'{name:8} order {n}, part end {cycles(g):16} {V:5} points, {size:4} sixes ({own} kept by the part end), {len(eqs)} arcs: '
    if not ok: print(line + 'NO labelling'); return None
    for e in eqs: assert (sum(v * x.get(c, 0) for c, v in e.items() if c >= 0) - e.get(-1, 0)) % n == 0, 'the solution is wrong'
    label = lambda y: tuple(y.get(V + s, 0) for s in range(size))
    base = label(x)                                             # labellings that differ in the labels, not only in the choice
    rk = 0; piv = {}
    for y in kernel:
        l = list(label(y))
        for c, p in piv.items():
            if l[c]: f = l[c]; l = [(a - f * b) % n for a, b in zip(l, p)]
        c = next((i for i, a in enumerate(l) if a), None)
        if c is None: continue
        inv = pow(l[c], -1, n); l = [a * inv % n for a in l]; piv[c] = l; rk += 1
    assert rk == V + size - rank - 1, 'a turned choice that changes no label must turn all points alike'
    sums = {sum(base) % n} if all(sum(label(y)) % n == 0 for y in kernel) else 'not always the same'
    print(line + f'{n}^{rk} labellings, the labels of all sixes add up to {sums}'); return V, size, six, base, piv, point, firsts, x


def cycles(g):
    out = ''; seen = set()
    for i in range(7):
        if i in seen or g[i] == i: continue
        c = [i]
        while g[c[-1]] != i: c.append(g[c[-1]])
        seen |= set(c); out += '(' + ''.join(str(b + 1) for b in c) + ')'
    return out


if __name__ == '__main__':
    ends = [((1, 0, 3, 2, 4, 5, 6), 2), ((1, 2, 0, 3, 4, 5, 6), 3), ((1, 2, 0, 4, 5, 3, 6), 3), ((1, 2, 3, 4, 0, 5, 6), 5), ((1, 2, 3, 4, 5, 6, 0), 7)]
    for name, words, turns in (('Erin', ERIN, False), ('Stedman', STEDMAN, True), ('mixtures', STEDMAN, False)):
        for g, n in ends: study(name, words, g, n, turns)
