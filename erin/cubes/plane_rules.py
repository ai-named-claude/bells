"""plane_rules.py : complete sets of sixes that keep all 168 symmetries of a plane of seven points, for Erin and for Stedman Triples with bobs only. The 840 sixes fall into 5 classes (front bells on a line; or the lonely bell behind in 4, 5, 6, 7), so there are 3^5 and 6^5 candidates. All are tried; for each that fits: the round blocks (calls at full rings: all plain and all bobbed)."""
import collections, itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expect'))
import problem as P
LINES = [frozenset(map(int, w)) for w in ('124', '135', '167', '237', '256', '346', '457')]; third = lambda a, b: next(iter(next(l for l in LINES if a in l and b in l) - {a, b}))
G = [p for p in itertools.permutations(range(1, 8)) if P.even(p) and all(frozenset(p[x - 1] for x in l) in LINES for l in LINES)]; assert len(G) == 168
def study(name, mirror):
    M = P.parse(name); L = LINES
    if mirror: M = dict(M)
    rows = [p for p in itertools.permutations(range(1, 8)) if P.even(p)]; T = len(M['types'])
    w = (2, 1, 3, 4, 5, 6, 7); lines = [frozenset(w[x - 1] for x in l) for l in LINES] if mirror else LINES
    grp = [p for p in itertools.permutations(range(1, 8)) if P.even(p) and all(frozenset(p[x - 1] for x in l) in lines for l in lines)]; assert len(grp) == 168
    act = lambda g, s: (s[0], tuple(g[b - 1] for b in s[1])); states = [(t, r) for t in range(T) for r in rows]; orb = {}; reps = []
    for s in states:
        if s in orb: continue
        for g in grp: orb[act(g, s)] = len(reps)
        reps.append(s)
    suc = {s: [(M['types'][s[0]][c][1], P.move(s[1], M['types'][s[0]][c][0])) for c in ('plain', 'bob')] for s in states}; bybob = {v[1]: s for s, v in suc.items()}
    six = collections.defaultdict(list)
    for k, s in enumerate(reps): six[frozenset(orb[x] for x in states if M['six'](x[1]) == M['six'](s[1]))].append(k)
    classes = [sorted(k) for k in six]; assert len(classes) == 5 and all(len(k) == 3 * T for k in classes), (len(classes), classes)
    rings = set()
    for a in reps:
        b = bybob[suc[a][0]]; c = bybob[suc[b][0]]; rings.add((orb[a], orb[b], orb[c], orb[suc[a][0]], orb[suc[b][0]], orb[suc[c][0]]))
    def fit(O, I): # O, I: booleans of a ring
        o = [j for j in range(3) if O[j]]; i = {j for j in range(3) if I[j]}
        if len(o) != len(i): return None
        return [t for t in itertools.product((0, 1), repeat=len(o)) if {(j - z) % 3 for j, z in zip(o, t)} == i]
    good = []
    for ch in itertools.product(*classes):
        S = set(ch)
        if all(fit([x in S for x in r[:3]], [x in S for x in r[3:]]) is not None and fit([x in S for x in r[:3]], [x in S for x in r[3:]]) != [] for r in rings): good.append(ch)
    print(name, 'other class of planes' if mirror else 'this class of planes', 'classes of starts', len(reps), 'candidates', (3 * T) ** 5, 'that fit:', len(good))
    for ch in good:
        S = set(ch); res = []
        for full in (0, 1):
            nx = {}
            for a in states:
                if orb[a] not in S or a in nx: continue
                b = bybob[suc[a][0]]; c = bybob[suc[b][0]]; o = (a, b, c); i = [suc[x][0] for x in o]; f = fit([orb[x] in S for x in o], [orb[x] in S for x in i]); t = f[0] if len(f) == 1 else f[full]; k = 0
                for j in range(3):
                    if orb[o[j]] in S: nx[o[j]] = (suc[o[j]][t[k]], 'pb'[t[k]]); k += 1
            seen = set(); B = collections.Counter()
            for s in nx:
                w = ''
                while s not in seen: seen.add(s); w += nx[s][1]; s = nx[s][0]
                if w: B[min(w[i:] + w[:i] for i in range(len(w)))] += 1
            res.append(B)
        # what the rule says in each class: type, and the bell in place 2 as a third of two places behind
        desc = []
        for k in ch:
            t, r = reps[k]; behind = [(i, j) for i, j in itertools.combinations(range(4, 8), 2) if next(iter(next(l for l in lines if r[i - 1] in l and r[j - 1] in l) - {r[i - 1], r[j - 1]})) == r[1]]; ln = frozenset(r[:3]) in lines; lonely = None if ln else next(p for p in range(4, 8) if frozenset(r[q - 1] for q in range(4, 8) if q != p) in lines); desc.append((('quick', 'slow')[t] if T == 2 else '', 'line' if ln else 'lonely %d' % lonely, behind))
        print('  blocks', [(len(w), n, w) for w, n in res[0].items()], '| full rings bobbed' if res[1] != res[0] else '', [(len(w), n, w) for w, n in res[1].items()] if res[1] != res[0] else ''); print('     ', sorted(desc, key=lambda x: x[1]))
for m in (False, True):
    for n in ('erin', 'stedman'): study(n, m)
