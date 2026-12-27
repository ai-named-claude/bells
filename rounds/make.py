"""Turns a find into what the page needs: both voices in one comfortable key, words, chords, rough places, and ABC text."""
import json, os
from fractions import Fraction as F
from fit import U, moments, Table
from chords import explain, NAMES, FLATS
from songs import T, MIN, laid

W = {}; WPAR = 0.0
for l in open("data/table.txt"):
    x = l.split()
    if x[0] == "p": WPAR = float(x[1])
    else: W[tuple(int(y) for y in x[:4])] = float(x[4])
SIG = {0: 0, 7: 1, 2: 2, 9: 3, 4: 4, 11: 5, 6: 6, 5: -1, 10: -2, 3: -3, 8: -4, 1: -5}            # sharps of the major keys


def sharps(tonic, minor):
    return SIG[(tonic + 3) % 12 if minor else tonic]


def rough(vs, met, pick, L):
    """moments that hymns avoid: (time, weight), for all pairs of voices"""
    out = {}
    for i in range(len(vs)):
        for j in range(i):
            for t, c, u, par in moments(vs[j], vs[i], met, pick, 0, L):
                if W[c] < -1.5: out[t] = min(out.get(t, 0), round(W[c], 1))
    return sorted(out.items())


def comfort(vs, tonic, minor):
    """shift so that the voices lie well (around C4 to C5) in a key with few signs"""
    lo, hi = min(m for v in vs for _, _, m in v), max(m for v in vs for _, _, m in v); best = None
    for s in range(-18, 19):
        k = abs(sharps((tonic + s) % 12, minor))
        c = abs((lo + hi) / 2 + s - 66.5) + (0 if k <= 2 else 1.5 if k == 3 else 5) + max(0, 57 - (lo + s)) * 2 + max(0, hi + s - 76) * 2
        if best is None or c < best[0]: best = (c, s)
    return best[1]


def words(t, L, sc=1, sh=0):
    k = max(1, round(L / (t["end"] * sc)))
    return [(o * sc + j * t["end"] * sc + sh, w) for j in range(k) for o, w in t["words"]]


MODE = {"dor": "dorian", "dorian": "dorian"}


def several(*songs):
    """two or more songs at once: (id, shift, speed) each, the first one with shift 0 and speed 0; speed 1 is half as fast"""
    ts = [T[i] for i, _, _ in songs]; A = ts[0]; sc = [2 ** sp for _, _, sp in songs]; L = max(t["end"] * s for t, s in zip(ts, sc)); shs = [A["pick"] - t["pick"] * s for t, s in zip(ts, sc)]
    assert all(L % (t["end"] * s) == 0 for t, s in zip(ts, sc)), "lengths"
    vs = [laid(t, L, s, tr, sh) for t, s, (_, tr, _), sh in zip(ts, sc, songs, shs)]
    keys = {((t["tonic"] + tr) % 12, t["mode"] in MIN) for t, (_, tr, _) in zip(ts, songs) if t["tonic"] is not None}
    ton, mi = max((explain(vs, tuple(A["meter"]), A["pick"], L, *k)[0], k) for k in keys)[1]
    s = comfort(vs, ton, mi); vs = [[(o, d, m + s) for o, d, m in v] for v in vs]; ton = (ton + s) % 12
    share, ch, miss = explain(vs, tuple(A["meter"]), A["pick"], L, ton, mi, sharps(ton, mi) < 0)
    # an upbeat longer than the first song's: all begin where the earliest one does
    add = max(0, -min(v[0][0] for v in vs)); vs = [[(o + add, d, m) for o, d, m in v] for v in vs]; pick = A["pick"] + add
    if add: ch = [(o + add, c) for o, c in ch]
    end = max(L + add, max(o + d for v in vs for o, d, _ in v)); bar = 4 * U * A["meter"][0] // A["meter"][1]
    if (end - pick) % bar not in (0, bar - pick): end += -(end - pick) % bar                       # fill the last bar
    return dict(kind="pair", ids=[i for i, _, _ in songs], titles=[t["title"] for t in ts], meter=A["meter"], pick=pick, end=end, sharps=sharps(ton, mi), minor=mi, tonic=ton, homes=[((t["tonic"] + tr + s) % 12, MODE.get(t["mode"], "major" if t["mode"] not in MIN else "minor")) for t, (_, tr, _) in zip(ts, songs)],
                voices=[dict(notes=v, words=[(o + add, w) for o, w in words(t, L, q, sh)]) for v, t, q, sh in zip(vs, ts, sc, shs)], chords=ch, chordshare=round(share, 3), rough=rough(vs, tuple(A["meter"]), pick, end))


def pair(a, b, tr, sp=0):
    return several((a, 0, 0), (b, tr, sp))


def ring(i, lag, n):
    """a round: lag in bars, n voices"""
    t = T[i]; bar = 4 * U * t["meter"][0] // t["meter"][1]; L = int(lag * bar); E = t["end"]; ton, mi = t["tonic"], t["mode"] in MIN
    s = comfort([t["notes"]], ton, mi); ton = (ton + s) % 12; base = [(o, d, m + s) for o, d, m in t["notes"]]
    vs = [sorted((o + k * L + j * E, d, m) for j in range(-n - 1, 2) for o, d, m in base if -bar < o + k * L + j * E < E + bar) for k in range(n)]
    share, ch, miss = explain([[x for x in v if x[0] < E and x[0] + x[1] > 0] for v in vs], tuple(t["meter"]), t["pick"], E, ton, mi, sharps(ton, mi) < 0)
    return dict(kind="round", ids=[i], titles=[t["title"]], meter=t["meter"], pick=t["pick"], end=E, lag=L, n=n, sharps=sharps(ton, mi), minor=mi, tonic=ton, voices=[dict(notes=base, words=[tuple(x) for x in t["words"]])],
                chords=ch, chordshare=round(share, 3), rough=rough(vs, tuple(t["meter"]), t["pick"], E))


def spell(m, sh):
    """MIDI number -> ABC pitch and accidental relative to the key signature"""
    sig = {c: 1 for c in "FCGDAEB"[:sh]} if sh > 0 else {c: -1 for c in "BEADGCF"[:-sh]} if sh < 0 else {}
    base = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); pc = m % 12
    for c, p in base.items():
        if (p + sig.get(c, 0)) % 12 == pc: return c, sig.get(c, 0), (m - sig.get(c, 0)) // 12 - 1, False
    for c, p in base.items():
        if p == pc: return c, 0, m // 12 - 1, True
    for c in ("FCGDA" if sh >= 0 else "BEADG"):
        x = 1 if sh >= 0 else -1
        if (base[c] + x) % 12 == pc: return c, x, (m - x) // 12 - 1, True


def abc(it, title, number=1):
    """two voices (or one, for a round) as ABC text with words and chords"""
    num, den = it["meter"]; bar = 4 * U * num // den; unit = U // 2; key = (FLATS if it["sharps"] < 0 else NAMES)[it["tonic"]] + ("m" if it["minor"] else "")
    out = ["X:%d" % number, "T:" + title, "M:%d/%d" % (num, den), "L:1/8"]
    if len(it["voices"]) > 1: out += ["%%score " + " ".join(str(v + 1) for v in range(len(it["voices"])))]
    out.append("K:" + key)
    cuts = [0] if it["pick"] else []
    t = it["pick"]
    while t < it["end"]: cuts.append(t); t += bar
    cuts.append(it["end"])
    def ln(d):
        f = F(d, unit); return "" if f == 1 else str(f.numerator) if f.denominator == 1 else ("%d/%d" % (f.numerator, f.denominator) if f.numerator > 1 else "/%d" % f.denominator)
    per = 4
    for vi, v in enumerate(it["voices"]):
        notes = list(v["notes"]); w = dict(v["words"]); ch = dict(it["chords"]) if vi == 0 else {}
        if len(it["voices"]) > 1: out.append("V:%d name=\"%d\"" % (vi + 1, vi + 1))
        line, wl, count = "", [], 0
        for a, b in zip(cuts, cuts[1:]):
            acc, t = {}, a; seg = sorted((max(a, o), min(b, o + d), m, o >= a, o + d > b, o) for o, d, m in notes if o < b and o + d > a); s = ""
            beat = U * 3 // 2 if den == 8 and num % 3 == 0 else U
            events = []
            for x, y, m, begins, goes, o in seg:
                if x > t: events.append((t, x, None, 0, 0, 0))
                events.append((x, y, m, begins, goes, o)); t = y
            if t < b: events.append((t, b, None, 0, 0, 0))
            cs = {q: c for q, c in ch.items() if a <= q < b}
            # triplets: from the first length with a third in it as far as the sum is even again
            three, i = {}, 0
            while i < len(events):
                if F(events[i][1] - events[i][0], unit).denominator % 3: i += 1; continue
                j = i + 1
                while F(events[j - 1][1] - events[i][0], unit).denominator % 3 == 0: j += 1
                three[events[i][0]] = j - i; i = j
            left = 0
            for x, y, m, begins, goes, o in events:
                if (x - it["pick"]) % beat == 0: s += " "
                for q in sorted(cs):
                    if q <= x: s += '"%s"' % cs.pop(q)
                if x in three: left = three[x]; s += "(3" if left == 3 else "(3:2:%d" % left
                parts = [F(y - x) * 3 / 2] if left else split(y - x); left = max(0, left - 1)
                for pi, d in enumerate(parts):
                    if m is None: s += "z" + ln(d); continue
                    c, al, octv, force = spell(m, it["sharps"]); k = (c, octv)
                    sg = {c2: 1 for c2 in "FCGDAEB"[:it["sharps"]]}.get(c, 0) if it["sharps"] > 0 else {c2: -1 for c2 in "BEADGCF"[:-it["sharps"]]}.get(c, 0)
                    now = acc.get(k, sg)
                    s += {1: "^", -1: "_", 0: "="}[al] if al != now else ""; acc[k] = al
                    s += (c + "," * (4 - octv)) if octv <= 4 else (c.lower() + "'" * (octv - 5)); s += ln(d) + ("-" if pi + 1 < len(parts) or goes else "")
                    if pi == 0 and begins: wl.append(w.get(o, "*").replace(" ", "~").replace("-", "") + ("-" if w.get(o, "").endswith("-") else ""))
                    else: wl.append("*")
            line += s + " |"; count += 1
            if count % per == 0 or b == it["end"]:
                out.append(line.strip() + ("]" if b == it["end"] else ""))
                if any(x != "*" for x in wl): out.append("w: " + " ".join(wl))
                line, wl = "", []
    return "\n".join(out) + "\n"


def split(d):
    """a length as one or more printable note values, longest first"""
    ok = [U * 4 * k // 8 for k in ()]; vals = sorted({int(U * 4 / 2 ** p * f) for p in range(0, 6) for f in (1, 1.5)} | {U // 3, 2 * U // 3, U // 6}, reverse=True); out = []
    while d > 0:
        x = next((v for v in vals if v <= d), d); out.append(x); d -= x
    return out
