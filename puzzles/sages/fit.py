"""fit.py FILE [LOW HIGH] : carries the curve of density.cpp on to E = 0. By Claude, an AI, 30 December 2026. CC0.
If the confused pairs were spread by chance, the number of rules with E of them would be about C * a^E / E!. So log g(E) + log E! is nearly straight in E; a parabola (and a cubic) through the measured part is read off at 0."""
import sys, math
def solve(A, b):
    n = len(b); M = [r[:] + [y] for r, y in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i: f = M[r][i] / M[i][i]; M[r] = [u - f * v for u, v in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]
def poly(xs, ys, d):
    A = [[sum(x ** (i + j) for x in xs) for j in range(d + 1)] for i in range(d + 1)]; return solve(A, [sum(y * x ** i for x, y in zip(xs, ys)) for i in range(d + 1)])
D = {}
for l in open(sys.argv[1]):
    w = l.split()
    if len(w) >= 4 and w[0].isdigit() and int(w[3]) > 0: D[int(w[0])] = float(w[1])
lo = int(sys.argv[2]) if len(sys.argv) > 2 else min(D); hi = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
print('lowest measured', min(D), D[min(D)])
for top in (lo + 20, lo + 30, lo + 45, lo + 60):
    xs = [e for e in D if lo <= e <= min(top, hi)]; ys = [D[e] + math.lgamma(e + 1) / math.log(10) for e in xs]
    print(f'from E = {lo} to {max(xs)}: log10 of the number at E = 0 by a line, parabola, cubic:', *('%.1f' % poly([x / 100 for x in xs], ys, d)[0] for d in (1, 2, 3)))
