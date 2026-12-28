"""four.py : why Stedman Triples has no exact four-part, with or without singles, and with bobs only no exact 5, 6, 7 or more either.
Every step of the page exact-parts.md in this folder is tried on all rows. Uses only place notation; bells 1 to 7. Takes a few seconds."""
from itertools import permutations, combinations
import random
random.seed(4)
def ch(r, places):
    r = list(r); i = 0
    while i < 7:
        if i+1 in places: i += 1
        else: r[i], r[i+1] = r[i+1], r[i]; i += 2
    return tuple(r)
KINDS = {"slow": "31313", "quick": "13131"}; CALLS = {"plain": (7,), "bob": (5,), "single": (5, 6, 7)}; ROUNDS = tuple(range(1, 8))
def even(p): return sum(a > b for a, b in combinations(p, 2)) % 2 == 0
def circle(x): i = x.index(min(x)); return x[i:]+x[:i]                      # three bells read as a circle, from the smallest on
def back(r): return circle(r[4:] if even(r) else r[:3:-1])                   # the last three bells: forwards in an even row, backwards in an odd one
def six(r, kind):
    l = [r]
    for p in KINDS[kind]: l.append(ch(l[-1], (int(p),)))
    return l
def name(l): (n,) = {r[3:] for r in l if even(r)}; return n                  # the last four bells of the even rows of a six: one name only
def power(p, k):
    q = ROUNDS
    for _ in range(k): q = tuple(p[x-1] for x in q)
    return q
def cycles(p):
    todo = set(ROUNDS); out = []
    while todo:
        x = todo.pop(); n = 1; y = p[x-1]
        while y != x: todo.discard(y); n += 1; y = p[y-1]
        out.append(n)
    return tuple(sorted(out, reverse=True))
ROWS = list(permutations(ROUNDS)); CIRCLES = sorted({circle(x) for x in permutations(ROUNDS, 3)}); NAMES = list(permutations(ROUNDS, 4)); assert (len(ROWS), len(CIRCLES), len(NAMES)) == (5040, 70, 840)
EXAMPLE = {("slow", "plain"): "caebgdf", ("slow", "bob"): "caebdfg", ("slow", "single"): "caebdgf", ("quick", "plain"): "abecgdf", ("quick", "bob"): "abecdfg", ("quick", "single"): "abecdgf"}
# 1. the six defg leads from the circle efg to dfg if it starts with an even row, and back if it starts with an odd one, whatever is called and however it is rung
tried = {True: 0, False: 0}
for r in ROWS:
    for kind in KINDS:
        l = six(r, kind); d, e, f, g = name(l); assert len(set(l)) == 6
        for call, places in CALLS.items():
            t = ch(l[-1], places); a, b = circle((e, f, g)), circle((d, f, g)); assert (back(r), back(t)) == ((a, b) if even(r) else (b, a)); assert even(t) == (even(r) ^ (call == "single")); tried[even(r)] += 1
            assert "".join("abcdefg"[r.index(y)] for y in t) == EXAMPLE[kind, call]
print("1. six ends tried, from even rows", tried[True], "from odd rows", tried[False], ": the six defg leads from the circle efg to dfg, or back")
# 2. renamings, sorted by their cycles. An odd one makes odd rows of even ones, so it also turns the circle round
def act(p, c): c = tuple(p[x-1] for x in c); return circle(c if even(p) else c[::-1])
def move(p, nm): d, e, f, g = (p[x-1] for x in nm); return (d, e, f, g) if even(p) else (e, d, g, f)          # what a renaming does to the name of a six
for p in random.sample(ROWS, 300):
    r = random.choice(ROWS); kind = random.choice(list(KINDS)); l = six(r, kind); m = [tuple(p[x-1] for x in y) for y in l]; assert name(m) == move(p, name(l)) and back(m[0]) == act(p, back(r))
kinds = {}
for p in ROWS:
    c = cycles(p); stay = sum(act(p, x) == x for x in CIRCLES)
    if c not in kinds:
        n = next(k for k in range(1, 13) if power(p, k) == ROUNDS); kinds[c] = [n, stay, any(move(power(p, k), nm) == nm for k in range(1, n) for nm in NAMES), 0, even(p)]
    assert kinds[c][1] == stay; kinds[c][3] += 1
print("2. cycles | parts | circles that stay | does it, done once or more often, turn a six into itself? | how many such renamings")
for ev in (True, False):
    print("   made of an", "even" if ev else "odd", "number of swaps")
    for c, (n, k, s, m, e) in sorted(kinds.items(), key=lambda x: x[1][0]):
        if e == ev: print("     ", *c, "|", n, "|", k, "|", "yes" if s else "no", "|", m)
# 3. four parts: colour the circles so that the part end changes the colour of each
tried = {}
for g in ROWS:
    if cycles(g) not in ((4, 2, 1), (4, 1, 1, 1)): continue
    colour = {}; rings = []
    for c in random.sample(CIRCLES, 70):
        if c not in colour:
            v = random.randrange(2); k = 0
            while c not in colour: colour[c] = v; v ^= 1; c = act(g, c); k += 1
            assert colour[c] == v; rings.append(k)                          # it fits when the ring closes
    assert sorted(rings) == [2]+[4]*17 and all(colour[act(g, c)] != colour[c] for c in CIRCLES)
    changes = {nm: colour[circle(nm[1:])] != colour[circle((nm[0],)+nm[2:])] for nm in NAMES}; seen = set(); groups = 0; own = 0
    for nm in NAMES:
        partner = (nm[1], nm[0])+nm[2:]; group = [move(power(g, k), nm) for k in range(4)]; assert len(set(group)) == 4 and len({changes[x] for x in group+[partner]}) == 1
        if partner in group: own += 1; assert not changes[nm] and group.index(partner) == 2
        if nm not in seen: seen |= set(group); groups += changes[nm]
    assert groups % 2 == 0; t = tried.setdefault(cycles(g), [0, 0, set()]); t[0] += 1; t[1] = own; t[2].add(groups)
for c, (n, own, N) in tried.items(): print("3. cycles", *c, "|", n, "renamings, each with a colouring drawn by chance | changing sixes in a part: always even, between", min(N), "and", max(N), "| sixes whose partner is in the same group", own)
print("ALL STEPS HOLD")
