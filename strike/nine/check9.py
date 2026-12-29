"""check9.py FILE [D] : reads only the changes (bit k-1 = swap k), nine bells. All 362,880 rows once each, back to rounds, every change legal, and in any D changes in a row (also round the end) no two swaps that differ by exactly 1. Then, by itself: strikes out blocks of 1 to D-1 rows at 200,000 places drawn by chance and looks whether every bell moves at most one place."""
import sys, random
def main(f, D):
    c = [int(x) for x in open(f).read().split()]; n = 9
    if len(c) != 362880: return 'wrong number of changes: %d' % len(c)
    r = list(range(n)); seen = set(); rows = []
    for m in c:
        t = bytes(r)
        if t in seen: return 'row twice, number %d' % len(rows)
        seen.add(t); rows.append(t)
        if not 0 < m < 256 or m & m << 1: return 'not a legal change, number %d' % len(rows)
        for k in range(8):
            if m >> k & 1: r[k], r[k+1] = r[k+1], r[k]
    if r != list(range(n)): return 'does not come back to rounds'
    N = len(c); worst = 99
    for i in range(N):
        for d in range(1, D+3):
            a = c[i]; b = c[(i+d) % N]
            if (a << 1 | a >> 1) & b: worst = min(worst, d); break
    if worst < D: return 'two swaps too close: %d changes apart, any %d fit' % (worst, worst)
    g = random.Random(9); bad = {}
    def legal(a, b):
        p = [0]*n
        for i, x in enumerate(b): p[x] = i
        return all(abs(p[x]-i) < 2 for i, x in enumerate(a))
    for k in range(1, D+1):
        bad[k] = sum(not legal(rows[i], rows[(i+k+1) % N]) for i in (range(N) if k == D or k == D-1 else [g.randrange(N) for _ in range(200000)]))
    if any(bad[k] for k in range(1, D)): return 'a gap that is not legal: %s' % bad
    return 'GOOD: %d rows, any %d changes in a row fit (exactly %d); gaps that are not legal after striking out k rows: %s' % (N, D, worst, bad)
if __name__ == '__main__': print(main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6))
