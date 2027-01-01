"""Stranded cellular automata, a second program, written in another way: here the strands move along 2m places, and the cells are only where two places meet.
  python3 check.py            runs the tests
  python3 check.py M TURNING CROSSING ROW      one pattern: how long its repeat is, and how many rows come before it
A row is written cell by cell: 0 empty, 1 left strand upright, 2 right upright, 3 both upright, 4 left strand slanted, 5 right slanted, 6 both slanted with / on top, 7 both slanted with \\ on top."""
import sys
def start(row):
    """What arrives at the 2m places above a row: None, or (slanted, top), top = 2 over the other strand, 0 under it, 1 no crossing"""
    out = []
    for x in row:
        out += {0: [None, None], 1: [(0, 1), None], 2: [None, (0, 1)], 3: [(0, 1), (0, 1)], 4: [None, (1, 1)], 5: [(1, 1), None], 6: [(1, 0), (1, 2)], 7: [(1, 2), (1, 0)]}[int(x)]
    return tuple(out)
def step(P, odd, turning, crossing):
    """One row of cells; its cells hold the places (odd, odd+1), (odd+2, odd+3), ... going round"""
    n = len(P); Q = [None] * n; t = lambda s: 1 if s is None else 2 * s[0]; c = lambda s: 1 if s is None else s[1]
    for p in range(odd, n + odd, 2):
        a, b = P[p % n], P[(p + 1) % n]; l, r = p % n, (p + 1) % n
        if a is None and b is None: continue
        if not turning >> (3 * t(a) + t(b)) & 1: Q[l], Q[r] = a and (0, 1), b and (0, 1)          # upright: everybody keeps the place
        elif a and b: over = crossing >> (3 * c(a) + c(b)) & 1; Q[r], Q[l] = (1, 2 * over), (1, 2 * (1 - over))   # the strand from the left goes to the right place
        else: Q[l], Q[r] = b and (1, 1), a and (1, 1)
    return tuple(Q)
def repeat(row, turning, crossing):
    """(rows before the repeat, length of the repeat); the rows are staggered, so the length is even"""
    P = start(row); seen = {}; k = 0
    while P not in seen: seen[P] = k; P = step(step(P, 1, turning, crossing), 0, turning, crossing); k += 1
    return 2 * seen[P], 2 * (k - seen[P])
if __name__ == "__main__":
    if len(sys.argv) > 1: m, t, c, row = sys.argv[1:]; assert len(row) == int(m); print("rows before the repeat %d, repeat %d" % repeat(row, int(t), int(c))); sys.exit()
    # from the paper of 2017: figure 1a (40 rows), figure 1b (6 rows), figure 2 (72 rows), and two strands on 2 to 5 cells: 2m(2m+1)
    assert repeat("66665", 511, 100)[1] == 40 or repeat("66664", 511, 100)[1] == 40; best = max(repeat(format(x, "05b").replace("0", "6").replace("1", "7"), 511, 257)[1] for x in range(32)); assert best == 6, best
    for m in (2, 3, 4, 5): assert max(repeat(s, 97, 0)[1] for s in ("3" + "0" * (m - 1), "1" * 2 + "0" * (m - 2), "12" + "0" * (m - 2), "55" + "0" * (m - 2), "45" + "0" * (m - 2), "6" + "0" * (m - 1))) == 2 * m * (2 * m + 1), m
    records = [(1, 34, 312, "1", 6), (2, 12, 1, "30", 20), (3, 12, 0, "320", 78), (4, 259, 0, "3330", 312), (5, 70, 0, "77410", 1230), (6, 70, 3, "333100", 6780), (7, 70, 6, "3333300", 55062), (8, 70, 7, "76717300", 151632)]
    for m, t, c, row, want in records: got = repeat(row, t, c); print(f"m {m}  turning {t:3d} crossing {c:3d} row {row:8s} repeat {got[1]:6d}  rows before it {got[0]}"); assert got[1] == want
    print("all as in the paper and in repeat.cpp")
