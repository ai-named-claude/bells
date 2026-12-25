"""saddleton10080.py KINDS : rings Philip Saddleton's 10,080 of Erin Triples, bobs only (posted on ringing-theory by Philip Earis, 13 August 2005, rung that day), from the printed calls, and asks how it is built. Compared with the 60 known kinds of weak solutions."""
import collections, itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from double import plain, bob, rows, RL, options, loops, ev, S
C = {'a': ('2 4 5 8 10 11 12', 12), 'b': ('1 6 8 9 12', 12), 'c': ('2 4 5 6 7 9', 9), 'd': ('2 4 5 6 7', 8), 'e': ('3 4 5 6 8', 8), 'f': ('5 6 8', 9), 'g': ('1 3 4 5 6 8', 9), 'h': ('1 4 5 7 12', 12), 'j': ('1 2 3 5 8 9 11', 12), 'k': ('1 2 3', 5)}
W = {x: ''.join('b' if str(i) in p.split() else 'p' for i in range(1, n + 1)) for x, (p, n) in C.items()}
X, Y = 'abcdec', 'abfgghjgghk'; ends = {'a': '4561732', 'b': '1365247', 'c': '6243517', 'd': '1435267', 'e': '6251437'}
def ring(calls, s):
    path = [s]
    for c in calls: path.append((plain if c == 'p' else bob)(path[-1]))
    return path
# where in a six do the printed rows stand? tried: all six places
for off in range(6):
    s0 = next(s for s in map(''.join, itertools.permutations('1234567')) if rows(s)[off] == '1234567')
    p = [s0]; ok = 0
    for x in 'abcde':
        p.append(ring(W[x], p[-1])[-1]); ok += rows(p[-1])[off] == ends[x]
    if ok: print('printed rows are row', off, 'of a six:', ok, 'of 5 course ends right'); OFF, START = off, s0
def rung(blocks): return ''.join(W[x] for x in blocks)
A = rung(X + Y) * 5; B = rung(Y + X) * 5; p = ring(A + B, START); half = [p[:len(A)], p[len(A):-1]]
print('sixes', len(A), len(B), 'ends right:', p[len(A)] == START, p[-1] == START); num = collections.Counter(r for s in p[:-1] for r in rows(s)); print('rows', len(num), 'each', set(num.values()), 'bobs', (A + B).count('b'))
for n, h in zip('AB', half): c = collections.Counter(h); print('half', n, 'different starts', len(c), 'how often', collections.Counter(c.values()), 'sixes covered', len({s[3:] for s in c}))
if not ev(START): F = str.maketrans('12', '21'); p = [x.translate(F) for x in p]; half = [[x.translate(F) for x in h] for h in half]   # odd starts: exchange two bells, then it is comparable
c = collections.Counter(p[:-1]); print('all: different starts', len(c), collections.Counter(c.values())); print('starts per six:', collections.Counter(len({t for t in c if t[3:] == z}) for z in {s[3:] for s in c}))
a, b = map(collections.Counter, half); both = set(a) & set(b); print('in both halves', len(both), 'only in A', len(set(a) - both), 'only in B', len(set(b) - both), '| in A twice', sum(v == 2 for v in a.values()), 'in B twice', sum(v == 2 for v in b.values()))
if len(c) == 840:
    op = options(set(c)); print('its set of starts is a weak solution; free joints', sum(len(o) > 1 for o in op))
    sys.path.insert(0, '.'); num2 = sorted(sum(x in c for x in o) for o in RL); print('numbers', collections.Counter(num2))
    for k, l in enumerate(open(sys.argv[1]), 1):
        K = l.split()
        if collections.Counter(sorted(sum(x in K for x in o) for o in RL) if 0 else [sum(x in SK for x in o) for SK in [set(K)] for o in RL]) != collections.Counter(num2): continue
        SK = set(K); hit = 0; t0 = sorted(c)[0]
        for q in itertools.permutations('1234567'):
            if ev(q):
                T = str.maketrans('1234567', ''.join(q))
                if t0.translate(T) in SK and all(x.translate(T) in SK for x in c): hit += 1
        print('same numbers as kind', k, '; relabellings that turn it into the stored set:', hit)
# is it kind 6 itself? numbers joint by joint, up to relabelling (even) and reading backwards (odd); exchanges do not change numbers
K = set(open(sys.argv[1]).read().split('\n')[5].split()); idx = {x: i for i, o in enumerate(RL) for x in o}; fidx = {plain(x): i for i, o in enumerate(RL) for x in o}; nk = [sum(x in K for x in o) for o in RL]; nc = [sum(x in c for x in o) for o in RL]
hits = 0
for q in itertools.permutations('1234567'):
    if ev(q): T = str.maketrans('1234567', ''.join(q)); hits += all(nk[idx[o[0].translate(T)]] == n for o, n in zip(RL, nc))
print('relabellings that turn its numbers into those of kind 6:', hits)
# all settings of the free joints that keep the five-part end: blocks
g = next(iter([None])); P5 = None
for q in itertools.permutations('1234567'):
    if ev(q) and q != tuple('1234567'):
        T = str.maketrans('1234567', ''.join(q))
        if all(x.translate(T) in c for x in list(c)[:60]) and all(x.translate(T) in c for x in c):
            o5 = '1234567'; n5 = 0
            while True:
                o5 = o5.translate(T); n5 += 1
                if o5 == '1234567': break
            if n5 == 5: P5 = T; break
fr = [i for i, o in enumerate(op) if len(o) > 1]; rep = {frozenset(o[0]): i for i, o in enumerate(op)}; orb = {}; reps = []
for i in fr:
    if i in orb: continue
    k = len(reps); reps.append(i); j = i
    while j not in orb: orb[j] = k; j = rep[frozenset(x.translate(P5) for x in op[j][0])]
print('five-part end found; free joints in', len(reps), 'classes')
oA, oB = set(a) - both, set(b) - both; T0 = str.maketrans('12', '21'); onlyA = {x if ev(x) else x.translate(T0) for x in oA}; onlyB = {x if ev(x) else x.translate(T0) for x in oB}
seen = collections.Counter()
for bits in itertools.product((0, 1), repeat=len(reps)):
    to = {}
    for i, o in enumerate(op): to.update(o[bits[orb[i]] if i in orb else 0])
    L = []; left = set(to)
    while left:
        s = min(left); blk = []
        while s in left: left.discard(s); blk.append(s); s = to[s][0]
        L.append(blk)
    if len(L) <= 4: seen[tuple(sorted(map(len, L)))] += 1
    if len(L) == 2:
        sm = set(min(L, key=len)); print('two blocks', sorted(map(len, L)), 'free joints plain/bobbed:', bits, '| the small block = the starts that half A leaves out:', sm == onlyB, ', half B leaves out:', sm == onlyA)
print('settings that keep the five parts, with at most 4 blocks:', dict(seen))
# the Q-sets: called how, the two times?
calls = collections.defaultdict(set)
for s, x in zip(p, A + B): calls[s].add(x)
print('Q-sets by their calls:', collections.Counter(''.join(sorted(set().union(*(calls[s] for s in op[i][0])))) for i in fr))
