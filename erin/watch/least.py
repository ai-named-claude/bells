"""b = how often a bell is bobbed from place 4 (as often as from 6 and from 7). Is there a complete set in which the 7 has 1 <= b <= K, or 120 - K <= b <= 119?
python3 least.py K low|high SECONDS [SOLVER]        low: b between 1 and K. high: plains between 1 and K"""
import sys, subprocess, time
from itertools import permutations, combinations
K, WAY, LIM = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); SOLVER = sys.argv[4] if len(sys.argv) > 4 else "kissat"; RARE = "b" if WAY == "low" else "p"
def change(r, place):
    out = list(r); i = 1
    while i < 8:
        if i == place: i += 1
        else: out[i-1], out[i] = r[i], r[i-1]; i += 2
    return "".join(out)
def walk(r, places):
    R = [r]
    for p in places: R.append(change(R[-1], p))
    return R
odd = lambda r: sum(a > b for a, b in combinations(r, 2)) % 2
H = [r for r in map("".join, permutations("1234567")) if not odd(r)]; V = {(r, c): 2 * i + j + 1 for i, r in enumerate(H) for j, c in enumerate("pb")}; n = 5040; cl = []; into = {r: [] for r in H}; six = {}
last = {r: walk(r, (3, 1, 3, 1, 3)) for r in H}
for r in H: six.setdefault(frozenset(last[r]), []).append(r); into[change(last[r][-1], 7)].append(V[r, "p"]); into[change(last[r][-1], 5)].append(V[r, "b"])
for v in six.values(): x = [V[r, c] for r in v for c in "pb"]; cl.append(tuple(x)); cl += [(-a, -b) for a, b in combinations(x, 2)]
for r in H: a, b = into[r]; p, q = V[r, "p"], V[r, "b"]; cl += [(-a, -b), (-a, p, q), (-b, p, q), (-p, a, b), (-q, a, b)]
def atmost(x, k):
    """sequential counter"""
    global n
    old = None
    for v in x:
        s = [n + 1 + i for i in range(k)]; n += k; cl.append((-v, s[0]))
        if old:
            for i in range(k): cl.append((-old[i], s[i]))
            for i in range(1, k): cl.append((-v, -old[i-1], s[i]))
            cl.append((-v, -old[k-1]))
        old = s
for place in (3, 5, 6): atmost([V[r, RARE] for r in H if r[place] == "7"], K)
if len(sys.argv) > 5:
    """KNOWN: sets whose tables of counts are forbidden, with all renamings that keep the 7"""
    J = {}
    for r in H: J.setdefault(change(last[r][-1], 7)[:4], []).append(r)
    E = {}
    for k, v in J.items():
        e = [n + 1 + i for i in range(4)]; n += 4; E[k] = e; u = []
        for r in v: n += 1; u.append(n); cl += [(-n, V[r, "p"], V[r, "b"]), (n, -V[r, "p"]), (n, -V[r, "b"])]
        for m in range(8): s = [(m >> i) & 1 for i in range(3)]; g = [-u[i] if s[i] else u[i] for i in range(3)]; cl += [tuple(g + [e[d] if d == sum(s) else -e[d]]) for d in range(4)]
    im = set()
    for l in open(sys.argv[5]):
        S = set(l.split()); T = {k: sum(r in S for r in v) for k, v in J.items()}; assert sum(T.values()) == 840
        for g in H:
            if g[6] == "7": im.add(tuple(sorted(("".join(g[int(y) - 1] for y in k), c) for k, c in T.items())))
    cl += [tuple(-E[k][c] for k, c in t) for t in im]; print("forbidden tables:", len(im), flush=True)
one = next(r for r in H if r[3] == "7"); cl.append((V[one, RARE],))             # the 360 heads with the 7 in 4 are the same up to names
t = time.time(); o = subprocess.run([SOLVER, "-q", f"--time={LIM}"] if SOLVER == "kissat" else [SOLVER, "-q", "-t", str(LIM)], input=f"p cnf {n} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl), capture_output=True, text=True); more = ""
if o.returncode == 10:
    x = {int(y) for l in o.stdout.splitlines() if l[0] == "v" for y in l[1:].split()}; S = {r: c for (r, c), v in V.items() if v in x}; to = {r: change(last[r][-1], 7 if c == "p" else 5) for r, c in S.items()}
    assert len(S) == 840 and len({y for r in S for y in last[r]}) == 5040 and set(to.values()) == set(S); left = set(S); k = 0
    while left:
        k += 1; s = next(iter(left))
        while s in left: left.discard(s); s = to[s]
    more = f"bobs from 4, 6, 7: {[sum(c == 'b' for r, c in S.items() if r[p] == '7') for p in (3, 5, 6)]} blocks {k}"; print(" ".join(sorted(S)), file=open(f"least-{WAY}-{K}.txt", "a"))
print(WAY, K, SOLVER, {10: "SET", 20: "none", 0: "open"}[o.returncode], f"{time.time() - t:.1f} s", more, flush=True)
