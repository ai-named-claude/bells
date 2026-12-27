"""A pair where the second song is also a round: how many voices of it go together with the first? usage: many.py A B TRANS SPEED LAG_IN_BARS"""
import sys
from songs import T, laid, MIN
from make import rough
from chords import explain
from fit import U
a, b, tr, sp, lag = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
A, B = T[a], T[b]; sc = 2 ** sp; bar = 4 * U * A["meter"][0] // A["meter"][1]; L = max(A["end"], B["end"] * sc); E = B["end"] * sc; sh = A["pick"] - B["pick"] * sc
va = laid(A, L); met = tuple(A["meter"])
def voice(k): return sorted((o * sc + j * E + sh + int(k * lag * bar), d * sc, m + tr) for j in range(-6, round(L / E) + 1) for o, d, m in B["notes"] if -bar < o * sc + j * E + sh + int(k * lag * bar) < L + bar)
n = max(1, round(E / (lag * bar)))
for v in range(1, n + 1):
    vs = [va] + [voice(k) for k in range(v)]
    print(v, "voices of", B["title"], "with", A["title"], ": rough", len(rough(vs, met, A["pick"], L)), rough(vs, met, A["pick"], L)[:6], "chords %.2f" % explain([[x for x in w if x[0] < L and x[0] + x[1] > 0] for w in vs], met, A["pick"], L, A["tonic"], A["mode"] in MIN)[0])
