"""longwalk.py [new] : a true walk through all 840 sixes of Erin Triples, plain and bob only, that does not come round. Rings longwalk.txt; with "new" it makes such a walk first (it writes over the file).
Looks at every way of calling kind 6 (all settings of its Q-sets that give two blocks) and joins the two blocks by breaking one Q-set. Prints how many walks there are and writes one."""
import re, os, collections, random, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def change(r, p):
    l = list(r); i = 0
    while i < 7:
        if i + 1 == p: i += 1
        else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
    return ''.join(l)
def after(s, c):
    for p in (3, 1, 3, 1, 3, 7 if c == 'p' else 5): s = change(s, p)
    return s
t = open('kinds60.txt').read(); m = re.search(r'# kind 6:[^\n]*\n([^#]*)', t); call = {x[:7]: x[7] for x in m[1].split()}
S = sorted(call); P = {s: after(s, 'p') for s in S}; B = {s: after(s, 'b') for s in S}
Q = []; seen = set()
for s in S:                                    # Q-sets: three starts, all three plained or all three bobbed
    if s in seen: continue
    o = [s]
    while True:
        x = next((w for w in S if P[w] == B[o[-1]]), None)   # the one that goes plain to where this one goes bobbed
        if x is None or x == s: break
        o.append(x)
    if x == s and len(o) == 3: Q.append(tuple(o)); seen |= set(o)
def loops(c):
    lab = {}; n = 0
    for s in sorted(S):
        if s in lab: continue
        n += 1
        while s not in lab: lab[s] = n; s = after(s, c[s])
    return n, lab
def main():
    walks = []; two = 0; size = collections.Counter()
    for z in range(2 ** len(Q)) if len(Q) <= 20 else ():
        c = dict(call)
        for i, q in enumerate(Q):
            for s in q: c[s] = 'pb'[z >> i & 1]
        n, lab = loops(c)
        if n != 2: continue
        two += 1; size[tuple(sorted(collections.Counter(lab.values()).values()))] += 1
        if len(walks) < 3000:
            for q in Q:
                for x in q:
                    o = 'b' if c[x] == 'p' else 'p'; y = after(x, o)
                    if lab[y] != lab[x]:
                        w = next(s for s in S if after(s, c[s]) == y); walks.append((z, x, after(x, c[x]), y, w))
        if '-all' not in sys.argv and walks: break
    print('settings with two blocks', two, dict(size), 'walks from them', len(walks))
    z, x, a, y, w = walks[0]; c = dict(call)
    for i, q in enumerate(Q):
        for s in q: c[s] = 'pb'[z >> i & 1]
    c[x] = 'b' if c[x] == 'p' else 'p'; s = a; line = []
    rows = set(); r = s
    for k in range(840):
        assert r == s
        for p in (3, 1, 3, 1, 3): rows.add(r); r = change(r, p)
        rows.add(r)
        line.append(c[s] if k < 839 else '.'); last = r
        r = change(r, 7 if c[s] == 'p' else 5); s = after(s, c[s])
    assert len(rows) == 5040
    calls = ''.join(line[:839])                 # the calls are the same whatever the bells are called, so it can start from rounds
    open('longwalk.txt', 'w').write('Erin Triples, all 5040 rows once, plain and bobs only, NOT round. Start: 1234567. Each line ten sixes: p = plain, b = bob at the end of the six; the last six has no call.\n' + '\n'.join(' '.join(calls[i + j:i + j + 5] for j in (0, 5)).strip() for i in range(0, 839, 10)) + '\n')
def check():
    calls = re.sub('[^pb]', '', open('longwalk.txt').read().split('\n', 1)[1]); r = '1234567'; rows = []
    for k in range(840):
        for p in (3, 1, 3, 1, 3): rows.append(r); r = change(r, p)
        rows.append(r)
        if k < 839: r = change(r, 7 if calls[k] == 'p' else 5)
    assert len(calls) == 839 and len(rows) == len(set(rows)) == 5040
    print('the walk from rounds:', len(set(rows)), 'different rows, calls', len(calls), 'bobs', calls.count('b'), 'last row', rows[-1], 'after a plain it would go on with', change(rows[-1], 7), 'after a bob with', change(rows[-1], 5))
if __name__ == '__main__':
    if sys.argv[1:] == ['new']: main()
    check()
