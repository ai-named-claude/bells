"""Is there a complete set of Erin Triples (or Stedman Triples), bobs only, that is kept by a rearrangement of the PLACES?

A complete set = one start for each of the 840 sixes, so that plains and bobs lead round and round (any number of round blocks).
A relabelling of the bells acts on a row from one side, a rearrangement k of the places from the other: row r -> r[k[0]], r[k[1]], ...
Question for each k other than the identity: is there a complete set S with S.k = S?
If S is kept by k, it is kept by every power of k, so only k of prime order have to be asked, and one for each group {1, k, k^2, ...}.

python3 place_maps.py er|st|control WORKERS SECONDS        needs the solver kissat
"""
import sys, itertools, subprocess, time, os
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
method, W, lim = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
N = 7; SOLVER = os.environ.get("SOLVER", "kissat")          # or cadical
even = lambda p: sum(p[i] > p[j] for i in range(N) for j in range(i + 1, N)) % 2 == 0
ROWS = [r for r in itertools.permutations(range(1, N + 1)) if even(r)]
def change(r, places):
    r = list(r); i = 0
    while i < N:
        if i + 1 in places: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return tuple(r)
def six(r, quick):
    out = [r]
    for c in ((1, 3, 1, 3, 1) if quick else (3, 1, 3, 1, 3)): r = change(r, (c,)); out.append(r)
    return out
def after(r, quick, call): return change(six(r, quick)[-1], (call,))      # call 7 = plain, 5 = bob

def problem(stedman):
    """states (row, quick); the sixes; clauses. In Stedman slow and quick take turns."""
    kinds = (0, 1) if stedman else (0,)
    st = [(r, q) for r in ROWS for q in kinds]; num = {s: i for i, s in enumerate(st)}
    arcs, into = [], [[] for _ in st]                                     # two arcs leave each state
    for i, (r, q) in enumerate(st):
        for call in (7, 5):
            j = num[(after(r, q, call), 1 - q if stedman else 0)]
            arcs.append((i, j)); into[j].append(len(arcs) - 1)
    n = len(st); a = lambda k: n + k + 1; x = lambda i: i + 1; cl = []
    for i in range(n):
        for two in ([a(2*i), a(2*i + 1)], [a(k) for k in into[i]]):
            assert len(two) == 2
            cl += [[-x(i)] + two, [-two[0], -two[1]], [-two[0], x(i)], [-two[1], x(i)]]
    sixes = {}
    for i, (r, q) in enumerate(st): sixes.setdefault(frozenset(six(r, q)), []).append(i)
    assert len(sixes) == 840 and {len(v) for v in sixes.values()} == {6 if stedman else 3}
    for v in sixes.values(): cl.append([x(i) for i in v]); cl += [[-x(i), -x(j)] for i, j in itertools.combinations(v, 2)]
    return st, num, arcs, sixes, n + 2*n, cl

def mul(a, b): return tuple(a[i] for i in b)
def groups():
    one = tuple(range(N)); seen = set(); out = []
    for k in itertools.permutations(range(N)):
        if k == one or not even(k): continue
        p, pw = k, [k]
        while (p := mul(p, k)) != one: pw.append(p)
        o = len(pw) + 1
        if o not in (2, 3, 5, 7) or k in seen: continue
        seen |= set(pw); out.append((o, k))
    return out

def check(chosen, used, st, arcs, sixes, k, flip):
    """from the rows: one start for each six, one way out and one way in, and kept by k"""
    S = {st[i] for i in chosen}; assert len(S) == 840 and all(len(set(v) & chosen) == 1 for v in sixes.values())
    assert sorted(arcs[u][0] for u in used) == sorted(chosen) == sorted(arcs[u][1] for u in used)
    assert {(tuple(r[i] for i in k), q ^ flip) for r, q in S} == S

def solve(job):
    (o, k), flip = job; st, num, arcs, sixes, nv, cl = PR; u = []
    for i, (r, q) in enumerate(st): u.append([-(i + 1), num[(tuple(r[c] for c in k), q ^ flip)] + 1])
    text = f"p cnf {nv} {len(cl) + len(u)}\n" + BODY + "".join(f"{c[0]} {c[1]} 0\n" for c in u)
    r = subprocess.run([SOLVER, "-q"] + ([f"--time={lim}"] if SOLVER == "kissat" else ["-t", str(lim)]), input=text, capture_output=True, text=True)
    if r.returncode == 10:
        v = {int(t) for l in r.stdout.splitlines() if l[0] == "v" for t in l[1:].split()}; n = len(st)
        check({i for i in range(n) if i + 1 in v}, [j for j in range(2*n) if n + j + 1 in v], st, arcs, sixes, k, flip)
    return o, k, flip, {10: "SET", 20: "none"}.get(r.returncode, "open")

if __name__ == "__main__":
    t0 = time.time(); stedman = method != "er"; PR = problem(stedman)
    BODY = "".join(" ".join(map(str, c)) + " 0\n" for c in PR[5])
    G = groups(); print(method, "groups of prime order:", sorted(Counter(o for o, _ in G).items()), flush=True)
    jobs = [(g, f) for g in G for f in ((0, 1) if stedman and g[0] == 2 else (0,))]
    # for order 3, 5, 7 a map that also turns quick into slow has an even order, and its square is asked with f = 0
    if method == "control": jobs = [j for j in jobs if j[0][0] == 2]          # Stedman, where one such set is known
    res = Counter()
    with ThreadPoolExecutor(W) as ex:
        for o, k, f, a in ex.map(solve, jobs):
            res[(o, f, a)] += 1
            if a != "none": print(" ", a, "order", o, "places", "".join(str(i + 1) for i in k), "quick<->slow" if f else "", flush=True)
    for key in sorted(res): print("order", key[0], "turns quick into slow" if key[1] else "", key[2], res[key])
    print(f"{time.time() - t0:.0f} s")
