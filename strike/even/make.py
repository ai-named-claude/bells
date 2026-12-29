"""make.py EXTENT8 LAST OUT : the plan for ringing, from a real extent on eight bells up to LAST (10, 12 or 14). Writes OUT (text, for ring_even.cpp).
The extent on eight bells may be read backwards and from either end. It has fewer runs than symbols, so that here one run may serve two joins at different quiet places (never the same or neighbouring groups)."""
import sys, itertools
from plan import *
import runs
def eight(f):
    R = runs.rows(runs.load(f)); assert len(R) == len(set(R)) == 40320; best = []
    for back in (False, True):
        for mirror in (False, True):
            Q = R[::-1] if back else R; Q = [x[::-1] for x in Q] if mirror else Q; A = [x for x in runs.runs(Q) if x[1] == 1]; B = [x for x in runs.runs([x[::-1] for x in Q])]
            if A and B: best.append((len(A), Q, A, B, (back, mirror)))
    assert best, 'no runs at both ends'; return max(best, key=lambda x: x[0])
def assign(s):
    """backtracking: for each join a run, a quiet position and three groups"""
    cand = []
    for tri, sym in s.joins:
        y, = set(sym.values()); cand.append([(i, p, t) for i, r in s.sites.items() for p, ts in QUIET.items() for t in ts if r[-4:][p] == y])
    order = sorted(range(len(cand)), key=lambda k: len(cand[k])); use = {q: ([(s.X0, None)] if max(q) < 6 else []) for q in s.mu}; got = {}
    def free(q, i, t): return all(j != i or (u is not None and abs(u-t) >= 4) for j, u in use[q])          # groups t..t+2 and u..u+2 with at least one between
    def go(k):
        if k == len(order): return True
        j = order[k]; qs = list(s.joins[j][1])
        for i, p, t in cand[j]:
            if all(free(q, i, t) for q in qs):
                for q in qs: use[q].append((i, t))
                got[j] = (i, p, t)
                if go(k+1): return True
                for q in qs: use[q].pop()
        return False
    if not go(0): return None
    return [(s.joins[j][0], {q: got[j][0] for q in s.joins[j][1]}, got[j][2]) for j in range(len(s.joins))]
def write(o, s, at):
    n = s.n; print('LEVEL', s.N, file=o); cid = {q: i for i, q in enumerate(sorted(s.mu, key=sorted))}; ids = sorted(s.sites, key=str); sid = {i: k for k, i in enumerate(ids)}
    print('SITES', len(ids), file=o)
    for i in ids: print(*s.sites[i], file=o)
    print('COURSES', len(cid), file=o)
    for q in cid: print(*sorted(q), *s.mu[q], file=o)
    print('GADGET', sid[s.X0], len(s.g.ways), file=o)
    for q, (a, js, z) in s.g.ways.items(): print(cid[q], cid[F(z[4:])], *a, len(js), *js, file=o)
    print('JOINS', len(at), file=o)
    for (a, b, c), idq, t in at: print(t, a, b, c, *(f'{cid[F(p)]} {sid[idq[F(p)]]}' for p in ((a, b), (b, c), (a, c))), file=o)
if __name__ == '__main__':
    f, last, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; even, odd = Gadget('gadget-one.txt'), Gadget('gadget-two.txt')
    k, Q, A, B, how = eight(f); print(f, 'read', 'backwards' if how[0] else 'forwards', 'mirrored' if how[1] else 'as it stands', len(A), 'runs at the active end,', len(B), 'at the other')
    sites = {i: tuple(Q[x[0]]) for i, x in enumerate(A)}; s = None
    for i, r in sites.items(): assert tuple(r[-4:]) == A[i][3]
    for d in (1, -1):
        for b in B:
            if b[1] != d or s: continue
            row = tuple(Q[b[0]][::-1]) if d == 1 else None
            if row is None: continue                                                            # a run that goes the other way in time: not needed so far
            for X0 in sites:
                if row[4+POS] in sites[X0][-4:]: continue
                t = Step(8, sites, row, X0, even); at = assign(t)
                if at: s = t; print('gadget at run', X0, 'other end: run at row', b[0]); break
    assert s, 'no assignment'
    with open(out, 'w') as o:
        print('EIGHT', len(Q), file=o)
        for r in Q: print(*r, file=o)
        write(o, s, at); st, X = s.result(); n = 10
        while n < last:
            s = Step(gadget=odd if (n+2) % 4 == 0 else even, **{k: v for k, v in st.items() if k != 'special'}, special=st.get('special') if (n+2) % 4 == 0 else None); at = s.place(X); need = {i for _, q, _ in at for i in q.values()} | {s.X0}; s.sites = {i: r for i, r in s.sites.items() if i in need}; write(o, s, at); st, X = s.result(); n += 2
    print('written up to', n, 'bells')
