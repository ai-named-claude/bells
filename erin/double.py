"""double.py KINDS : every row exactly twice (10080), plain and bob only.
Take a weak solution A and the same set of starts with other calls (exchanges, Q-sets turned). Together they are a graph in which every start has two ways in and two ways out. If it is connected, Euler's walk gives one single round block with every row twice; no parity stands in the way.
For each kind: is the graph of all possible calls connected? Which block sizes have the settings with the fewest blocks? For the connected ones a walk is built and rung row by row."""
import itertools, sys, random, collections
def ev(p): return sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
S = [''.join(p) for p in itertools.permutations('1234567') if ev(p)]; plain = lambda s: s[2]+s[0]+s[4]+s[1]+s[6]+s[3]+s[5]; bob = lambda s: s[2]+s[0]+s[4]+s[1]+s[3]+s[5]+s[6]
prdb = {bob(s): s for s in S}; seen = set(); RL = []
for s in S:
    if s in seen: continue
    o = [s]
    while len(o) < 3: o.append(prdb[plain(o[-1])])
    seen |= set(o); RL.append(o)
def options(A):
    """per ring: the list of possible {start: (next, call)}"""
    out = []
    for o in RL:
        j = [x for x in range(3) if o[x] in A]
        if not j: continue
        f = [plain(x) for x in o]; b = {x for x in range(3) if f[x] in A}
        w = [w for w in itertools.product('pb', repeat=len(j)) if {x if c == 'p' else (x - 1) % 3 for x, c in zip(j, w)} == b and (len(j) < 3 or len(set(w)) == 1)]
        assert w; out.append([{o[x]: ((plain if c == 'p' else bob)(o[x]), c) for x, c in zip(j, y)} for y in w])
    return out
def loops(to):
    seen = set(); L = []
    for s in to:
        if s in seen: continue
        n = 0
        while s not in seen: seen.add(s); s = to[s][0]; n += 1
        L.append(n)
    return sorted(L)
def rows(s):
    R = [s]
    for p in ((1, 4, 6), (2, 4, 6), (1, 4, 6), (2, 4, 6), (1, 4, 6)):
        l = list(R[-1])
        for i in p: l[i - 1], l[i] = l[i], l[i - 1]
        R.append(''.join(l))
    return R
if __name__ == '__main__':
    for k, l in enumerate(open(sys.argv[1]), 1):
        A = set(l.split()); op = options(A); assert len(A) == 840
        # connected?
        g = collections.defaultdict(set)
        for o in op:
            for d in o:
                for s, (t, c) in d.items(): g[s].add(t); g[t].add(s)
        comp = 0; seen = set()
        for s in A:
            if s in seen: continue
            comp += 1; st = [s]; seen.add(s)
            while st:
                for t in g[st.pop()]:
                    if t not in seen: seen.add(t); st.append(t)
        free = sum(len(o) > 1 for o in op); print('kind', k, 'free joints', free, 'pieces', comp, end='')
        if comp > 1: print(); continue
        # best settings by random descent
        rnd = random.Random(1); best = collections.Counter(); bn = 99
        fr = [i for i, o in enumerate(op) if len(o) > 1]
        for t in range(40):
            ch = [rnd.randrange(len(o)) for o in op]; mk = lambda: {s: v for o, c in zip(op, ch) for s, v in o[c].items()}; cur = loops(mk()); stay = 0
            while stay < 3 * len(fr):
                i = rnd.choice(fr); old = ch[i]; ch[i] = (old + 1) % len(op[i]); new = loops(mk())
                if len(new) <= len(cur): stay = 0 if len(new) < len(cur) else stay + 1; cur = new
                else: ch[i] = old; stay += 1
            if len(cur) < bn: bn = len(cur); best.clear()
            if len(cur) == bn: best[tuple(cur)] += 1
        print('  fewest blocks found', bn, 'sizes', best.most_common(4))
        # Euler: first setting + second setting (all options 0, all options 1)
        out = collections.defaultdict(list)
        for o in op:
            for d in (o[0], o[-1]):
                for s, v in d.items(): out[s].append(v)
        s0 = min(A); st = [(s0, '')]; walk = []
        while st:
            s, c = st[-1]
            if out[s]: st.append(out[s].pop())
            else: walk.append(st.pop())
        walk.reverse(); calls = ''.join(c for _, c in walk[1:]); assert walk[0][0] == walk[-1][0] == s0 and len(calls) == 1680
        # ring it from the calls alone
        s = s0; cnt = collections.Counter()
        for c in calls:
            for r in rows(s): cnt[r] += 1
            s = (plain if c == 'p' else bob)(s)
        print('   10080 rung from its calls: back at the start', s == s0, 'different rows', len(cnt), 'each', set(cnt.values()), 'bobs', calls.count('b'))
