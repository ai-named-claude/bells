"""classes.py : Grandsire Triples from plain leads and ordinary singles only. The 72 classes of rows with the treble leading, their neighbours and the 60 rings of singles; then every way to choose the classes where plain leads stand,
and for each of them all 360 leads, row by row. The names U, R, S, T are those of README.md, where the reasons are. Plain Python, ten seconds."""
import itertools
CALL = {'p': ('7', '1'), 'b': ('3', '1'), 's': ('3', '123')}
def change(r, places):
    r = list(r); i = 0
    while i < 7:
        if str(i+1) in places: i += 1
        else: r[i], r[i+1] = r[i+1], r[i]; i += 2
    return ''.join(r)
def lead(head, call):
    """the 14 rows of a lead of Grandsire Triples from its lead head, and the next lead head"""
    x, rows = head, []
    for pn in ('3', '1', '7', '1', '7', '1', '7', '1', '7', '1', '7', '1')+CALL[call]: rows.append(x); x = change(x, pn)
    return rows, x
ROWS = ['1'+''.join(q) for q in itertools.permutations('234567')]
S = lambda x: change(x, '123')                                             # what the single adds
R = lambda x: change(change(x, '7'), '3')                                  # 7ths, then 3rds: turns the five bells behind the hunt bell in second place by one step
T = lambda x: x[0]+x[2]+x[1]+x[3:]                                         # the bells in 2nds and 3rds change over
U = lambda x: change(x, '1')
def power(f, k, x):
    for _ in range(k): x = f(x)
    return x
for x in ROWS: assert power(R, 5, x) == x and S(R(S(R(x)))) == x and U(x) == S(T(x)) == T(S(x))
name, cls = {}, []
for x in ROWS:
    if x not in name:
        for y in (x, S(x)):
            for k in range(5): name[power(R, k, y)] = len(cls)
        cls.append(x)
assert len(cls) == 72 and all(list(name.values()).count(c) == 10 for c in range(72))
near = [[name[T(power(R, k, x))] for k in range(5)] for x in cls]          # the five neighbours of a class, in their round order
assert all(len(set(n)) == 5 and c not in n for c, n in enumerate(near)) and all(c in near[d] for c in range(72) for d in near[c])
W = lambda x: power(R, 3, T(x))                                            # from the row where one lead is entered to the next, with a single between
rings, had = [], set()
for x in ROWS:
    if x in had: continue
    ring = [power(W, i, x) for i in range(6)]; assert W(ring[-1]) == x; had |= set(ring) | {U(y) for y in ring}
    rings.append([(name[y], name[T(R(y))]) for y in ring])                 # at each joint: its class, and the class that decides whether a plain lead arrives there
assert len(rings) == 60 and len(had) == 720
def good(Z):
    """Z = classes whose leads are followed by plain. No two are neighbours, and around every ring plain leads leave and arrive in turn"""
    if any(d in Z for c in Z for d in near[c]): return False
    for ring in rings:
        marks = ''.join('L' if c in Z else 'A' if d in Z else '' for c, d in ring)
        if any(marks[i] == marks[i-1] for i in range(len(marks))): return False
    return True
def search():
    """every good Z, class by class; a stretch of a ring that is settled is looked at at once"""
    order = [0]
    while len(order) < 72: order.append(max((c for c in range(72) if c not in order), key=lambda c: sum(any(c in p for p in ring) and any(x in order for p in ring for x in p) for ring in rings)))
    touch = [[ring for ring in rings if any(c in p for p in ring)] for c in range(72)]; v, found, nodes = {}, [], 0
    def fits(c):
        if v[c] and any(v.get(d) for d in near[c]): return False
        for ring in touch[c]:
            m = ['L' if v.get(a) else 'A' if v.get(b) else '' if v.get(a) == 0 and v.get(b) == 0 else '?' for a, b in ring]
            for i in range(6):
                if m[i] in ('L', 'A'):
                    j = i+1
                    while m[j % 6] == '' and j < i+6: j += 1
                    if m[j % 6] == m[i]: return False
        return True
    def go(i):
        nonlocal nodes; nodes += 1
        if i == 72: found.append({c for c in v if v[c]}); return
        for w in (0, 1):
            v[order[i]] = w
            if fits(order[i]): go(i+1)
            del v[order[i]]
    go(0); assert all(good(Z) for Z in found); return found, nodes
def layout(Z):
    """the leads themselves: from every row where a plain lead arrives, lead by lead; rings without plain leads in either direction"""
    back = lambda h: power(R, 4, h); call = lambda h: 'p' if name[U(back(h))] in Z else 's'; go, used = {}, set()
    def follow(h):
        while h not in go:
            rows, e = lead(h, call(h)); assert not used & set(rows), 'a row twice'; used.update(rows); go[h] = (call(h), e); h = e
    for a in ROWS:
        if name[T(R(a))] in Z: follow(R(a))
    for a in ROWS:
        if name[a] not in Z and lead(R(a), 's')[0][1] not in used: follow(R(a))
    assert len(used) == 5040 and len(go) == 360 and {e for _, e in go.values()} == set(go); left, words = set(go), []   # every row once, and every lead head is reached once
    while left:
        h = min(left); w = ''
        while h in left: left.remove(h); w += go[h][0]; h = go[h][1]
        words.append(min(w[i:]+w[:i] for i in range(len(w))))
    return words, {h: c for h, (c, _) in go.items()}
if __name__ == '__main__':
    found, nodes = search(); table = {}
    for Z in found: words, _ = layout(Z); key = (sum(w.count('p') for w in words), len(words), tuple(sorted((w, words.count(w)) for w in set(words)))); table[key] = table.get(key, 0)+1
    print(f'{len(found)} ways to choose the plain leads ({nodes} steps of the search); all rows were written out for each:')
    for (p, b, kinds), n in sorted(table.items()): print(f'  {n:2} with {p:3} plain leads and {360-p:3} singles: {b} round blocks,', ' and '.join(f'{k} times {w}' for w, k in kinds))
    assert [(k[0], k[1], n) for k, n in sorted(table.items())] == [(0, 60, 1), (60, 50, 12), (120, 40, 6), (360, 72, 2)]
