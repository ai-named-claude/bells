"""ring9.py PLAN OUT : rings the plan of glue.py on nine bells: writes the changes (one line, bit k-1 = swap k) to OUT. check9.py knows only that file."""
import sys, ast
from join9 import JOINS
from glue import extent, special, stretches
from stretch import step
def ring(plan, D=5):
    P = ast.literal_eval(open(plan).read()); E, ech = extent(); B = special(P['line']); sp = (7, 8)
    Es = stretches(E, ech); S = []                                   # the special course: stretch number -> (block, place), as in glue.py
    for k, b in enumerate(B): S += [(k, i) for i in stretches([x for x, m in b], [m for x, m in b])]
    course = {}                                                       # (course, block) -> rows on seven bells, changes
    for q, m in P['names'].items():
        assert sorted(m+q) == list(range(9))
        if q == sp:
            for k, b in enumerate(B): course[q, k] = ([tuple(m[c] for c in x) for x, u in b], [u for x, u in b])
        else: course[q, 0] = ([tuple(m[c] for c in x) for x in E], ech)
    assert len(P['names']) == 36
    place = lambda q, i: ((q, S[i][0]), S[i][1]) if q == sp else ((q, 0), Es[i])
    entry = {}                                                        # (block, place of the entry) -> way
    leave = {}                                                        # row at which a way ends -> (block, place after the stretch)
    for front, beta, d, kind in P['joins']:
        for f, five, js, zf, zfive in JOINS[kind]:
            q = tuple(sorted(beta[x] for x in five[3:])); b, i = place(q, d[q]); assert course[b][0][i] == front+tuple(beta[x] for x in five[:3])
            z = tuple(sorted(beta[x] for x in zfive[3:])); b2, i2 = place(z, d[z]); rows, ch = course[b2]; n = len(rows)
            start = front+tuple(beta[x] for x in five); r = start
            for m in js: r = tuple(step9(r, m))
            assert r[:7] == rows[(i2+23) % n] and set(r[7:]) == set(z); assert (b, i) not in entry; entry[b, i] = (start, js, r, (b2, (i2+23) % n))
    out = []; b = next(k for k in course if k[0] != sp); i = (Es[0]+100) % 5040; assert all(not (Es[0] <= i-24*0 < 0) for _ in (0,))
    r0 = r = course[b][0][i]+b[0]; first = (b, i); done = 0
    def go(m):
        nonlocal r; out.append(m); r = step9(r, m)
    while True:
        if (b, i) in entry:
            start, js, end, nxt = entry[b, i]; assert r == start, (r, start)
            for m in js: go(m)
            assert r == end; b, i = nxt
        else: go(128)                                                 # the other order of the last two
        rows, ch = course[b]; n = len(rows); m = ch[i]; i = (i+1) % n; assert r[:7] == rows[(i-1) % n]
        # which order next: a way begins with its own, the start of the tour with r0's, otherwise free (without swap 8)
        t = step9(r, m); want = entry[b, i][0] if (b, i) in entry else r0 if (b, i) == first else t
        if t != want: m |= 128; t = step9(r, m); assert t == want, (t, want)
        go(m)
        if (b, i) == first: break
    return out
def step9(r, m):
    l = list(r)
    for k in range(8):
        if m >> k & 1: l[k], l[k+1] = l[k+1], l[k]
    return tuple(l)
if __name__ == '__main__':
    o = ring(sys.argv[1]); open(sys.argv[2], 'w').write(' '.join(map(str, o))+'\n'); print(len(o), 'changes written')
