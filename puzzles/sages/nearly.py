"""nearly.py: tests the steps of the proof about nearly all seatings on small tables, by going through everything.

1. A seating K against the fixed seating H = 0 1 2 ... S-1: k new arrows in r stretches, d changed views.
   d = k + r (d = S if all arrows are new), the same numbers seen from H, k is never 1 or 2, and the number of K with
   given k and r is at most 2 C(S,2r) (k-1)!  (k < S), at most (S-1)! for k = S.
2. The sum in the proof is not less than the true expected number of partners.
3. The repair (on a circle and in a row): a rule by chance, and one symbol of its own for one view out of each bad pattern with at most K0 new
   arrows. Afterwards two seatings with the same bag differ in more than K0 arrows, and had the same bag before.
4. The constant for two names.
With an argument (planted mistake 1 to 5) the test must fail.
"""
import sys, random, itertools, math, functools
from fractions import Fraction
from collections import Counter, defaultdict

plant = int(sys.argv[1]) if len(sys.argv) > 1 else 0


def views(p):
    S = len(p)
    return frozenset((p[i - 1], p[i], p[(i + 1) % S]) for i in range(S))


def arrows(p):
    return frozenset((p[i - 1], p[i]) for i in range(len(p)))


def stretches(p, other):
    """number of maximal stretches of consecutive arrows of p that are not in other; 0 if all are such"""
    new = [(p[i - 1], p[i]) not in other for i in range(len(p))]
    return sum(new[i] and not new[i - 1] for i in range(len(p)))


def seatings(S):
    for q in itertools.permutations(range(1, S)):
        yield (0,) + q


@functools.cache
def same(d, n):
    """the chance that two bags of d symbols each, drawn one by one out of n, are the same"""
    # sum over all bags b of (d! / prod b_s!)^2 / n^(2d): the coefficient of x^d in (sum x^j / j!^2)^n, times d!^2 / n^(2d)
    row = [Fraction(1)] + [Fraction(0)] * d
    base = [Fraction(1, math.factorial(j) ** 2) for j in range(d + 1)]
    e = n
    power = base
    mul = lambda a, b: [sum(a[i] * b[j - i] for i in range(j + 1)) for j in range(d + 1)]
    while e:
        if e & 1:
            row = mul(row, power)
        power = mul(power, power); e >>= 1
    p = row[d] * math.factorial(d) ** 2 / Fraction(n) ** (2 * d)
    assert p <= Fraction(math.factorial(d), n ** d)
    return p


# a second way, by counting: d = 3, n = 4
words = list(itertools.product(range(4), repeat=3))
assert same(3, 4) == Fraction(sum(sorted(a) == sorted(b) for a in words for b in words), len(words) ** 2)
expected = {}

# 1 and 2
for S in range(4, 10):
    H = tuple(range(S)); aH, vH = arrows(H), views(H)
    number = Counter(); total = 0
    for K in seatings(S):
        if K == H:
            continue
        total += 1
        aK, vK = arrows(K), views(K)
        k, r, d = len(aK - aH), stretches(K, aH), len(vK - vH)
        if plant == 1:
            d += k == 4
        assert k >= 3
        assert len(aH - aK) == k and len(vH - vK) == d and stretches(H, aK) == r
        assert d == (S if k == S else k + r), (H, K)
        assert (r == 0) == (k == S)
        number[k, r] += 1
    assert total == math.factorial(S - 1) - 1
    for (k, r), c in number.items():
        bound = math.factorial(S - 1) if k == S else 2 * math.comb(S, 2 * r) * math.factorial(k - 1)
        assert c <= bound, (S, k, r, c, bound)
    for n in (S, 2 * S, S * S // 2, S * S):
        true = sum(c * same(k if k == S else k + r, n) for (k, r), c in number.items())
        text = Fraction(math.factorial(S - 1) * math.factorial(S), n ** S)
        text += sum(Fraction(2 * math.comb(S, 2 * r) * math.factorial(k - 1) * math.factorial(k + r), n ** (k + r))
                    for k in range(3, S) for r in range(1, k + 1) if k + r <= S)
        assert true <= (text / 100 if plant == 4 else text)
        expected[S, n] = float(true)
    print('S', S, 'seatings', total + 1, 'k, r and d as in the text; expected partners with', S * S // 2, 'symbols:', round(expected[S, S * S // 2], 5))


# 3
def bag(p, f):
    return tuple(sorted(f[v] for v in views(p)))


remaining = 0
for S, n, K0 in ((7, 4, 3), (7, 6, 3), (7, 8, 5), (7, 14, 3), (8, 8, 4), (8, 10, 5), (8, 14, 3), (8, 18, 3), (8, 20, 4), (9, 18, 3), (9, 18, 4)):
    rng = random.Random(100 * S + 10 * n + K0)
    f = {v: rng.randrange(n) for v in itertools.permutations(range(S), 3)}
    everything = list(seatings(S))
    groups = defaultdict(list)
    for p in everything:
        groups[bag(p, f)].append(p)
    patterns = set()
    for g in groups.values():
        for H, K in itertools.permutations(g, 2):
            if len(arrows(K) - arrows(H)) <= K0:
                patterns.add((views(H) - views(K), views(K) - views(H)))
    g2 = dict(f); extra = n; recoloured = set()
    for A, B in sorted((tuple(sorted(a)), tuple(sorted(b))) for a, b in patterns):
        v = A[0]
        if v not in recoloured:
            recoloured.add(v); g2[v] = extra; extra += 1
    if plant == 2:   # the repaired view gets an old symbol
        for v in recoloured:
            g2[v] = 0
    after = defaultdict(list)
    for p in everything:
        after[bag(p, g2)].append(p)
    left = 0
    for g in after.values():
        for H, K in itertools.combinations(g, 2):
            assert len(arrows(K) - arrows(H)) > K0, 'a small one is left'
            assert bag(H, f) == bag(K, f), 'a new one has come'
        left += len(g) if len(g) > 1 else 0
    before = sum(len(g) for g in groups.values() if len(g) > 1)
    print('S', S, 'n', n, 'K0', K0, 'bad patterns', len(patterns), 'new symbols', extra - n,
          'seatings that share a bag', before, 'afterwards', left, 'of', len(everything))
    remaining += left
assert remaining > 0, 'the last two checks had nothing to look at'

# 3, in a row: a circle with the empty chair 0, which writes nothing; the repaired view must be a sage's
def slips(p, f):
    return tuple(sorted(f[v] for v in views(p) if v[1] != 0))


seen = 0
for S, n, K0 in ((6, 8, 3), (7, 10, 3), (7, 14, 4)):
    rng = random.Random(100 * S + 10 * n + K0)
    f = {v: rng.randrange(n) for v in itertools.permutations(range(S + 1), 3)}
    rows = list(seatings(S + 1)); groups = defaultdict(list)
    for p in rows:
        groups[slips(p, f)].append(p)
    patterns = set()
    for g in groups.values():
        for H, K in itertools.permutations(g, 2):
            if len(arrows(K) - arrows(H)) <= K0:
                patterns.add(tuple(sorted(views(H) - views(K))))
    seen += len(patterns)
    g2 = dict(f); extra = n
    for A in sorted(patterns):
        chair = [v for v in A if v[1] == 0]; sages_ = [v for v in A if v[1] != 0]
        assert len(sages_) >= 3
        v = chair[0] if plant == 5 and chair else sages_[0]
        if g2[v] < n:
            g2[v] = extra; extra += 1
    after = defaultdict(list)
    for p in rows:
        after[slips(p, g2)].append(p)
    for g in after.values():
        for H, K in itertools.combinations(g, 2):
            assert len(arrows(K) - arrows(H)) > K0, 'a small one is left in a row'
            assert slips(H, f) == slips(K, f), 'a new one has come in a row'
    print('row of', S, 'n', n, 'K0', K0, 'bad patterns', len(patterns), 'new symbols', extra - n)
assert seen > 0

# 4: the largest value of g(x) = ln x - (1-x)/x ln(1-x) on (0, 1)
g = lambda x: math.log(x) - (1 - x) / x * math.log(1 - x)
best = max((g(i / 100000), i / 100000) for i in range(1, 100000))
if plant == 3:
    best = (0, 0)
c = math.exp(best[0] - 2)
print('two names: the sum goes to 0 for more than', round(c, 5), 'S^2 symbols; 1/e^2 =', round(math.exp(-2), 5), 'at', best[1])
assert 0.161 < c < 0.163
print('all right')
