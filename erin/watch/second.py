"""The one-bell rules again, written separately from one.py: the changes written anew, variables for the calls in place of patterns at the joints. For each even row r two variables, "r is a head, plain follows" and "r is a head, bob follows".
Each six: exactly one of its 6 variables. Each row: a head exactly when one call leads to it (never two). Tables found are forbidden as numbers of heads at the 840 front fours, with the renamings that keep the bell.
python3 second.py RULE BELL SOLVER SECONDS        RULE as in one.py: seven letters p b . for the places 1 to 7 of BELL at the head"""
import sys, subprocess, time
from itertools import permutations, combinations
W, BELL, SOLVER, LIM = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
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
H = [r for r in map("".join, permutations("7654321")) if not odd(r)]; assert len(H) == 2520
V = {}; 
for i, r in enumerate(H): V[r, "p"] = 2 * i + 1; V[r, "b"] = 2 * i + 2
n = 5040; cl = []; into = {r: [] for r in H}; six = {}
for r in H:
    R = walk(r, (3, 1, 3, 1, 3)); six.setdefault(frozenset(R), []).append(r)
    into[change(R[-1], 7)].append(V[r, "p"]); into[change(R[-1], 5)].append(V[r, "b"])
    c = W[r.index(BELL)]
    if c != ".": cl.append((-V[r, "b" if c == "p" else "p"],))
assert len(six) == 840
for v in six.values():
    x = [V[r, c] for r in v for c in "pb"]; assert len(x) == 6; cl.append(tuple(x)); cl += [(-a, -b) for a, b in combinations(x, 2)]
for r in H:
    a, b = into[r]; p, q = V[r, "p"], V[r, "b"]; cl += [(-a, -b), (-a, p, q), (-b, p, q), (-p, a, b), (-q, a, b)]
# numbers of heads for each front four of the followers
J = {}
for r in H: J.setdefault(change(walk(r, (3, 1, 3, 1, 3))[-1], 7)[:4], []).append(r)
assert len(J) == 840 and all(len(v) == 3 for v in J.values()); E = {}
for k, v in J.items():
    e = [n + 1 + i for i in range(4)]; n += 4; E[k] = e; u = []
    for r in v: n += 1; u.append(n); cl += [(-n, V[r, "p"], V[r, "b"]), (n, -V[r, "p"]), (n, -V[r, "b"])]
    for m in range(8):
        s = [(m >> i) & 1 for i in range(3)]; g = [-u[i] if s[i] else u[i] for i in range(3)]; cl += [tuple(g + [e[d] if d == sum(s) else -e[d]]) for d in range(4)]
t0 = time.time(); tables = 0; images = 0
others = [x for x in "1234567" if x != BELL]; REN = [dict(zip(others + [BELL], list(p) + [BELL])) for p in permutations(others) if not odd("".join(others.index(x) * "" + x for x in p))]; assert len(REN) == 360
while True:
    o = subprocess.run([SOLVER, "-q", f"--time={LIM}"] if SOLVER == "kissat" else [SOLVER, "-q", "-t", str(LIM)], input=f"p cnf {n} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl), capture_output=True, text=True)
    if o.returncode != 10: print(W, "bell", BELL, SOLVER, {20: "no further one", 0: "OPEN"}[o.returncode], "| tables", tables, "images", images, f"| {time.time() - t0:.1f} s", flush=True); break
    x = {int(t) for l in o.stdout.splitlines() if l[0] == "v" for t in l[1:].split()}; S = {r: c for r in H for c in "pb" if V[r, c] in x}
    assert len(S) == 840 and len({y for r in S for y in walk(r, (3, 1, 3, 1, 3))}) == 5040 and {change(walk(r, (3, 1, 3, 1, 3))[-1], 7 if c == "p" else 5) for r, c in S.items()} == set(S) and all(W[r.index(BELL)] in (".", c) for r, c in S.items())
    T = {k: sum(r in S for r in v) for k, v in J.items()}; tables += 1; im = {tuple(sorted(("".join(g[y] for y in k), c) for k, c in T.items())) for g in REN}; images += len(im)
    cl += [tuple(-E[k][c] for k, c in t) for t in im]
