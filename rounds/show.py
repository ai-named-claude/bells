"""show.py A B : the best few ways in which A and B fit, and the best as ABC text with its rough places"""
import sys, make
from songs import T, R
a, b = sys.argv[1:3]; w = []
for l in open(R + "pairs.tsv"):
    x = l.rstrip("\n").split("\t")
    if {x[6], x[7]} == {"w" + a, "w" + b}: w.append((float(x[0]), x))
w.sort(reverse=True, key=lambda q: q[0])
for s, x in w[:4]: print("score %.2f clash %s unison %s/%s beats %s shift %s speed %s" % (s, x[2], x[3], x[4], x[5], x[8], x[9]))
if w:
    x = w[0][1]; it = make.pair(x[6], x[7], int(x[8]), int(x[9])); print(make.abc(it, " + ".join(it["titles"]))); print("rough", [(t, v, "bar %d beat %.2f" % ((t - it["pick"]) // (192 * it["meter"][0] // it["meter"][1]) + 1, (t - it["pick"]) % (192 * it["meter"][0] // it["meter"][1]) / 48 + 1)) for t, v in it["rough"]], "chords", it["chordshare"], "guessed", [T[i]["guessed"] for i in it["ids"]])
