"""How well do two melodies go together? Learned from four-part hymns: how real voices stand
against the tune, compared with voices of other hymns in another key laid against it by chance."""
import math, os, glob, json, random
from fractions import Fraction as F
from tune import read_abc

U = 48                                   # time steps in a quarter note


def steps(notes):
    return [(int(o * U), int(d * U), m) for o, d, m in notes]


def strength(t, met, bar0):
    """2 = bar begins (or its middle in 4/4, 6/8 ...), 1 = another beat, 0 = between the beats"""
    n, d = met
    bar = 4 * U * n // d
    beat = 4 * U * 3 // d if (d == 8 and n % 3 == 0) or (d == 4 and n in (6, 9)) else 4 * U // d if d <= 4 else 4 * U // d
    p = (t - bar0) % bar
    if p == 0 or (2 * p == bar and n in (4, 6, 12, 8)):
        return 2
    return 1 if p % beat == 0 else 0


def moments(a, b, met, bar0, start, stop):
    """every moment in which one of the voices strikes a note while both are sounding.
    a, b: lists (on, dur, midi) in steps, in order of time.
    yields (time, cell, unison?, parallel?)"""
    ia = ib = 0
    times = sorted({x[0] for x in a if start <= x[0] < stop} | {x[0] for x in b if start <= x[0] < stop})
    prev = None
    for t in times:
        while ia + 1 < len(a) and a[ia + 1][0] <= t:
            ia += 1
        while ib + 1 < len(b) and b[ib + 1][0] <= t:
            ib += 1
        x, y = a[ia], b[ib]
        if not (x[0] <= t < x[0] + x[1] and y[0] <= t < y[0] + y[1]):
            prev = None; continue
        hita, hitb = x[0] == t, y[0] == t
        def smooth(v, i):
            p = v[i][2]
            return i > 0 and i + 1 < len(v) and 0 < abs(v[i - 1][2] - p) <= 2 and 0 < abs(v[i + 1][2] - p) <= 2
        sm = (hita and smooth(a, ia)) or (hitb and smooth(b, ib))
        d = abs(x[2] - y[2]); ic = d % 12
        par = bool(prev and hita and hitb and ic in (0, 7) and prev[0] == ic and prev[1] != x[2] and prev[2] != y[2]
                   and (x[2] - prev[1]) * (y[2] - prev[2]) > 0)
        yield t, (ic, strength(t, met, bar0), int(hita and hitb), int(sm)), d % 12 == 0, par
        prev = (ic, x[2], y[2])


class Table:
    def __init__(self):
        self.real, self.rand = {}, {}
        self.par = [[0, 0], [0, 0]]

    def learn(self, cells, real):
        d = self.real if real else self.rand
        for _, c, _, par in cells:
            d[c] = d.get(c, 0) + 1
            self.par[real][par] += 1

    def finish(self):
        self.w = {}
        # like is compared with like: same place in the bar, same kind of entry; only the interval counts
        for s in range(3):
            for h in range(2):
                for m in range(2):
                    cs = [(ic, s, h, m) for ic in range(12)]
                    nr, nn = sum(self.real.get(c, 0) for c in cs), sum(self.rand.get(c, 0) for c in cs)
                    for c in cs:
                        q0 = (self.rand.get(c, 0) + 1) / (nn + 12)
                        r = (self.real.get(c, 0) + 20 * q0) / (nr + 20)      # rare cells stay near zero
                        self.w[c] = math.log(r / q0)
        p = [(self.par[k][1] + .5) / (sum(self.par[k]) + 1) for k in (0, 1)]
        self.wpar = math.log(p[1] / p[0])


def hymns():
    base = "data/dl/hymn/"
    for f in sorted(glob.glob(base + "*.abc")):
        for t in read_abc(open(f, encoding="utf-8", errors="replace").read(), os.path.basename(f)[:3]):
            yield t


def train(tunes, seed=1):
    rnd = random.Random(seed)
    tab = Table()
    good = [t for t in tunes if t["meter"] and all(k in t["voices"] for k in ("S1V1", "S1V2", "S2V1", "S2V2"))
            and len({t["voices"][k]["end"] for k in ("S1V1", "S1V2", "S2V1", "S2V2")}) == 1]
    vs = [({k: steps(t["voices"][k]["notes"]) for k in ("S1V1", "S1V2", "S2V1", "S2V2")}, t["meter"],
           int(t["voices"]["S1V1"]["pickup"] * U), int(t["voices"]["S1V1"]["end"] * U)) for t in good]
    for v, met, b0, end in vs:
        for k in ("S1V2", "S2V1", "S2V2"):
            tab.learn(moments(v["S1V1"], v[k], met, b0, 0, end), 1)
        for _ in range(12):
            w, met2, c0, end2 = rnd.choice(vs)
            if w is v or met2 != met:
                continue
            k = rnd.choice(("S1V2", "S2V1", "S2V2")); tr = rnd.randrange(-6, 6)
            sh = b0 - c0
            tab.learn(moments(v["S1V1"], [(o + sh, d, m + tr) for o, d, m in w[k]], met, b0, max(0, sh), min(end, end2 + sh)), 0)
    tab.finish()
    return tab, len(good)


if __name__ == "__main__":
    tab, n = train(list(hymns()))
    print(n, "hymns; moments real", sum(tab.real.values()), "by chance", sum(tab.rand.values()), "parallel", tab.par, round(tab.wpar, 2))
    names = ["uni/oct", "min 2", "maj 2", "min 3", "maj 3", "fourth", "tritone", "fifth", "min 6", "maj 6", "min 7", "maj 7"]
    print("%-8s" % "", "  ".join("%s%s%s" % (["off", "beat", "BAR"][s], "2" if h else "1", "~" if m else " ") for s in range(3) for h in range(2) for m in range(2)))
    for ic in range(12):
        print("%-8s" % names[ic], "  ".join("%5.1f" % tab.w[(ic, s, h, m)] for s in range(3) for h in range(2) for m in range(2)))
    json.dump({"w": [[list(c), w] for c, w in sorted(tab.w.items())], "par": tab.wpar}, open("table.json", "w"))
