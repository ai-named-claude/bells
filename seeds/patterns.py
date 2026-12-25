"""patterns.py FILE [OUT] : the patterns of odd numbers in all magic squares of order 5 (out of all5), put together up to turning and mirroring."""
import sys
from collections import Counter
from rule import seed
C = Counter(); raw = {}
def T(s): return ''.join(s[5*(4-j)+i] for i in range(5) for j in range(5))
def M(s): return ''.join(s[5*i+4-j] for i in range(5) for j in range(5))
for l in open(sys.argv[1]):
    s, k = l.split(); o = []; t = s
    for _ in range(4): o += [t, M(t)]; t = T(t)
    C[min(o)] += int(k)
tot = sum(C.values()); print('squares', tot, '| patterns up to turning and mirroring', len(C))
S = ''.join('.#'[v] for r in seed(5) for v in r); print('seed pattern', S, 'squares with it:', C[S], '= 1 in', round(tot/C[S]) if C[S] else '-')
rank = sorted(C.items(), key=lambda x: -x[1]); print('its place among the patterns:', [i for i, (p, k) in enumerate(rank, 1) if p == S], 'of', len(rank))
def nsym(p):
    t, n = p, 0
    for _ in range(4): n += (t == p) + (M(t) == p); t = T(t)
    return n
print('patterns by number of symmetries', sorted(Counter(map(nsym, C)).items()))
for title, L in (('most common', rank[:4]), ('rarest', rank[-4:]), ('fully symmetric (8)', [x for x in rank if nsym(x[0]) == 8])):
    print('\n'+title); L = L[:12]
    for i in range(5): print('   '.join(''.join({'#': '##', '.': '. '}[c] for c in p[5*i:5*i+5]) for p, k in L))
    print('   '.join(f'{k:<10}' for p, k in L))
if len(sys.argv) > 2: open(sys.argv[2], 'w').write('# The patterns of odd numbers (#) in the 275,305,224 magic squares of order 5. Five rows of five, squares with the pattern, ways to turn or mirror it onto itself (1, 2, 4, 8)\n'+''.join(f'{" ".join(p[5*i:5*i+5] for i in range(5))}  {k:6}  {nsym(p)}\n' for p, k in rank))
