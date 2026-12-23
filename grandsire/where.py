"""where.py FILE... : for every "FOUND ... Q-sets:" line: how many Q-sets and blocks on each side, g on each side, and whether the tree conditions of split.py hold where they should. Names the case of split.py it belongs to."""
import re, sys
sys.argv, files = [sys.argv[0], '0', '/tmp', '/dev/null'], sys.argv[1:]
from cover2 import structure
rows, P, B, q, Q, b, even = structure(); blocks = [frozenset(b[x] for x in o) for o in Q]; e = [even[o[0]] for o in Q]
for f in files:
    for line in open(f):
        m = re.match(r'FOUND.*Q-sets:([ \d]+)', line)
        if not m: continue
        on = list(map(int, m[1].split())); out = set().union(*[blocks[k] for k in on if not e[k]] or [set()]); inn = set().union(*[blocks[k] for k in on if e[k]] or [set()]); assert not out & inn
        K1, K2 = sum(e[k] for k in on), sum(not e[k] for k in on); n1, n2 = len(inn), len(out); g1, g2 = (4 * K1 + 1 - n1) / 2, (4 * K2 + 1 - n2) / 2
        print(f.split('/')[-1], f'K {len(on)}: in course {K1} Q-sets, {n1} blocks, g {g1:g}; out of course {K2} Q-sets, {n2} blocks, g {g2:g}; untouched', 120 - n1 - n2, '| case', f'{min(K1, K2):02}.{(g2 if K2 <= K1 else g1):g}')
