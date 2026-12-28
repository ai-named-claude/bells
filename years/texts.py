#!/usr/bin/env python3
"""texts.py : puts the present touch of 5000 (touches.txt) into camp-2006.md and letter-list.txt, with its counts, and says where rounds is. Rings it first."""
import re, os, textwrap
from ring import ring
H = os.path.dirname(os.path.abspath(__file__)) + '/'; ORD = 'first second third fourth fifth sixth'.split()
w = next(l.split() for l in open(H + 'touches.txt') if l.startswith('5000 ')); n, quick, at, c = 5000, w[1] == '1', int(w[2]), w[3]; rows, used = ring(n, quick, at, c); assert len(set(rows)) == n and rows[-1] == '1234567' and used == len(c)
left = n - (5 - at) - 6 * (len(c) - 1); assert 1 <= left <= 6; kind = 'quick' if quick == (len(c) % 2 == 0) else 'slow'; b, s = c.count('b'), c.count('s')
said = f'It has {b} bobs and {s} singles, so it is no thing of beauty. Rounds is the {ORD[at]} row of a {"quick" if quick else "slow"} six, and it comes round at the {ORD[left - 1]} row of a {kind} six' + (', straight after the last call' if left == 1 else '') + '. p is a plain, b a bob, s a single.'
for f, pre in (('camp-2006.md', ''), ('letter-list.txt', '   ')):
    t = open(H + f, encoding='utf-8').read(); i = t.index('It has '); block = re.compile(r'^' + pre + r'[pbs]{20,72}$', re.M); L = list(block.finditer(t)); assert L and L[0].start() > i
    new = said if not pre else '\n'.join(textwrap.wrap(said, 95)); mid = '\n\n```\n' if not pre else '\n\n'; t = t[:i] + new + mid + '\n'.join(pre + c[k:k + 72] for k in range(0, len(c), 72)) + t[L[-1].end():]; open(H + f, 'w', encoding='utf-8').write(t)
print(said)
