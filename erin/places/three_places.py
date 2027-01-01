"""Complete sets of Erin Triples in which the call after a six depends only on which bells stand in the places P of its head, in whatever order (a list of threes of bells).
python3 three_places.py SECONDS SOLVER OUT P...        P like 467. Gives the first set, or "none"; three_places_again.py lists all rules."""
import sys, subprocess, time
from itertools import permutations, combinations
if __name__ == "__main__": LIM, SOLVER, OUT = int(sys.argv[1]), sys.argv[2], sys.argv[3]
def change(r, place):
    out = list(r); i = 1
    while i < 8:
        if i == place: i += 1
        else: out[i-1], out[i] = r[i], r[i-1]; i += 2
    return "".join(out)
def walk(r, places=(3, 1, 3, 1, 3)):
    R = [r]
    for p in places: R.append(change(R[-1], p))
    return R
odd = lambda r: sum(a > b for a, b in combinations(r, 2)) % 2
H = [r for r in map("".join, permutations("1234567")) if not odd(r)]; V = {(r, c): 2 * i + j + 1 for i, r in enumerate(H) for j, c in enumerate("pb")}; six = {}; into = {r: [] for r in H}; last = {r: walk(r) for r in H}
for r in H: six.setdefault(frozenset(last[r]), []).append(r); into[change(last[r][-1], 7)].append(V[r, "p"]); into[change(last[r][-1], 5)].append(V[r, "b"])
BASE = [(V["1234567", "p"], V["1234567", "b"])]
for v in six.values(): x = [V[r, c] for r in v for c in "pb"]; BASE.append(tuple(x)); BASE += [(-a, -b) for a, b in combinations(x, 2)]
for r in H: a, b = into[r]; p, q = V[r, "p"], V[r, "b"]; BASE += [(-a, -b), (-a, p, q), (-b, p, q), (-p, a, b), (-q, a, b)]
def ask(P):
    """P: string of places"""
    cl = BASE[:]; n = 5040; c = {}
    for r in H:
        z = "".join(sorted(r[int(x) - 1] for x in P))
        if z not in c: n += 1; c[z] = n
        cl += [(-V[r, "b"], c[z]), (-V[r, "p"], -c[z])]
    t = time.time(); o = subprocess.run([SOLVER, "-q", f"--time={LIM}"] if SOLVER == "kissat" else [SOLVER, "-q", "-t", str(LIM)], input=f"p cnf {n} {len(cl)}\n" + "".join(" ".join(map(str, x)) + " 0\n" for x in cl), capture_output=True, text=True); more = ""
    if o.returncode == 10:
        x = {int(y) for l in o.stdout.splitlines() if l[0] == "v" for y in l[1:].split()}; S = {r: k for (r, k), v in V.items() if v in x}; to = {r: change(last[r][-1], 7 if k == "p" else 5) for r, k in S.items()}; rule = {}
        assert len(S) == 840 and len({y for r in S for y in last[r]}) == 5040 and set(to.values()) == set(S) and all(rule.setdefault("".join(sorted(r[int(y) - 1] for y in P)), k) == k for r, k in S.items()); left = set(S); k = 0
        while left:
            k += 1; s = next(iter(left))
            while s in left: left.discard(s); s = to[s]
        more = f"blocks {k}, bobs {sum(v == 'b' for v in S.values())}"; print(" ".join(sorted(S)), file=open(OUT, "a"))
    print(P, len(c), SOLVER, {10: "SET", 20: "none", 0: "open"}[o.returncode], f"{time.time() - t:.1f} s", more, flush=True)
if __name__ == "__main__":
    for P in sys.argv[4:]: ask(P)
