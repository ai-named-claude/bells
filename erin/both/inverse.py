"""The third kind of symmetry: exchange BELLS and PLACES. Row r (bell r[i] in place i) -> g.r^-1.k.
Applied twice it is r -> (g k^-1) r (g^-1 k), a pair as in both.py. Where no such pair keeps S, g = k, and then an even renaming
turns g into 1 (g even) or into one exchange of two bells (g odd). So there are two questions: S^-1 = S, and t.S^-1.t = S.
python3 inverse.py SECONDS OUTDIR [kissat options]"""
import both as B, sys, subprocess, time, os
from concurrent.futures import ThreadPoolExecutor
sys.setrecursionlimit(5000)
BASE, _ = B.base()
def quotient(f):
    rep = [None] * 2520; cnt = 0
    for i, r in enumerate(B.ROWS):
        assert f(f(r)) == r and B.par(f(r)) == 0
        if rep[i] is None: cnt += 1; rep[i] = rep[B.NUM[f(r)]] = cnt
    out = set()
    for c in BASE:
        d = {(1 if l > 0 else -1) * rep[abs(l) - 1] for l in c}
        if not any(-l in d for l in d): out.add(tuple(sorted(d)))
    return rep, cnt, sorted(out)
def ask(job):
    name, t, seed = job; f = lambda r: B.mul(B.mul(t, B.inv(r)), t); rep, n, cl = quotient(f); t0 = time.time()
    fixed = sum(f(r) == r for r in B.ROWS)
    text = f"p cnf {n} {len(cl)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)
    open(f"{OUT}/{name}.cnf", "w").write(text)
    r = subprocess.run(["kissat", "-q", f"--time={LIM}", f"--seed={seed}"] + sys.argv[3:], input=text, capture_output=True, text=True); more = ""
    if r.returncode == 10:
        v = {int(x) for l in r.stdout.splitlines() if l[0] == "v" for x in l[1:].split()}
        S = {x for i, x in enumerate(B.ROWS) if rep[i] in v}; assert {f(x) for x in S} == S
        more = f"blocks {B.check(S, B.ONE, B.ONE)}"; print(" ".join(B.word(x) for x in sorted(S)), file=open(f"{OUT}/{name}-{seed}.txt", "w"))
    return name, seed, n, f"rows that are their own image: {fixed}", {10: "SET", 20: "none", 0: "open"}.get(r.returncode, r.returncode), more, f"{time.time() - t0:.1f} s"
if __name__ == "__main__":
    LIM, OUT = int(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    T = (1, 0, 2, 3, 4, 5, 6)
    with ThreadPoolExecutor(14) as ex:
        for a in ex.map(ask, [(n, t, s) for s in range(7) for n, t in (("even", B.ONE), ("odd", T))]): print(*a, flush=True)
