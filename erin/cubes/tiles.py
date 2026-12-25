"""tiles.py KINDS : Erin as a puzzle of 70 tiles.
A six is known by its last four bells d e f g. Tile = the four bells {d,e,f,g} with an orientation: (d; e f g) up to even rearrangements. 2 x 35 = 70 tiles, 12 sixes each, one for each ordered pair (d, e).
Claim to check: every ring (three starts, three followers) has its three starts in one tile and its three followers in one other tile, and two tiles share no ring or two (one each way).
Then, for each known solution: how many rings carry 0, 1, 2, 3 starts."""
import collections, itertools, sys
even = lambda s: sum(s[i] > s[j] for i in range(len(s)) for j in range(i + 1, len(s))) % 2 == 0
rows = [''.join(p) for p in itertools.permutations('1234567') if even(''.join(p))]
plain = lambda s: s[2] + s[0] + s[4] + s[1] + s[6] + s[3] + s[5]; bob = lambda s: s[2] + s[0] + s[4] + s[1] + s[3] + s[5] + s[6]; back = {bob(s): s for s in rows}
def tile(s): return (frozenset(s[3:]), even(s[3:]))
rings, done = [], set()
for a in rows:
    if a in done: continue
    b = back[plain(a)]; c = back[plain(b)]; assert back[plain(c)] == a; done |= {a, b, c}; rings.append(((a, b, c), (plain(a), plain(b), plain(c))))
if __name__ == '__main__':
    T = collections.Counter(tile(s) for s in rows); assert len(T) == 70 and set(T.values()) == {36}
    pair = collections.Counter()
    for o, i in rings:
        A, B = {tile(x) for x in o}, {tile(x) for x in i}; assert len(A) == len(B) == 1 and A != B; pair[(min(A, key=repr), min(B, key=repr))] += 1
    assert set(pair.values()) == {1} and all((b, a) in pair for a, b in pair); near = collections.Counter(a for a, b in pair); print('tiles', len(T), '| rings', len(rings), '| neighbouring tiles of each', set(near.values()), '| pairs', len(pair) // 2)
    for k, l in enumerate(open(sys.argv[1]), 1):
        S = set(l.split()); c = collections.Counter(sum(x in S for x in o) for o, i in rings); assert all(sum(x in S for x in o) == sum(x in S for x in i) for o, i in rings); print(k, *(c[j] for j in range(4)), end=' | ')
    print()
