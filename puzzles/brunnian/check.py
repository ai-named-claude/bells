"""Reads patches (lines 'mates ...' of fill.cpp) and checks them without using anything from there.
A patch: crossings 0.., half edges 4v+i in cyclic order, i and i+2 opposite; mate -1 = an end on the border
(3 mod 4 at x_k: corner k; at u_k: middle of side k). Checks: joined both ways, flat (Euler), faces with 3 or 6 sides,
three colours that come in turn round every face, every strand one colour, over and under in turn by the rule A > B > C > A,
the strand from corner k+1 leaves at the middle of side k, no loop, no strand crosses itself, the half faces on the border."""
import sys
def check(mate, n):
    H = len(mate); V = H // 4; assert H % 4 == 0
    for h, g in enumerate(mate): assert g == -1 and h % 4 == 3 or g >= 0 and mate[g] == h and g != h, h
    ends = [h for h in range(H) if mate[h] == -1]; assert len(ends) == 2 * n
    name = {4 * 3 * k + 3: ('corner', k) for k in range(n)} | {4 * (3 * k + 1) + 3: ('middle', k) for k in range(n)}; assert set(name) == set(ends)
    # faces: leave a crossing by half edge h, arrive by mate[h], leave by the next half edge in turn
    nxt = lambda g: g // 4 * 4 + (g + 1) % 4
    seen, faces, halves = set(), [], []
    for h in ends:                                    # from an end along the border faces to the next end
        g, walk = h, 0
        while True:
            g = nxt(g)
            if mate[g] == -1: halves.append((name[h], name[g], walk)); break
            seen.add(g); g = mate[g]; walk += 1
    for h in range(H):
        if h in seen or mate[h] == -1: continue
        g, f = h, []
        while g not in seen: seen.add(g); f.append(g); g = nxt(mate[g])
        assert g == h; faces.append(f)
    edges = (H - len(ends)) // 2
    assert V - edges + len(faces) == 1, 'not flat'    # a disc: crossings - edges + inner faces = 1 (ends cut off)
    sizes = sorted(map(len, faces)); assert set(sizes) <= {3, 6}, sizes
    # strands
    strand, pairs = {}, []
    for h in ends:
        if h in strand: continue
        g, k, path = h, len(pairs), []
        while True:
            strand[g] = k; path.append(g // 4); g ^= 2; strand[g] = k
            if mate[g] == -1: break
            g = mate[g]
        pairs.append((name[h], name[g], len(path))); assert len(set(path)) == len(path), 'crosses itself'
    assert len(strand) == H, 'a loop'
    for a, b, _ in pairs: c, m = (a, b) if a[0] == 'corner' else (b, a); assert c[0] == 'corner' and m == ('middle', (c[1] - 1) % n), (a, b)
    # colours: neighbours in the turn round a crossing differ by +1 and -1; spread from one strand, then test everywhere
    colour = {0: 0}; todo = [0]
    at = {}
    for h in range(H): at.setdefault(strand[h], []).append(h)
    sign = {}                                         # of a crossing: +1 when the turn from half edge 0 to 1 raises the colour
    # faces are coloured black and white: the corner between half edges i and i+1 is white when (i + s) is even
    s = {0: 0}; stack = [0]
    while stack:
        v = stack.pop()
        for i in range(4):
            g = mate[4 * v + i]
            if g == -1: continue
            w, j = g // 4, g % 4                      # corner (i, i+1) at v and corner (j-1, j) at w lie on the same side of the edge
            t = (i + s[v] - (j - 1)) % 2
            if w not in s: s[w] = t; stack.append(w)
            assert s[w] == t, 'faces not black and white'
    while todo:
        a = todo.pop()
        for h in at[a]:
            v, i = divmod(h, 4); up = 1 if (i + s[v]) % 2 == 0 else -1; b = strand[4 * v + (i + 1) % 4]
            c = (colour[a] + up) % 3
            if b not in colour: colour[b] = c; todo.append(b)
            assert colour[b] == c, 'colours do not fit'
    for f in faces:
        c = [colour[strand[h]] for h in f]; assert all((c[(i + 1) % len(c)] - c[i]) % 3 == (c[1] - c[0]) % 3 != 0 for i in range(len(c)))
    over = lambda a, b: (b - a) % 3 == 1              # A(0) over B(1) over C(2) over A
    for h in range(H):
        g = h ^ 2; m = mate[g]
        if m == -1: continue
        x, y = colour[strand[4 * (h // 4) + (h + 1) % 4]], colour[strand[4 * (m // 4) + (m + 1) % 4]]
        assert over(colour[strand[h]], x) != over(colour[strand[m]], y), 'not over and under in turn'
    return dict(crossings=V, triangles=sizes.count(3), hexagons=sizes.count(6), halves=sorted(halves), strands=sorted((c if c[0] == 'corner' else m, l) for c, m, l in pairs), colour=[colour[k] for k in range(len(pairs))])
if __name__ == '__main__':
    n = int(sys.argv[1]); good = planted = noticed = 0; kinds = {}
    for line in open(sys.argv[2]) if len(sys.argv) > 2 else sys.stdin:
        if not line.startswith('  mates'): continue
        mate = list(map(int, line.split()[1:])); r = check(mate, n); good += 1
        kinds.setdefault((r['crossings'], r['triangles'], r['hexagons']), []).append([l for _, l in r['strands']])
        if good == 1: print('border:', *(f'{a[0]} {a[1]} to {b[0]} {b[1]}: {w} edges;' for a, b, w in r['halves'][:4]), '...')
        # planted mistakes: join two edges the wrong way, or the same way crossed
        if good <= 8:
            import random; rnd = random.Random(good); caught = tries = 0
            while tries < 200:
                a, b = rnd.randrange(len(mate)), rnd.randrange(len(mate))
                if mate[a] < 0 or mate[b] < 0 or a == b or mate[a] == b: continue
                m = mate[:]; c, d = m[a], m[b]; m[a], m[b], m[c], m[d] = b, a, d, c; tries += 1
                try: check(m, n)
                except AssertionError: caught += 1
            planted += tries; noticed += caught
    for k, v in kinds.items(): print(f'{len(v)} patches with {k[0]} crossings, {k[1]} triangles, {k[2]} whole hexagons inside; crossings along the strands:', v)
    print(f'{good} patches good, planted mistakes noticed: {noticed} of {planted}')
