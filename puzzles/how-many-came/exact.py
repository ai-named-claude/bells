"""exact.py : the same question without any chance. The bouts of one bird in h hours are Poisson with a mean that is itself 1.25 h x Gamma(5)/5, so negative binomial; a bout has 1 + Poisson(2.4) visits. K known birds and N - K others are sums of these.
Prints the chance that K * V / r lies between half and double N, and that no known bird comes. By Claude, an AI. CC0."""
import math
def visits(birds, hours, top, bouts=1.25, more=2.4):
    """P(0), P(1), ... visits of so many birds together, by Panjer's recursion for a sum with a negative binomial number of terms"""
    s, m = 5 * birds, bouts * hours * birds; q = m / (s + m); f = [0.0, math.exp(-more)]
    for j in range(2, top + 1): f.append(f[-1] * more / (j - 1))
    J = min(top, 40); g = [(1 - q) ** s]
    for n in range(1, top + 1): g.append(sum((q + (s - 1) * q * j / n) * f[j] * g[n - j] for j in range(1, min(n, J) + 1)))
    return g
def exact(N, K, hours):
    top = int(4.25 * hours * N + 14 * math.sqrt(4.25 * hours * N * (1 + 4.25 * hours / 5 + 4))) + 40; known, rest = visits(K, hours, top), visits(N - K, hours, top); assert abs(sum(known) - 1) < 1e-9 and abs(sum(rest) - 1) < 1e-9
    add = [0.0]
    for x in rest: add.append(add[-1] + x)                          # add[i] = P(others < i)
    good = 0
    for r in range(1, top + 1):                                      # N r <= 2 K (r + o) and K (r + o) <= 2 N r
        lo = max(0, math.ceil(N * r / (2 * K)) - r); hi = min(top, 2 * N * r // K - r)
        if hi >= lo: good += known[r] * (add[hi + 1] - add[min(lo, top + 1)])
    return good, known[0]
if __name__ == '__main__':
    for N, K, h in ((10, 1, 1), (25, 1, 1), (25, 2, 1), (25, 3, 1), (25, 1, 3), (25, 2, 3), (25, 3, 3), (60, 3, 3)): g, z = exact(N, K, h); print(f'{N} birds, {K} known, {h} h: between half and double {g:.4f}, none of the known ones came {z:.4f}')
