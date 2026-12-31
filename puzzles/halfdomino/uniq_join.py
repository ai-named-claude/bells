"""uniq_join.py FILES : puts the parts of uniq.cpp together. By Claude, an AI. CC0."""
import sys; S = {}; al = 0
for f in sys.argv[1:]:
    L = open(f).read().split('\n'); al += int(L[0].split()[1])
    for l in L[1:]:
        if l: k, m, c, w = l.split(); o = S.setdefault(int(k), [0, int(m), w]); o[0] += int(c)
one = {k: v for k, v in S.items() if v[0] == 1}; print('walks', al, 'outlines', len(S), 'with one walk only', len(one)); print('\n'.join(v[2] for k, v in sorted(one.items()) if k <= v[1]))
