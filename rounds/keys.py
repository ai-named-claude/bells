"""When two unrelated songs fit, in which keys do they stand to each other? Every one of the 12 shifts was tried for every pair, so by chance each distance would come up equally often.
Only written keys (none guessed), the best shift of each pair, no pair that is one tune twice."""
import json, os, sys, collections
R = "data/"; T = {t["id"]: t for t in json.load(open(R + "tunes.json"))}; MIN = ("m", "minor", "dor", "dorian", "aeolian")
MAJ = ("maj", "major", "", None, "mix", "ion", "ionian")
def count(srcs, minscore, words=0):
    best = {}
    for l in open(R + "pairs.tsv"):
        x = l.rstrip("\n").split("\t"); a, b, s = x[6], x[7], float(x[0]); A, B = T[a], T[b]
        if len(A["words"]) < words or len(B["words"]) < words or A["src"] not in srcs or B["src"] not in srcs or A["guessed"] or B["guessed"] or A["title"].lower() == B["title"].lower(): continue
        if s < minscore or int(x[3]) / int(x[4]) > .38 or int(x[10]) / max(1, int(x[11])) > .35 or int(x[4]) < .8 * int(x[5]): continue
        k = tuple(sorted((a, b)))
        if k not in best or best[k][0] < s: best[k] = (s, (B["tonic"] + int(x[8]) - A["tonic"]) % 12, A["mode"] in MIN, B["mode"] in MIN)
    c = {q: collections.Counter() for q in ("major+major", "minor+minor", "mixed")}
    for s, d, m, n in best.values():
        if m != n: c["mixed"][(d if n else -d) % 12] += 1                                  # how far the minor key note lies above the major one
        else: c["minor+minor" if m else "major+major"][min(d, 12 - d)] += 1
    return c
if __name__ == "__main__":
    for srcs in (("wikipedia",), ("nottingham",), ("hymnal",), ("wikipedia", "nottingham", "hymnal")):
        for m in (.1, .2):
            c = count(srcs, m); print("+".join(srcs), "score from", m)
            for k, v in c.items():
                n = sum(v.values())
                if n: print("   %-12s %5d pairs: " % (k, n) + ", ".join("%d half tones %.0f%%" % (d, 100 * z / n) for d, z in v.most_common(5)))
