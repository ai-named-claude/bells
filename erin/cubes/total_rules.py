"""total_rules.py [KINDS] : complete sets of sixes that keep all 60 even symmetries of a tournament schedule for six bells (five rounds, each pair once; "total"), the seventh bell standing apart. Erin Triples, plain and bob.
The 840 sixes fall into 14 classes, so there are 3^14 candidates; found by going through the classes with the ring conditions. For each one that fits: number of round blocks with all full rings plain, and a search for a short rule:
  opp(a,b;c) = the opponent of c in the round in which a and b meet (a, b, c among the six bells).
  a rule = a list of looks (i,j;k), places 4 to 7: the first look whose answer is in front names the bell that goes back; if none helps, bell 7 goes back."""
import itertools, sys, collections
def ev(p): return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p))) % 2 == 0
S = [''.join(p) for p in itertools.permutations('1234567') if ev(p)]; plain = lambda s: s[2]+s[0]+s[4]+s[1]+s[6]+s[3]+s[5]; bob = lambda s: s[2]+s[0]+s[4]+s[1]+s[3]+s[5]+s[6]
# the six schedules: sets of five disjoint perfect pairings covering all 15 pairs
pairs = [frozenset(p) for p in itertools.combinations('123456', 2)]
pairings = [frozenset(q) for q in itertools.combinations(pairs, 3) if len(frozenset().union(*q)) == 6]
totals = [t for t in itertools.combinations(pairings, 5) if len(frozenset().union(*t)) == 15]; assert len(pairings) == 15 and len(totals) == 6
T = totals[0]; rnd = {p: i for i, r in enumerate(T) for p in r}; opp1 = {(i, x): next(iter(p - {x})) for i, r in enumerate(T) for p in r for x in p}
def opp(a, b, c): return None if '7' in (a, b, c) else opp1[(rnd[frozenset((a, b))], c)]
G = []
for p in itertools.permutations('123456'):
    if ev(p):
        t = str.maketrans('123456', ''.join(p))
        if all(rnd[frozenset(x.translate(t) for x in a)] == rnd[frozenset(x.translate(t) for x in b)] for r in T for a, b in itertools.combinations(r, 2)): G.append(t)
assert len(G) == 60
orb = {}; reps = []
for s in S:
    if s not in orb:
        for t in G: orb[s.translate(t)] = len(reps)
        reps.append(s)
six = lambda s: (s[3:]); byc = collections.defaultdict(set)
for s in S: byc[six(s)].add(orb[s])
classes = sorted({frozenset(v) for v in byc.values()}, key=sorted); print(len(reps), 'classes of starts,', len(classes), 'classes of sixes')
# rings: walk plain, bob backwards
prdb = {bob(s): s for s in S}; seen = set(); rings = set()
for s in S:
    if s in seen: continue
    o = [s]; f = [plain(s)]
    while True:
        n = prdb[f[-1]]
        if n == o[0]: break
        o.append(n); f.append(plain(n))
    seen |= set(o); assert len(o) == 3; rings.add((tuple(orb[x] for x in o), tuple(orb[x] for x in f)))
print(len(rings), 'classes of joints')
def fits(ins, o, f):
    a = [x in ins for x in o]; b = [x in ins for x in f]
    if sum(a) != sum(b): return False
    # o[j] -> f[j] plain, f[j-1] bob
    return any(all(b[j if c == 'p' else j - 1] for j, c in zip([j for j in range(3) if a[j]], w)) and len({(j if c == 'p' else (j - 1) % 3) for j, c in zip([j for j in range(3) if a[j]], w)}) == sum(a) for w in itertools.product('pb', repeat=sum(a)))
sols = [frozenset(ch) for ch in itertools.product(*[sorted(c) for c in classes]) if True] if 3 ** len(classes) < 1e5 else None
if sols is None:
    sols = []; order = list(classes)
    def go(i, ins, out):
        for o, f in rings:
            if all(x in ins or x in out for x in o + f) and not fits(ins, o, f): return
        if i == len(order): sols.append(frozenset(ins)); return
        for x in order[i]: go(i + 1, ins | {x}, out | (order[i] - {x}))
    go(0, frozenset(), frozenset())
sols = [q for q in sols if all(fits(q, o, f) for o, f in rings)]; print(len(sols), 'sets fit')
def ringlist():
    seen = set(); out = []
    for s in S:
        if s in seen: continue
        o = [s]
        while len(o) < 3: o.append(prdb[plain(o[-1])])
        assert prdb[plain(o[-1])] == s; seen |= set(o); out.append(o)
    return out
RL = ringlist()
def blocks(q, full='p'):
    A = {s for s in S if orb[s] in q}; to = {}
    for o in RL:
        j = [x for x in range(3) if o[x] in A]; f = [plain(x) for x in o]; b = {x for x in range(3) if f[x] in A}   # bob leads from o[x] to f[x-1]
        w = next(w for w in ([full * 3] if len(j) == 3 else itertools.product('pb', repeat=len(j))) if {x if c == 'p' else (x - 1) % 3 for x, c in zip(j, w)} == b)
        for x, c in zip(j, w): to[o[x]] = (plain if c == 'p' else bob)(o[x]), c
    assert len(set(v[0] for v in to.values())) == 840; seen = set(); L = []
    for s in sorted(A):
        if s in seen: continue
        t = s; k = ''
        while t not in seen: seen.add(t); t, c = to[t]; k += c
        assert t == s; L.append(k)
    return A, L
looks = [(i, j, k) for i, j in itertools.combinations(range(3, 7), 2) for k in range(3, 7) if k not in (i, j)]
val = {r: [opp(r[i], r[j], r[k]) for i, j, k in looks] for r in reps}
want = {frozenset(orb[s] for s in ()): None}
def rulesets(maxlen):
    out = collections.defaultdict(list)
    for n in range(1, maxlen + 1):
        for w in itertools.permutations(range(12), n):
            ins = set()
            for r in reps:
                b = next((val[r][x] for x in w if val[r][x] and val[r][x] in r[:3]), '7')
                if b not in r[:3]: ins = None; break
                if r[1] == b: ins.add(orb[r])
            if ins is not None and frozenset(ins) in SO: out[frozenset(ins)].append(w)
    return out
SO = set(sols); R = rulesets(4); show = lambda w: ', '.join('(%d,%d;%d)' % tuple(x + 1 for x in looks[y]) for y in w)
K = {}
for q in sols:
    A, L = blocks(q); c = collections.Counter((len(k), min(k[i:] + k[:i] for i in range(len(k)))) for k in L); num = {}
    print('set', sorted(q), len(L), 'blocks', [(n, k if len(k) < 31 else k[:28] + '..', m) for (n, k), m in sorted(c.items())]); r = R.get(q, []); print('   rules:', len(r), '; '.join(show(w) for w in sorted(r, key=len)[:3]))
if '-t' in sys.argv:
    for q in sols:
        print('---', sorted(q))
        for x in sorted(q, key=lambda x: (reps[x].index('7'), x)):
            r = reps[x]; r = r if '7' not in r[:3] else r; g = r[1]; print(r, 'back:', '7' if g == '7' else ' '.join('(%d,%d;%d)' % tuple(y + 1 for y in l) for l, v in zip(looks, val[r]) if v == g), '| other looks in front:', ' '.join('(%d,%d;%d)=%s' % (*[y + 1 for y in l], v) for l, v in zip(looks, val[r]) if v and v in r[:3] and v != g))
