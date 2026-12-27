"""Read the melody and the first verse out of the LilyPond scores in Wikipedia articles.
read_lily(text) -> dict like tune.read_abc's: meter, key, tonic, mode, voices {name: notes, bars, end, words, pickup, bad}"""
import re
from fractions import Fraction as F

STEP = dict(c=0, d=1, e=2, f=3, g=4, a=5, b=6, h=6)
SEMI = [0, 2, 4, 5, 7, 9, 11]
MODES = ("major", "minor", "dorian", "mixolydian", "phrygian", "lydian", "aeolian", "ionian", "locrian")
ACC = {"nl": {"": 0, "is": 1, "es": -1, "s": -1, "isis": 2, "eses": -2, "ses": -2},
       "en": {"": 0, "s": 1, "f": -1, "sharp": 1, "flat": -1, "ss": 2, "x": 2, "ff": -2, "-sharp": 1, "-flat": -1}}
TOK = re.compile(r'''"(?:\\.|[^"\\])*" | \#\#[tf] | \#?'\([^)]*\) | \#'?[A-Za-z0-9.:\-]+ | \#\( | \\\\ | \\[A-Za-z]+ | \\[<>!()\[\]] | << | >> | [{}<>] | \| |
   ~ | [()\[\]] | [\^_\-] | = | [A-Za-z]+[',]*[!?]?\d*\.*(?:\*\d+(?:/\d+)?)? | \d+/\d+ | \d+\.* | [^\s]''', re.X)


class Bad(Exception):
    pass


class Tok(str):
    """a piece of the source that knows where it stood"""


def clean(s):
    s = re.sub(r"%\{.*?%\}", " ", s, flags=re.S)
    return "\n".join(re.sub(r'%.*', "", l) if '"' not in l else re.sub(r'%[^"]*$', "", l) for l in s.split("\n"))


def block(t, i):
    """t[i] opens a bracket: number of the token after its end"""
    pair = {"{": "}", "<<": ">>", "<": ">", "#(": ")"}
    o = t[i]; c = pair[o]; n = 0
    while i < len(t):
        if t[i] == o or (o == "#(" and t[i] == "("):
            n += 1
        elif t[i] == c:
            n -= 1
            if n == 0:
                return i + 1
        i += 1
    raise Bad("open " + o)


class Reader:
    def __init__(self, text):
        t = clean(text)
        self.lang = "nl"
        m = re.search(r'\\(?:language|include)\s*"([a-z]+)', t)
        if m:
            self.lang = {"english": "en", "deutsch": "de", "nederlands": "nl"}.get(m.group(1), "nl")
        self.t = []
        for m in TOK.finditer(t):
            x = Tok(m.group(0)); x.a, x.b = m.start(), m.end(); self.t.append(x)
        self.text, self.marks = t, []
        self.vars, self.voices, self.lyr, self.nid = {}, [], [], 0
        self.names, self.pending = {}, []

    def pitch(self, name):
        m = re.fullmatch(r"([a-h])(.*)", name)
        if not m:
            return None
        let, acc = m.group(1), m.group(2)
        if self.lang == "de":
            if let == "b" and acc == "":
                return 6, -1
            table = ACC["nl"]
        else:
            if let == "h":                      # LilyPond takes a German h for b in some versions
                return (6, 0) if acc == "" else None
            table = ACC[self.lang]
        if acc == "s" and self.lang != "en" and let not in "ea":
            return None
        return (STEP[let], table[acc]) if acc in table else None

    # ---- music
    def music(self, t, i, st):
        """one music expression starting at t[i]: (tree, next i)"""
        while i < len(t):
            x = t[i]
            if x == "{":
                e = block(t, i); return ("seq", self.seq(t[i + 1:e - 1], st)), e
            if x == "<<":
                e = block(t, i); return ("sim", self.seq(t[i + 1:e - 1], st)), e
            if x == "\\relative":
                i += 1; old = st.get("rel")
                p = self.note(t[i]) if i < len(t) and t[i] not in ("{", "<<") else None
                if p:
                    st["rel"] = (p[0], p[2]); i += 1            # step number, octave
                else:
                    st["rel"] = (3, -1)                         # as if the first note were near f
                    st["rel"] = (0, 0) if t[i] in ("{", "<<") else st["rel"]
                r, i = self.music(t, i, st); st["rel"] = old
                return r, i
            if x in ("\\fixed", "\\absolute"):
                old = st.get("rel"), st.get("fix", 0); i += 1
                p = self.note(t[i]) if t[i] not in ("{", "<<") else None
                if p:
                    st["fix"] = p[2]; i += 1
                st["rel"] = None
                r, i = self.music(t, i, st); st["rel"], st["fix"] = old
                return r, i
            if x == "\\transpose":
                a, b = self.note(t[i + 1]), self.note(t[i + 2])
                old = st.get("rel"); st["rel"] = None
                r, i = self.music(t, i + 3, st); st["rel"] = old
                return ("tr", self.midi(b) - self.midi(a), r), i
            if x in ("\\times", "\\tuplet"):
                f = F(t[i + 1]); f = f if x == "\\times" else 1 / f
                i += 2
                if re.fullmatch(r"\d+", t[i]):
                    i += 1
                r, i = self.music(t, i, st)
                return ("x", f, r), i
            if x == "\\repeat":
                kind, n = t[i + 1].strip('"'), int(t[i + 2])
                r, i = self.music(t, i + 3, st)
                alt = []
                if i < len(t) and t[i] == "\\alternative":
                    e = block(t, i + 1); inner = t[i + 2:e - 1]; j = 0
                    while j < len(inner):
                        if inner[j] in ("{", "\\relative", "<<") or inner[j].startswith("\\"):
                            a, j = self.music(inner, j, st); alt.append(a)
                        else:
                            j += 1
                    i = e
                return ("rep", kind, n, r, alt), i
            if x in ("\\grace", "\\acciaccatura", "\\appoggiatura", "\\slashedGrace"):
                d = st["dur"]; r, i = self.music(t, i + 1, st); st["dur"] = d
                return ("none",), i
            if x in ("\\new", "\\context"):
                kind = t[i + 1]; i += 2; name = None
                if i < len(t) and t[i] == "=":
                    name = t[i + 1].strip('"'); i += 2
                if i < len(t) and t[i] == "\\with":
                    i = block(t, i + 1)
                if kind in ("Lyrics", "ChordNames", "FretBoards", "DrumStaff", "Dynamics", "FiguredBass", "TabStaff"):
                    j = i
                    while j < len(t) and t[j] not in ("{", "<<") and not (t[j].startswith("\\") and t[j][1:] in self.vars):
                        j += 1
                    e = block(t, j) if j < len(t) and t[j] in ("{", "<<") else j + 1
                    if kind == "Lyrics":
                        self.lyrics(t[i:e])
                    return ("none",), e
                if i < len(t) and self.note(t[i]):           # \\new Voice = "x" d8 d ...: a voice opened in the middle of the music; the notes follow by themselves
                    return ("none",), i
                r, i = self.music(t, i, st)
                return ("voice", kind, name, r), i
            if x in ("\\chordmode", "\\chords", "\\drummode", "\\drums", "\\figuremode", "\\lyricmode", "\\header", "\\layout", "\\midi", "\\paper", "\\markup", "\\with"):
                j = i + 1
                while j < len(t) and t[j] not in ("{", "<<", "{") and t[j].startswith(("\\", "#")):
                    j += 1
                if j < len(t) and t[j] in ("{", "<<"):
                    return ("none",), block(t, j)
                return ("none",), j + 1
            if x in ("\\addlyrics", "\\lyricsto"):
                j = i + 1
                while t[j] not in ("{", "<<") and not (t[j].startswith("\\") and t[j][1:] in self.vars):
                    j += 1
                e = block(t, j) if t[j] in ("{", "<<") else j + 1
                self.lyrics(t[i:e])
                return ("none",), e
            if x in ("\\score", "\\simultaneous", "\\sequential", "\\removeWithTag", "\\keepWithTag", "\\oneVoice", "\\unfoldRepeats", "\\autoBeamOff", "\\voiceOne"):
                i += 1; continue
            if x.startswith("\\") and x[1:] in self.vars:
                old = dict(st); st["rel"] = None; st["dur"] = F(1)
                r, _ = self.music(self.vars[x[1:]], 0, st)
                st.clear(); st.update(old)
                return r, i + 1
            return ("none",), i + 1
        return ("none",), i

    def note(self, tok):
        m = re.fullmatch(r"([a-z]+)([',]*)[!?]?(\d*)(\.*)(?:\*(\d+(?:/\d+)?))?", tok)
        if not m:
            return None
        p = self.pitch(m.group(1))
        if p is None:
            return None
        return p[0], p[1], m.group(2).count("'") - m.group(2).count(","), (m.group(3), m.group(4), m.group(5))

    def midi(self, p):
        return 48 + 12 * p[2] + SEMI[p[0]] + p[1]

    def place(self, p, st):
        """octave of a note, from the one before in relative mode"""
        if st.get("rel") is None:
            return (p[0], p[1], p[2] + st.get("fix", 0))
        s0, o0 = st["rel"]
        o = o0
        d = p[0] - s0
        if d > 3:
            o -= 1
        elif d < -3:
            o += 1
        o += p[2]
        st["rel"] = (p[0], o)
        return (p[0], p[1], o)

    def duration(self, d, st):
        if d[0]:
            n = F(4, int(d[0]))
            st["dur"] = n * (2 - F(1, 2 ** len(d[1])))
        x = st["dur"]
        if d[2]:
            x = x * F(d[2])
        return x

    def seq(self, t, st):
        out, i = [], 0
        while i < len(t):
            x = t[i]
            if x in ("{", "<<") or x in ("\\relative", "\\fixed", "\\absolute", "\\transpose", "\\times", "\\tuplet", "\\repeat", "\\grace", "\\acciaccatura", "\\appoggiatura",
                     "\\slashedGrace", "\\new", "\\context", "\\chordmode", "\\chords", "\\drummode", "\\drums", "\\figuremode", "\\lyricmode", "\\header", "\\layout", "\\midi", "\\paper",
                     "\\addlyrics", "\\lyricsto", "\\score") or (x.startswith("\\") and x[1:] in self.vars):
                r, i = self.music(t, i, st); out.append(r); continue
            if x == "\\key":
                p = self.note(t[i + 1]); out.append(("key", (SEMI[p[0]] + p[1]) % 12 if p else None, t[i + 1], t[i + 2].strip("\\"))); i += 3; continue
            if x == "\\time":
                j = i + 1
                while not re.fullmatch(r"\d+/\d+", t[j]):
                    j += 1
                a, b = t[j].split("/"); out.append(("time", (int(a), int(b)))); i = j + 1; continue
            if x == "\\partial":
                m = re.fullmatch(r"(\d+)(\.*)(?:\*(\d+(?:/\d+)?))?", t[i + 1])
                if m:
                    v = F(4, int(m.group(1))) * (2 - F(1, 2 ** len(m.group(2)))); k = i + 2
                    if k + 1 < len(t) and t[k] == "*":
                        v *= F(t[k + 1]); k += 2
                    out.append(("partial", v)); i = k; continue
                i += 2; continue
            if x == "\\tempo":
                i += 1
                while i < len(t) and (t[i].startswith('"') or t[i] in ("=", "-", ".") or re.match(r"\d", t[i])):
                    i += 1
                continue
            if x == "\\transposition":             # an instruction for the player with a pitch of its own, not a note
                i += 2; continue
            if x == "\\bar":
                out.append(("barline", t[i + 1].strip('"'))); i += 2; continue
            if x in ("\\override", "\\set", "\\unset", "\\revert", "\\once", "\\tweak", "\\omit", "\\hide", "\\clef", "\\language", "\\include", "\\version", "\\mark"):
                i += 1
                if x == "\\clef":
                    i += 1; continue
                while i < len(t) and not re.match(r"[{}|]|\\[a-z]|[a-h](?:is|es)?[',]*\d", t[i]) or (i < len(t) and t[i] == "="):
                    if t[i] in ("#(",):
                        i = block(t, i); break
                    i += 1
                    if t[i - 1].startswith(("#", '"')) :
                        break
                continue
            if x == "\\markup":
                j = i + 1
                while j < len(t) and t[j].startswith("\\"):
                    j += 1
                i = block(t, j) if j < len(t) and t[j] == "{" else j + 1; continue
            if x == "\\autoBeamOff":
                out.append(("beamoff",)); i += 1; continue
            if x == "\\\\":
                out.append(("split",)); i += 1; continue
            if x == "|":
                out.append(("|",)); i += 1; continue
            if x == "~":
                out.append(("tie",)); i += 1; continue
            if x in ("(", ")", "[", "]"):
                out.append((x,)); i += 1; continue
            if x == "<":
                e = block(t, i); ps, first = [], None
                keep = st.get("rel")
                for y in t[i + 1:e - 1]:
                    p = self.note(y)
                    if p:
                        q = self.place(p, st); ps.append(self.midi(q))
                        if first is None:
                            first = st.get("rel")
                st["rel"] = first if keep is not None else None
                d = ("", "", None)
                if e < len(t):
                    m = re.fullmatch(r"(\d+)(\.*)", t[e])
                    if m:
                        d = (m.group(1), m.group(2), None); e += 1
                if ps:
                    self.nid += 1; out.append(("n", self.duration(d, st), max(ps), self.nid))
                i = e; continue
            if x in ("^", "_", "-") and i + 1 < len(t):
                y = t[i + 1]
                if y.startswith('"'):
                    m = re.fullmatch(r'"\(?([1-9])[.):]*"', y)
                    if m:
                        out.append(("entry", int(m.group(1))))
                    i += 2; continue
                i += 1 if y in ("(", ")", "[", "]", "~", "|", "{", "}") or y.startswith("\\") else 2; continue
            if x.startswith('"'):
                i += 1; continue
            m = re.fullmatch(r"([rsR])(\d*)(\.*)(?:\*(\d+(?:/\d+)?))?", x)
            if m:
                out.append(("r", self.duration((m.group(2), m.group(3), m.group(4)), st))); i += 1; continue
            p = self.note(x) if re.match(r"[a-h]", x) else None
            if p:
                q = self.place(p, st); self.nid += 1
                out.append(("n", self.duration(p[3], st), self.midi(q), self.nid)); i += 1; continue
            if re.fullmatch(r"\d+\.*", x) and out and out[-1][0] == "n" and re.fullmatch(r"(1|2|4|8|16|32)\.*", x):
                st["dur"] = F(4, int(x.rstrip("."))) * (2 - F(1, 2 ** x.count(".")))
                self.nid += 1; out.append(("n", st["dur"], out[-1][2], self.nid)); i += 1; continue
            i += 1
        return out

    # ---- words
    def lyrics(self, t, deep=0):
        """the first verse in a piece of lyrics: follows names and goes into nested brackets"""
        if deep > 6:
            return
        j = 0
        while j < len(t) and t[j] not in ("{", "<<"):
            if t[j].startswith("\\") and t[j][1:] in self.vars:
                return self.lyrics(self.vars[t[j][1:]], deep + 1)
            j += 1
        if j == len(t):
            return
        inner = t[j + 1:block(t, j) - 1]; k = 0
        while k < len(inner) and inner[k].startswith("\\") and inner[k][1:] not in self.vars:     # \set stanza = "1." and the like
            k += 1
            while k < len(inner) and (inner[k] in ("=", ".") or inner[k].startswith(("#", '"')) or (k and inner[k - 1] in ("\\set", "\\override")) or (k + 1 < len(inner) and inner[k + 1] in ("=", "."))):
                k += 1
        if k < len(inner) and (inner[k] in ("{", "<<") or (inner[k].startswith("\\") and inner[k][1:] in self.vars)):
            return self.lyrics(inner[k:], deep + 1)
        self.lyr.append(self.raw_words(inner[k:]))

    def raw_words(self, t):
        return self.text[t[0].a:t[-1].b] if t else ""

    def run(self):
        t, i, trees = self.t, 0, []
        st = dict(dur=F(1), rel=None)
        while i < len(t):
            if i + 1 < len(t) and t[i + 1] == "=" and re.fullmatch(r"[A-Za-z]+", t[i]):
                j = i + 2
                while j < len(t) and t[j] not in ("{", "<<") and not (j > i + 2 and j + 1 < len(t) and t[j + 1] == "="):
                    j += 1
                e = block(t, j) if j < len(t) and t[j] in ("{", "<<") else j
                self.vars[t[i]] = t[i + 2:e]; i = e; continue
            r, i = self.music(t, i, st) if t[i].startswith("\\") or t[i] in ("{", "<<") else (("none",), i + 1)
            trees.append(r)
        return trees


def words_of(text):
    """'Row, row your boat gent -- ly' -> syllables, '_' for a note without one"""
    text = re.sub(r"^\s*(volta|unfold)\s+(\d+)", r"\\repeat \1 \2", text); text = re.sub(r"\\(new|context)\s+\w+(\s*=\s*\S+)?", " ", text)
    text = re.sub(r"\\(?:once\s*\\)?(?:set|override)\s+[\w.]+(?:\s*[.#]?\s*'[\w-]+)*\s*(?:[.\w-]+\s*)?=\s*#?(?:\"[^\"]*\"|'?\([^)]*\)|\S+)", " ", text)       # \set stanza = #"1." and the like
    text = re.sub(r"\\(set|override)[^\n]*?(?=\s[A-Z0-9])", " ", text); text = re.sub(r"(?:^|(?<=\s))[A-Za-z.-]+\s*=\s*#*(?:\"[^\"]*\"|\S+)", " ", text)      # nobody sings an equals sign
    text = re.sub(r"\\repeat\s+unfold\s+(\d+)\s*\{([^{}]*)\}", lambda m: (m.group(2) + " ") * int(m.group(1)), text); text = re.sub(r"\\repeat\s+\w+\s+\d+", " ", text)
    out = []
    for w in re.findall(r'"(?:\\.|[^"\\])*"[,.;:!?]*|--|__|\S+', text):
        if w == "--":
            if out and out[-1] != "_":
                out[-1] = out[-1] + "-"
            continue
        if w == "__" or w.startswith(("\\", "%")) or w in "{}|":
            continue
        if w in ("<<", ">>", "=") or re.fullmatch(r"\d+\.*", w):                 # brackets, a length or the number of a verse
            continue
        w = re.sub(r"(?<=[^\W\d])([,.;:!?-]?)\d+\.*$", r"\1", w) if not w.startswith('"') else w; w = re.sub(r"--+$", "-", w)       # Half4 : a word with a length
        w = w.strip('"').replace('\\"', '"').replace('--', '-')
        out.append("_" if w == "_" else w.replace("~", " ").replace("_", " "))
    return out


def flatten(tree):
    """lists of events, one per voice"""
    voices = [[]]; turn = []                      # turn: which pass of which \\repeat unfold; there the words run on, in a volta repeat they stay
    def go(x, cur, tr, fac):
        k = x[0]
        if k in ("seq",):
            for y in x[1]:
                go(y, cur, tr, fac)
        elif k == "sim":
            parts, now = [], []
            split = any(y[0] == "split" for y in x[1])
            if split:
                for y in x[1]:
                    if y[0] == "split":
                        parts.append(now); now = []
                    else:
                        now.append(y)
                parts.append(now)
            else:
                parts = [[y] for y in x[1] if y[0] not in ("none", "|", "key", "time", "partial", "tie", "barline")]
                for y in x[1]:
                    if y[0] in ("key", "time", "partial"):
                        go(y, cur, tr, fac)
            real = [p for p in parts if any(has(y) for y in p)]
            for n, p in enumerate(real):
                target = cur if n == 0 else []
                if n:
                    voices.append(target)
                for y in p:
                    go(y, target, tr, fac)
        elif k == "voice":
            go(x[3], cur, tr, fac)
        elif k == "tr":
            go(x[2], cur, tr + x[1], fac)
        elif k == "x":
            go(x[2], cur, tr, fac * x[1])
        elif k == "rep":
            _, kind, n, body, alt = x
            for r in range(n):
                if kind == "unfold": turn.append(r)
                go(body, cur, tr, fac)
                if alt:
                    go(alt[max(0, r - (n - len(alt)))], cur, tr, fac)
                if kind == "unfold": turn.pop()
        elif k == "n":
            cur.append(("n", x[1] * fac, x[2] + tr, (x[3],) + tuple(turn)))
        elif k == "r":
            cur.append(("r", x[1] * fac))
        elif k != "none":
            cur.append(x)
    def has(x):
        if x[0] == "n":
            return True
        return any(has(y) for y in x[1:] if isinstance(y, tuple)) or any(has(z) for y in x[1:] if isinstance(y, list) for z in y)
    go(tree, voices[0], 0, F(1))
    return [v for v in voices if any(x[0] == "n" for x in v)]


def spell(ev, syl):
    met, key, tonic, mode, t, notes, bars, bad, words = None, "", None, "", F(0), [], [F(0)], [], []
    tie = slur = beam = False; beamoff = False; seen = {}; k = 0; pick = None; marks = []; mets = []; entries = []
    for x in ev:
        a = x[0]
        if a == "n":
            new = not (tie and notes and notes[-1][2] == x[2] and notes[-1][0] + notes[-1][1] == t)
            if new:
                notes.append((t, x[1], x[2]))
                if not slur and not (beam and beamoff):
                    if x[3] not in seen:
                        seen[x[3]] = syl[k] if k < len(syl) else None; k += 1
                    if seen[x[3]] not in (None, "_"):
                        words.append((t, seen[x[3]]))
            else:
                notes[-1] = (notes[-1][0], notes[-1][1] + x[1], x[2])
            tie = False; t += x[1]
        elif a == "r":
            t += x[1]; tie = False
        elif a == "tie":
            tie = True
        elif a == "(":
            slur = True
        elif a == ")":
            slur = False
        elif a == "[":
            beam = True
        elif a == "]":
            beam = False
        elif a == "beamoff":
            beamoff = True
        elif a == "time":
            mets.append((t, x[1]))
            met = met or x[1]
        elif a == "partial":
            if t == 0:
                pick = x[1]
        elif a == "key" and tonic is None:
            tonic, key, mode = x[1], x[2], x[3]
        elif a == "|":
            marks.append(t)
        elif a == "entry" and notes:
            entries.append((x[1], notes[-1][0]))
    met = met or (4, 4)
    if len({m for _, m in mets}) > 1:
        bad.append((F(0), F(0), F(0), "meter changes"))
    full = F(4 * met[0], met[1])
    guess = False
    if pick is None:                     # no \\partial: most bar lines may still tell the upbeat
        off = [m % full for m in marks if m]
        best = max(set(off), key=off.count) if off else F(0)
        pick = best if off and off.count(best) > len(off) / 2 else F(0)
        guess = pick != 0
    if pick >= full:
        pick = F(0)
    for m in marks:
        if (m - pick) % full != 0 and m != 0:
            bad.append((m, (m - pick) % full, full, "bar line"))
    if (t - pick) % full not in (0, full - pick):
        bad.append((t, (t - pick) % full, full, "last"))
    b = pick
    while b < t:
        if b:
            bars.append(b)
        b += full
    bars.append(t)
    return met, key, tonic, mode, dict(notes=notes, bars=bars, end=t, bad=bad, words=words, pickup=pick, marks=len(marks), sung=k, syl=len(syl), entries=entries, guess=guess)


def read_lily(text):
    r = Reader(text); trees = r.run()
    voices = []
    for tr in trees:
        voices += flatten(tr)
    if not voices:
        raise Bad("no notes")
    syl = words_of(r.lyr[0]) if r.lyr else []
    out = dict(voices={}, nverses=len(r.lyr))
    for n, v in enumerate(voices):
        met, key, tonic, mode, d = spell(v, syl if n == 0 else [])
        if n == 0:
            out.update(meter=met, key=(key + " " + mode).strip(), tonic=tonic, mode=mode)
        out["voices"][str(n + 1)] = d
    return out
