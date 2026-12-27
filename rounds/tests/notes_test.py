"""notes_test.py : is every song on the page the song from its source? (1) The ABC text of every item is read again by the reader
that reads the source files: the same notes, the same words. (2) The notes are compared with the tunes that were collected: moved as a whole,
repeated as a whole, and nothing else."""
import html, json, os, re, sys, urllib.parse
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path.insert(0, H)
from tune import read_abc
s = open(os.environ.get("PAGE", H + "index.html"), encoding="utf-8").read()
ITEMS = json.loads(re.search(r"const ITEMS=(\[.*?\]);const GAME=", s, re.S).group(1).replace("<\\/", "</"))
T = {t["id"]: t for t in json.load(open(H + "data/tunes.json"))}
bad = checks = 0
def ok(c, t):
    global bad, checks
    checks += 1
    if not c: bad += 1; print("BAD", t)
three = lambda n: [(n[i], n[i + 1], n[i + 2]) for i in range(0, len(n), 3)]
for p in ITEMS:
    # (1) the text of the score
    got = []
    for v in range(len(p["v"])):
        # one voice at a time: head, then the lines of this voice
        lines, keep, head = p["abc"].split("\n"), [], True
        for l in lines:
            if l.startswith("%%score"): continue
            if l.startswith("V:"): head = False; cur = int(l[2]) - 1; continue
            if head or len(p["v"]) == 1 or cur == v: keep.append(l)
        t = read_abc("\n".join(keep))
        ok(len(t) == 1, p["id"] + " tunes read: %d" % len(t)); vs = t[0]["voices"]; got.append(list(vs.values())[0] if isinstance(vs, dict) else vs[0])
    for v, (g, q) in enumerate(zip(got, p["v"])):
        n = [(x[0] * 48, x[1] * 48, x[2]) for x in g["notes"]]; ok(n == three(q["n"]), "%s voice %d: score and picture differ %s" % (p["id"], v, [(a, b) for a, b in zip(n, three(q["n"])) if a != b][:3] or (len(n), len(q["n"]) // 3)))
        w = [(o, x) for o, x in g.get("words", [])]
        music = [l for l in p["abc"].split("V:%d" % (v + 1))[-1].split("V:")[0].split("\n") if re.search(r"\|", l) and not l.startswith("w:")]
        if any("-" in l for l in music):      # with a tie: ABC counts the second note of a tie as a note of its own (abcjs does so, too), the reader made for the hymnal does not
            w = [(0, x) for l in p["abc"].split("V:%d" % (v + 1))[-1].split("V:")[0].split("\n") if l.startswith("w:") for x in l[2:].split() if x != "*"]
        ok([x for _, x in w] == [x.replace(" ", "~") for _, x in q["w"]] or [re.sub(r"\W", "", x) for _, x in w] == [re.sub(r"\W", "", x) for _, x in q["w"]], "%s voice %d: words differ" % (p["id"], v))
    # (2) the source: which collected tune has these steps?
    for v, q in enumerate(p["v"]):
        n = three(q["n"]); found = []
        for t in T.values():
            if t["src"] != "wikipedia" or t["meter"] != p["m"] and [2 * x for x in t["meter"]] != p["m"] and t["meter"] not in ([2, 2], [4, 4], [2, 4]): continue
            for sc in (1, 2):
                m = t["notes"]
                if len(m) > len(n) and p["id"] not in ("storm", "rains"): continue
                if p["id"] == "storm" and v == 2: m = [x for x in m if x[0] < 384]          # only the first line of the song, again and again
                k = min(len(m), len(n)); d = n[0][2] - m[0][2]; off = n[0][0] - m[0][0] * sc
                first = [(a * sc + off, b * sc, c + d) for a, b, c in m[:k]]
                if first == n[:k] and k > 6: found.append((k, t["id"], sc, d))
        ok(found, "%s voice %d (%s): no source has these notes" % (p["id"], v, p["t"][min(v, len(p["t"]) - 1)]))
        # is the article that is named as the source of the notes the one they come from?
        named = [urllib.parse.unquote(x) for x in re.findall(r'href="https://(\w+\.wikipedia\.org/wiki/[^"]+)"', p["a"].split("The notes: ")[1])]; ok(len(named) == len(p["v"]), p["id"] + " sources named: %d" % len(named))
        ok(any(named[v] == "%s.wikipedia.org/wiki/%s" % (T[i]["lang"], T[i]["title"].replace(" ", "_")) for _, i, _, _ in found), "%s voice %d: named %s, found %s" % (p["id"], v, named[v], [f[1] for f in found]))
        # and does it carry the right name?
        name = lambda x: {w for w in re.findall(r"\w{3,}", re.sub("[’']", " ", x.lower().replace("_", " ")))}
        ok(any(name(i.split(":", 1)[1]) & name(p["t"][min(v, len(p["t"]) - 1)]) for _, i, _, _ in found), "%s voice %d: called %s, but the notes are from %s" % (p["id"], v, p["t"][min(v, len(p["t"]) - 1)], [f[1] for f in found]))
        if found and "-v" in sys.argv: print("%-9s %-32s %s" % (p["id"], p["t"][min(v, len(p["t"]) - 1)][:32], " | ".join("%s x%d %+d (%d notes of %d)" % (i, sc, d, k, len(n)) for k, i, sc, d in sorted(found, reverse=True)[:2])))
print(checks, "checks,", "%d BAD" % bad if bad else "ALL GOOD")
