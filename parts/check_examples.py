"""check_examples.py DIR : takes the examples that parts_sat found (DIR/*.txt and *.txt.out), writes the calls of one part, repeats them n times and rings everything from the place notation.
Shares only the table of place notations with law.py. True = every row exactly once and back to rounds after n parts, not before. For Grandsire Triples also the spin, worked out change by change with signs only (no matrices): W must be (-1)^bobs."""
import glob, math, os, re, sys, ast
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'law.py')).read(); a = src.index("def plainish"); b = src.index("def null(M, p):") if "def null(M, p):" in src else src.index("def span(")
env = {'rep': lambda x, k: '.'.join([x] * k)}; exec(src[a:b], env); METHODS = env['METHODS']


def ring(row, notation):
    for x in notation.split('.'):
        stay = set() if x == 'x' else {int(c) - 1 for c in x}; r = list(row); i = 0
        while i < len(r):
            if i in stay: i += 1
            else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
        yield tuple(r), x; row = tuple(r)


def spin(changes, n):
    """the product of the lifts, as a sum of ordered products e_a e_b ... with whole coefficients (each swap e_i - e_j, the factor 1/sqrt 2 left out and divided at the end by counting)"""
    E = {0: 1}; half = 0
    def times(E, i, s):
        out = {}
        for m, v in E.items():
            sign = -1 if bin(m >> (i + 1)).count('1') % 2 else 1; k = m ^ (1 << i); out[k] = out.get(k, 0) + s * sign * v
        return out
    for x in changes:
        stay = set() if x == 'x' else {int(c) - 1 for c in x}; i = 0
        while i < n:
            if i in stay: i += 1; continue
            A = times(E, i, 1)
            for k, v in times(E, i + 1, -1).items(): A[k] = A.get(k, 0) + v
            E = {k: v for k, v in A.items() if v}; half += 1; i += 2
            if half % 2 == 0 and all(v % 2 == 0 for v in E.values()): E = {k: v // 2 for k, v in E.items()}; half -= 2
    assert set(E) == {0} and E[0] ** 2 == 2 ** half, (half, E); return 1 if E[0] > 0 else -1


good = bad = 0
for f in sorted(glob.glob(sys.argv[1] + '/*.txt')):
    outs = sorted(glob.glob(f + '.out*'))
    if not outs: continue
    name, calls, pe = os.path.basename(f)[:-4].split('.'); name = name.replace('_', ' '); bells, treble, kinds = METHODS[name]
    lines = open(f).read().split('\n'); n = int(lines[0].split()[2]); arcs = [list(map(int, l.split())) for l in lines[1:] if l]
    # which call is an arc? law.py writes them state by state in the order of the calls; found here by ringing, trying the calls in turn is not needed: the names come from the .calls file
    names = open(f[:-4] + '.calls').read().split()
    for l in (l for o in outs for l in open(o)):
        if not l.startswith('example'): continue
        k, *path = map(int, l.split()[1:]); part = ''.join(names[i] for i in path);
        for first in range(len(kinds)):                                                # the block found may start anywhere, so the bells are named anew: the part begins with rounds. Stedman: with a quick or a slow six
            r = tuple(range(bells)); rows = []; ch = []; kind = first; ends = []
            for c in part * n:
                for r, x in ring(r, kinds[kind][c]): rows.append(r); ch.append(x)
                kind = (kind + 1) % len(kinds); ends.append(r)
            want = math.factorial(bells); ok = len(rows) == want == len(set(rows)) and r == tuple(range(bells))
            if ok: break
        W = spin(ch, bells); text = ''
        if name == 'Grandsire Triples': text = f'bobs {part.count("b") * n} spin {W:+d}'; ok &= W == (-1) ** (part.count('b') * n)
        if ok and len(sys.argv) > 2 and name.endswith('Triples'): print(name, calls, pe, 'slow' if name[0] == 'E' or first else 'quick' if name[0] == 'S' else '-', n, part, sep='|', file=open(sys.argv[2], 'a'))
        good += ok; bad += not ok; print('ok ' if ok else 'BAD', f'{name:18} {calls:4} {pe:10} k={k} part end', ''.join(str(x + 1) for x in ends[len(part) - 1]), f'singles {part.count("s") * n}', text)
print('good', good, 'bad', bad)
