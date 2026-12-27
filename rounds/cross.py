"""The best pairs across languages: both measures, few unisons, words present in both. usage: cross.py [LIMIT] [same]"""
import sys, collections
from songs import T, MIN, laid, chordfit, pairs
lim = int(sys.argv[1]) if len(sys.argv) > 1 else 60; n = 0; used = collections.Counter()
def lang(t):
    c = " ".join(t.get("cats", [])).lower()
    return t["lang"]
for s, w, c, u, L, a, b, tr, sp, lock, d in pairs(minscore=.2):
    A, B = T[a], T[b]
    if len(A["words"]) < 12 or len(B["words"]) < 12: continue
    if (lang(A) == lang(B)) != (len(sys.argv) > 2): continue
    sc = 2 ** sp; keys = {((q["tonic"] + z) % 12, q["mode"] in MIN) for q, z in ((A, 0), (B, tr))}
    e = chordfit([laid(A, L * 48), laid(B, L * 48, sc, tr, A["pick"] - B["pick"] * sc)], A, L * 48, keys)[0]
    if e < .92 or c > L / 12: continue
    n += 1; used[a] += 1; used[b] += 1
    if used[a] > 7 or used[b] > 7: continue
    print("%.2f chords %.2f clash %d unison %.2f lock %.2f beats %3d %s%s + %s%s [%d/%d %+d%s]" % (s, e, c, u, lock, L, a[1:], "?" if A["guessed"] else "", b[1:], "?" if B["guessed"] else "", *A["meter"], tr, " half" if sp else ""))
    if n >= lim: break
