"""Full sets of round blocks of Erin Triples with plains and bobs, as a formula, without assuming a table of counts.
A six start abcdefg is an even order of the bells. For each back four (d,e,f,g) exactly one of the three even starts is chosen; then every row occurs once.
After abcdefg comes caebgdf (plain) or caebdfg (bob); caebfgd is forbidden. For each front four (c,a,e,b): as many chosen starts lead there as begin there,
and if it is one, it isn't the forbidden pair. (With two or three there is always a way to match them.)
ten.py list                     the kinds of sets of ten pairings, up to even renamings of the six bells, and what they omit
ten.py cnf K FILE               the formula for kind K: with bell 7 in sixths at the six starts exactly these ten pairings occur
ten.py check K ANSWER           reads the solver's answer, checks everything from the rows and says which table it is"""
import sys, itertools
def even(p): return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p))) % 2 == 0
STARTS = [p for p in itertools.permutations(range(1, 8)) if even(p)]; NUM = {p: i + 1 for i, p in enumerate(STARTS)}; assert len(STARTS) == 2520
def after(p):
    a, b, c, d, e, f, g = p; return (c, a, e, b, g, d, f), (c, a, e, b, d, f, g), (c, a, e, b, f, g, d)      # plain, bob, forbidden
def pairing(p): a, b, c, d, e, f, g = p; return tuple(sorted((tuple(sorted((a, c))), tuple(sorted((b, d))), tuple(sorted((e, g))))))
SIX = range(1, 7)
PAIRINGS = sorted({tuple(sorted((tuple(sorted(q[:2])), tuple(sorted(q[2:4])), tuple(sorted(q[4:]))))) for q in itertools.permutations(SIX)}); assert len(PAIRINGS) == 15
PAIRS = list(itertools.combinations(SIX, 2))
SYSTEMS = [m for m in itertools.combinations(PAIRINGS, 5) if len({d for s in m for d in s}) == 15]; assert len(SYSTEMS) == 6
def rename(r, m): return tuple(sorted(tuple(sorted(tuple(sorted(r[x - 1] for x in d)) for d in s)) for s in m))
EVEN6 = [r for r in itertools.permutations(SIX) if even(r)]
def kinds(size=5):
    "sets of omitted pairings, one of each kind; every pair of bells must still occur in one of the others"
    todo = {m for m in itertools.combinations(PAIRINGS, size) if all(any(d in s for s in PAIRINGS if s not in m) for d in PAIRS)}; out = []; n = len(todo)
    while todo:
        m = min(todo); o = {rename(r, m) for r in EVEN6}; assert o <= todo; todo -= o; out.append((m, len(o)))
    assert sum(k for _, k in out) == n; return out
def text(m): return ' | '.join(' '.join(f'{a}{b}' for a, b in s) for s in m)
MEMO = {}
def short(bad):
    """all shortest clauses that follow from the rule at one front four, so that the solver sees every consequence at once.
    Six places: three possible starts that lead here, three that begin here; bad[i] is the forbidden goal of the i-th. Returns [(places, values)]"""
    if bad in MEMO: return MEMO[bad]
    ok = [b for b in itertools.product((0, 1), repeat=6) if sum(b[:3]) == sum(b[3:]) and not (sum(b[:3]) == 1 and b[3 + bad[b.index(1)]])]
    assert len(ok) == 17; out = []
    for n in range(1, 7):
        for I in itertools.combinations(range(6), n):
            for B in itertools.product((0, 1), repeat=n):
                if any(all(b[i] != x for i, x in zip(I, B)) for b in ok): continue
                c = dict(zip(I, B))
                if not any(set(zip(J, E)) <= set(c.items()) for J, E in out): out.append((I, B))
    assert all((b in ok) == all(any(b[i] == x for i, x in zip(I, B)) for I, B in out) for b in itertools.product((0, 1), repeat=6))
    MEMO[bad] = out; return out
def base():
    C = []; back = {}; src = {}; dst = {}
    for p in STARTS:
        back.setdefault(p[3:], []).append(NUM[p]); dst.setdefault(p[:4], []).append(p); src.setdefault(after(p)[0][:4], []).append(p)
    assert len(back) == len(src) == len(dst) == 840
    for v in back.values(): assert len(v) == 3; C.append(v[:]); C += [[-a, -b] for a, b in itertools.combinations(v, 2)]
    for w in src:
        S, D = src[w], dst[w]; assert len(S) == len(D) == 3; v = [NUM[p] for p in S] + [NUM[p] for p in D]
        assert all(after(p)[2] in D for p in S)
        C += [[x if b else -x for x, b in zip((v[i] for i in I), B)] for I, B in short(tuple(D.index(after(p)[2]) for p in S))]
    return C
def rows7(): return [p for p in STARTS if p[5] == 7]
def formula(omit, all_there=True):
    C = base(); by = {s: [] for s in PAIRINGS}
    for p in rows7(): by[pairing(p)].append(NUM[p])
    assert all(len(v) == 24 for v in by.values())
    for s in PAIRINGS:
        if s in omit: C += [[-x] for x in by[s]]
        elif all_there: C.append(by[s])
    return C
def write(C, f):
    with open(f, 'w') as h: h.write(f'p cnf 2520 {len(C)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in C))
def read(f):
    t = open(f).read()
    if 's UNSATISFIABLE' in t: return None
    if 's SATISFIABLE' not in t: return False
    on = {int(a) for l in t.splitlines() if l.startswith('v') for a in l[1:].split() if int(a) > 0}; return [p for p in STARTS if NUM[p] in on]
def last(p):
    "the last row of a six, before the call: the changes 3.1.3.1.3 rung one after the other"
    r = list(p)
    for c in (3, 1, 3, 1, 3):
        for i in ((0, 3, 5) if c == 3 else (1, 3, 5)): r[i], r[i + 1] = r[i + 1], r[i]
    return tuple(r)
def ring(S):
    "checks a set of 840 starts from the rows: every row once, and calls at each joint; the lengths of round blocks for one way to call"
    S = set(S); assert len(S) == 840; rows = set()
    for p in S:
        r = list(p); rows.add(tuple(r))
        for c in (3, 1, 3, 1, 3):
            i = 0; q = r[:]
            for i in ((0, 3, 5) if c == 3 else (1, 3, 5)): q[i], q[i + 1] = r[i + 1], r[i]
            r = q; rows.add(tuple(r))
        a, b, e = after(p); z = tuple(r); assert z == last(p)
        pl = list(z); bo = list(z)
        for i in (0, 2, 4): pl[i], pl[i + 1] = z[i + 1], z[i]
        for i in (0, 2, 5): bo[i], bo[i + 1] = z[i + 1], z[i]
        assert tuple(pl) == a and tuple(bo) == b, (p, z, a, b)
    assert len(rows) == 5040
    into = {}; go = {}
    def place(p, seen):
        for q in after(p)[:2]:
            if q in S and q not in seen:
                seen.add(q)
                if q not in into or place(into[q], seen): into[q] = p; return True
        return False
    for p in S: assert place(p, set()), 'a joint has no call'
    go = {p: q for q, p in into.items()}; assert len(go) == 840; left = set(S); L = []
    while left:
        p = q = min(left); n = 0
        while q in left: left.remove(q); q = go[q]; n += 6
        L.append(n)
    return sorted(L, reverse=True)
def table(S):
    t = dict.fromkeys(itertools.permutations(range(7), 4), 0)
    for p in S: t[tuple(x - 1 for x in p[:4])] += 1
    return t
def which(S, tables):
    "the table among the 34, up to even renamings, read from either end"
    out = []
    for end in ('start', 'before call'):
        if end == 'start': R = S
        else:      # the rows before the calls, read backwards: the starts of the same blocks rung the other way
            R = [last(p) for p in S]
        t = table(R); sig = sorted(t.values())
        for k, u in tables.items():
            if sorted(u.values()) != sig: continue
            for r in itertools.permutations(range(7)):
                if all(t[r[a], r[b], r[c], r[d]] == x for (a, b, c, d), x in u.items()): out.append((k, end)); break
    return out
if __name__ == '__main__':
    K = kinds()
    if sys.argv[1] == 'list':
        for i, (m, n) in enumerate(K): print(i, n, 'a pentagon system' if m in SYSTEMS else '', 'systems wholly among the ten:', sum(not set(s) & set(m) for s in SYSTEMS), '| omits', text(m))
    elif sys.argv[1] == 'cnf': write(formula(K[int(sys.argv[2])][0]), sys.argv[3])
    else:
        S = read(sys.argv[3])
        if not S: print(sys.argv[2], 'NONE' if S is None else 'no answer'); sys.exit()
        print(sys.argv[2], 'FOUND', 'blocks', ring(S), 'pairings', len({pairing(p) for p in S if p[5] == 7}))
