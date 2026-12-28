"""ends.py COVERS FOLDER SECONDS SEED LOW HIGH [LIMIT] : from the covers of 834 sixes with a symmetry (the way to 5004) to sets of rounds with other beginnings and ends.
Any six of such a cover can be the six of rounds: the bells are renamed at random. Then one large area, in which the six of rounds and the six unused ones are, is rung again with the ends and the number of sixes that a number of changes
between LOW and HIGH asks for. New sets go to FOLDER (as in climb.py). Prints how often each number of unused sixes was possible."""
import sys, os, random, time, glob
from bend import *
from grow import NB
CLOSED = {5005, 5008, 5011, 5013, 5015, 5017, 5019, 5020, 5021, *range(5023, 5040)}
def base(f):
    st = {}
    for q in open(f).read().split(): v, c = map(int, q.split(':')); st[v] = c
    return st
def renamed(b, p):
    st = {}
    for v, c in b.items(): r, k = S[v]; w = num[tuple(p[x - 1] for x in r), k]; st[six[w]] = (w, w, c)
    return st
def area(st, size, stretch, rnd, start):
    """'start' and stretches of rounds near it and near each other, about 'size' sixes"""
    succ = {x: six[nx[v][c]] for x, (a, v, c) in st.items()}; pred = {y: x for x, y in succ.items()}; R = set(); w = {}
    def add(x):
        R.add(x); w.pop(x, None)
        for y, z in NB[x].items():
            if y not in R: w[y] = w.get(y, 0) + z
    def run(x):
        lo = hi = x; k = rnd.randint(stretch // 2 + 1, stretch + stretch // 2); add(x)
        for _ in range(k):
            if rnd.random() < .5: lo = pred[lo]; add(lo)
            else: hi = succ[hi]; add(hi)
    for x in start:
        if x in st: run(x)
        else: add(x)
    while len(R) < size: c = rnd.sample(sorted(w), min(25, len(w))); x = max(c, key=lambda y: w[y]); run(x) if x in st else add(x)
    return R
def rering_ends(st, R, home, lost, rnd, tag, sec):
    """ring the area R again; the rounds go on outside of it as before; home = (state in which the six of rounds is entered, state from which it is left); exactly 'lost' sixes of R stay out"""
    ex, en = [], []
    for x, (a, v, c) in st.items():
        y = six[nx[v][c]]
        if x not in R and y in R: ex.append(v)
        if x in R and y not in R: en.append(nx[v][c])
    V = [v for x in sorted(R) for v in BYSIX[x]]; no = {v: i + 1 for i, v in enumerate(V)}; nv = len(V); E = {}; cl = []; IN = {}; ens = set(en); h = HOMESIX; assert h in R
    for v in V + ex:
        if six[v] == h and v != home[1]: continue
        for c, w in enumerate(nx[v]):
            if (w in no or w in ens) and not (six[w] == h and w != home[0]): nv += 1; E[v, c] = nv; IN.setdefault(w, []).append(nv)
    def amo(a): cl.extend([-a[x], -a[y]] for x in range(len(a)) for y in range(x))
    def one(a): cl.append(a[:]); amo(a)
    for v in ex: one([E[v, c] for c in range(3) if (v, c) in E])
    for w in en: one(IN.get(w, []))
    one([E[home[1], c] for c in range(3) if (home[1], c) in E]); one(IN.get(home[0], [])); U = []
    for x in sorted(R):
        if x != h: nv += 1; U.append(nv); one([no[v] for v in BYSIX[x]] + [nv])
    for v in V:
        if six[v] == h: continue
        for a in ([E[v, c] for c in range(3) if (v, c) in E], IN.get(v, [])): cl.append([-no[v]] + a); cl.extend([-e, no[v]] for e in a); amo(a)
    rnd.shuffle(U); prev = {0: None}                         # cur[a]: at least a of the first ones stay out; both ways
    for x in U:
        cur = {0: None}
        for a in range(1, min(lost + 1, max(prev) + 1) + 1):
            nv += 1; cur[a] = nv; p, q = prev.get(a), prev[a - 1]            # q None: true
            cl.append([nv, -x] + ([-q] if q else []))
            if p: cl.append([nv, -p]); cl.append([-nv, p, x]); (cl.append([-nv, p, q]) if q else None)
            else: cl.append([-nv, x]); (cl.append([-nv, q]) if q else None)
        prev = cur
    cl.append([-prev[lost + 1]]); cl.append([prev[lost]]); on = kissat(cl, nv, rnd, tag, sec)
    if not on: return on
    new = {x: y for x, y in st.items() if x not in R}
    for (v, c), e in E.items():
        if e in on: x = six[v]; new[x] = (home[0] if x == h else new[x][0] if x in new and x not in R else v, v, c)
    ent = {}
    for x, (a, v, c) in new.items(): w = nx[v][c]; assert six[w] in new and new[six[w]][0] == w and w not in ent; ent[w] = x
    return new
if __name__ == '__main__':
    F, out, sec, seed, low, high, lim = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7]); rnd = random.Random(seed); t0 = time.time(); log = {}; found = []
    B = [base(f) for f in sorted(glob.glob(F + '/*.cover'))]; assert B
    while time.time() - t0 < sec:
        top = {}
        for x in os.listdir(out):
            if x.endswith('.cover'): top[int(x[:-6]) % 60] = max(top.get(int(x[:-6]) % 60, 0), int(x[:-6]))
        N = [n for n in range(low, high + 1) if n not in CLOSED and top.get(n % 60, 0) < n]; n = rnd.choice(N); W = [w for w in ways(n) if w[4] < 840 and (w[0], w[1]) != (w[2], w[3])]
        if not W: continue
        k, i, k2, j, m = rnd.choice(W); p = list(HOME); rnd.shuffle(p); st = renamed(rnd.choice(B), p)
        if HOMESIX not in st: continue
        size = rnd.choice([int(x) for x in os.environ.get('SIZES', '150 200 250 300 350').split()]); stretch = rnd.choice((4, 8, 16)); R = area(st, size, stretch, rnd, [HOMESIX] + [x for x in range(840) if x not in st])
        t = time.time(); new = rering_ends(st, R, (at(j, k2), at(i, k)), 840 - m, rnd, f'e{seed}', lim); z = log.setdefault((840 - m, size, 'yes' if new else 'no' if new is None else 'late'), [0, 0.]); z[0] += 1; z[1] += time.time() - t
        if not new: continue
        assert len(new) == m; found.append(n)
        if not os.path.exists(f'{out}/{n}.cover'): open(f'{out}/{n}.cover.{seed}.new', 'w').write(' '.join(f'{a}:{v}:{c}' for x, (a, v, c) in sorted(new.items()))); os.rename(f'{out}/{n}.cover.{seed}.new', f'{out}/{n}.cover')
    print(seed, 'found', found, {f'{a} {s} {b}': (x, round(y)) for (a, s, b), (x, y) in sorted(log.items())}, flush=True)
