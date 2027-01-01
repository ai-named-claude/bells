"""Why is the answer no so fast? For each question: (1) unit propagation alone, (2) one guess at a time (failed literals) up to the end,
(3) the equations modulo 3: one start for each six, as many starts as followers at each joint (weights 1/3 solve them for every other prime).
python3 why.py WORKERS OUT [inverse]"""
import both as B, sys, time
from multiprocessing import Pool
from collections import Counter, defaultdict
BASE, _ = B.base()
def eqs(rep, zero):
    """equations as (ones, twos) in bits; bit 0 = the constant"""
    S6 = defaultdict(list); out = []
    for r in B.ROWS: S6[min(B.sixrows(r))].append(r)
    def add(plus, minus, const):
        c = Counter()
        for r in plus: c[rep[B.NUM[r]]] += 1
        for r in minus: c[rep[B.NUM[r]]] -= 1
        a = b = 0
        for v, n in c.items():
            if v in zero: continue
            n %= 3
            if n == 1: a |= 1 << v
            elif n == 2: b |= 1 << v
        n = -const % 3
        if n == 1: a |= 1
        elif n == 2: b |= 1
        out.append((a, b))
    for v in S6.values(): add(v, [], 1)
    seen = set(); ip = B.inv(B.PLAIN)
    for r in B.ROWS:
        if r in seen: continue
        so = [r]
        while (n := B.mul(B.mul(so[-1], B.BOB), ip)) != so[0]: so.append(n)
        seen |= set(so); add(so, [B.mul(s, B.PLAIN) for s in so], 0)
    return out
def add3(a, b, c, d):
    n0, m0 = ~(a | b), ~(c | d)
    return (a & m0) | (n0 & c) | (b & d), (b & m0) | (n0 & d) | (a & c)
def linear(E):
    piv = {}
    for a, b in E:
        while True:
            m = (a | b) >> 1 << 1
            if not m: break
            h = m.bit_length() - 1
            if h not in piv:
                if b >> h & 1: a, b = b, a                          # leading coefficient 1
                piv[h] = (a, b); break
            c, d = piv[h]
            if a >> h & 1: c, d = d, c                              # subtract
            a, b = add3(a, b, c, d)
        if not m and (a | b) & 1: return False
    return len(piv)
def quot(f):
    rep = [None] * 2520; cnt = 0
    for i, r in enumerate(B.ROWS):
        if rep[i] is not None: continue
        cnt += 1; x = r
        while rep[B.NUM[x]] is None: rep[B.NUM[x]] = cnt; x = f(x)
    out = set()
    for c in BASE:
        d = {(1 if l > 0 else -1) * rep[abs(l) - 1] for l in c}
        if not any(-l in d for l in d): out.add(tuple(sorted(d)))
    return rep, cnt, sorted(out)
class UP:
    def __init__(s, n, cl):
        s.cl = cl; s.occ = defaultdict(list); s.val = {}
        for i, c in enumerate(cl):
            for l in c: s.occ[l].append(i)
    def put(s, lits):
        """set literals; returns the list set, or None at a contradiction (then undone)"""
        q = list(lits); done = []; i = 0
        def bad():
            for l in done: del s.val[abs(l)]
        while i < len(q):
            l = q[i]; i += 1; v = s.val.get(abs(l))
            if v is not None:
                if v != (l > 0): bad(); return None
                continue
            s.val[abs(l)] = l > 0; done.append(l)
            for ci in s.occ[-l]:
                free = []; sat = False
                for m in s.cl[ci]:
                    w = s.val.get(abs(m))
                    if w is None: free.append(m)
                    elif w == (m > 0): sat = True; break
                if sat: continue
                if not free: bad(); return None
                if len(free) == 1: q.append(free[0])
        return done
def study(job):
    name, f = job[0], job[1]; t0 = time.time()
    fn = (lambda r: B.mul(B.mul(f[0], r), f[1])) if f[2] == 1 else (lambda r: B.mul(B.mul(f[0], B.inv(r)), f[1]))
    rep, n, cl = quot(fn); U = UP(n, cl); d = U.put([c[0] for c in cl if len(c) == 1])
    zero = {c[0] * -1 for c in cl if len(c) == 1 and c[0] < 0}; lin = linear(eqs(rep, zero))
    first = len(U.val) if d is not None else -1; rounds = 0; dead = d is None
    while not dead:
        rounds += 1; new = 0
        for v in range(1, n + 1):
            if v in U.val: continue
            a = U.put([v])
            if a is None:
                new += 1
                if U.put([-v]) is None: dead = True; break
                continue
            for l in a: del U.val[abs(l)]
            a = U.put([-v])
            if a is None:
                new += 1
                if U.put([v]) is None: dead = True; break
                continue
            for l in a: del U.val[abs(l)]
        if not new: break
    return name, n, len(zero), "units:dead" if first < 0 else f"units:{first}", ("guess:dead" if dead else f"guess:{len(U.val)}") + f"/{rounds}", "mod3:dead" if lin is False else f"mod3:{lin}", f"{time.time()-t0:.1f}"
if __name__ == "__main__":
    import random
    for _ in range(2000):                                           # the addition, tested
        x, y = random.randrange(3), random.randrange(3); a = add3(*map(int, (x == 1, x == 2, y == 1, y == 2))); z = (x + y) % 3
        assert (a[0] & 1, a[1] & 1) == (int(z == 1), int(z == 2))
    W = int(sys.argv[1]); T = (1, 0, 2, 3, 4, 5, 6)
    jobs = [(f"{p} {'odd' if o else 'even'} {B.word(g)} {B.word(k)}", (g, k, 1)) for p, o, g, k in B.pairs()[0]]
    if len(sys.argv) > 3: jobs = [("inverse even", (B.ONE, B.ONE, -1)), ("inverse odd", (T, T, -1)), ("no symmetry", (B.ONE, B.ONE, 1))]
    c = Counter()
    with Pool(W) as P, open(sys.argv[2], "w") as F:
        for r in P.imap(study, jobs, chunksize=1):
            print(*r, file=F, flush=True); c[" ".join(r[0].split()[:2]), r[3].split(":")[1] == "dead", r[4].startswith("guess:dead"), r[5] == "mod3:dead"] += 1
    print("(question, dead by units, dead by single guesses, dead modulo 3): how many")
    for x in sorted(c): print(*x, c[x])
