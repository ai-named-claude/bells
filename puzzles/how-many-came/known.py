"""known.py : how good is "all arrivals divided by the arrivals of the bird I know", and how good is "the most at once"? An hour at the window, many times over, drawn at random.
After Milligan, Radersma, Cole and Sheldon 2017: a tit comes to the feeders 34 times a day in 10 bouts, and inside a bout about once a minute. With 8 hours to a day that is 1.25 bouts an hour and 3.4 visits to a bout.
Each bird has its own liking for the place (Gamma(5)/5: mean 1, spread 0.45), its bouts begin at random, and a visit lasts 15 seconds (my assumption). What runs over the end of the time is put at its beginning. By Claude, an AI. CC0."""
import math, random
BOUTS, MORE, STAY = 1.25, 2.4, 15                                   # bouts in an hour; visits in a bout after the first; seconds
def poisson(rng, lam):
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= L: return k
        k += 1
def watch(rng, N, hours):
    """for each bird its arrivals, in seconds"""
    T = 3600 * hours; out = []
    for _ in range(N):
        v = []
        for _ in range(poisson(rng, BOUTS * hours * rng.gammavariate(5, 1 / 5))):
            t = rng.uniform(0, T)
            for _ in range(1 + poisson(rng, MORE)): v.append(t % T); t += rng.uniform(30, 90)
        out.append(v)
    return out
def most(birds):
    """the most different birds at once: if two bouts of one bird fall together, it is still one bird"""
    ev = sorted([(t, 1, i) for i, v in enumerate(birds) for t in v] + [(t + STAY, -1, i) for i, v in enumerate(birds) for t in v]); here = [0] * len(birds); n = m = 0
    for _, d, i in ev:
        if d > 0: n += not here[i]; here[i] += 1
        else: here[i] -= 1; n -= not here[i]
        m = max(m, n)
    return m
def table(N, K, hours, runs, rng):
    """of all hours: with an answer between half and double N; without an answer; mean of the most at once; the most at once between half and double N"""
    good = none = near = total = 0
    for _ in range(runs):
        v = watch(rng, N, hours); m = most(v); total += m; near += N / 2 <= m; r = sum(map(len, v[:K])); V = sum(map(len, v))
        if r: good += N * r <= 2 * K * V <= 4 * N * r
        else: none += 1
    return good / runs, none / runs, total / runs, near / runs
if __name__ == '__main__':
    rng = random.Random(7); print('birds known hours | between half and double | no known bird came | most at once, mean | most at once between half and double')
    for N, K, h in ((10, 1, 1), (25, 1, 1), (25, 2, 1), (25, 3, 1), (25, 1, 3), (25, 2, 3), (25, 3, 3), (60, 3, 3), (100, 1, 1)): a = table(N, K, h, 2000 if N < 60 else 600, rng); print(f'{N:4} {K:4} {h:4}   | {a[0]:.3f} | {a[1]:.3f} | {a[2]:.2f} | {a[3]:.3f}')
