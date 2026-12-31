#!/usr/bin/env python3
"""halfturn.py : the finite part of the proof in HALFTURN.md (when does a board with two even sides have a walk that a half turn leaves alone?).
A "place" (x, y, l, s) is a domino with lower left square (x, y), lying (l = 1) or standing (l = 0), with the jump / (s = 1) or \\ (s = 0).
All sums are modulo 2.  By Claude, an AI, 31 December 2026. CC0.   PLANT=1..6 spoils one thing each, and then the program must complain."""
import os, sys
from itertools import product
PLANT = int(os.environ.get('PLANT', '0')); R = 0; CAP = R + 3      # the equations of a window itself are enough (R > 0: also those up to R squares away); the places in them reach 2 squares further
def places(w, h): return [(x, y, l, s) for l in (1, 0) for x in range(w - l) for y in range(h - 1 + l) for s in (0, 1)]
def squares(p): x, y, l, s = p; return ((x, y), (x + l, y + 1 - l))
def ends(p): x, y, l, s = p; a, b = (2, 1) if l else (1, 2); return ((x, y), (x + a, y + b)) if s else ((x + a, y), (x, y + b))
def shift(p, dx, dy): return (p[0] + dx, p[1] + dy) + p[2:]
def turn(p, w, h): x, y, l, s = p; return (w - 1 - x - l, h - 2 - y + l, l, s)
def touch(p): return [('S', c) for c in squares(p)] + [('C', c) for c in ends(p)]     # what a place touches: two squares and two crossings
def partner(p):
    """for a standing place: the one lying place to its left that is paired with it in Q"""
    x, y, l, s = p; k = (x - y) % 4 == (2 if s else 0)
    if PLANT == 1 and x % 4 == 1 and y % 4 == 2: k = not k
    return (x - 1, y + 1, 1, 1 - s) if k else (x - 1, y, 1, s)
def pairs(w, h): return [(p, partner(p)) for p in places(w, h) if not p[2] and p[0] > 0]

# ---- linear algebra modulo 2 with whole numbers as rows
def echelon(rows):
    piv = {}
    for v in rows:
        while v:
            b = v.bit_length() - 1
            if b in piv: v ^= piv[b]
            else: piv[b] = v; break
    return piv
def null(rows, n):
    """basis of all x with row . x = 0 for every row (n unknowns)"""
    piv = echelon(rows)
    for b in sorted(piv):
        v = piv[b]
        for c in sorted(piv):
            if c < b and v >> c & 1: v ^= piv[c]
        piv[b] = v
    return [1 << f | sum(1 << b for b in piv if piv[b] >> f & 1) for f in range(n) if f not in piv]

def extra(w, h):
    """a solution of the homogeneous conditions in the 4 x 4 window round the centre, equal to its half turn, but not of the form g + (g turned)"""
    P = [p for p in places(4, 4) if p < turn(p, 4, 4)]; ix = {p: i for i, p in enumerate(P)}; at = {}
    for p in places(4, 4):
        for q in touch(p): at[q] = at.get(q, 0) ^ 1 << ix[min(p, turn(p, 4, 4))]
    S = null(list(at.values()), len(P)); assert len(S) == 7
    al = places(4, 4); jx = {p: i for i, p in enumerate(al)}; n = [('S', c) for c in product(range(4), range(4))] + [('C', c) for c in product(range(5), range(5))]
    L = null([sum(1 << i for i, p in enumerate(al) if q in touch(p)) for q in n], len(al)); assert len(L) == 13
    bits = lambda z: sum(1 << jx[p] for p in z); both = [bits([p for i, p in enumerate(al) if v >> i & 1]) for v in L]
    piv = echelon([v ^ bits([turn(p, 4, 4) for i, p in enumerate(al) if v >> i & 1]) for v in both]); assert len(piv) == 6
    for v in S:
        z = {q for p in P if v >> ix[p] & 1 for q in (p, turn(p, 4, 4))}
        if len(echelon(list(piv.values()) + [bits(z)])) == 7: return {shift(p, w // 2 - 2, h // 2 - 2) for p in z}

# ---- 1. potentials: a value for every square and crossing so that every place touches an even sum
def potentials(w, h):
    names = [('S', c) for c in product(range(w), range(h))] + [('C', c) for c in product(range(w + 1), range(h + 1))]; ix = {q: i for i, q in enumerate(names)}
    return names, null([sum(1 << ix[q] for q in touch(p)) for p in places(w, h)], len(names))
def rank_on(names, vecs, keep): return len(echelon([sum((v >> i & 1) << k for k, i in enumerate([i for i, q in enumerate(names) if keep(q)])) for v in vecs]))
def part1():
    out = []
    for w, h in ((2, 2), (2, 3), (3, 2), (3, 3)):
        n, K = potentials(w, h); assert len(K) == 6, (w, h, len(K)); out.append((w, h))
        for W, H in ((w - 1, h), (w, h - 1)):                                 # a potential is known from the smaller board (two rows and columns are enough)
            if min(W, H) >= 2: assert rank_on(n, K, lambda q: q[1][0] < W + (q[0] == 'C') and q[1][1] < H + (q[0] == 'C')) == 6
    # the six potentials are periodic: on the torus of 4 x 4 there are six too, and they stay independent on a 2 x 2 board
    names = [(k, c) for k in 'SC' for c in product(range(4), range(4))]; ix = {q: i for i, q in enumerate(names)}
    T = null([sum(1 << ix[k, (c[0] % 4, c[1] % 4)] for k, c in touch((x, y, l, s))) for x in range(4) for y in range(4) for l in (0, 1) for s in (0, 1)], 32)
    assert len(T) == 6 == rank_on(names, T, lambda q: max(q[1]) < 2 + (q[0] == 'C'))
    # those that a half turn round (X, Y) leaves alone and that are 0 there: three, for all even X, Y
    for X, Y in product((0, 2), (0, 2)):
        eq = []; t = {'S': lambda c: ((-1 - c[0]) % 4, (-1 - c[1]) % 4), 'C': lambda c: (-c[0] % 4, -c[1] % 4)}
        comb = lambda q: sum((v >> ix[q] & 1) << j for j, v in enumerate(T))
        for k, c in names: eq.append(comb((k, c)) ^ comb((k, t[k](c))))
        eq.append(comb(('C', (X, Y)))); K1 = null(eq, 6); assert len(K1) == 3, (X, Y)
        # the extra solution round the centre: for one of the three, the sum over half of its places is 1, and that is 0 for every g + (g turned)
        w, h = X or 4, Y or 4; w, h = 2 * w, 2 * h; half = {}                          # a board with this centre
        for p in extra(w, h):
            if p < turn(p, w, h):
                for q in touch(p): half[q] = half.get(q, 0) ^ 1
        im = lambda q: ('S', (w - 1 - q[1][0], h - 1 - q[1][1])) if q[0] == 'S' else ('C', (w - q[1][0], h - q[1][1]))
        assert all(half.get(q, 0) == half.get(im(q), 0) for q in half) and not half.get(('C', (w // 2, h // 2)), 0)
        assert any(sum(v * (bin(comb((q[0], (q[1][0] % 4, q[1][1] % 4))) & k).count('1')) for q, v in half.items() if q < im(q)) % 2 for k in K1), (X, Y)
    return 'six potentials, all with period 4; three of them for the half turn; the extra solution is one'

# ---- 2. the homogeneous solutions in a window of 3 x 3 squares, and what they do to Q
def window():
    P = places(3, 3); n = [('S', c) for c in product(range(3), range(3))] + [('C', c) for c in product(range(4), range(4))]
    B = null([sum(1 << i for i, p in enumerate(P) if q in touch(p)) for q in n], len(P)); assert len(B) == 2 * 9 - 9 - 9 + 5 == 5
    return [[p for i, p in enumerate(P) if v >> i & 1] for v in B]
def around(w, h):
    """all that the check of a window can see: where it lies modulo 4, the borders near it, the centre near it; and the same for the extra solution"""
    c = lambda d: max(-9, min(9, d)); X, Y = w // 2, h // 2
    return ({(x % 4, y % 4, min(x, CAP), min(y, CAP), min(w - 3 - x, CAP), min(h - 3 - y, CAP)) for x in range(w - 2) for y in range(h - 2)}
            | {('centre', x - X, y - Y, X % 4, Y % 4) for x in range(w - 2) for y in range(h - 2) if abs(x - X) < 7 and abs(y - Y) < 7} | {('extra', X % 4, Y % 4, min(X, 2 + CAP), min(Y, 2 + CAP))})
def part2(boards):
    G = window(); seen = 0; kinds = set()
    for w, h in boards:
        kinds |= around(w, h)
        PQ = pairs(w, h); near = {}
        for a, b in PQ + [(turn(a, w, h), turn(b, w, h)) for a, b in PQ]: near.setdefault(a, []).append(b); near.setdefault(b, []).append(a)
        plain = {}
        for a, b in PQ: plain.setdefault(a, []).append(b); plain.setdefault(b, []).append(a)
        at = {}
        for p in places(w, h):
            for q in touch(p): at.setdefault(q, []).append(p)
        for x0 in range(w - 2):
            for y0 in range(h - 2):
                eqs = [(at[q], int(PLANT != 2 or q[1][0] % 4 != 1) if q[0] == 'S' else int(q[1] in ((0, 0), (w, h)))) for q in at if x0 - R <= q[1][0] <= x0 + 2 + R + (q[0] == 'C') and y0 - R <= q[1][1] <= y0 + 2 + R + (q[0] == 'C')]
                ix = {}; rows = []
                for l, c in eqs: rows.append(sum(1 << ix.setdefault(p, len(ix) + 1) for p in l) | c)
                piv = echelon(rows); assert 0 not in piv or PLANT                       # bit 0 is the constant: the equations don't contradict each other
                for g0 in G:
                    g = {shift(p, x0, y0) for p in g0}; lin = {}; const = 0
                    for a in g:
                        for b in near.get(a, ()):
                            lin[b] = lin.get(b, 0) ^ 1; const += b in g                     # every pair inside g is met twice
                    assert const % 2 == 0; v = const // 2 % 2
                    for p, k in lin.items():
                        if k: assert p in ix, 'too far away'; v ^= 1 << ix[p]
                    while v:
                        b = v.bit_length() - 1
                        if b not in piv: break
                        v ^= piv[b]
                    if v: return f'Q CHANGES on {w} x {h}, window {x0}, {y0}'
                    tg = {turn(p, w, h) for p in g}; cross = sum(b in tg for a in g for b in plain.get(a, ()))
                    if cross % 2: return f'CROSS TERM on {w} x {h}, window {x0}, {y0}'
                    seen += 1
        # the extra solution u round the centre, for z equal to its half turn
        u = extra(w, h); lin = {}; const = 0; rep = lambda p: min(p, turn(p, w, h)); X, Y = w // 2, h // 2
        for a in u:
            for b in plain.get(a, ()): lin[rep(b)] = lin.get(rep(b), 0) ^ 1; const += b in u
        ix = {}; rows = []
        for q in at:
            if abs(2 * q[1][0] + (q[0] == 'S') - w) <= 4 + 2 * R and abs(2 * q[1][1] + (q[0] == 'S') - h) <= 4 + 2 * R:
                m = 0
                for p in at[q]: m ^= 1 << ix.setdefault(rep(p), len(ix) + 1)
                rows.append(m | (1 if q[0] == 'S' else int(q[1] in ((0, 0), (w, h)))))
        # not local, but true on every board: of the pairs {place, its half turn}, an odd number ends in the centre (handshakes: only the pair start and goal has one end)
        if PLANT != 6: rows.append(1 | sum(1 << ix[p] for p in {rep(p) for p in at['C', (X, Y)]}))
        piv = echelon(rows); v = const // 2 % 2; assert const % 2 == 0
        for p, k in lin.items():
            if k: v ^= 1 << ix[p]
        while v:
            b = v.bit_length() - 1
            if b not in piv: break
            v ^= piv[b]
        if v: return f'Q CHANGES on {w} x {h} by the extra solution'
    top = max(w for w, h in boards)
    for w in range(4, top + 17, 4):
        for h in range(4, top + 17, 4): assert around(w, h) <= kinds, (w, h, 'has something new')
    # and no larger board has: from 28 on, a side shows the same as one that is 8 shorter (borders and centre are far from each other; 8 because the centre counts modulo 4)
    side = lambda n: {(x % 4, min(x, CAP), min(n - 3 - x, CAP)) for x in range(n - 2)} | {('centre', x - n // 2, n // 2 % 4) for x in range(n - 2) if abs(x - n // 2) < 7} | {('extra', n // 2 % 4, min(n // 2, 2 + CAP))}
    assert all(side(n) == side(n - 8) for n in range(28, 81, 4))
    return f'Q does not change: {len(boards)} boards, {seen} windows with a solution, {len(kinds)} different surroundings, no new ones on larger boards'

# ---- 3. one example for each kind of board
def solution(w, h, mirror=False):
    """some half-turn symmetric solution of the linear conditions (not a drawing in general); mirror: start and goal are the upper left and lower right corners"""
    odd = ((0, h), (w, 0)) if mirror else ((0, 0), (w, h))
    P = [p for p in places(w, h) if p <= turn(p, w, h)]; ix = {p: i for i, p in enumerate(P)}; at = {}
    for p in places(w, h):
        for q in touch(p): at[q] = at.get(q, 0) ^ 1 << ix[min(p, turn(p, w, h))]
    rows = [(m << 1) | (1 if q[0] == 'S' else int(q[1] in odd)) for q, m in at.items()]; piv = echelon(rows); assert 0 not in piv
    x = 1
    for b in sorted(piv):
        if bin(piv[b] & x & ((1 << b) - 1)).count('1') % 2: x |= 1 << b
    z = {p for p in places(w, h) if x >> (1 + ix[min(p, turn(p, w, h))]) & 1}
    for q in at: assert sum(q in touch(p) for p in z) % 2 == (1 if q[0] == 'S' else int(q[1] in odd)), q
    return z
def here(): sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def Q(w, h, z): return sum(a in z and b in z for a, b in pairs(w, h)) % 2
def part3():
    here()
    vals = {(w, h): Q(w, h, solution(w, h)) for w in (4, 8, 12) for h in (4, 8, 12)}
    if PLANT == 3: vals[8, 4] ^= 1
    assert all(v == (w - h) // 4 % 2 for (w, h), v in vals.items()), vals
    # the same for every size with w - h = 4 modulo 8: a middle block of 4 x 8 or 8 x 4 with a solution of the linear conditions, round it real walks
    mid = {(w, h, m): solution(w, h, m) for w, h in ((4, 8), (8, 4)) for m in (False, True)}; assert all(Q(w, h, z) == 1 for (w, h, m), z in mid.items())
    W = base(); n = 0
    for w in range(4, 41, 4):
        for h in range(4, 41, 4):
            if (w - h) % 8 == 0: continue
            cols, rows = cut(w), cut(h); bw, bh = cols[len(cols) // 2], rows[len(rows) // 2]; X, Y = (w - bw) // 2, (h - bh) // 2; mirror = (len(rows) // 2 + len(cols) // 2) % 2 == 1
            z = {p for p in jumps(build(w, h, W)) if not all(X <= x < X + bw and Y <= y < Y + bh for x, y in squares(p))} | {shift(p, X, Y) for p in mid[bw, bh, mirror]}
            tot = {}
            for p in z:
                for q in touch(p): tot[q] = tot.get(q, 0) ^ 1
            assert {q for q, v in tot.items() if v} == {('S', c) for c in product(range(w), range(h))} | {('C', (0, 0)), ('C', (w, h))} and {turn(p, w, h) for p in z} == z and Q(w, h, z) == 1, (w, h); n += 1
    return 'Q = (w - h)/4 on one example each: ' + ', '.join(f'{w}x{h}: {v}' for (w, h), v in vals.items()) + f'; Q = 1 by blocks on {n} boards'

# ---- 4. drawings: Q is 0, and walks with a half turn exist on 4 x 4 and 8 x 8
def part4():
    here(); from quarter import coverings, drawing
    n = 0; have = set()
    for w, h in ((4, 4), (8, 4), (4, 8), (12, 4), (8, 8)):
        for c in coverings(w, h, True):
            s = drawing(w, h, c)
            if s is None: continue
            z = {(x, y, l, s[x, y]) for x, y, l in c}; n += 1; near = {}
            if PLANT == 4 and n == 5: z.add((0, 0, 1, 1)); z.add((0, 0, 0, 1)); z.add((0, 0, 0, 0)); z.add((1, 0, 0, 1)); z.add((1, 0, 0, 0))
            assert Q(w, h, z) == 0 and all(turn(p, w, h) in z for p in z)
            for p in z: a, b = ends(p); near.setdefault(a, []).append(b); near.setdefault(b, []).append(a)
            got = {(0, 0)}; todo = [(0, 0)]
            while todo:
                for q in near[todo.pop()]:
                    if q not in got: got.add(q); todo.append(q)
            if len(got) == len(near): have.add((w, h))
    assert have == ({(4, 4), (12, 4), (8, 8)} if PLANT != 5 else {(4, 4), (8, 4)}), have
    return f'{n} drawings with a half turn: Q = 0 in all; walks in one piece on ' + ', '.join('%d x %d' % q for q in sorted(have))
# ---- 5. the other direction: a walk with a half turn on every board where it is possible
def base():
    """walks from the lower left to the upper right corner of 4 x 4, 8 x 4, 4 x 8 and 8 x 8 as lists of crossings; with a half turn for 4 x 4 and 8 x 8"""
    from quarter import coverings, drawing
    out = {}
    for w, h, half in ((4, 4, True), (8, 8, True), (8, 4, False), (4, 8, False)):
        for c in coverings(w, h, half):
            s = drawing(w, h, c)
            if s is None: continue
            near = {}; n = 0
            for x, y, l in c:
                a, b = ends((x, y, l, s[x, y])); near.setdefault(a, []).append((n, b)); near.setdefault(b, []).append((n, a)); n += 1
            used = set(); st = [(0, 0)]; path = []
            while st:                                                                # a trail through all jumps
                v = st[-1]
                while near[v] and near[v][-1][0] in used: near[v].pop()
                if near[v]: i, q = near[v].pop(); used.add(i); st.append(q)
                else: path.append(st.pop())
            if len(path) == n + 1: out[w, h] = path[::-1]; break
    return out
def cut(n): return [4] * (n // 4) if n % 8 else [4] * (n // 8 - 1) + [8] + [4] * (n // 8 - 1)          # an odd number of pieces, the same from both sides
def build(w, h, W):
    if w % 2 or h % 2:                                                              # one side odd: to and fro, one row of dominoes after the other
        if w % 2: return [(x, y) for y, x in build(h, w, W)]
        path = [(0, 0)]
        for r in range(h):
            for i in range(w // 2): x, y = path[-1]; path.append((x + (2 if r % 2 == 0 else -2), y + (1 if i % 2 == 0 else -1)))
        return path
    cols, rows = cut(w), cut(h); path = [(0, 0)]
    for r, bh in enumerate(rows):
        for i in range(len(cols)):
            bw = cols[i]; x, y = path[-1]; dx = 1 if r % 2 == 0 else -1; dy = 1 if i % 2 == 0 else -1; way = W[bw, bh]
            if (r, i) > (len(rows) // 2, len(cols) // 2): way = [(bw - a, bh - b) for a, b in way[::-1]]     # after the middle block: the partner's walk, turned
            path += [(x + dx * a, y + dy * b) for a, b in way[1:]]
    return path
def jumps(path):
    z = set()
    for (a, b), (c, d) in zip(path, path[1:]):
        assert {abs(a - c), abs(b - d)} == {1, 2}; l = int(abs(a - c) == 2); z.add((min(a, c), min(b, d), l, int((c - a > 0) == (d - b > 0))))
    return z
def check(w, h, path):
    z = jumps(path); sq = [q for p in z for q in squares(p)]; assert len(z) == len(path) - 1 == w * h // 2 and len(set(sq)) == w * h and all(0 <= x < w and 0 <= y < h for x, y in sq)
    assert path[0] == (0, 0) and path[-1] == (w, h); return {turn(p, w, h) for p in z} == z
def part5(top=40):
    W = base(); n = 0
    for w in range(1, top + 1):
        for h in range(1, top + 1):
            odd = (w % 2 and h % 4 == 2) or (h % 2 and w % 4 == 2)
            if odd or (w % 4 == 0 == h % 4 and (w - h) % 8 == 0): assert check(w, h, build(w, h, W)), (w, h); n += 1
    return f'a walk with a half turn built on {n} boards, all that should have one up to {top} x {top}'
if __name__ == '__main__':
    N = [4, 8, 12, 16, 20, 24]; res = [part1(), part2([(w, h) for w in N for h in N]), part3(), part4(), part5()]
    print('\n'.join(res)); bad = any('CHANGES' in r or 'CROSS' in r for r in res); print('WRONG' if bad else 'all right'); sys.exit(bad)
