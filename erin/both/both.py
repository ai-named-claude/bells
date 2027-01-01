"""Complete sets of Erin Triples (bobs only, any number of blocks) that are kept by a renaming g of the bells TOGETHER with a rearrangement k of the places.

A row r is a word: r[i] is the bell in place i. New row: g[r[k[i]]]. Question for each pair (g, k): is there a complete set S of starts with g.S.k = S?
If a pair keeps S, so do its powers: only pairs of prime order are asked. One of them alone (g = 1 or k = 1) is settled elsewhere, so both have order p.
Starts are even rows, so g and k are both even or both odd. Renaming a solution by an EVEN h keeps it a solution in even rows and turns g into h g h^-1:
g is asked once for each class of A7. For k all subgroups of order p (for p > 2 every generator of g's side counts, k's generator is fixed).

python3 both.py ask WORKERS SECONDS OUTDIR [p [even|odd]]    needs kissat; one line per pair, sets into OUTDIR/sets.txt
"""
import sys, subprocess, time, os
from itertools import permutations, combinations, product
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
CH = {3: (1,0,2,4,3,6,5), 1: (0,2,1,4,3,6,5), 7: (1,0,3,2,5,4,6), 5: (1,0,3,2,4,6,5)}
mul = lambda a, b: tuple(a[i] for i in b)                       # row a, then places b
ONE = tuple(range(7))
par = lambda r: sum(r[i] > r[j] for i in range(7) for j in range(i + 1, 7)) % 2
ALL = list(permutations(range(7))); ROWS = [r for r in ALL if par(r) == 0]; NUM = {r: i for i, r in enumerate(ROWS)}
W = ONE
for c in (3, 1, 3, 1, 3): W = mul(W, CH[c])                      # first row of a six -> its last row
PLAIN, BOB = mul(W, CH[7]), mul(W, CH[5])                       # first row -> first row of the next six
def sixrows(r):
    out = [r]
    for c in (3, 1, 3, 1, 3): out.append(mul(out[-1], CH[c]))
    return out

def base():
    """clauses over the 2520 starts alone: one start for each six, and at each joint a pattern that plain and bob can fill"""
    cl = []; S6 = defaultdict(list)
    for r in ROWS: S6[min(sixrows(r))].append(NUM[r] + 1)
    assert len(S6) == 840 and all(len(v) == 3 for v in S6.values())
    for v in S6.values(): cl.append(tuple(v)); cl += [(-a, -b) for a, b in combinations(v, 2)]
    ok = set()                                                  # sources 0,1,2; targets 0,1,2; source i leads to target i (plain) or i+1 (bob)
    for c in product((None, 0, 1), repeat=3):
        t = [(i + x) % 3 for i, x in enumerate(c) if x is not None]
        if len(set(t)) == len(t): ok.add(tuple(int(x is not None) for x in c) + tuple(int(j in t) for j in range(3)))
    assert len(ok) == 17
    prim = []                                                   # smallest clauses that follow from the 17 patterns
    for n in range(1, 7):
        for pos in combinations(range(6), n):
            for s in product((0, 1), repeat=n):                 # clause: NOT all p[pos[i]] == s[i]
                if any(all(p[a] == b for a, b in zip(pos, s)) for p in ok): continue
                if any(all(x in zip(pos, s) for x in q) for q in prim): continue
                prim.append(tuple(zip(pos, s)))
    for p in product((0, 1), repeat=6):
        assert (p in ok) == (not any(all(p[a] == b for a, b in q) for q in prim))
    back = {mul(r, BOB): r for r in ROWS}; seen = set(); nj = 0
    for r in ROWS:
        if r in seen: continue
        so = [r]                                                # plain of the next source = bob of this one
        pl = {mul(x, PLAIN): x for x in ()}
        while True:
            t = mul(so[-1], BOB); n = mul(t, inv(PLAIN))
            if n == so[0]: break
            so.append(n)
        assert len(so) == 3; seen |= set(so); nj += 1
        names = [NUM[s] + 1 for s in so] + [NUM[mul(s, PLAIN)] + 1 for s in so]
        for q in prim: cl.append(tuple(-names[a] if b else names[a] for a, b in q))
    assert nj == 840
    return cl, len(prim)
def inv(a):
    o = [0] * 7
    for i, x in enumerate(a): o[x] = i
    return tuple(o)

def order(k):
    p, n = k, 1
    while p != ONE: p = mul(p, k); n += 1
    return n
def powers(k):
    out = [k]
    while (p := mul(out[-1], k)) != ONE: out.append(p)
    return out
def pairs():
    """the 1073 questions: (p, odd?, g, k)"""
    classes = defaultdict(list)                                 # classes of elements of prime order under EVEN renamings
    seen = set()
    for g in ALL:
        o = order(g)
        if o not in (2, 3, 5, 7) or g in seen: continue
        orb = {mul(mul(h, g), inv(h)) for h in ROWS}; seen |= orb; classes[o, par(g)].append(min(orb))
    out = []; done = set()
    for k in ALL:
        o = order(k)
        if o not in (2, 3, 5, 7) or k in done: continue
        done |= set(powers(k))
        reps = set(classes[o, par(k)])
        for g in sorted(reps): out.append((o, par(k), g, k))
    # for p = 7 the two classes are powers of each other, and that is a different question for a fixed k: both stay
    return sorted(out), {c: len(v) for c, v in classes.items()}

def quotient(cl, g, k):
    """one variable for each orbit of rows under (g, k)"""
    rep = [None] * 2520; cnt = 0
    for i, r in enumerate(ROWS):
        if rep[i] is not None: continue
        cnt += 1; x = r
        while rep[NUM[x]] is None: rep[NUM[x]] = cnt; x = mul(mul(g, x), k)
    out = set()
    for c in cl:
        d = {(1 if l > 0 else -1) * rep[abs(l) - 1] for l in c}
        if any(-l in d for l in d): continue
        out.add(tuple(sorted(d)))
    return rep, cnt, sorted(out)

def check(S, g, k):
    """from the rows, with nothing of the above but the changes: all 840 sixes once, plain or bob lead round and round, kept by (g, k)"""
    assert len(S) == 840 and len({x for r in S for x in sixrows(r)}) == 5040
    assert {tuple(g[r[i]] for i in k) for r in S} == S
    to = {r: [t for t in (mul(sixrows(r)[-1], CH[7]), mul(sixrows(r)[-1], CH[5])) if t in S] for r in S}
    used = {}                                                   # matching by paths
    def put(r, seen):
        for t in to[r]:
            if t in seen: continue
            seen.add(t)
            if t not in used or put(used[t], seen): used[t] = r; return True
        return False
    assert all(put(r, set()) for r in S)
    nxt = {a: b for b, a in used.items()}; left = set(S); loops = 0
    while left:
        loops += 1; s = next(iter(left))
        while s in left: left.discard(s); s = nxt[s]
    return loops

word = lambda r: "".join(str(x + 1) for x in r)
def ask(job):
    p, odd, g, k = job; t0 = time.time(); rep, n, cl = quotient(BASE, g, k)
    text = f"p cnf {n} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
    r = subprocess.run(["kissat", "-q", f"--time={LIM}"], input=text, capture_output=True, text=True); S = None
    if r.returncode == 10:
        v = {int(t) for l in r.stdout.splitlines() if l[0] == "v" for t in l[1:].split()}
        S = {x for i, x in enumerate(ROWS) if rep[i] in v}; check(S, g, k)
    return job, {10: "SET", 20: "none", 0: "open"}.get(r.returncode, f"strange {r.returncode}"), n, time.time() - t0, S

if __name__ == "__main__":
    sys.setrecursionlimit(5000)
    assert sys.argv[1] == "ask"; WK, LIM, OUT = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; os.makedirs(OUT, exist_ok=True)
    BASE, np_ = base(); jobs, cls = pairs(); print("smallest clauses at a joint:", np_, "| classes (order, odd):", cls, "| questions:", len(jobs), dict(Counter(j[:2] for j in jobs)), flush=True)
    if len(sys.argv) > 5: jobs = [j for j in jobs if j[0] == int(sys.argv[5])]
    if len(sys.argv) > 6: jobs = [j for j in jobs if j[1] == (sys.argv[6] == "odd")]
    t0 = time.time(); res = Counter()
    with open(OUT + "/answers.txt", "a") as A, open(OUT + "/sets.txt", "a") as F, ThreadPoolExecutor(WK) as ex:
        for (p, odd, g, k), a, n, t, S in ex.map(ask, jobs):
            res[p, "odd" if odd else "even", a] += 1
            print(p, "odd" if odd else "even", word(g), word(k), a, n, f"{t:.1f}", file=A, flush=True)
            if S: print(" ".join(word(r) for r in sorted(S)), file=F, flush=True)
    for x in sorted(res): print(*x, res[x])
    print(f"{time.time() - t0:.0f} s")
