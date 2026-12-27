"""more.py : for the box "Look for a partner yourself": every song that may be played, and its best partners, as more.js.
A partner is kept if it has enough points (.2), the chords explain at least 90 % of both songs, and it isn't the same tune again."""
import collections, json, os, re
import choice
from songs import T, R
from make import several
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)) + "/"
LEAVE = {l.strip() for l in open(H + "leave.txt", encoding="utf-8") if l[0] != "#"}
SONGS = {i for i, t in T.items() if t["src"] == "wikipedia" and len(t["words"]) >= 8 and t["title"] not in LEAVE and not i.startswith("esik")}
KEEP = 8


def one(k):
    a, b, tr, sp = k
    it = several((a, 0, 0), (b, tr, sp)); v = it["voices"]
    return dict(s=v[0]["notes"][0][2] - T[a]["notes"][0][2], c=it["chords"], r=[t for t, _ in it["rough"]], ton=it["tonic"], mi=int(it["minor"]), share=it["chordshare"], bars=it["end"] / (192 * it["meter"][0] / it["meter"][1]))


def main():
    best, twin = {}, {}
    def root(x):
        while twin.get(x, x) != x: x = twin[x]
        return x
    for l in open(R + "all.tsv"):                                  # all ways of all pairs: where two songs have nearly the same notes at the same time, they are one tune
        x = l.split("\t"); a, b = x[6], x[7]
        if a in SONGS and b in SONGS and int(x[4]) >= .8 * int(x[5]) and int(x[3]) / int(x[4]) >= .7: twin[root(a)] = root(b)
    for l in open(R + "pairs.tsv"):
        x = l.rstrip("\n").split("\t"); a, b, s = x[6], x[7], float(x[0])
        if a not in SONGS or b not in SONGS or root(a) == root(b) or s < .2: continue
        if int(x[3]) / int(x[4]) > .45 or int(x[10]) / max(1, int(x[11])) > .35 or int(x[4]) < .8 * int(x[5]): continue
        k = tuple(sorted((a, b)))
        if k not in best or best[k][0] < s: best[k] = (s, a, b, int(x[8]), int(x[9]))
    ways = [best[k] for k in sorted(best)]
    with Pool(12) as p: made = p.map(one, [w[1:] for w in ways], chunksize=20)
    good = [(w, m) for w, m in zip(ways, made) if m["share"] >= .9]
    # the order in the list: the place by points and the place by chords and rough places, added
    pt = {w: n for n, (w, m) in enumerate(sorted(good, key=lambda g: -g[0][0]))}
    ch = {w: n for n, (w, m) in enumerate(sorted(good, key=lambda g: (len(g[1]["r"]) / g[1]["bars"] - g[1]["share"], g[0])))}
    good.sort(key=lambda g: (pt[g[0]] + ch[g[0]], g[0])); chosen, lists = set(), collections.defaultdict(list)
    for n, ((s, a, b, tr, sp), m) in enumerate(good):
        for x, y in ((a, b), (b, a)):
            if len(lists[x]) < KEEP and root(y) not in [root(good[q][0][2] if good[q][0][1] == x else good[q][0][1]) for q in lists[x]]: lists[x].append(n); chosen.add(n)
    order = sorted(lists, key=lambda i: (T[i]["lang"], T[i]["title"].lower())); no = {i: n for n, i in enumerate(order)}; num = {q: n for n, q in enumerate(sorted(chosen))}
    songs = []
    for i in order:
        t = T[i]; d, last = [], 0                                  # notes: how long after the end of the one before, length, pitch
        for o, l, m in t["notes"]: d += [o - last, l, m]; last = o + l
        w = {o: x for o, x in t["words"]}; on = [o for o, _, _ in t["notes"]]; assert set(w) <= set(on), i; w = {o: x.replace("ë", "e").replace("Ë", "E") if t["lang"] == "hu" else x for o, x in w.items() if x.strip()}
        songs.append(dict(t=re.sub(r" \((song|chanson|dal|Lied|Volkslied|Kanon|canon|csárdás|Matthias Claudius)\)$", "", t["title"]), l=t["lang"], u=t["title"], v=(re.search(r"~\d+$", i) or [""])[0], m=t["meter"], p=t["pick"], e=t["end"], k=t["tonic"], mo="dorian" if t["mode"] == "dorian" else "minor" if t["mode"] in ("m", "minor", "aeolian") else "major",
                          n=d, w=[w.get(o, 0) for o in on], b=[num[q] for q in lists[i]]))
    pairs = []
    for q in sorted(chosen):
        (s, a, b, tr, sp), m = good[q]; pairs.append([no[a], no[b], tr, sp, m["s"], m["ton"], m["mi"], round(100 * m["share"]), round(s, 2), [y for x in m["c"] for y in x], m["r"]])
    js = "const MORE=" + json.dumps(dict(songs=songs, pairs=pairs), ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(H + "more.js", "w", encoding="utf-8").write(js)
    print(len(songs), "songs,", len(pairs), "pairs of", len(good), "good ones;", len(js.encode()) // 1024, "KB;", "partners each:", sorted(collections.Counter(len(v) for v in lists.values()).items()), "| tunes that are the same:", len([1 for x in SONGS if root(x) != x]))


if __name__ == "__main__":
    main()
