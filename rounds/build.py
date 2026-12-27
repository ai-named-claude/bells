"""build.py : puts choice.py's songs, the texts and the player into index.html"""
import json, os, random, re
from songs import laid
from make import rough, pair, several, ring, abc, T, MIN
from urllib.parse import quote
from choice import ESIK, PAIRS, ROUNDS, INTRO, ROUNDTEXT, GAME, TEXT, MORE
H = os.path.dirname(os.path.abspath(__file__)) + "/"
BPM = {(4, 4): 108, (2, 4): 92, (3, 4): 112, (6, 8): 102, (3, 8): 60, (2, 2): 120, (3, 2): 120, (6, 4): 150, (9, 8): 100}


def item(it, c):
    flat = lambda v: [y for x in v for y in x]
    t = c.get("t") or it["titles"]
    return dict(id=c["id"], k=it["kind"], t=t, s=c["s"], a=c["a"] + scores(c), m=it["meter"], p=it["pick"], e=it["end"], sh=it["sharps"], mi=int(it["minor"]), ton=it["tonic"], **({"ks": it["homes"]} if len(set(it.get("homes", ()))) > 1 else {}), q=c.get("q") or BPM[tuple(it["meter"])],
                n=it.get("n", 2), lag=it.get("lag", 0), **({"f": fleet(c)} if "fleet" in c else {}), v=[dict(n=flat(v["notes"]), w=v["words"]) for v in it["voices"]], c=it["chords"], r=it["rough"], abc=abc(it, " + ".join(t)))


TONGUE = dict(de="German", en="English", fr="French", hu="Hungarian")


def scores(c):
    """the articles from which the notes were really taken (the links in the text may lead to another language)"""
    ids = [x[0] for x in c["songs"]] if "songs" in c else list(c["pair"][:2]) if "pair" in c else [c["ring"][0]]
    link = lambda t: '<a href="https://%s.wikipedia.org/wiki/%s">%s</a>' % (t["lang"], quote(t["article"].replace(" ", "_")), t["article"])
    ts = [dict(T[i], article=T[ESIK if i.startswith("esik") else i]["title"]) for i in ids]
    return "<br>The notes: " + "; ".join("%s (%s Wikipedia)" % (link(t), TONGUE[t["lang"]]) for t in ts) + "."


NUMBER = "no one two three four five six seven eight nine ten eleven twelve".split()


def fleet_rough(c):
    """rough places when the second song is sung as a round over the first, once all voices are in"""
    a, b, tr, sp = c["pair"]; n, bars = c["fleet"]; A, B = T[a], T[b]; sc = 2 ** sp; bar = 192 * A["meter"][0] // A["meter"][1]; L = max(A["end"], B["end"] * sc); E = B["end"] * sc; sh = A["pick"] - B["pick"] * sc
    vs = [laid(A, L)] + [sorted((o * sc + j * E + sh + k * bars * bar, d * sc, m + tr) for j in range(-4, L // E + 1) for o, d, m in B["notes"] if -bar < o * sc + j * E + sh + k * bars * bar < L + bar) for k in range(n)]
    return len(rough(vs, tuple(A["meter"]), A["pick"], L))


def fleet(c):
    a, b, tr, sp = c["pair"]; n, bars = c["fleet"]; A, B = T[a], T[b]                          # n voices of the second song, each so many bars (of the first song) after the one before
    return [n, int(bars * 192 * A["meter"][0] / A["meter"][1]), B["end"] * 2 ** sp, max(0, A["pick"] - B["pick"] * 2 ** sp), max(A["end"], B["end"] * 2 ** sp)]


items = [item(several(*c["songs"]) if "songs" in c else pair(*c["pair"]), c) for c in PAIRS] + [item(ring(*c["ring"]), c) for c in ROUNDS]
assert len({x["id"] for x in items}) == len(items)


def chance(c, rnd):
    """for the blind test: the first song of a pair with a partner drawn by chance: same metre, same length, same kind of key, first bars together"""
    a, b, tr, sp = c["pair"]; A, B = T[a], T[b]; it = pair(a, b, tr, sp); L = max(A["end"], B["end"] * 2 ** sp)
    pool = [t for t in T.values() if t["src"] == "wikipedia" and t["title"] not in LEAVE and not t["id"].startswith("esik") and t["id"] not in (a, b) and t["title"] not in (A["title"], B["title"]) and t["meter"] == B["meter"] and t["tonic"] is not None and not t["guessed"] and len(t["words"]) > 9 and (a, t["id"]) not in RIVAL
            and max(A["end"], t["end"] * 2 ** sp) == L and L % (t["end"] * 2 ** sp) == 0 and (t["mode"] in MIN) == (B["mode"] in MIN)]
    pool.sort(key=lambda t: t["id"]); x = rnd.choice(pool)
    # the same distance of the keys as in the pair that was found, and near it in height
    want = (B["tonic"] + tr - x["tonic"]) % 12; mid = lambda n: sum(m for _, _, m in n) / len(n); goal = mid(B["notes"]) + tr - mid(x["notes"])
    ts = min((want + 12 * k for k in range(-3, 4)), key=lambda v: abs(v - goal)); jt = pair(a, x["id"], ts, sp)
    flat = lambda v, s: [y for o, d, m in v for y in (o, d, m + s)]
    s = it["voices"][0]["notes"][0][2] - jt["voices"][0]["notes"][0][2]; q = jt["voices"][0]["notes"][0][0] - it["voices"][0]["notes"][0][0]
    first, second, wrong = it["voices"][0]["notes"], it["voices"][1]["notes"], jt["voices"][1]["notes"]
    add = max(0, q); first = [(o + add, d, m) for o, d, m in first]; second = [(o + add, d, m) for o, d, m in second]; wrong = [(o + add - q, d, m) for o, d, m in wrong]
    return dict(t=(c.get("t") or it["titles"]) + [x["title"]], m=it["meter"], p=it["pick"] + add, e=max(it["end"] + add, jt["end"] + add - q), q=c.get("q") or BPM[tuple(it["meter"])], a=flat(first, 0), b=flat(second, 0), x=flat(wrong, s)), len(pool), len(jt["rough"]), len(it["rough"])


LEAVE = {l.strip() for l in open(H + "leave.txt", encoding="utf-8") if l[0] != "#"}; assert not LEAVE - {t["title"] for t in T.values()}, LEAVE - {t["title"] for t in T.values()}
RIVAL = set()
for l in open("data/pairs.tsv"):                                  # what the program itself finds good is no wrong answer
    x = l.split("\t"); RIVAL.add((x[6], x[7])); RIVAL.add((x[7], x[6]))
rnd = random.Random(1609)
game = [chance(c, rnd) for c in PAIRS if c.get("game")]
print("game:", [(g["t"][0][:12], g["t"][2][:18], "from", n, "rough", r, "against", q) for g, n, r, q in game])
s = open(H + "page.html", encoding="utf-8").read()
N = json.load(open(H + "numbers.json")); fleet_rubs = {}
def put(t):
    """the numbers in the texts come from numbers.json (stats.py) and from the songs themselves"""
    return re.sub(r"[A-Z]{4,}(?=[^A-Za-z]|$)", lambda m: str(N.get(m.group(0), m.group(0))), t)
for x, c in zip(items, PAIRS + ROUNDS):
    x["a"] = x["a"].replace("RUBS", NUMBER[len(x["r"])]).replace("FLEET", NUMBER[fleet_rough(c)] if "fleet" in c else "FLEET")
for k, v in {"/*INTRO*/": put(INTRO), "/*ROUNDS*/": ROUNDTEXT, "/*GAME*/": GAME, "/*TEXT*/": put(TEXT), "/*DATA*/": "const ITEMS=" + json.dumps(items, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";const GAME=" + json.dumps([g[0] for g in game], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";", "/*MORE*/": MORE, "/*PARTNER*/": open(H + "partner.js", encoding="utf-8").read(), "/*PLAYER*/": open(H + "player.js", encoding="utf-8").read()}.items():
    assert s.count(k) == 1, k
    s = s.replace(k, v)
open(H + "index.html", "w", encoding="utf-8").write(s)
print(len(items), "items,", len(s) // 1024, "KB;", "rough places:", {x["id"]: len(x["r"]) for x in items})
