"""All melodies from the three sources into one list: tunes.json (with words and titles) and tunes.txt, table.txt for search.cpp"""
import glob, json, os, re, sys
from fractions import Fraction as F
from tune import read_abc
from lily import read_lily
from fit import U, steps, hymns, train
from chords import explain
R = "data/"; out, drop = [], {}


def home(n, met, pick, end):
    """the key of a tune from its notes: the chords that explain it best, and the last note"""
    best = None
    for k in range(12):
        for mi in (False, True):
            e = explain([n], tuple(met), pick, end, k, mi)[0] + (.12 if n[-1][2] % 12 == k else 0) - (.02 if mi else 0)
            if best is None or e > best[0]: best = (e, k, mi)
    return best[1], "m" if best[2] else "maj"


def add(id_, src, title, t, v, extra):
    met = t["meter"]
    def no(why):
        drop.setdefault(why, []).append(title)
    if not met: return no("no meter")
    if v["bad"]: return no("bars")
    if len(v["notes"]) < 12: return no("short")
    n = [x for x in steps(v["notes"])]
    if any(F(o * U).denominator != 1 or F(d * U).denominator != 1 for o, d, _ in v["notes"]): return no("fine rhythm")
    span = max(x[2] for x in n) - min(x[2] for x in n)
    if span > 24: return no("wide range")
    bar = 4 * U * met[0] // met[1]; end = int(v["end"] * U); pick = int(v["pickup"] * U)
    rest = (-(end - pick)) % bar                    # what the last bar lacks: the upbeat of the next verse, or a rest
    if rest and rest != pick:
        if pick: return no("last bar")
        end += rest
    elif not rest and pick:                          # last bar full although there is an upbeat: begin the next verse a bar later
        end += bar - pick
    found = home(n, met, pick, end) if t["tonic"] is None else None
    out.append(dict(id=id_, src=src, title=title, meter=met, pick=pick, end=end, notes=n, span=span, key=t["key"], tonic=found[0] if found else t["tonic"], mode=found[1] if found else t["mode"], guessed=bool(found),
                    words=[(int(o * U), w) for o, w in v["words"]], **extra))


hy = list(hymns())
for t in hy:
    for name in ("S1V1", "S1"):
        if name in t["voices"]:
            rights = " | ".join(x for x in t["head"].get("C", []))
            add("h" + t["src"], "hymnal", t["title"], t, t["voices"][name], dict(about=rights)); break
for f in sorted(glob.glob(R + "dl/nott/*/ABC_cleaned/*.abc")):
    for t in read_abc(open(f, encoding="utf-8", errors="replace").read(), os.path.basename(f)[:-4]):
        if "1" in t["voices"]:
            add("n" + t["id"].replace("#", ":"), "nottingham", t["title"], t, t["voices"]["1"], dict(about=" ".join(t["head"].get("S", []))))
seen = set(); k = 0; errors = 0
for f in sorted(glob.glob(R + "wiki/pages-*.jsonl")):
    for l in open(f):
        if not l.endswith("\n"): continue
        p = json.loads(l)
        for n, (mid, s) in enumerate(p["scores"]):
            if mid in seen: continue
            seen.add(mid)
            try: t = read_lily(s)
            except Exception: errors += 1; continue
            v = t["voices"]["1"]; k += 1
            add("w%s:%s%s" % (p["page"][0], p["page"][1].replace(" ", "_"), "~%d" % (n + 1) if n else ""), "wikipedia", p["page"][1].replace("_", " "), t, v,
                dict(cats=p["allcats"], midi=mid, entries=[(a, int(b * U)) for a, b in v["entries"]], lang=p["page"][0]))
json.dump(out, open(R + "tunes.json", "w"), ensure_ascii=False)
with open(R + "tunes.txt", "w") as f:
    for t in out:
        f.write(" ".join([t["id"], str(t["meter"][0]), str(t["meter"][1]), str(t["pick"]), str(t["end"]), str(len(t["notes"]))] + ["%d %d %d" % x for x in t["notes"]]) + "\n")
tab, _ = train(hy)
with open(R + "table.txt", "w") as f:
    for c, w in sorted(tab.w.items()): f.write("%d %d %d %d %.6f\n" % (*c, w))
    f.write("p %.6f\n" % tab.wpar)
print(len(out), "tunes:", {s: sum(t["src"] == s for t in out) for s in ("hymnal", "nottingham", "wikipedia")}, "| left out:", {k: len(v) for k, v in drop.items()}, "| not read:", errors)
