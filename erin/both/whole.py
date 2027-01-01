"""One question of twice.py, uncut, for several solvers and settings at once; the first answer ends nothing, all are waited for (or the time is up).
python3 whole.py threes|keep NAME SECONDS [SETFILE]"""
import sys; A = sys.argv; sys.argv = ["x", A[1], "1", "1", "/tmp"]
import twice as T, both as B, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
MODE, NAME, LIM = A[1], A[2], A[3]; key = tuple(int(c) - 1 for c in NAME); EX = T.second(key) if MODE == "threes" else T.moved(key)
KNOWN = [[B.NUM[tuple(int(c) - 1 for c in w)] + 1 for w in l.split()] for l in open(A[4])] if len(A) > 4 else []
CL = [(B.NUM[B.ONE] + 1,)] + T.BASE + EX + [tuple(-x for x in k) for k in KNOWN]; TEXT = f"p cnf 2520 {len(CL)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in CL)
RUNS = [["cadical", "-q", "-t", LIM, "--unsat", f"--seed={s}"] for s in (1, 2, 3, 4)] + [["cadical", "-q", "-t", LIM, f"--seed={s}"] for s in (5, 6, 7)] + [["kissat", "-q", f"--time={LIM}", "--unsat", f"--seed={s}"] for s in (1, 2, 3)] + [["kissat", "-q", f"--time={LIM}", f"--seed={s}"] for s in (4, 5)]
def go(c): t = time.time(); r = subprocess.run(c, input=TEXT, capture_output=True, text=True); return " ".join(c), {10: "SET", 20: "none"}.get(r.returncode, "open"), time.time() - t
with ThreadPoolExecutor(len(RUNS)) as ex:
    for f in as_completed([ex.submit(go, c) for c in RUNS]): c, a, t = f.result(); print(NAME, c, a, f"{t:.0f} s", flush=True)
