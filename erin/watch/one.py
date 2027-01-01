"""Attempt 31, part A. Complete sets of Erin Triples (bobs only) under a rule for the calls that looks at ONE bell, the 7.
A rule is a word of seven letters, one for each place of the 7 at a six-head: p = always plain after such a six, b = always bob, . = free.
python3 one.py WORKERS SECONDS OUT [LEVELS like 7,6,5 [SOLVER]]    writes one line per rule; rules that are the same read backwards are asked once"""
import sys, subprocess, time, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/both")
import both as B
from itertools import combinations, product
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
X = {r: i + 1 for i, r in enumerate(B.ROWS)}
def joints():
    """(three heads, three followers): head i leads to follower i when plain and to follower i+1 when bob"""
    seen = set(); out = []
    for r in B.ROWS:
        if r in seen: continue
        so = [r]
        while True:
            n = B.mul(B.mul(so[-1], B.BOB), B.inv(B.PLAIN))
            if n == so[0]: break
            so.append(n)
        assert len(so) == 3; seen |= set(so); out.append((so, [B.mul(s, B.PLAIN) for s in so]))
        assert all(B.mul(so[i], B.BOB) == out[-1][1][(i + 1) % 3] for i in range(3))
    assert len(out) == 840; return out
JT = joints()
@lru_cache(None)
def prime(allow):
    """smallest clauses for (heads used, followers used), when head i may only have the calls in allow[i]"""
    ok = set()
    for c in product((None, 0, 1), repeat=3):
        if any(x is not None and "pb"[x] not in allow[i] for i, x in enumerate(c)): continue
        t = [(i + x) % 3 for i, x in enumerate(c) if x is not None]
        if len(set(t)) == len(t): ok.add(tuple(int(x is not None) for x in c) + tuple(int(j in t) for j in range(3)))
    pr = []
    for n in range(1, 7):
        for pos in combinations(range(6), n):
            for s in product((0, 1), repeat=n):
                if any(all(p[a] == b for a, b in zip(pos, s)) for p in ok): continue
                if any(all(x in zip(pos, s) for x in q) for q in pr): continue
                pr.append(tuple(zip(pos, s)))
    for p in product((0, 1), repeat=6): assert (p in ok) == (not any(all(p[a] == b for a, b in q) for q in pr))
    return tuple(pr)
def clauses(allowed):
    """allowed(head) -> 'p', 'b' or 'pb'"""
    cl = []; six = defaultdict(list)
    for r in B.ROWS: six[frozenset(B.sixrows(r))].append(X[r])
    assert len(six) == 840
    for v in six.values(): cl.append(tuple(v)); cl += [(-a, -b) for a, b in combinations(v, 2)]
    for so, ta in JT:
        names = [X[s] for s in so] + [X[t] for t in ta]
        for q in prime(tuple(allowed(s) for s in so)): cl.append(tuple(-names[a] if b else names[a] for a, b in q))
    return cl
def dimacs(cl): return f"p cnf 2520 {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
def solve(cl, lim, solver="kissat", opts=()):
    r = subprocess.run([solver, "-q", f"--time={lim}", *opts] if solver == "kissat" else [solver, "-q", "-t", str(lim), *opts], input=dimacs(cl), capture_output=True, text=True)
    if r.returncode == 10:
        v = {int(t) for l in r.stdout.splitlines() if l[0] == "v" for t in l[1:].split()}; return "SET", {y for i, y in enumerate(B.ROWS) if i + 1 in v}
    return {20: "none", 0: "open"}[r.returncode], None
def loops(S, allowed):
    """from the rows: every six once, every call allowed by the rule; the number of blocks (one setting of the Q-sets)"""
    B.check(S, B.ONE, B.ONE); to = {r: [t for c, t in (("p", B.mul(r, B.PLAIN)), ("b", B.mul(r, B.BOB))) if t in S and c in allowed(r)] for r in S}; used = {}
    def put(r, seen):
        for t in to[r]:
            if t in seen: continue
            seen.add(t)
            if t not in used or put(used[t], seen): used[t] = r; return True
        return False
    assert all(put(r, set()) for r in S); nxt = {a: b for b, a in used.items()}; left = set(S); n = 0
    while left:
        n += 1; s = next(iter(left))
        while s in left: left.discard(s); s = nxt[s]
    return n
FIRST = B.ONE                                                    # the 7 stands behind in it, so (1 2 3) keeps the rule and leads the heads of this six into each other
def rule_allowed(w): return lambda r: {"p": "p", "b": "b", ".": "pb"}[w[r.index(6)]]
def backwards(w):
    """the same rule for the same blocks read backwards"""
    out = ["."] * 7
    for s, c in enumerate(w):
        if c != ".":
            k = B.mul(B.PLAIN if c == "p" else B.BOB, B.W); t = k.index(s)
            if out[t] not in (".", c): return None                # neither plain nor bob there: the 7 may never stand in that place. No rule of this form
            out[t] = c
    return "".join(out)
def affected(): return [s for s in range(7) if B.PLAIN.index(s) != B.BOB.index(s)]
if __name__ == "__main__":
    sys.setrecursionlimit(5000); WK, LIM, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; LEV = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [7]; SV = sys.argv[5] if len(sys.argv) > 5 else "kissat"
    R = ["".join(w) for w in product("pb.", repeat=7)]; assert all(backwards(backwards(w)) == w for w in R if backwards(w)); R = [w for w in R if w <= (backwards(w) or w)]
    print(len(R), "rules up to reading backwards; the place of the 7 where it notices the call:", [s + 1 for s in affected()], flush=True)
    def ask(w):
        t0 = time.time(); a, S = solve([(X[FIRST],)] + clauses(rule_allowed(w)), LIM, SV); more = ""
        if S: more = f"blocks {loops(S, rule_allowed(w))}"; print(" ".join(B.word(y) for y in sorted(S)), file=open(OUT + ".sets", "a"), flush=True)
        return w, a, f"{time.time() - t0:.1f}", more
    for L in LEV:
        Q = [w for w in R if 7 - w.count(".") == L][int(os.environ.get("PART", 0))::int(os.environ.get("PARTS", 1))]; C = Counter(); t0 = time.time()
        with open(OUT, "a") as F, ThreadPoolExecutor(WK) as ex:
            for a in ex.map(ask, Q): print(*a, file=F, flush=True); C[a[1]] += 1; a[1] == "SET" and print("   ", *a, flush=True)
        print(f"{L} places settled: {len(Q)} rules,", dict(C), f"{time.time() - t0:.0f} s", flush=True)
