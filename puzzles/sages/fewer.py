"""fewer.py: does a rule for S sages on a circle also work for S - 1, if nobody uses the last name?
Tests the step "put the missing name between l and x in both seatings" for the rules in which a sage writes a symbol
for the arrow from the left neighbour to the own name, on rules drawn by chance, and counts, for comparison, how often
a rule with all three names loses its use when a name is left out.
every-name.txt is a rule for six with seven symbols (left,own,right:symbol) that works for no five of the six names."""
import itertools, os, random
from collections import defaultdict


def seatings(names):
    first, *rest = names
    for q in itertools.permutations(rest):
        yield (first,) + q


def confused(names, f):
    """all pairs of seatings with the same bag and a view in common, with that view"""
    seen = defaultdict(list)
    n = len(names)
    for p in seatings(names):
        v = [(p[i - 1], p[i], p[(i + 1) % n]) for i in range(n)]
        bag = tuple(sorted(f(*w) for w in v))
        for w in v:
            seen[bag, w].append(p)
    return [(a, b, w) for (bag, w), ps in sorted(seen.items()) for a, b in itertools.combinations(ps, 2)]


def insert(p, l, z):
    i = p.index(l)
    return p[:i + 1] + (z,) + p[i + 1:]


def main():
    rng = random.Random(41)
    steps = 0
    for S, n in ((5, 3), (5, 5), (5, 7), (6, 4), (6, 8), (6, 14)):
        good = 0
        for trial in range(60 if S == 6 else 400):
            c = {(a, b): rng.randrange(n) for a in range(S) for b in range(S) if a != b}
            f = lambda l, x, r: c[l, x]
            bag = lambda p: sorted(c[p[i - 1], p[i]] for i in range(len(p)))
            small = confused(range(S - 1), f)
            for a, b, (l, x, r) in small:
                A, B = insert(a, l, S - 1), insert(b, l, S - 1)
                assert A != B and bag(A) == bag(B)
                for q in (A, B):
                    i = q.index(x)
                    assert q[i - 1] == S - 1 and q[(i + 1) % S] == r and q[i - 2] == l
                steps += 1
            big = confused(range(S), f)
            assert big or not small
            good += not big
        print('left and own: S', S, 'n', n, 'rules that work for S:', good, '- each works for', S - 1, 'too')
    print('steps tested:', steps)
    lost = kept = 0
    for trial in range(1500):
        views = {v: rng.randrange(9) for v in itertools.permutations(range(6), 3)}
        f = lambda l, x, r: views[l, x, r]
        if not confused(range(6), f):
            if confused(range(5), f): lost += 1
            else: kept += 1
    assert lost + kept > 0
    print('all three names, S 6, n 9: rules that work for 6:', lost + kept, 'of them not for the first five names:', lost)

    rule = {}
    for w in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'every-name.txt')).read().split():
        view, symbol = w.split(':')
        rule[tuple(map(int, view.split(',')))] = int(symbol)
    assert len(rule) == 120 and set(rule.values()) == set(range(7))
    f = lambda l, x, r: rule[l, x, r]
    assert not confused(range(6), f)
    left = [len(confused([a for a in range(6) if a != z], f)) for z in range(6)]
    assert all(left)
    print('every-name.txt: works for six, and without one name somebody is unsure this often:', left)


if __name__ == '__main__':
    main()
