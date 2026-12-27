"""Three songs at once: triangles in the list of pairs whose shifts agree. usage: trios.py [LOWEST PAIR SCORE] [HOW MANY]"""
import sys, collections
from songs import T, R, laid, MIN
from make import rough
from chords import explain
lim = float(sys.argv[1]) if len(sys.argv) > 1 else .15; top = int(sys.argv[2]) if len(sys.argv) > 2 else 40
E = collections.defaultdict(list)                          # (a, b) -> [(score, shift of b against a, speed of b against a)]
for l in open(R + "pairs.tsv"):
    x = l.rstrip("\n").split("\t"); a, b, s, tr, sp = x[6], x[7], float(x[0]), int(x[8]), int(x[9])
    if T[a]["src"] != "wikipedia" or T[b]["src"] != "wikipedia" or s < lim or T[a]["title"] == T[b]["title"] or len(T[a]["words"]) < 8 or len(T[b]["words"]) < 8: continue
    if int(x[3]) / int(x[4]) > .42 or int(x[10]) / max(1, int(x[11])) > .35: continue
    E[a, b].append((s, tr, sp)); E[b, a].append((s, -tr, -sp))
near = collections.defaultdict(set)
for a, b in E: near[a].add(b)
seen = {}
for a in near:
    for b in near[a]:
        for c in near[a] & near[b]:
            if len({a, b, c}) < 3 or len({T[x]["title"] for x in (a, b, c)}) < 3: continue
            for s1, t1, p1 in E[a, b]:
                for s2, t2, p2 in E[a, c]:
                    for s3, t3, p3 in E[b, c]:
                        if (t1 + t3 - t2) % 12 or p1 + p3 != p2 or min(p1, p2) < 0: continue       # a is the slowest-written one: b and c at the same or half speed
                        k = tuple(sorted((a, b, c))); s = min(s1, s2, s3)
                        if k not in seen or seen[k][0] < s: seen[k] = (s, a, b, c, t1, t2, p1, p2)
out = []
for s, a, b, c, t1, t2, p1, p2 in seen.values():
    A, B, C = T[a], T[b], T[c]; q1, q2 = 2 ** p1, 2 ** p2; L = max(A["end"], B["end"] * q1, C["end"] * q2)
    if any(L % (t["end"] * q) for t, q in ((A, 1), (B, q1), (C, q2))): continue
    vs = [laid(A, L), laid(B, L, q1, t1, A["pick"] - B["pick"] * q1), laid(C, L, q2, t2, A["pick"] - C["pick"] * q2)]
    r = rough(vs, tuple(A["meter"]), A["pick"], L); e = explain(vs, tuple(A["meter"]), A["pick"], L, A["tonic"], A["mode"] in MIN)[0]
    out.append((e - len(r) / (L / 48) * 1.5, s, e, len(r), L // 48, a, b, c, t1, t2, p1, p2))
out.sort(reverse=True); print(len(out), "trios"); used = collections.Counter()
for v, s, e, r, L, a, b, c, t1, t2, p1, p2 in out:
    if max(used[a], used[b], used[c]) > 5: continue
    for x in (a, b, c): used[x] += 1
    print("weakest pair %.2f chords %.2f rough %d of %d beats: %s + %s %+d%s + %s %+d%s" % (s, e, r, L, a[1:], b[1:], t1, " half" if p1 else "", c[1:], t2, " half" if p2 else ""))
    top -= 1
    if not top: break
