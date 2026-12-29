"""join9.py : the join of three on nine bells (join.txt), checked from its text; and how a course with names is joined at a stretch. Imported by glue.py and ring9.py.
The order of the last two bells at the entry and at the exit needn't fit: outside the stretches every seven-bell row is rung with both orders (swap 8 between them), and the change to the next row may take swap 8 along or not, so it can arrive at either order. Swap 8 is close only to 7, and 7 occurs only inside joins."""
import os, re
from stretch import step
HERE = os.path.dirname(os.path.abspath(__file__)); FILE, NEED = os.path.join(HERE, 'join.txt'), 6
def load(f=FILE):
    """the joins in the file: blocks of lines with ->, separated by empty lines"""
    out = []
    for block in re.split(r'\n\s*\n', open(f).read()):
        W = []
        for l in block.split('\n'):
            if '->' in l:
                a, b = l.split(':'); js, z = b.split('->'); a = a.strip(); z = z.strip(); W.append((a[:2], tuple(map(int, a[2:])), [sum(1 << (int(d)-1) for d in c) for c in js.split()], z[:2], tuple(map(int, z[2:]))))
        if W: assert len(W) == 3; out.append(W)
    return out
pattern = lambda W: {frozenset(w[1][3:]): w[1][:3] for w in W}                 # pair -> last three at the entry
def check(WAYS, D=NEED):
    """144 rows (as nine places: four front bells, then five), each once; ends right; distances inside"""
    NAMES = pattern(WAYS); assert len(NAMES) == 3 and {frozenset(w[4][3:]) for w in WAYS} == set(NAMES)
    F = ('p', 'q', 'r', 's'); seen = set(); word = '6.1.13.15.13.3.136.6.16.13.1.5.3.1.3.16.1.3.1.15.13.1.6'.split('.')
    for f, five, js, zf, zfive in WAYS:
        assert f == '00'; r = F+five; rows = [r]; last = {}
        for t, m in enumerate(js):
            assert not m & m << 1 and not m & 2 and not m & 8                                  # never swaps 2 and 4
            for k in range(8):
                if m >> k & 1:
                    for u in (k-1, k+1): assert t-last.get(u, -99) >= D
                    last[k] = t
            l = list(r)
            for k in range(8):
                if m >> k & 1: l[k], l[k+1] = l[k+1], l[k]
            r = tuple(l); rows.append(r)
        # the end of the course that follows
        q = frozenset(zfive[3:]); s = F+NAMES[q]
        for c in word:
            for d in c: k = int(d)-1; s = s[:k]+(s[k+1], s[k])+s[k+2:]
        assert r[4:] == zfive and r[:7] == s, (r, s); assert not seen & set(rows); seen |= set(rows)
    assert len(seen) == 144
    want = set()
    for q, n in NAMES.items():
        for pair in (tuple(q), tuple(q)[::-1]):
            s = F+n; w = {s}
            for c in word:
                for d in c: k = int(d)-1; s = s[:k]+(s[k+1], s[k])+s[k+2:]
                w.add(s)
            assert len(w) == 24; want |= {x+pair for x in w}
    assert want == seen
FRONT = load()
for W in FRONT: check(W)
# The join run backwards is a second one: what comes before a stretch (16.1.4) and after it (4.1.16) is the same read backwards, and the effect of the stretch (both front pairs exchanged, a b c -> a c b) is its own inverse.
JOINS = FRONT+[[('00', zfive, js[::-1], '11', five) for f, five, js, zf, zfive in W] for W in FRONT]; PATTERN = [pattern(W) for W in JOINS]
if __name__ == '__main__': print(len(FRONT), 'joins are right (144 rows, three ways, any', NEED, 'changes fit), and as many backwards:'); [print({tuple(sorted(a)): b for a, b in p.items()}) for p in PATTERN]
