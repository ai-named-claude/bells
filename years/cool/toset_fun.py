"""toset_fun.py : toset.py as a class, for better.py: a touch as ring.py reads it -> its set (line), the way of its six of rounds (way), how many sixes it leaves out (out)"""
import sys
from flat import change, IN
class Sets:
    def __init__(me, sysf):
        f = open(sysf); nq, nf, ne, ng = map(int, f.readline().split()); W = [tuple(map(int, f.readline().split())) for _ in range(nf)]; f = f.read().split('\n')[ne:]; NO = {}; first = {}; six = {}; out = {}
        for i in range(10080): r, k = f[i].split(); NO[r, int(k)] = i
        way = {}
        for i, w in enumerate(W):
            first.setdefault(w[0], i); way[frozenset(w[1:3]) if w[1] >= 0 else ('out', w[0])] = i
        def end(r, k): return NO[r, int(k)]
        me.end, me.memo = end, {}
        me.W, me.way_, me.first, me.f, me.out_, me.nq = W, way, first, f, out, nq
    def cut(me, l):
        if l in me.memo: return me.memo[l]
        W, way, first, f, out, nq, end = me.W, me.way_, me.first, me.f, me.out_, me.nq, me.end
        n, k, a, calls = l.split(); n, quick, a = int(n), k == '1', int(a); st = [None] * nq; r = '1234567'; six_ = IN['q' if quick else 's']
        for c in six_[a:]: r = change(r, c)
        begin = end(r, quick); r_left = n - (5 - a)
        for i, c in enumerate(calls):
            r = change(r, {'p': '7', 'b': '5', 's': '567'}[c]); quick = not quick; e = end(r, quick); r_left -= 1
            if i == len(calls) - 1: break
            for x in IN['q' if quick else 's']: r = change(r, x)
            r_left -= 5; w = way[frozenset((e, end(r, quick)))]; assert st[W[w][0]] is None; st[W[w][0]] = w - first[W[w][0]]
        x = r
        for t in IN['q' if quick else 's'][:r_left]: x = change(x, t)
        assert x == '1234567' and 0 <= r_left < 6, (n, x, r_left); h = {begin, e}
        if len(h) == 1: h = {begin, 10080 if f[10080].split()[1] == str(int(quick)) else 10081}
        w = way[frozenset(h)]; assert W[w][0] == 0; st[0] = w - first[0]
        for q in range(nq):
            if st[q] is None: st[q] = way['out', q] - first[q]
        assert sum(W[first[q] + st[q]][3] for q in range(nq)) == n, n
        me.memo[l] = st; return st
    def line(me, l): return f"{l.split()[0]} 0 " + ' '.join(map(str, me.cut(l)))
    def way(me, l): return me.cut(l)[0]
    def out(me, l): st = me.cut(l); return sum(me.W[me.first[q] + st[q]][1] < 0 for q in range(1, me.nq))
    def stay(me, l): st = me.cut(l); return ','.join(str(q) for q in range(1, me.nq) if me.W[me.first[q] + st[q]][1] < 0)
