"""join.py COVER [SEED] : makes one touch out of rounds that have no six in common. COVER: 'state:call state:call ...' (from back.py). At a junction (the same first four bells in the same order, before a call) up to six sixes
end and as many begin; the calls can pair them in several ways. Each way of pairing is as true as the other. The program changes pairings as long as this joins rounds, and then as long as it saves calls.
The touch is then renamed so that it has the usual start (rounds is the 4th row of a quick six), and rung row by row from its calls alone."""
import sys, random
from itertools import product
from stedman import *
def rounds(st):
    no, k = {}, 0
    for x in st:
        if x in no: continue
        while x not in no: no[x] = k; v, c = st[x]; x = six[nx[v][c]]
        k += 1
    return k
def pairings(outs, ins):
    """all ways to give every six in outs a call so that every state in ins is begun once"""
    res = []
    def rec(i, left, calls):
        if i == len(outs): res.append(tuple(calls)); return
        for c in range(3):
            w = nx[outs[i]][c]
            if w in left: rec(i + 1, left - {w}, calls + [c])
    rec(0, frozenset(ins), []); return res
PRICE = (0, 1, 3)
def join(st, seed=1, steps=60000):
    rnd = random.Random(seed); st = dict(st); J = {}
    for x, (v, c) in st.items(): r = ROWS[v][5]; J.setdefault((r[:4], S[v][1]), []).append(v)
    W = []
    for key in sorted(J):
        outs = J[key]; ins = [nx[v][st[six[v]][1]] for v in outs]; P = pairings(outs, ins)
        if len(P) > 1: W.append((outs, P))
    k = rounds(st); n = 0; first = k
    while W and n < steps:
        n += 1; outs, P = rnd.choice(W); old = tuple(st[six[v]][1] for v in outs); new = rnd.choice(P)
        if new == old: continue
        for v, c in zip(outs, new): st[six[v]] = (v, c)
        q = rounds(st); d = sum(PRICE[c] for c in new) - sum(PRICE[c] for c in old)
        if q < k or (q == k and (d <= 0 or (k > 1 and rnd.random() < .2))): k = q
        else:
            for v, c in zip(outs, old): st[six[v]] = (v, c)
    return st, first, k, len(W)
def as_line(st):
    v0 = min(v for v, c in st.values() if S[v][1] == 1); w, calls = v0, ''
    while True:
        c = st[six[w]][1]; calls += CALLS[c]; w = nx[w][c]
        if w == v0: return f'{6 * len(calls)} 1 3 {calls}'          # the calls do not depend on the names of the bells
def load(f):
    st = {}
    for q in open(f).read().split(): v, c = map(int, q.split(':')); st[six[v]] = (v, c)
    assert all(st[six[nx[v][c]]][0] == nx[v][c] for v, c in st.values()); return st
if __name__ == '__main__':
    one, first, k, w = join(load(sys.argv[1]), int((sys.argv + ['1'])[2]), 25000); print(f'{len(one)} sixes, {first} rounds, {w} junctions with a choice, in the end {k}', file=sys.stderr)
    if k == 1:
        l = as_line(one); n, true, home = ring(l); print(l); print(f'{n} changes, true: {true}, comes round: {home}, {dict((c, l.split()[3].count(c)) for c in "pbs")}', file=sys.stderr)
