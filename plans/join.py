"""join.py CALLS START-ROW [GENERATORS...] : rings one part, takes all its copies under the group G (given by generators as part ends, e.g. 1342567), and joins them to one peal by exchanging pairs of bobs for pairs of singles.
Written apart from plans.cpp; only the rows count. Prints the peal, one line for each part, changed calls in capitals."""
import collections, itertools, random, sys
def step(r, places):
    l = list(r); i = 0
    while i < 7:
        if str(i + 1) in places: i += 1
        else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
    return ''.join(l)
END = {'p': ('7', '1'), 'b': ('3', '1'), 's': ('3', '123')}
def lead(h, c):
    rows = []
    for x in ('3', '1') + ('7', '1') * 5 + END[c]: h = step(h, x); rows.append(h)
    return rows
def rename(g, r): return ''.join(g[int(x) - 1] for x in r)
def group(gens):
    G = ['1234567']
    for x in G:
        for g in gens:
            y = rename(x, g)
            if y not in G: G.append(y)
    return G
def rounds(call, nxt):
    seen = {}; k = 0
    for h in call:
        if h not in seen:
            while h not in seen: seen[h] = k; h = nxt(h)
            k += 1
    return seen, k
def join(part, start, gens, seed=0, wish=None):
    G = group(gens); call = {}; h = start; place = {}
    for i, c in enumerate(part):
        for n, g in enumerate(G): x = rename(g, h); assert x not in call; call[x] = c; place[x] = (n, i)
        h = lead(h, c)[-1]
    rows = [r for x, c in call.items() for r in lead(x, c)]; assert len(rows) == 5040 == len(set(rows)), 'not a complete part'; end = h
    nxt = lambda x: lead(x, call[x])[-1]; into = {}
    for x in call: into[lead(x, 'b')[-1]] = x                          # x rung with a bob would lead there
    seen, k = rounds(call, nxt); first = k; pairs = []; rnd = random.Random(seed); order = list(call); rnd.shuffle(order)
    if wish: order.sort(key=lambda x: wish(place[x]))
    for x in order:
        if call[x] == 'p': continue
        z = into.get(lead(x, 's')[-1])
        if z is None or z == x or call[z] != call[x] or seen[z] == seen[x]: continue
        new = 's' if call[x] == 'b' else 'b'; call[x] = call[z] = new; pairs.append((x, z)); seen, k2 = rounds(call, nxt); assert k2 == k - 1; k = k2
    changed = {x for p in pairs for x in p}; h = '1234567' if '1234567' in call else start; calls = ''; full = ''; blocks = k; h0 = h; ends = []
    while True:
        calls += call[h]; full += (call[h].upper() if h in changed else call[h]) + (' ' if place[h][1] == len(part) - 1 else ''); h = nxt(h)
        if place[h][1] == 0: ends.append(h)
        if h == h0: break
    return dict(G=len(G), first=first, blocks=blocks, swaps=len(pairs), calls=calls, full=full, end=end, ends=ends)
def check(calls):
    h = '1234567'; rows = []
    for c in calls: rows += lead(h, c); h = rows[-1]
    return len(rows) == 5040 == len(set(rows)) and h == '1234567'
if __name__ == '__main__':
    d = join(sys.argv[1], sys.argv[2], sys.argv[3:]); print(f"{d['G']} parts of {len(sys.argv[1])} leads; round blocks at first {d['first']}, after {d['swaps']} exchanges {d['blocks']}")
    print(d['full'].replace(' ', '\n')); c = d['calls']; print('TRUE PEAL' if check(c) else 'no peal from rounds', collections.Counter(c))
