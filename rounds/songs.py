"""The finds among songs with words: pairs, rounds, halves. Prints candidates; build.py takes a choice of them."""
import json, os, sys, collections
from chords import explain
R = "data/"; T = {t["id"]: t for t in json.load(open(R + "tunes.json"))}
MIN = ("m", "minor", "dor", "dorian", "aeolian")


def laid(t, L, sc=1, tr=0, sh=0):
    k = max(1, round(L / (t["end"] * sc)))
    return [(o * sc + j * t["end"] * sc + sh, d * sc, m + tr) for j in range(k) for o, d, m in t["notes"]]


def chordfit(vs, t, L, keys):
    best = None
    for ton, mi in keys:
        e = explain(vs, tuple(t["meter"]), t["pick"], L, ton, mi)
        if best is None or e[0] > best[0]: best = e + ((ton, mi),)
    return best


def pairs(src=("wikipedia",), minscore=.15):
    seen = {}
    for l in open(R + "pairs.tsv"):
        x = l.rstrip("\n").split("\t"); a, b = x[6], x[7]
        if T[a]["src"] not in src or T[b]["src"] not in src or T[a]["title"] == T[b]["title"]: continue
        s, w, c, u, n, L, tr, sp, lock, mov = float(x[0]), float(x[1]), int(x[2]), int(x[3]), int(x[4]), int(x[5]), int(x[8]), int(x[9]), int(x[10]), int(x[11])
        if s < minscore or u / n > .38 or lock / max(1, mov) > .35 or n < .8 * L: continue
        k = tuple(sorted((a, b)))
        if k not in seen or seen[k][0] < s: seen[k] = (s, w, c, u / n, L, a, b, tr, sp, lock / max(1, mov), n / L)
    return sorted(seen.values(), reverse=True)


def rounds(src=("wikipedia",), minscore=.15):
    rows = collections.defaultdict(dict); out = []
    for l in open(R + "rounds.tsv"):
        x = l.rstrip("\n").split("\t"); rows[x[0]][int(x[1])] = [int(x[2])] + [float(x[3]), float(x[4])] + [int(y) for y in x[5:10]]
    for i, r in rows.items():
        t = T[i]
        if t["src"] not in src: continue
        n = next(iter(r.values()))[0]                       # half bars in the tune
        three = t["meter"][0] in (3, 9) and t["meter"] != [9, 4]
        for lag in r:
            if lag % 2 or lag < 2: continue                 # whole bars only
            if n % lag: voices = 2                           # entries at equal distances only when the tune is a multiple of the lag
            else: voices = n // lag
            lags = [min(j * lag, n - j * lag) for j in range(1, voices)] if n % lag == 0 else [lag]
            if not all(q in r for q in lags): continue
            # as many voices as still go together
            for v in range(voices, 1, -1):
                q = [r[min(j * lag, n - j * lag)] for j in range(1, v)] if n % lag == 0 else [r[lag]]
                s = min(z[1] for z in q); c = max(z[3] for z in q); u = max(z[4] / max(1, z[5]) for z in q)
                if s >= minscore and u <= .5 and c <= max(1, n / 8):
                    out.append((s, i, lag / 2, v, n / 2, c, u, min(z[2] for z in q), max(z[6] / max(1, z[7]) for z in q))); break
    return sorted(out, reverse=True)


if __name__ == "__main__":
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    if sys.argv[1] == "pairs":
        for s, w, c, u, L, a, b, tr, sp, lock, d in pairs()[:lim]:
            A, B = T[a], T[b]; sc = 2 ** sp
            keys = {(q["tonic"] + z if q["tonic"] is not None else z, q["mode"] in MIN) for q, z in ((A, 0), (B, tr))}
            e = chordfit([laid(A, L * 48), laid(B, L * 48, sc, tr, A["pick"] - B["pick"] * sc)], A, L * 48, {(k % 12, m) for k, m in keys})
            print("%.2f chords %.2f clash %d worst %.1f unison %.2f lock %.2f beats %3d  %s + %s  [%s, %+d%s]" % (s, e[0], c, w, u, lock, L, A["title"], B["title"], "%d/%d" % tuple(A["meter"]), tr, ", second at half speed" if sp else ""))
    else:
        for s, i, lag, v, n, c, u, w, lock in rounds()[:lim]:
            print("%.2f %d voices, after %g of %g bars, clash %d worst %.1f unison %.2f lock %.2f  %s %s %s" % (s, v, lag, n, c, w, u, lock, T[i]["title"], "%d/%d" % tuple(T[i]["meter"]), "KNOWN" if any("ound" in x or "Kanon" in x or "anon" in x for x in T[i]["cats"]) else ""))
