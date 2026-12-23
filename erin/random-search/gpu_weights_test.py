"""The formulas of the macro EN in gpu.py, taken from its text and worked out for all 64 patterns of a ring, against a plain definition of the 14 cases."""
import re, sys, itertools
sys.argv = ['x']; import gpu
m = gpu.SRC[gpu.SRC.index('#define EN('):gpu.SRC.index('#define ADD(')]; m = re.sub(r'[\\\s]+', ' ', m)
pats = list(itertools.product((0, 1), repeat=6)); ALL = (1 << 64) - 1
v = {n: sum(p[i] << k for k, p in enumerate(pats)) for i, n in enumerate(('o0', 'o1', 'o2', 'i0', 'i1', 'i2'))}
for d in re.findall(r'uint ([^;]*);', m):
    for part in re.split(r',\s*(?=\w+=)', d): n, e = part.split('=', 1); v[n] = eval(e, {}, v) & ALL
got = {n: eval(e, {}, v) & ALL for n, e in re.findall(r'BIT\(W(\w+),(.*?)\)(?= BIT| *\}| *$)', m)}
assert len(got) == 14, sorted(got)
def case(p):
    o, i = [j for j in range(3) if p[j]], [j for j in range(3) if p[3 + j]]; a, b = len(o), len(i)
    if a != b: return {(0, 1): '01', (1, 2): '12', (2, 3): '23', (0, 2): '02', (1, 3): '13', (0, 3): '03'}[tuple(sorted((a, b)))]
    if a in (0, 3): return '00' if a == 0 else '33'
    w = [c for c in itertools.product((0, 1), repeat=a) if sorted((x - y) % 3 for x, y in zip(o, c)) == i]          # calls (1 = bob, o_j to i_(j-1)) that lead the starts to the successors
    if a == 1: return {(): 'M', ((0,),): '1P', ((1,),): '1B'}[tuple(w)]
    assert len(w) == 1; return {0: 'PP', 1: 'PB', 2: 'BB'}[sum(w[0])]
bad = [(p, case(p), [n for n in got if got[n] >> k & 1]) for k, p in enumerate(pats) if [n for n in got if got[n] >> k & 1] != [case(p)]]
print('patterns', len(pats), 'wrong', len(bad), bad[:5]); sys.exit(bool(bad))
