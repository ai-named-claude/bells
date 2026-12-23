"""lemma.py DIR : the structure, checked from the rows themselves. Shares no code with the search.
Unknown: which of the possible leads are rung, and with which call. Known: every one of the 5040 rows comes exactly once, every lead rung is reached from exactly one lead, at most two singles. (Nothing about hanging together.)
o_ = ordinary singles, all 720 lead heads. Then, for one plain lead x (all are alike, by the names of the bells): the other four leads of its Q-set are plain too, and nothing is plain in the bob block of x read backwards.
h_ = Holt's singles (for a bob or for a plain lead), 360 lead heads in course. If x is a plain lead, with or without the single, so are the other four of its Q-set.
One CNF for each: ..._no_... impossible = proved. The files ..._yes_... are controls and must have solutions."""
import itertools, sys
def step(r, places):
    r = list(r); i = 0
    while i < 7:
        if i + 1 < 7 and str(i + 1) not in places and str(i + 2) not in places: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
        else: i += 1
    return ''.join(r)
CALL = {'p': ('7', '1'), 'b': ('3', '1'), 's': ('3', '123'), 'h': ('3', '14567'), 'q': ('7', '14567')}
def ring(h, c):
    r = h; out = [h]
    for x in ('3', '1') + ('7', '1') * 5 + CALL[c]: r = step(r, x); out.append(r)
    return out[:-1], out[-1]
odd = lambda r: sum(r[a] > r[b] for a in range(7) for b in range(a + 1, 7)) % 2
def write_all(D, tag, calls, heads):
    var = {}; rows = {}; reach = {}; nxt = {}
    for h in heads:
        for c in calls:
            var[h, c] = len(var) + 1; body, n = ring(h, c); nxt[h, c] = n; assert len(set(body)) == 14
            for r in body: rows.setdefault(r, []).append(var[h, c])
            reach.setdefault(n, []).append(var[h, c])
    assert len(rows) == 5040 and set(reach) == set(heads); clauses = []; nv = len(var)
    def one(lits): clauses.append(lits); clauses.extend([-a, -b] for a, b in itertools.combinations(lits, 2))
    for r in rows.values(): one(r)
    for h in heads:                                                    # a lead is rung if and only if one leads to it
        here = [var[h, c] for c in calls]; to = reach[h]
        for v in here: clauses.append([-v] + to)
        for v in to: clauses.append([-v] + here)
        clauses.extend([-a, -b] for a, b in itertools.combinations(to, 2))
    singles = [var[h, c] for h in heads for c in calls if c in 'shq']; prev = [0, 0, 0]
    for v in singles:                                                  # at most two singles
        now = [0] * 3
        for j in range(3): nv += 1; now[j] = nv
        for j in range(3):
            if prev[j]: clauses.append([-prev[j], now[j]])
            if j == 0: clauses.append([-v, now[0]])
            elif prev[j - 1]: clauses.append([-v, -prev[j - 1], now[j]])
        clauses.append([-now[2]]); prev = now
    before = {nxt[h, 'b']: h for h in heads}; x = '1234567'; mates = []; y = before[nxt[x, 'p']]
    while y != x: mates.append(y); y = before[nxt[y, 'p']]
    plain = lambda h: [var[h, c] for c in calls if c in 'pq']; assert len(mates) == 4
    def write(name, extra):
        with open(f'{D}/{tag}_{name}.cnf', 'w') as f:
            print('p cnf', nv, len(clauses) + len(extra), file=f)
            for c in clauses + extra: print(*c, 0, file=f)
    for i, m in enumerate(mates): write(f'no_mate{i}', [plain(x)] + [[-v] for v in plain(m)])
    far = [h for h in heads if h not in mates and h != x]; write('yes_plain', [plain(x)]); write('yes_plain_single', [plain(x), singles]); write('yes_other_bob', [plain(x), singles, [var[h, 'b'] for h in far[:200]]])
    if 's' in calls:
        def block(h):
            s = set(); y = h
            while True:
                s |= set(ring(y, 'b')[0]); y = nxt[y, 'b']
                if y == h: return s
        mine = block(x); own = [x, nxt[x, 'b'], nxt[nxt[x, 'b'], 'b']]; back = [h for h in heads if h not in own and block(h) == mine]; assert len(back) == 3
        for i, m in enumerate(back): write(f'no_back{i}', [plain(x), plain(m)])
        write('yes_far_plain', [plain(x), singles, [var[h, 'p'] for h in far if h not in back]])
    else:
        write('yes_single_on_plain', [[var[x, 'q']]]); write('yes_one_of_each', [[var[x, 'q']], [var[h, 'h'] for h in heads]])
allheads = ['1' + ''.join(p) for p in itertools.permutations('234567')]
write_all(sys.argv[1], 'o', 'pbs', allheads); write_all(sys.argv[1], 'h', 'pbhq', [h for h in allheads if not odd(h)])
