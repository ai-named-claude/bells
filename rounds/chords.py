"""One chord sequence under two tunes (or a tune against itself): a second opinion that knows nothing of the interval table.
Viterbi over the plain chords of the key; a note outside the chord costs, more on the beat and when it is long."""
from fit import U, strength
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
FLATS = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "Cb"]


def palette(tonic, minor):
    M, m, d7 = (0, 4, 7), (0, 3, 7), (0, 4, 7, 10)
    deg = [(0, M, 0), (5, M, 0), (7, M, 0), (7, d7, .1), (2, m, .25), (9, m, .25), (4, m, .5), (2, d7, .5), (0, d7, .5)] if not minor else \
          [(0, m, 0), (5, m, .1), (7, M, .1), (7, d7, .1), (3, M, .2), (8, M, .25), (10, M, .2), (7, m, .3), (5, M, .4)]
    return [((tonic + r) % 12, q, c) for r, q, c in deg]


def explain(voices, met, bar0, end, tonic, minor, flat=False):
    """voices: lists (on, dur, midi). -> (share of the weighted time explained, [(time, chord name)], [unexplained])"""
    bar = 4 * U * met[0] // met[1]
    step = bar // 2 if met in ((4, 4), (6, 8), (2, 2), (6, 4), (12, 8)) else bar
    cuts = [0] if bar0 % step else []
    t = bar0 % step
    while t < end:
        cuts.append(t); t += step
    pal = palette(tonic, minor)
    def cost(a, b, ch):
        bad = tot = 0
        for v in voices:
            for i, (o, d, m) in enumerate(v):
                x, y = max(a, o), min(b, o + d)
                if y <= x: continue
                w = (y - x) / U * (1.6 if strength(o, met, bar0) else .8 if d < U else 1)
                tot += w
                if (m - ch[0]) % 12 not in ch[1]:
                    step_in = 0 < i < len(v) - 1 and abs(v[i - 1][2] - m) <= 2 and abs(v[i + 1][2] - m) <= 2 and d <= U
                    bad += w * (.35 if step_in else 1)
        return bad, tot
    best, back, tots = [], [], 0
    for k, a in enumerate(cuts):
        b = cuts[k + 1] if k + 1 < len(cuts) else end
        cs = [cost(a, b, c) for c in pal]; tots += cs[0][1]
        row = []
        for j, c in enumerate(pal):
            e = cs[j][0] + c[2] * .5
            if k == 0: row.append((e, -1)); continue
            strong = (a - bar0) % bar == 0
            p = min(range(len(pal)), key=lambda q: best[-1][q][0] + (0 if q == j else (.25 if strong else .6)))
            row.append((best[-1][p][0] + (0 if p == j else (.25 if strong else .6)) + e, p))
        best.append(row)
    j = min(range(len(pal)), key=lambda q: best[-1][q][0]); path = []
    for k in range(len(cuts) - 1, -1, -1):
        path.append(j); j = best[k][j][1]
    path.reverse(); bad = 0; out = []; miss = []
    N = FLATS if flat else NAMES
    for k, j in enumerate(path):
        b = cuts[k + 1] if k + 1 < len(cuts) else end
        x, y = cost(cuts[k], b, pal[j]); bad += x
        if y and x / y > .34: miss.append((cuts[k], round(x / y, 2)))
        q = pal[j][1]; nm = N[pal[j][0]] + ("m" if q[1] == 3 else "") + ("7" if len(q) == 4 else "")
        if not out or out[-1][1] != nm: out.append((cuts[k], nm))
    return 1 - bad / max(tots, 1e-9), out, miss
