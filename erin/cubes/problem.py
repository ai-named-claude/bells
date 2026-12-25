"""problem.py WHAT GENERATORS OUT : writes a "one walk through all sixes" problem, folded up by a group of relabellings.

WHAT        erin | stedman | erin:T,P,B on n bells as place maps, e.g. rel:23145,51234,...   (see relatives)
GENERATORS  relabellings as rows, joined by "+", e.g. 2345167 ; "-" for none
OUT         first line: sixes, starts per six, rings, starts, size of the group; then one line for each six (its starts); then one line for each ring: o0 o1 o2 i0 i1 i2,
            where o_j leads to i_j (plain) and to i_(j-1) (bob).
A start is (type, even row). A row is a word: the bell in place 1, 2, ... A place map m sends the bell in place j to place m[j]."""
import itertools, sys
def even(p): return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p))) % 2 == 0
def move(row, m):
    r = [None] * len(row)
    for j, b in enumerate(row): r[m[j] - 1] = b
    return tuple(r)
ERIN = dict(n=7, types=[dict(plain=((2,4,1,6,3,7,5), 0), bob=((2,4,1,5,3,6,7), 0))], six=lambda r: r[3:], front=3)
def changes(n, notation):
    """place map of a sequence of changes, each given by its places"""
    pos = list(range(1, n + 1))
    for places in notation:
        m = list(range(n + 1)); j = 1
        while j <= n:
            if j in places: j += 1
            else: m[j], m[j + 1] = j + 1, j; j += 2
        pos = [m[x] for x in pos]
    return tuple(pos)
def stedman():
    q = [(1,), (3,), (1,), (3,), (1,)]; s = [(3,), (1,), (3,), (1,), (3,)]
    return dict(n=7, types=[dict(plain=(changes(7, q + [(7,)]), 1), bob=(changes(7, q + [(5,)]), 1)), dict(plain=(changes(7, s + [(7,)]), 0), bob=(changes(7, s + [(5,)]), 0))], six=lambda r: r[3:], front=3)
def relative(t, p, b):
    """even rows x with a turn t of order 3 (six = x, xt, xtt), a plain and a bob, all as place maps"""
    n = len(t)
    def six(r):
        a = move(r, t); return min(r, a, move(a, t))
    return dict(n=n, types=[dict(plain=(p, 0), bob=(b, 0))], six=six, front=None)
def build(M, gens):
    n = M["n"]; rows = [p for p in itertools.permutations(range(1, n + 1)) if even(p)]; T = len(M["types"])
    states = [(t, r) for t in range(T) for r in rows]
    suc = {(t, r): tuple((M["types"][t][c][1], move(r, M["types"][t][c][0])) for c in ("plain", "bob")) for t, r in states}
    byplain = {}; bybob = {}
    for s, (a, b) in suc.items(): byplain[a] = s; bybob[b] = s
    group = {tuple(range(1, n + 1))}; todo = list(group)
    while todo:
        g = todo.pop()
        for h in gens:
            x = tuple(h[g[i] - 1] for i in range(n))
            if x not in group: group.add(x); todo.append(x)
    act = lambda g, s: (s[0], tuple(g[b - 1] for b in s[1]))
    cls = {}; reps = []
    for s in states:
        if s not in cls:
            for g in group:
                x = act(g, s); assert cls.setdefault(x, len(reps)) == len(reps)
            reps.append(s)
    assert len(reps) * len(group) == len(states), "the group does not act freely on the starts"
    sixes = {}
    for t, r in states: sixes.setdefault(M["six"](r), []).append((t, r))
    S = set(); R = {}
    for v in sixes.values(): S.add(tuple(sorted(cls[s] for s in v)))
    done = set()
    for a in states:
        if a in done: continue
        b = bybob[suc[a][0]]; c = bybob[suc[b][0]]; assert bybob[suc[c][0]] == a and len({a, b, c}) == 3
        done |= {a, b, c}; ring = [cls[x] for x in (a, b, c, suc[a][0], suc[b][0], suc[c][0])]
        k = min(tuple(ring[(j + d) % 3] for j in range(3)) + tuple(ring[3 + (j + d) % 3] for j in range(3)) for d in range(3)); R[k] = 1
    return len(group), reps, cls, sorted(S), sorted(R)
def parse(what):
    if what == "erin": return ERIN
    if what == "stedman": return stedman()
    return relative(*[tuple(map(int, w)) for w in what[4:].split(",")])
if __name__ == "__main__":
    M = parse(sys.argv[1]); gens = [] if sys.argv[2] == "-" else [tuple(map(int, w)) for w in sys.argv[2].split("+")]
    m, reps, cls, S, R = build(M, gens); q = len(S[0])
    with open(sys.argv[3], "w") as f:
        print(len(S), q, len(R), len(reps), m, file=f)
        for v in S: print(*v, file=f)
        for v in R: print(*v, file=f)
    print(sys.argv[1:], "sixes", len(S), "starts per six", q, "rings", len(R), "starts", len(reps), "group", m, "| all sixes equal size:", all(len(set(v)) == q for v in S), "| rings with a start twice:", sum(len(set(v[:3])) < 3 or len(set(v[3:])) < 3 for v in R))
