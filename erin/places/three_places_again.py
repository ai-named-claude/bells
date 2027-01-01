"""The question of three_places.py in other clauses, written anew: variables are only "this even row begins a six" and "these three bells in the places P: bob".
python3 three_places_again.py SECONDS SOLVER [P ...]      without P: all 35 threes of places. Lists ALL rules."""
import sys, subprocess, time
from itertools import permutations, combinations
A = list(range(7)); EV = [p for p in permutations(A) if sum(p[i] > p[j] for i, j in combinations(A, 2)) % 2 == 0]; X = {p: i + 1 for i, p in enumerate(EV)}
PL = (2, 0, 4, 1, 6, 3, 5); BO = (2, 0, 4, 1, 3, 5, 6)                                     # place j of the next six-head holds the bell from place PL[j] (from the table: 1 to 2, 2 to 4, 3 to 1, 4 to 6, 5 to 3, 6 to 7, 7 to 5; bob 4 to 5, 6 and 7 stay)
go = lambda r, m: tuple(r[m[j]] for j in A); inv = lambda r, m: tuple(r[m.index(j)] for j in A); T = [frozenset(t) for t in combinations(A, 3)]; C = {t: 2521 + i for i, t in enumerate(T)}
def ask(P, lim, solver):
    z = lambda r: C[frozenset(r[int(c) - 1] for c in P)]; cl = []; t0 = time.time(); found = []
    for r in EV:
        a, b = (r[1], r[2], r[0]) + r[3:], (r[2], r[0], r[1]) + r[3:]; cl += [(X[r], X[a], X[b]), (-X[r], -X[a])]   # one of the three rows that begin the six
        cl += [(-X[r], -z(r), X[go(r, BO)]), (-X[r], z(r), X[go(r, PL)])]; p, q = inv(r, PL), inv(r, BO); assert go(p, PL) == r == go(q, BO); cl.append((-X[p], -X[q], z(p), -z(q))); cl += [(-X[r], X[p], X[q]), (-X[r], X[p], z(q)), (-X[r], X[q], -z(p))]   # the call leads to a row that begins a six; no two lead to one. The last three follow from the rest (840 rows lead to 840 different ones) and only help
    while (left := lim - time.time() + t0) > 1:
        o = subprocess.run([solver, "-q", f"--time={int(left)}"] if solver == "kissat" else [solver, "-q", "-t", str(int(left))], input=f"p cnf 2555 {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl), capture_output=True, text=True)
        if o.returncode != 10: break
        m = {int(y) for l in o.stdout.splitlines() if l[0] == "v" for y in l[1:].split()}; L = tuple(t for t in T if C[t] in m); assert sum(X[r] in m for r in EV) == 840; found.append(L); cl.append(tuple(-C[t] if C[t] in m else C[t] for t in T))
    planes = sum(len(L) == 7 and all(len(a & b) == 1 for a, b in combinations(L, 2)) for L in found)
    print(P, solver, {20: "that is all", 0: "open", 10: "open"}[o.returncode], "| rules:", len(found), "of them planes:", planes, f"{time.time() - t0:.1f} s", flush=True)
for P in sys.argv[3:] or ["".join(map(str, c)) for c in combinations(range(1, 8), 3)]: ask(P, float(sys.argv[1]), sys.argv[2])
