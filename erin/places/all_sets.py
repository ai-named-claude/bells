"""All complete sets of Erin that are kept by one rearrangement k of the places (only the starts count, not the calls).
python3 all_sets.py 1543267 SECONDS OUTFILE      one line per set: its 840 starts"""
import sys, subprocess, time
sys.argv, mine = ["x", "er", "1", "60"], sys.argv
import place_maps as P
k = tuple(int(c) - 1 for c in mine[1]); lim = float(mine[2]); t0 = time.time()
st, num, arcs, sixes, nv, cl = P.problem(False); n = len(st); cl = list(cl)
for i, (r, q) in enumerate(st): cl.append([-(i + 1), num[(tuple(r[c] for c in k), q)] + 1])
found = []
while time.time() - t0 < lim:
    text = f"p cnf {nv} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
    r = subprocess.run(["kissat", "-q", "--time=40"], input=text, capture_output=True, text=True)
    if r.returncode != 10: print("end:", {20: "no more, the list is complete", 0: "time"}.get(r.returncode, r.returncode)); break
    v = {int(t) for l in r.stdout.splitlines() if l[0] == "v" for t in l[1:].split()}
    ch = {i for i in range(n) if i + 1 in v}; used = [j for j in range(2*n) if n + j + 1 in v]
    P.check(ch, used, st, arcs, sixes, k, 0); found.append(ch); cl.append([-(i + 1) for i in sorted(ch)])
    nxt = dict(arcs[u] for u in used); left = set(ch); loops = []
    while left:
        s = min(left); c = 0
        while s in left: left.discard(s); s = nxt[s]; c += 1
        loops.append(c)
    print(len(found), f"{time.time() - t0:.1f} s, blocks with these calls:", len(loops), flush=True)
with open(mine[3], "w") as f:
    for ch in found: f.write(" ".join("".join(map(str, st[i][0])) for i in sorted(ch)) + "\n")
print(len(found), "sets")
