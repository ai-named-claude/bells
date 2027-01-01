"""All complete sets that contain 1234567 and are right for a second three F.   python3 list_twice.py 145 SECONDS OUTFILE"""
import sys; sys.argv, A = ["x", "threes", "1", "1", "/tmp"], sys.argv
import twice as T, both as B, subprocess, time
sys.setrecursionlimit(5000)
F = tuple(int(c) - 1 for c in A[1]); lim = float(A[2]); t0 = time.time(); cl = [(B.NUM[B.ONE] + 1,)] + T.BASE + T.second(F); cnt = 0; end = "time"; blocks = {}
with open(A[3], "w") as f:
    while (left := lim - time.time() + t0) > 1:
        r = subprocess.run(["kissat", "-q", f"--time={int(left)}"], input=f"p cnf 2520 {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl), capture_output=True, text=True)
        if r.returncode != 10: end = {20: "no more, the list is complete"}.get(r.returncode, "time"); break
        v = {int(x) for l in r.stdout.splitlines() if l[0] == "v" for x in l[1:].split()}; I = [i for i in range(1, 2521) if i in v]
        S = {B.ROWS[i - 1] for i in I}; b = B.check(S, B.ONE, B.ONE); blocks[b] = blocks.get(b, 0) + 1; cnt += 1; cl.append(tuple(-i for i in I)); print(" ".join(B.word(x) for x in sorted(S)), file=f, flush=True)
print(A[1], cnt, "sets with 1234567;", end, "| blocks:", blocks, f"| {time.time() - t0:.0f} s")
