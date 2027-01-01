"""One hard question of twice.py cut into independent pieces: look ahead, take the six whose three ways force the most, try each way, until there are enough pieces.
Then every piece goes to kissat with a short limit; what stays open is cut again (up to DEEP times).
python3 split.py threes|keep|tiles NAME WORKERS PIECES SECONDS DEEP OUTDIR [SETFILE]     SETFILE: known sets, one a line; asked is then for any other set.
SOLVER=cadical in the environment takes the other solver."""
import sys; A = sys.argv; sys.argv = ["x", A[1], "1", "1", A[7]]
import twice as T, both as B, subprocess, time, os
from why import UP
from itertools import combinations
from concurrent.futures import ThreadPoolExecutor
sys.setrecursionlimit(5000)
MODE, NAME, WK, PIECES, LIM, DEEP, OUT = A[1], A[2], int(A[3]), int(A[4]), int(A[5]), int(A[6]), A[7]
TYPE, _, WORD = NAME.rpartition(":"); key = tuple(int(c) - 1 for c in WORD)          # tiles: NAME = 3:1234567, the type of u and the word v
if MODE == "tiles": import tiles
EX = T.second(key) if MODE == "threes" else T.moved(key) if MODE == "keep" else tiles.second(int(TYPE), key)
KNOWN = [[B.NUM[tuple(int(c) - 1 for c in w)] + 1 for w in l.split()] for l in open(A[8])] if len(A) > 8 else []; assert all(len(k) == 840 for k in KNOWN)
CL = list(dict.fromkeys([(B.NUM[B.ONE] + 1,)] + T.BASE + EX + [tuple(-x for x in k) for k in KNOWN])); U = UP(2520, CL); WAYS = [c for c in CL if len(c) == 3 and min(c) > 0]
t0 = time.time(); start = U.put([c[0] for c in CL if len(c) == 1]); assert start is not None
def undo(d):
    for l in d: del U.val[abs(l)]
def branch(lits):
    """pieces of a piece: [] if it is impossible already"""
    d = U.put(lits)
    if d is None: return []
    seen = set(); near = []                                         # only ways next to something decided, they force the most
    for w in WAYS:
        if all(U.val.get(x) is None for x in w) or any(U.val.get(x) for x in w): continue
        near.append(w)
    near = near or [w for w in WAYS if not any(U.val.get(x) for x in w)]
    best = None
    for w in near[:: max(1, len(near) // 60)]:
        s = []; ok = []
        for x in w:
            if U.val.get(x) is False: continue
            e = U.put([x])
            if e is None: continue
            s.append(len(e)); ok.append(x); undo(e)
        if not ok: undo(d); return []
        v = (len(ok), -min(s))
        if best is None or v < best[0]: best = (v, ok)
        if len(ok) == 1: break
    undo(d); return [lits + [x] for x in best[1]] if best else None
def cut(pieces, want):
    """always the piece with the fewest decided ways first"""
    todo = list(pieces); whole = []                                 # whole: every six decided, nothing left to cut
    while todo and len(todo) + len(whole) < want:
        p = todo.pop(0); b = branch(p)
        if b is None: whole.append(p)
        else: todo += b
    return todo + whole
BODY = "".join(" ".join(map(str, c)) + " 0\n" for c in CL)
def solve(p):
    d = p; text = f"p cnf 2520 {len(CL) + len(d)}\n" + BODY + "".join(f"{l} 0\n" for l in d)
    r = subprocess.run(["cadical", "-q", "-t", str(LIM)] if os.environ.get("SOLVER") == "cadical" else ["kissat", "-q", f"--time={LIM}"], input=text, capture_output=True, text=True)
    if r.returncode == 10:
        v = {int(x) for l in r.stdout.splitlines() if l[0] == "v" for x in l[1:].split()}; S = {x for i, x in enumerate(B.ROWS) if i + 1 in v}; b = B.check(S, B.ONE, B.ONE)
        print(" ".join(B.word(x) for x in sorted(S)), file=open(f"{OUT}/split-{MODE}-{NAME}.txt", "a"), flush=True); return p, f"SET {b} blocks"
    return p, {20: "none"}.get(r.returncode, "open")
pieces = [[]]; sets = []
for deep in range(DEEP):
    pieces = cut(pieces, PIECES if deep == 0 else min(6 * len(pieces), 2000)); left = []; n = len(pieces)
    with ThreadPoolExecutor(WK) as ex:
        for p, a in ex.map(solve, pieces):
            if a == "open": left.append(p)
            elif a != "none": sets.append(a)
    print(NAME, f"round {deep + 1}: {n} pieces, {len(left)} open, {len(sets)} sets {sorted(set(sets))}, {time.time() - t0:.0f} s", flush=True); pieces = left
    if not left: break
print(NAME, os.environ.get("SOLVER", "kissat"), f"({len(KNOWN)} known sets left out)" if KNOWN else "", "ANSWER:", "sets found" if sets else ("none" if not pieces else f"{len(pieces)} pieces open"), flush=True)
