"""Numbers for the page: how many pairs of songs were compared, where the chosen ones stand among them, what the voices of hymns themselves get."""
import collections, json, os, statistics, subprocess, sys
import choice
from songs import T, R, laid, MIN, chordfit
from make import several
import make, partners2, random, re
from multiprocessing import Pool
from fit import hymns, U, moments, steps, train
from keys import count
from build_chords import shares


def hymnal():
    """what the voices of hymns get themselves"""
    def score(a, b, met, pick, end):
        m = list(moments(a, b, met, pick, 0, end)); return sum(make.W[c] + (make.WPAR if p else 0) for _, c, _, p in m) / max(1, len(m))
    rnd = random.Random(7); real, wrong = collections.defaultdict(list), []; H = [t for t in hymns() if t["meter"]]
    for t in H:
        vs = {q: steps(w["notes"]) for q, w in t["voices"].items() if q in ("S1V1", "S1V2", "S2V1", "S2V2") and not w["bad"]}
        if len(vs) < 4: continue
        end = int(t["voices"]["S1V1"]["end"] * U); pick = int(t["voices"]["S1V1"]["pickup"] * U)
        for q in ("S1V2", "S2V1", "S2V2"): real[q].append(score(vs["S1V1"], vs[q], tuple(t["meter"]), pick, end))
        o, d, m = zip(*vs["S1V1"]); wrong.append(score(vs["S1V1"], [(a, b, c + rnd.choice([z for z in range(-6, 7) if z])) for a, b, c in vs["S2V1"]], tuple(t["meter"]), pick, end))
    say = ["hymns: tune with %s on average %.2f, middle half %.2f to %.2f, %d hymns" % ({"S1V2": "alto", "S2V1": "tenor", "S2V2": "bass"}[q], statistics.mean(real[q]), *[statistics.quantiles(real[q], n=4)[z] for z in (0, 2)], len(real[q])) for q in real]
    al = [x for q in real.values() for x in q]; hy = statistics.quantiles(al, n=4); say.append("hymns: all voices, middle half %.2f to %.2f, in the middle %.2f" % (hy[0], hy[2], hy[1]))
    say.append("hymns: tune with the tenor moved to a wrong key: %.2f" % statistics.mean(wrong))
    return say, train(H)[1]


def main():
    with Pool(12) as pool: work(pool)


def work(pool):
    hymnwork = pool.apply_async(hymnal)                            # doesn't depend on the rest
    songs = [i for i in T if T[i]["src"] == "wikipedia" and len(T[i]["words"]) >= 8 and not i.startswith("esik")]
    lines = [l for l in open(R + "tunes.txt") if l.split(" ", 1)[0] in set(songs)]; assert len(lines) == len(songs), (len(lines), len(songs))
    open(R + "all.txt", "w").writelines(lines)
    subprocess.run("cd data && ../search pairs table.txt all.txt 12 -99 1e9 > all.tsv", shell=True, check=True)
    best, comparable, ways = {}, set(), 0
    same = lambda a, b: T[a]["title"].split(" (")[0].lower().replace("’", "'") == T[b]["title"].split(" (")[0].lower().replace("’", "'")
    for l in open(R + "all.tsv"):
        x = l.rstrip("\n").split("\t"); a, b, s = x[6], x[7], float(x[0]); ways += 1
        if same(a, b): continue
        k = tuple(sorted((a, b))); comparable.add(k)
        if int(x[3]) / int(x[4]) > .45 or int(x[10]) / max(1, int(x[11])) > .35 or int(x[4]) < .8 * int(x[5]): continue
        if k not in best or best[k][0] < s: best[k] = (s, a, b, int(x[8]), int(x[9]), int(x[2]), int(x[5]))
    v = sorted((q[0] for q in best.values()), reverse=True); n = len(comparable)
    lang = collections.Counter(T[i]["lang"] for i in songs)
    print(len(songs), "scores with words,", len({T[i]["title"] for i in songs}), "titles, from the Wikipedias", dict(lang)); print(n, "pairs of fitting length and metre,", ways, "ways tried,", len(best), "pairs left after sorting out near unisons")
    print("half of the pairs reach at best", round(statistics.median(v), 2), "| below zero:", sum(x < 0 for x in v), "of", len(v), "| from .1:", sum(x >= .1 for x in v), "| from .3:", sum(x >= .3 for x in v), "| from .4:", sum(x >= .4 for x in v))
    # the table in the README: the chosen pairs and those inside the trios
    ways = [(choice.FIRE, choice.FARMER), (choice.FIRE, choice.ROW), (choice.FARMER, choice.ROW)] + [c["pair"][:2] for c in choice.PAIRS if "pair" in c]; table = []
    of = collections.defaultdict(list)
    for (a, b), q in best.items(): of[a].append(q[0]); of[b].append(q[0])
    for a, b in ways:
        q = best[tuple(sorted((a, b)))]; r = sum(x > q[0] for x in v) + 1; x, y = (q[3], q[4]) if q[1] == a or q[4] else (-q[3], 0); c = several((q[1], 0, 0), (q[2], q[3], q[4]))["chordshare"]
        table.append((r, "| %s + %s | %.2f | %s | %d %% |" % (T[a]["title"], T[b]["title"], q[0], f"{r:,}", round(100 * c)))); print("%.2f place %5d of %d, better than %d and %d %% of the other partners, chords %.3f  %s + %s" % (q[0], r, len(v), 100 * sum(z < q[0] for z in of[a]) / len(of[a]), 100 * sum(z < q[0] for z in of[b]) / len(of[b]), c, T[a]["title"], T[b]["title"]))
    readme = open("README.md", encoding="utf-8").read(); i, j = readme.index("|---|---|---|---|\n") + len("|---|---|---|---|\n"), readme.index("\nI chose by"); open("README.md", "w", encoding="utf-8").write(readme[:i] + "".join(l + "\n" for _, l in sorted(table)) + readme[j:])
    # how much of an ordinary pair can chords explain, in its best position?
    some = random.Random(3).sample(sorted(best), 300)
    ordinary = sorted(pool.starmap(several, [((best[k][1], 0, 0), (best[k][2], best[k][3], best[k][4])) for k in some], chunksize=10), key=lambda it: it["chordshare"])
    ordinary = [it["chordshare"] for it in ordinary]; print("chords of 300 ordinary pairs: middle half %.3f to %.3f, in the middle %.3f" % (ordinary[75], ordinary[225], ordinary[150]))
    # the friendliest song: of all songs that fit in length and metre, how many are good partners (.2 points)?
    may, good = collections.Counter(), collections.Counter()
    for k in comparable:
        for i in k: may[i] += 1; good[i] += k in best and best[k][0] >= .2
    tones = lambda i: len({m % 12 for _, _, m in T[i]["notes"]}); often = [i for i in may if may[i] >= 40]; top = sorted(often, key=lambda i: -good[i] / may[i])
    print("friendliest:", [(T[i]["title"], good[i], may[i], tones(i)) for i in top[:4]], "of", len(often), "songs; none at all:", sum(good[i] == 0 for i in often))
    kind = {}
    for name, lo, hi in (("FEWNOTES", 1, 4), ("SOMENOTES", 5, 6), ("MANYNOTES", 7, 12)):
        q = [100 * good[i] / may[i] for i in often if lo <= tones(i) <= hi]; kind[name] = round(statistics.mean(q)); print("   songs with %d to %d different notes: %d, they go with %.1f %% of the others on average" % (lo, hi, len(q), statistics.mean(q)))
    assert top[0] == choice.FIRE
    lines_, hymncount = hymnwork.get(); print(*lines_, sep="\n")
    c = count(("wikipedia",), .1, 8)["major+major"]; tot = sum(c.values()); print("keys, major with major:", tot, dict(c))
    known = partners2.compare(pool); print(*[l[:190] for l in known], sep="\n")
    num = lambda l, k: int(re.search(k + r" [-.\d]+ better than (\d+)%", l).group(1))
    sh = shares()
    N = dict(**kind, FRIENDS=good[choice.FIRE], FRIENDSOF=may[choice.FIRE], PAIRCOUNT=f"{n:,}", SONGCOUNT=len(songs), HYMNCOUNT=hymncount, BELOW=round(100 * sum(x < 0 for x in v) / len(v)), KEYPAIRS=f"{tot:,}", ORDINARY=round(100 * ordinary[150]), BOATS="%.2f" % best[tuple(sorted(choice.PAIRS[0]["pair"][:2]))][0], CHORDLOW=round(100 * min(sh)), CHORDHIGH=round(100 * max(sh)),
             KNOWNLOW=min(num(l, "chords") for l in known), KNOWNHIGH="no one two three four five six seven eight nine ten".split()[sum(num(l, "score") >= 90 for l in known)], KEYSAME=round(100 * c[0] / tot), KEYFIFTH=round(100 * c[5] / (tot - c[0])))
    json.dump(N, open("numbers.json", "w"), indent=1); print(N)


if __name__ == "__main__":
    main()
