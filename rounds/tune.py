"""Read tunes in ABC notation: notes with exact times, bar lines, words, and a check of every bar.

A tune is a dict:
  id, title, src, rights, meter (num, den), key (text), tonic (0..11 or None), mode,
  voices: {name: {"notes": [(on, dur, midi)], "bars": [on, ...], "end": t, "bad": [...], "words": [(on, syllable)]}}
Times are Fractions in quarter notes. Repeats are written out.
"""
import re
from fractions import Fraction as F

LETTER = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
SHARPS = "FCGDAEB"
MAJOR = {"C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7, "F": -1, "Bb": -2, "Eb": -3, "Ab": -4, "Db": -5, "Gb": -6, "Cb": -7}
MODE = {"": 0, "maj": 0, "ion": 0, "mix": -1, "dor": -2, "m": -3, "min": -3, "aeo": -3, "phr": -4, "loc": -5, "lyd": 1}


FIX_KEY = {"FC": "C"}      # Open Hymnal no. 103 has "K: FC"; its B flats are written out, so C is meant


def key(text):
    """'Bbm' -> (accidentals by letter, tonic pitch class, mode)"""
    t = re.sub(r"%.*", "", text).strip()
    t = FIX_KEY.get(t, t)
    m = re.match(r"([A-G])([#b]?)\s*([A-Za-z]*)", t)
    if not m or t.lower().startswith(("none", "hp")):
        return {}, None, ""
    mode = m.group(3).lower()
    mode = "" if mode.startswith(("clef", "treble", "bass")) else mode
    mode = "m" if mode in ("m", "min", "minor") else mode[:3]
    if mode not in MODE:
        raise ValueError("key " + text)
    n = MAJOR.get(m.group(1) + m.group(2))
    if n is None:
        raise ValueError("key " + text)
    n += MODE[mode]
    acc = {c: 1 for c in SHARPS[:n]} if n > 0 else {c: -1 for c in SHARPS[::-1][:-n]} if n < 0 else {}
    tonic = (LETTER[m.group(1)] + {"#": 1, "b": -1, "": 0}[m.group(2)]) % 12
    return acc, tonic, mode or "maj"


def meter(text):
    t = re.sub(r"%.*", "", text).strip()
    if t in ("C",):
        return 4, 4
    if t == "C|":
        return 2, 2
    m = re.match(r"(\d+)/(\d+)", t)
    return (int(m.group(1)), int(m.group(2))) if m else None


TOKEN = re.compile(r"""
  (?P<field>\[[A-Za-z]:[^\]]*\]) | (?P<text>"[^"]*") | (?P<deco>![^!]*!|\+[a-z]+\+) | (?P<grace>\{[^}]*\})
 | (?P<ending>\[\s*[12](?![0-9])) | (?P<bar>:*\|+[\]:|]*(?:\s*(?<=\|)[12](?![0-9]))?|::|\[\||\|\]) | (?P<tup>\((?P<tp>[2-9])(?::(?P<tq>\d*))?(?::(?P<tr>\d*))?)
 | (?P<chord>\[(?P<cn>[^\]:]*)\](?P<cl>\d*/*\d*))
 | (?P<note>(?P<acc>\^{1,2}|_{1,2}|=)?(?P<let>[A-Ga-g])(?P<oct>[,']*)(?P<len>\d*/*\d*))
 | (?P<rest>[zx](?P<rlen>\d*/*\d*)) | (?P<multi>Z\d*) | (?P<broken><+|>+) | (?P<tie>-) | (?P<slur>[()]) | (?P<skip>[\s~.vuTHLMPSOJRy\\`*&$]) """, re.X)


def length(s):
    if not s:
        return F(1)
    m = re.fullmatch(r"(\d*)(/*)(\d*)", s)
    n = F(int(m.group(1) or 1))
    if m.group(2):
        n = n / int(m.group(3)) if m.group(3) else n / 2 ** len(m.group(2))
    return n


class Voice:
    def __init__(self, unit, acc, met):
        self.unit, self.acc, self.met = unit, acc, met
        self.items = []          # ("n", dur, midi, syllable) ("r", dur) ("bar", text) ("m", met)
        self.words = []          # (index of item, text)
        self.local, self.tie, self.tup, self.broken = {}, False, [0, F(1)], None
        self.odd = []


def feed(v, s, where):
    """one line of music into voice v; returns the item numbers of the notes that take a syllable"""
    pos, sung = 0, []
    while pos < len(s):
        m = TOKEN.match(s, pos)
        if not m:
            v.odd.append((where, s[pos:pos + 12])); pos += 1; continue
        pos = m.end(); k = m.lastgroup if m.lastgroup in m.groupdict() else None
        g = m.groupdict()
        def put(pitches, dur):
            dur = dur * v.unit
            if v.tup[0]:
                dur *= v.tup[1]; v.tup[0] -= 1
            if v.broken:
                sign, n = v.broken
                big, small = 2 - F(1, 2 ** n), F(1, 2 ** n)
                i = max(i for i, x in enumerate(v.items) if x[0] in "nr")
                x = v.items[i]
                v.items[i] = (x[0], x[1] * (big if sign == ">" else small)) + x[2:]
                dur *= small if sign == ">" else big
                v.broken = None
            if pitches is None:
                v.items.append(("r", dur)); v.tie = False; return
            if v.tie:
                i = max(i for i, x in enumerate(v.items) if x[0] in "nr")
                if v.items[i][0] == "n" and v.items[i][2] == pitches[-1]:
                    v.items.append(("t", dur, pitches[-1])); v.tie = False
                    v.items[-1] = ("n", dur, pitches[-1], "tied"); sung.append(None); sung.pop()
                    return
            v.tie = False
            v.items.append(("n", dur, pitches[-1], "")); sung.append(len(v.items) - 1)
        def pitch(acc, let, octave):
            up = let.upper(); base = LETTER[up] + (72 if let.islower() else 60) + 12 * octave.count("'") - 12 * octave.count(",")
            slot = (up, base)
            if acc:
                v.local[slot] = {"^": 1, "^^": 2, "_": -1, "__": -2, "=": 0}[acc]
            return base + v.local.get(slot, v.acc.get(up, 0))
        if g["note"]:
            put([pitch(g["acc"], g["let"], g["oct"])], length(g["len"]))
        elif g["chord"]:
            ps, d = [], None
            for a, l, o, n in re.findall(r"(\^{1,2}|_{1,2}|=)?([A-Ga-g])([,']*)(\d*/*\d*)", g["cn"]):
                ps.append(pitch(a, l, o)); d = d or length(n)
            if ps:
                put(sorted(ps), d * length(g["cl"]))
        elif g["rest"]:
            put(None, length(g["rlen"]))
        elif g["multi"]:
            v.items.append(("z", int(g["multi"][1:] or 1)))
        elif g["bar"] or g["ending"]:
            v.items.append(("bar", (g["bar"] or g["ending"]).replace(" ", ""))); v.local = {}
        elif g["tup"]:
            p = int(g["tp"]); q = int(g["tq"]) if g["tq"] else {2: 3, 3: 2, 4: 3, 6: 2, 8: 3}.get(p, 2)
            v.tup = [int(g["tr"]) if g["tr"] else p, F(q, p)]
        elif g["broken"]:
            v.broken = (g["broken"][0], len(g["broken"]))
        elif g["tie"]:
            v.tie = True
        elif g["field"]:
            f, val = g["field"][1], g["field"][3:-1]
            if f == "K":
                v.acc = key(val)[0]
            elif f == "M":
                v.met = meter(val); v.items.append(("m", v.met))
            elif f == "L":
                v.unit = 4 * F(val.split("%")[0].strip())
    return sung


def syllables(line):
    line = re.sub(r"%.*", "", line)
    out = []
    for w in re.findall(r"\*|_|\||(?:[^\s\-_*|]|\\-)+-?|-", line):
        out.append(w)
    return out


def lay(v, sung, line):
    """put the syllables of one w: line under the notes of the music line before it"""
    i, n = 0, len(sung)
    for w in syllables(line):
        if i >= n:
            break
        if w == "|":
            continue
        if w in ("*", "_"):
            i += 1; continue
        if w == "-":
            if v.words and not v.words[-1][1].endswith("-"):
                v.words[-1] = (v.words[-1][0], v.words[-1][1] + "-")
            continue
        v.words.append((sung[i], w.replace("~", " "))); i += 1


def spell(v):
    """write out repeats, then give every note its time; check every bar"""
    it, order, start, i, passno, jump = v.items, [], 0, 0, 1, None
    n, guard = len(it), 0
    while i < n:
        guard += 1
        if guard > 50 * n + 50:
            raise ValueError("repeats run in circles")
        x = it[i]
        if x[0] == "bar":
            b = x[1]
            if ":" in b and (b.startswith(":") or b == "::") and passno == 1:
                order.append(i); passno = 2; i = start; continue
            if b.startswith(":") or b == "::":
                passno = 1
            if b.endswith(":"):
                if start != i + 1:
                    start = i + 1; passno = 1
            if b.endswith("1") and passno == 2:
                order.append(i)
                j = i + 1
                while j < n and not (it[j][0] == "bar" and (it[j][1].endswith("2"))):
                    j += 1
                if j == n:
                    raise ValueError("no second ending")
                i = j + 1; passno = 1; start = i
                continue
        order.append(i); i += 1
    notes, bars, bad, words, t, last = [], [F(0)], [], [], F(0), F(0)
    where = dict(v.words); met = v.first
    full = F(4 * met[0], met[1]) if met else None
    lens = []
    for i in order:
        x = it[i]
        if x[0] == "n":
            if x[3] == "tied" and notes and notes[-1][0] + notes[-1][1] == t and notes[-1][2] == x[2]:
                notes[-1] = (notes[-1][0], notes[-1][1] + x[1], x[2])
            else:
                notes.append((t, x[1], x[2]))
                if i in where:
                    words.append((t, where[i]))
            t += x[1]
        elif x[0] == "r":
            t += x[1]
        elif x[0] == "z":
            t += x[1] * (full or 0)
        elif x[0] == "m":
            met = x[1]; full = F(4 * met[0], met[1]) if met else None
        elif x[0] == "bar" and t > last:
            lens.append((last, t - last, full)); last = t; bars.append(t)
    if t > last:
        lens.append((last, t - last, full))
    pick = F(0)
    if lens and lens[0][2] and lens[0][1] < lens[0][2]:
        pick = lens[0][1]
    # a bar may be cut in two by a repeat sign or a line break: add short neighbours together
    k = 1 if pick else 0
    while k < len(lens):
        on, d, f = lens[k]
        if f and d != f:
            j, s = k, d
            while s < f and j + 1 < len(lens):
                j += 1; s += lens[j][1]
            if s == f:
                k = j + 1; continue
            if j == len(lens) - 1 and (s + pick == f or s < f):
                if s + pick != f:
                    bad.append((on, s, f, "last"))
                break
            bad.append((on, d, f, ""))
        k += 1
    return dict(notes=notes, bars=bars, end=t, bad=bad, words=words, pickup=pick)


def read_abc(text, src=""):
    """all tunes in an ABC file"""
    out = []
    for chunk in re.split(r"(?m)^(?=X:)", text):
        if not chunk.startswith("X:"):
            continue
        head, voices, cur, unit, acc, met, tonic, mode, ktext = {}, {}, "1", None, {}, None, None, "", ""
        body, parts, sung, lastv, gap, inside = False, None, [], None, False, False
        for ln, line in enumerate(chunk.split("\n")):
            line = line.rstrip("\r")
            if line.startswith("%%begintext"):
                inside = True
            if line.startswith("%%endtext"):
                inside = False
            if inside:
                continue
            if not line.strip() and voices:
                gap = True
            if gap and not re.match(r"\s*\[V:|[wVKMP]:|%", line):      # an ABC tune ends at an empty line
                continue
            if line.startswith("%") or not line.strip():
                continue
            m = re.match(r"([A-Za-z]):(.*)", line)
            if m and not line.startswith("[") and m.group(1) not in "":
                f, val = m.group(1), m.group(2)
                if f == "w" and body:
                    if lastv and not lastv.wdone:
                        lay(lastv, sung, val); lastv.wdone = True
                    continue
                if f == "V":
                    cur = val.split("%")[0].split()[0]; continue
                if f == "K":
                    a, tn, md = key(val)
                    if not body:
                        acc, tonic, mode, ktext, body = a, tn, md, val.split("%")[0].strip(), True
                    else:
                        for v in voices.values():
                            v.acc = a
                    continue
                if f == "M":
                    if body:
                        for v in voices.values():
                            v.met = meter(val); v.items.append(("m", v.met))
                        if not voices:
                            met = meter(val)
                    else:
                        met = meter(val)
                    continue
                if f == "L":
                    unit = 4 * F(val.split("%")[0].strip())
                    for v in voices.values():
                        v.unit = unit
                    continue
                if f in "PY" and body and f == "P":
                    parts = val.split("%")[0].strip()
                    for v in voices.values():
                        v.items.append(("part", parts))
                    if not voices:
                        head.setdefault("firstpart", parts)
                    continue
                head.setdefault(f, []).append(val.strip()) if f != "firstpart" else None
                continue
            if not body:
                continue
            s = re.sub(r"(?<!\\)%.*", "", line)
            m = re.match(r"\s*\[V:\s*([^\]\s]+)[^\]]*\]", s)
            if m:
                cur = m.group(1); s = s[m.end():]
            if unit is None:
                unit = F(1, 2) if met and F(*met) >= F(3, 4) else F(1, 4)
            if cur not in voices:
                v = voices[cur] = Voice(unit, dict(acc), met); v.first = met; v.wdone = False
            v = voices[cur]
            v.wdone = False
            sung = feed(v, s, ln); lastv = v
        if not voices:
            continue
        t = dict(id=src + "#" + chunk[2:chunk.index("\n")].strip(), src=src, title=(head.get("T") or ["?"])[0], head=head,
                 meter=met, key=ktext, tonic=tonic, mode=mode, voices={}, odd=[])
        for name, v in voices.items():
            try:
                t["voices"][name] = parts_out(v, head)
            except ValueError as e:
                t["odd"].append((name, "error", str(e)))
            t["odd"] += [(name,) + o for o in v.odd]
        out.append(t)
    return out


def parts_out(v, head):
    """tunes in parts (P:A, P:B with an order Y:AAB): every part is written out, then put in order"""
    marks = [i for i, x in enumerate(v.items) if x[0] == "part"]
    if not marks:
        return spell(v)
    order = re.sub(r"[^A-Z]", "", (head.get("Y") or [""])[0])
    first = head.get("firstpart")
    pieces, name, begin = {}, first or "A", 0
    for i in marks + [len(v.items)]:
        if i > begin:
            pieces.setdefault(name, []).append((begin, i))
        if i < len(v.items):
            name = v.items[i][1]; begin = i + 1
    if not order:
        order = "".join(pieces)
    res = None
    for p in order:
        if p not in pieces:
            raise ValueError("part %s is missing" % p)
        for a, b in pieces[p]:
            w = Voice(v.unit, v.acc, v.met); w.first = v.first
            w.items = v.items[a:b]; w.words = [(i - a, s) for i, s in v.words if a <= i < b]
            r = spell(w)
            if res is None:
                res = r
            else:
                e = res["end"]
                res["notes"] += [(o + e, d, m) for o, d, m in r["notes"]]
                res["bars"] += [o + e for o in r["bars"][1:]]
                res["words"] += [(o + e, s) for o, s in r["words"]]
                res["bad"] += [(o + e, d, f, k) for o, d, f, k in r["bad"]]
                res["end"] = e + r["end"]
    return res
