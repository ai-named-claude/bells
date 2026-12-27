"""Why do some teachers' pairs score low? Same key, first bar lines together: the hymn measure, unisons, parallels, and the chords one sequence can explain;
and the same for all tunes of the same length and kind of bar, so that each number has something to be compared with."""
import json, os, sys
from fit import U, moments, steps
from tune import read_abc
from chords import explain
import partners as P
import make
T = {t["id"]: t for t in json.load(open(P.R + "tunes.json"))}
for t in read_abc(P.TYPED, "t"):
    v = t["voices"]["1"]; m = t["meter"]; bar = 4 * U * m[0] // m[1]; pick = int(v["pickup"] * U); end = int(v["end"] * U)
    if pick and (end - pick) % bar == 0: end += bar - pick
    T["t" + t["id"].split("#")[-1]] = dict(title=t["title"], meter=m, pick=pick, end=end, notes=steps(v["notes"]), tonic=0, mode="maj")
def comp(m): return (m[1] == 8 and m[0] % 3 == 0)
def laid(t, L, sc, tr, sh):
    return [(o * sc + j * t["end"] * sc + sh, d * sc, m + tr) for j in range(round(L / (t["end"] * sc))) for o, d, m in t["notes"]]
def look(A, B, same=True):
    out = None
    for sa, sb in ((1, 1), (1, 2), (2, 1)):
        a, b = A["end"] * sa, B["end"] * sb; L = max(a, b); S = min(a, b)
        if L not in (S, 2 * S, 4 * S): continue
        ba, bb = A["meter"], B["meter"]; x, y = F(ba[0] * sa, ba[1]), F(bb[0] * sb, bb[1])
        if x not in (y, 2 * y, y / 2): continue
        tr = (B["tonic"] - A["tonic"] + 6) % 12 - 6; pa = A["pick"] * sa; sh = pa - B["pick"] * sb
        va, vb = laid(A, L, sa, 0, 0), laid(B, L, sb, -tr, sh)
        met = tuple(ba) if x >= y else tuple(bb); met = (met[0] * (sa if x >= y else sb), met[1])
        s = n = u = c = par = 0
        for t, k, un, pr in moments(va, vb, met, pa, 0, L):
            w = make.W[k] + (make.WPAR if pr else 0); s += w; n += 1; u += un; c += make.W[k] < -1.5; par += pr
        if not n: continue
        e = explain([va, vb], met, pa, L, A["tonic"], A["mode"] in ("m", "minor", "dor"))[0]
        r = dict(score=s / n, chords=e, clash=c / n, unison=u / n, par=par / n)
        if out is None or r["chords"] > out["chords"]: out = r
    return out
from fractions import Fraction as F
from multiprocessing import Pool
ids = [i for i in T if T[i]["tonic"] is not None]
MINOR = ("m", "minor", "dor")
def other(a, b, i):
    """the same numbers for tune a with another partner i in the place of b, or None if it doesn't fit"""
    p, q = T[a], T[b]
    if comp(T[i]["meter"]) != comp(p["meter"]) or i in (a, b) or (T[i]["mode"] in MINOR) != (q["mode"] in MINOR): return None
    return look(p, T[i])


def compare(pool):
    """a line for each known pair: its numbers, and how many of the other partners of the same two songs it beats"""
    jobs = [(p, q, i) for a, b, why in P.KNOWN for p, q in ((a, b), (b, a)) for i in ids]; back = pool.starmap_async(other, jobs, chunksize=60); out = []
    real = pool.starmap(look, [(T[a], T[b]) for a, b, why in P.KNOWN]); back = back.get(); n = 2 * len(ids)
    for k, ((a, b, why), r) in enumerate(zip(P.KNOWN, real)):
        z = [x for x in back[k * n:(k + 1) * n] if x]
        out.append("%s + %s, against %d others: " % (T[a]["title"], T[b]["title"], len(z)) + "  ".join("%s %.2f better than %d%%" % (q, r[q], round(100 * sum((x[q] < r[q]) if q in ("score", "chords", "unison", "par") else (x[q] > r[q]) for x in z) / len(z))) for q in r))
    return out


if __name__ == "__main__":
    with Pool(12) as p: print(*compare(p), sep="\n")
