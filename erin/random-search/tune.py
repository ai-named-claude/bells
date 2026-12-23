"""tune.py : weights for gpu.py that make the random state look like a wanted kind of solution (attempt 9).
    python3 tune.py MAP KIND|random SECONDS OUT [GROUPS] [SEED]
For the wanted share of the seven allowed patterns (00, 11 plain, 11 bob, 22 plain, 22 bob, 22 mixed, 33; from a kind in kinds.txt, or drawn at random) the weights are changed until the random state (the liquid, before any solution
freezes out) has these shares among its good rings: h += ln(seen / wanted). Then it searches, at several strengths of the punishment for wrong rings. Prints moves per hit for each."""
import array, math, os, random, sys, time
import gpu
NAMES = '00 1P 1B PP BB PB 33'.split(); STARTS = (0, 1, 1, 2, 2, 2, 3)


def shares(ring, word, full):                                                           # number of (search, ring) pairs with each allowed pattern; word: class -> bits of many searches
    n = [0] * 7; bad = 0
    for t in ring:
        o0, o1, o2, i0, i1, i2 = (word[k] for k in t); a0, b0 = o0 ^ o1 ^ o2, i0 ^ i1 ^ i2; a1, b1 = (o0 & o1) | (o2 & (o0 | o1)), (i0 & i1) | (i2 & (i0 | i1)); eq = full & ~(a0 ^ b0) & ~(a1 ^ b1)
        same = ~((o0 ^ i0) | (o1 ^ i1) | (o2 ^ i2)); shift = ~((o0 ^ i1) | (o1 ^ i2) | (o2 ^ i0)); one, two = eq & a0 & ~a1, eq & a1 & ~a0
        for q, x in enumerate((eq & ~a0 & ~a1, one & same, one & ~same & ~shift, two & same, two & ~same & ~shift, two & shift, eq & a0 & a1)): n[q] += x.bit_count()
        bad += (full & ~eq).bit_count() + (one & shift).bit_count()
    return n, bad


def draw(rg):
    """seven random shares with one start for each ring on average"""
    while True:
        p = [rg.expovariate(1) * rg.choice((.1, 1, 1, 3)) for _ in range(7)]; up, down = p[6] * 2 + p[3] + p[4] + p[5], p[0]                       # rings with too many starts against empty ones
        p[0] = up; t = sum(p); p = [x / t for x in p]
        if .02 < p[0] < .45: return p


def profile(rows, ring, line):
    """how many rings of each allowed pattern a solution without classes has"""
    u = set(line.split()); return shares(ring, [int(r in u) for r in rows], 1)[0]


class Tuner:
    def __init__(self, path, groups=256, B=7): self.c = gpu.Card(path, groups, [3.0]); self.B = B; self.groups = groups; self.path = path

    def weights(self, h, T):
        x = [T * v for v in h]; m = min(x); w = [min(15, round(v - m)) for v in x]; B = self.B - m; f = lambda v: max(0, min(15, round(v)))
        return dict(zip('00 1P 1B PP BB PB 33 01 12 23 02 13 03 M'.split(), w + [f(B), f(B), f(B), f(B + .8 * self.B), f(B + .8 * self.B), 15, f(B + .5 * self.B)]))

    def seen(self, items=8):
        ws = self.c.take([(g * self.groups // items, g % 32) for g in range(items)]); word = [sum(w[k] << 32 * q for q, w in enumerate(ws)) for k in range(self.c.K)]
        return shares(self.c.ring, word, (1 << 32 * items) - 1)

    def tune(self, p, mu, rounds=7, show=False):
        T = self.B / mu; h = [0.0] * 7; tot = sum(p); p = [max(x / tot, .0008) for x in p]; tot = sum(p); p = [x / tot for x in p]; self.c.heat([T]); best = None
        for r in range(rounds):
            s = sum(p); k = sum(a * b for a, b in zip(p, STARTS)); a = sum(q * v * (y - k) for q, v, y in zip(p, h, STARTS)) / sum(q * (y - k) ** 2 for q, y in zip(p, STARTS)); m = sum(q * v for q, v in zip(p, h))
            h = [v - m - a * (y - k) for v, y in zip(h, STARTS)]                           # a constant and a price for each start change nothing: taken out
            w = self.weights(h, T); self.c.build(w); self.c.renew(array.array('I', [0xFFFFFFFF]) * (32 * self.groups)); self.c.run(self.c.N * 25); n, bad = self.seen(); t = sum(n); f = [x / t for x in n]
            d = sum(abs(x - y) for x, y in zip(f, p)) / 2 + (bad / (bad + t))
            if best is None or d < best[0]: best = (d, w, f, bad / (bad + t))
            h = [v + .8 * math.log(max(x, 1e-5) / y) for v, x, y in zip(h, f, p)]; h = [max(-4, min(4, v)) for v in h]
        self.c.build(best[1]); self.c.renew(array.array('I', [0xFFFFFFFF]) * (32 * self.groups)); return T, best

    def search(self, T, secs, out, lev=6, lo=.86, hi=1.06, cap=10 ** 9):
        c = self.c; temps = [T * (lo + (hi - lo) * i / (lev - 1)) for i in range(lev)]; c.heat(temps); t0 = time.time(); total, hits, moves = 0, [0] * lev, 200; o = open(out, 'a')
        while time.time() - t0 < secs and sum(hits) < cap:
            t1 = time.time()
            while time.time() - t1 < .4: t2 = time.time(); c.run(moves); d = time.time() - t2; total += moves; moves = max(20, min(100000, int(moves * min(2, .02 / d))))
            done = c.look(); it = [(i // 32, i % 32) for i, w in enumerate(done) if w]
            for a in range(0, len(it), 256):
                for (g, l), w in zip(it[a:a + 256], c.take(it[a:a + 256])):
                    for b in range(32):
                        if done[g * 32 + l] >> b & 1: hits[g % lev] += 1; o.write(' '.join(r for r, k in zip(c.rows, c.cls) if w[k] >> b & 1) + '\n')
            if it: o.flush(); c.renew(done)
        return total * self.groups * 1024, hits


def main():
    path, kind, secs, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]; groups = int(sys.argv[5]) if len(sys.argv) > 5 else 256; t = Tuner(path, groups)
    if kind != 'random':
        rows, cl, six, ring, *_ = gpu.tables(os.path.join(os.path.dirname(path), 'one.map')); L = open('kinds.txt').read().split('\n'); u = set(L[int(kind) - 1].split()); word = [0] * 2520
        for r, k in zip(rows, cl): word[k] = int(r in u)
        p = shares(ring, word, 1)[0]
    else: p = draw(random.Random(int(sys.argv[6])))
    print('wanted', dict(zip(NAMES, p)))
    for mu in (float(x) for x in os.environ.get('MU', '2.2 2.5 2.8 3.1').split()):
        T, (d, w, f, bad) = t.tune(p, mu); m, hits = t.search(T, secs, out)
        print(f"strength {mu}: W {' '.join(map(str, w.values()))} T {T:.2f} | wrong rings {bad:.3f} | shares {' '.join('%.3f' % x for x in f)} | hits {hits}, moves per hit {'%.2e' % (m / sum(hits)) if sum(hits) else '- of %.1e' % m}", flush=True)


if __name__ == '__main__': main()
