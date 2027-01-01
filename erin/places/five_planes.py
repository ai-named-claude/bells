"""The extent of Erin Triples in 48 round blocks, by five patterns. Checks what README.md says about them.
python3 five_planes.py          needs nothing but Python"""
import itertools
LINES = {"A": "126 134 157 235 247 367 456", "B": "123 145 167 247 256 346 357", "C": "124 137 156 235 267 346 457",
         "D": "127 134 156 236 245 357 467", "E": "126 135 147 237 245 346 567"}
WAYS = {"A": ("plain", "A"), "B": ("bob", "C"), "C": ("bob", "D"), "D": ("plain", "E"), "E": ("plain", "B")}
BELLS = "127 134 156 236 245 357 467"
MARK = ("123", "456", "457", "467", "567")
plane = lambda text: frozenset(frozenset(map(int, t)) for t in text.split())
even = lambda p: sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
move = lambda pl, m: frozenset(frozenset(m[x] for x in l) for l in pl)            # m: place (or bell) -> place (or bell)

def change(r, still):                                                            # the bell in place `still` stays, the others swap in pairs
    r = list(r); i = 0
    while i < 7:
        if i + 1 == still: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return tuple(r)
def six(r):
    out = [r]
    for c in (3, 1, 3, 1, 3): r = change(r, c); out.append(r)
    return out
CALL = {"plain": 7, "bob": 5}
def after(r, call): return change(six(r)[-1], CALL[call])

def postcard(lines, ways):
    """the ten little checks; returns the first thing that is wrong, or None"""
    P = {n: plane(t) for n, t in lines.items()}
    for n, p in P.items():
        if len(p) != 7 or any(len(l) != 3 for l in p) or any(sum({a, b} <= l for l in p) != 1 for a, b in itertools.combinations(range(1, 8), 2)): return n + " is no plane"
    if len({sum(frozenset(map(int, m)) in P[n] for m in MARK) for n in P} | {1}) != 1: return "a plane without exactly one of the five marks"
    if len({next(m for m in MARK if frozenset(map(int, m)) in P[n]) for n in P}) != 5: return "two planes with the same mark"
    r0 = tuple(range(1, 8))
    for n, (call, to) in ways.items():
        for c in CALL:
            nxt = after(r0, c); m = {b: nxt.index(b) + 1 for b in r0}; got = move(P[n], m)
            if (c == call) != (got in P.values()): return f"from {n} by {c}"
            if c == call and got != P[to]: return f"from {n} by {c} to {to}"
    return None if sorted(t for _, t in ways.values()) == sorted(P) else "two arrows to one plane"

def extent(bells):
    """rings everything: the rows, the blocks"""
    P = {plane(t): n for n, t in LINES.items()}; X = plane(bells)
    name = lambda r: P.get(move(X, {b: i + 1 for i, b in enumerate(r)}))
    starts = {r: name(r) for r in itertools.permutations(range(1, 8)) if even(r) and name(r)}
    rows = [x for r in starts for x in six(r)]; left = set(starts); blocks = []
    while left:
        r = s = min(left); w = ""
        while True:
            left.remove(r); call = WAYS[starts[r]][0]; w += call[0]; r = after(r, call); assert r in starts
            if r == s: break
        blocks.append(w)
    return len(starts), len(rows), len(set(rows)), blocks, starts

if __name__ == "__main__":
    assert postcard(LINES, WAYS) is None; print("the ten checks: right")
    planes = {move(plane(BELLS), dict(zip(range(1, 8), p))) for p in itertools.permutations(range(1, 8)) if even(p)}; assert len(planes) == 15
    assert all(plane(t) in planes for t in LINES.values())
    assert all(sum(frozenset(map(int, m)) in p for m in MARK) == 1 for p in planes)
    assert all(sum(frozenset(t) in p for p in planes) == 3 for t in itertools.combinations(range(1, 8), 3))
    print("15 planes of this class, each with exactly one of the marks", *MARK, "; each of the 35 threes is a line in 3 of them")
    byname = {n: plane(t) for n, t in LINES.items()}; sw = {1: 1, 2: 5, 3: 4, 4: 3, 5: 2, 6: 6, 7: 7}
    print("places 2-5 and 3-4 exchanged:", {n: next(k for k, q in byname.items() if q == move(p, sw)) for n, p in byname.items()})
    n, rows, diff, blocks, starts = extent(BELLS); assert (n, rows, diff) == (840, 5040, 5040)
    print(n, "sixes,", diff, "different rows,", len(blocks), "round blocks:", sorted({(len(b), b.count("b")) for b in blocks}), [sum(len(b) == L for b in blocks) for L in (7, 28)])
    assert {tuple(r[i] for i in (0, 4, 3, 2, 1, 5, 6)) for r in starts} == set(starts); print("the set of 840 starts is kept by that exchange")
    block = {}; courses = []                                                     # which block a start is in, and the plain courses
    for s in starts:
        if s in block: continue
        r, run = s, []
        while r not in block: block[r] = s; run.append(r); r = after(r, WAYS[starts[r]][0])
        if len(run) == 7: courses.append(run)
    ex = lambda r: tuple(r[i] for i in (0, 4, 3, 2, 1, 5, 6)); size = {b: list(block.values()).count(b) for b in set(block.values())}
    assert len(courses) == 24 and all(len({block[ex(r)] for r in c}) == 7 and {size[block[ex(r)]] for r in c} == {28} for c in courses); print("but the seven starts of each plain course go into seven different long blocks")
    turn = {1: 2, 2: 3, 3: 1, 4: 4, 5: 5, 6: 6, 7: 7}; assert all(move(p, turn) != p for p in planes); print("turning places 1, 2, 3 leaves none of the 15 planes as it is")
    # one choice of 243: take one plane for each mark, and ask whether the arrows close
    cls = {m: [p for p in planes if frozenset(map(int, m)) in p] for m in MARK}; r0 = tuple(range(1, 8)); ok = []
    mv = {c: {b: after(r0, c).index(b) + 1 for b in r0} for c in CALL}
    for five in itertools.product(*cls.values()):
        out = [[move(p, mv[c]) for c in CALL if move(p, mv[c]) in five] for p in five]
        if any(len(set(t)) == 5 for t in itertools.product(*out)): ok.append(set(five))
    assert ok == [set(byname.values())]; print("of the 243 ways to take one plane for each mark, only this one closes")
    bad = 0                                                                      # planted mistakes: exchange two places in one plane, or the call at one arrow
    tries = [({**LINES, n: " ".join("".join(sorted(x.translate(str.maketrans(a + b, b + a)))) for x in LINES[n].split())}, WAYS) for n in LINES for a, b in itertools.combinations("1234567", 2)]
    tries += [(LINES, {**WAYS, n: ({"plain": "bob", "bob": "plain"}[WAYS[n][0]], WAYS[n][1])}) for n in WAYS]
    for l, w in tries: bad += postcard(l, w) is not None
    print(f"planted mistakes noticed: {bad} of {len(tries)}"); assert bad == len(tries)
