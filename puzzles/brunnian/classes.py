"""Reads the lines "  w d a1 a2 a3 a4 b1 b2 b3" of `count DMAX LIST`, builds every weaving crossing by crossing, checks it from
scratch and counts the kinds: up to turning the sphere, and up to turning, mirror and inside out. python3 classes.py"""
import sys
from collections import Counter
def build(d, a1, a2, a3, a4, b1, b2, b3):
    """mate[4v + i]: half edges of a crossing counterclockwise seen from outside; v = crossing of the octahedron * d + sheet.
    even i = the strand that lies over. Crossings: 0 z+, 1 z-, 2 x+, 3 y+, 4 x-, 5 y-"""
    one = tuple(range(d)); E = {}
    def edge(u, w, p):
        for s in range(d): E[u, w, s] = p[s]; E[w, u, p[s]] = s
    for w in (2, 3, 4, 5): edge(0, w, one)
    edge(2, 3, a1); edge(3, 4, a2); edge(4, 5, a3); edge(5, 2, a4)
    edge(1, 2, one); edge(1, 3, b1); edge(1, 4, b2); edge(1, 5, b3)
    # neighbours counterclockwise seen from outside. Rings: A = z0 (2 3 4 5), B = x0 (0 3 1 5), C = y0 (0 2 1 4).
    # A over B (at 3 and 5), B over C (at 0 and 1), C over A (at 2 and 4): the over strand first
    around = {0: [3, 4, 5, 2], 1: [3, 2, 5, 4], 2: [0, 5, 1, 3], 3: [2, 1, 4, 0], 4: [0, 3, 1, 5], 5: [2, 0, 4, 1]}
    mate = [0] * (24 * d)
    for u in range(6):
        for i, w in enumerate(around[u]):
            for s in range(d): mate[4 * (u * d + s) + i] = 4 * (w * d + E[u, w, s]) + around[w].index(u)
    return mate
def check(mate):
    """sizes of the faces and number of threads; every claim from scratch"""
    n = len(mate)
    for h in range(n): assert mate[mate[h]] == h != mate[h] and (h ^ mate[h]) & 1, 'not alternating'
    colour = [None] * n; threads = []                # follow the threads
    for h in range(n):
        if colour[h] is None:
            g = h; k = 0
            while colour[g] is None: colour[g] = len(threads); g = mate[g]; colour[g] = len(threads); g ^= 2; k += 1
            assert g == h; threads.append(k)
    seen = [0] * n; faces = []
    for h in range(n):
        if not seen[h]:
            g, k = h, 0
            while not seen[g]: seen[g] = 1; g = mate[g]; g = g // 4 * 4 + (g % 4 + 1) % 4; k += 1
            faces.append(k)
    todo = [0]; got = {0}
    while todo:
        v = todo.pop()
        for i in range(4):
            u = mate[4 * v + i] // 4
            if u not in got: got.add(u); todo.append(u)
    assert len(got) == n // 4, 'not in one piece'
    assert n // 4 - n // 2 + len(faces) == 2, 'not a sphere'
    over = Counter((colour[4 * v], colour[4 * v + 1]) for v in range(n // 4))
    return sorted(faces), threads, over
def code(mate, start, sign):
    """the map read off from one half edge. sign -1: read clockwise. An odd start: the under strand takes the part of the over strand"""
    num = {start // 4: 0}; first = [start % 4]; order = [start // 4]; out = []
    for v in order:
        for j in range(4):
            u, k = divmod(mate[4 * v + (first[num[v]] + sign * j) % 4], 4)
            if u not in num: num[u] = len(order); order.append(u); first.append(k if (k - start) % 2 == 0 else (k + sign) % 4)
            out.append((num[u], sign * (k - first[num[u]]) % 4))
    return tuple(out)
def canon(mate, mirror):
    """mirror False: turning the sphere. True: also mirrored in a plane (clockwise, over stays over), inside out (clockwise, over
    becomes under: the same thing seen from within), and both at once (over and under exchanged)"""
    starts = range(len(mate)) if mirror else range(0, len(mate), 2)
    return min(code(mate, h, s) for h in starts for s in ((1, -1) if mirror else (1,)))
def other(mate, way):
    """the three pictures themselves, built anew: a test of canon"""
    n = len(mate); f = [0] * n
    for h in range(n):
        v, i = divmod(h, 4)
        f[h] = 4 * v + {'mirror': -i % 4, 'inside out': (1 - i) % 4, 'exchange': (i + 1) % 4}[way]
    new = [0] * n
    for h in range(n): new[f[h]] = f[mate[h]]
    return new
def main():
    """A weaving with one marked way out over a crossing is read off in one way only, so all codes must differ, and marking another
    way out must lead to a code that is in the list as well: that tests the list for repetitions and for holes."""
    D = None
    def report():
        if D is None: return
        left = dict(table); kinds = []; own = Counter(); sizes = Counter(); wide = set()
        while left:
            c, (mate, faces) = next(iter(left.items())); n = len(mate)
            all_codes = {code(mate, h, 1) for h in range(0, n, 2)}; assert 12 * D % len(all_codes) == 0
            for x in all_codes: del left[x]          # KeyError = a hole in the list
            own[12 * D // len(all_codes)] += 1; sizes[tuple(sorted(Counter(faces).items()))] += 1; kinds.append(min(all_codes))
            full = min(min(all_codes), min(code(mate, h, s) for h in range(n) for s in (1, -1) if h & 1 or s < 0))
            if full not in wide:
                wide.add(full)
                for way in ('mirror', 'inside out', 'exchange'): m = other(mate, way); check(m); assert canon(m, True) == full
        print(f'd {D}: {6 * D} crossings, rooted {len(table)}, kinds {len(kinds)}, with mirror and inside out {len(wide)}')
        print('   own symmetries', dict(sorted(own.items())))
        for s, k in sorted(sizes.items(), key=lambda t: -t[1])[:6]: print('   ', k, 'with faces', dict(s))
        sys.stdout.flush()
    for line in sys.stdin:
        if not line.startswith('  w'): continue
        w = line.split()[1:]; d = int(w[0])
        if d != D: report(); D = d; table = {}
        mate = build(d, *[tuple(map(int, x)) for x in w[1:]]); faces, threads, over = check(mate)
        assert threads == [4 * d] * 3 and len(over) == 3 and set(over.values()) == {2 * d} and all(f % 3 == 0 for f in faces) and len(mate) == 24 * d
        assert {a for a, b in over} == {0, 1, 2} == {b for a, b in over}
        c = code(mate, 0, 1); assert c not in table, 'twice'; table[c] = (mate, faces)
    report()
if __name__ == '__main__': main()
