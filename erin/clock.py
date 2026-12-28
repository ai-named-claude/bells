"""clock.py: every step of exact-parts.md, tried on all rows of Erin and Stedman Triples, and on touches where the proof must not work. Place notation, bells 1 to 7."""
from itertools import permutations, combinations
import os, random
def ch(r, *fixed):
    r = list(r); i = 0
    while i < 7:
        if i+1 in fixed: i += 1
        else: r[i], r[i+1] = r[i+1], r[i]; i += 2
    return tuple(r)
def even(r): return sum(a > b for a, b in combinations(r, 2)) % 2 == 0
KIND = {"slow": (3, 1, 3, 1, 3), "quick": (1, 3, 1, 3, 1)}; CALL = {"p": (7,), "b": (5,), "s": (5, 6, 7)}
def six(r, kind):
    l = [r]
    for p in KIND[kind]: l.append(ch(l[-1], p))
    return l
ROWS = list(permutations(range(1, 8))); ROUNDS = tuple(range(1, 8)); random.seed(5)
def clock(n):
    """the part end turns bells 1 to n; the 35 sets of four bells fall into rings of n; where each ring begins to count is drawn by chance"""
    P = lambda b: b % n + 1 if b <= n else b
    move = lambda S: frozenset(map(P, S)); sets = [frozenset(S) for S in combinations(range(1, 8), 4)]; reading = {}
    assert len(sets) == 35 and all(move(S) != S for S in sets)
    random.shuffle(sets); rings = 0
    for S in sets:
        if S not in reading:
            rings += 1
            for k in range(n): reading[S] = k; S = move(S)
            assert reading[S] == 0                       # the ring closes after n
    assert rings == 35//n
    return P, reading
def short(d, n): d %= n; return d-n if d > n//2 else d   # the shorter way round: -2 to 2, or -3 to 3
for n in (5, 7):
    P, reading = clock(n); step = lambda r: short(reading[frozenset(r[:3]+r[4:5])]-reading[frozenset(r[:4])], n)
    tried = 0; total = 0; seen = {}
    for r in ROWS:
        for kind in KIND:
            l = six(r, kind)
            for call in "pb":
                nx = ch(l[-1], *CALL[call]); assert set(nx[:4]) == {r[0], r[1], r[2], r[4]} and even(nx) == even(r); tried += 1      # 1. the bell in 4 goes out, the bell in 5 comes in; starts keep their parity
        if not even(r): continue
        for kind in KIND:
            l = six(r, kind); E = [x for x in l if even(x)]; assert len(set(l)) == 6 and len(E) == 3 and {x[3:] for x in E} == {r[3:]}    # three even rows with the same last four
            assert {step(x) for x in E} == {step(r)}
        mate = (r[0], r[2], r[1], r[4], r[3], r[5], r[6]); assert even(mate) and step(mate) == -step(r)                                # 2. the mate goes back: d and e change places in the last four
        assert mate != r and (mate[0], mate[2], mate[1], mate[4], mate[3], mate[5], mate[6]) == r
        for kind in KIND:                                                                                                              # the six after a bob and the six after a single are mates
            l = six(r, kind)
            for k2 in KIND:
                b, s = (next(x[3:] for x in six(ch(l[-1], *CALL[c]), k2) if even(x)) for c in "bs"); assert s == (b[1], b[0], b[2], b[3])
        q = tuple(map(P, r)); assert step(q) == step(r) and reading[frozenset(q[:4])] == (reading[frozenset(r[:4])]+1) % n               # 3. the part end
        seen[r[3:]] = step(r)
    assert len(seen) == 840 and sum(seen.values()) == 0
    print(f"{n} parts: {tried} six-ends tried, 840 sixes, steps "+", ".join(f"{list(seen.values()).count(k)} of {k:+d}" for k in range(-(n//2), n//2+1))+", sum 0")
    # where the proof must not work
    def ring(w, r=ROUNDS, kind="slow"):
        rows = []; starts = []
        for c in w: starts.append(r); l = six(r, kind); rows += l; r = ch(l[-1], *CALL[c])
        return rows, starts, r
    def look(name, w):
        rows, starts, r = ring(w); assert len(rows) == len(set(rows))
        part = len(w)//n; assert w == w[:part]*n and r == ROUNDS; end = ring(w[:part])[2]; j = 0; x = ROUNDS
        # name the bells so that the part end is P: follow one bell
        moving = next(b for b in ROUNDS if end[b-1] != b); order = [moving]
        while len(order) < n: order.append(end[order[-1]-1])
        order += [b for b in ROUNDS if b not in order]; new = {b: i+1 for i, b in enumerate(order)}
        S = [step(tuple(new[b] for b in s)) for s in starts[:part]]; odd = sum(not even(s) for s in starts[:part])
        asif = sum(step(tuple(new[b] for b in s)) if even(s) else -step(tuple(new[b] for b in s)) for s in starts[:part])
        print(f"  {name}: {len(rows)} changes in {n} exact parts; the hand goes {sum(S):+d} in one part, that is {sum(S) % n} on the clock; {odd} of {part} sixes start odd; all taken from their even side {asif:+d}")
        assert sum(S) % n == 1
    look("plain course" if n == 7 else "five bobs", ("p" if n == 7 else "b")*n)
    here = os.path.dirname(os.path.abspath(__file__)); t = open(os.path.join(here, "lean", "Control.lean")).read().split("def "+("five" if n == 5 else "seven")+" : String :=")[1].split("/--")[0].split("def ")[0]
    w = "".join(t.split('"')[1::2]); look("the extent with singles from lean/Control.lean", w*n)
print("ALL STEPS HOLD")
