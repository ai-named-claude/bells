"""figures.py [FILE] : writes the peal in 24 parts in the usual figures (lead ends at the calls, s = single, and the number of leads since the last call), reads these figures back, and rings them."""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..', 'grandsire'))
import ringout
from write24 import peal
PART = 'sbspbbpsspbbppb'; I, J = 2, 7; PATTERN = ('. + . . - - ' * 4).split(); PATTERN[-1] = '+++'
def figures(calls, h='1234567'):
    out = ['  ' + h[1:]]; n = 0
    for k, c in enumerate(calls):
        n += 1; h = ringout.ring('b')[-1] and ''.join(h[int(x) - 1] for x in ringout.ring(c)[-1])
        if c != 'p': out.append(('s ' if c == 's' else '- ') + h[1:] + f'  {n}'); n = 0
    return out, h, n
parts = [x.lower() for x in peal(PART, I, J, ['' if x == '.' else x for x in PATTERN])]
A, end, rest = figures(PART); assert rest == 0
bracket = [k for k, l in enumerate(A)]; text = []; n = 0; k = 0
for l in A:
    text.append(l)
a = sum(c != 'p' for c in PART[:I + 1]); b = sum(c != 'p' for c in PART[:J + 1])   # the calls up to * and up to #
text[a] += ' *'; text[b] += ' #'; h = '1234567'; ends = []
for p in parts: h = figures(p, h)[1]; ends.append(h[1:])
quarter = [ends[i:i + 6] for i in range(0, 24, 6)]
page = ['5040 Grandsire Triples', 'in 24 parts', ''] + text + ['', 'The section is what stands after * up to and with #.',
 'Parts 5, 6, 11, 12, 17, 18, 23: leave the section out, with a bob for the single at *.', 'Parts 2, 8, 14, 20: call the section twice, with a bob for the single at # the first time.',
 'Part 24: call the section four times, with a bob for the single at # the first three times.', 'All other parts as they stand.', '', 'Part ends:'] + ['  ' + ' '.join(q) for q in quarter] + ['',
 'All 24 part ends are in course: the twelve in-course xxxx67 and the twelve xxxx76.', 'Without the change in part 24 it would be the same six parts, called four times.', '']
t = '\n'.join(page)
def read(t):
    "rings the text itself: figures and instructions, nothing else"
    rows = re.findall(r'^([s-]) (\d{6})  (\d)( [*#])?', t, re.M); word = {'-': 'b', 's': 's'}; first, mid, last = [], [], []; now = first
    for c, _, n, mark in rows:
        now.append('p' * (int(n) - 1) + word[c])
        if mark == ' *': now = mid
        if mark == ' #': now = last
    lists = {k: [int(x) for x in m.split(', ')] for k, m in re.findall(r'^Parts? ([\d, ]+): (?:leave|call) the section (out|twice|four)', t, re.M) for k, m in [(m, k)]}
    swap = lambda w: w[:-1] + 'b'; calls = ''
    for p in range(1, 25):
        times = 0 if p in lists['out'] else 2 if p in lists['twice'] else 4 if p in lists['four'] else 1
        f = ''.join(first); m = ''.join(mid); calls += (swap(f) if times == 0 else f + swap(m) * (times - 1) + m) + ''.join(last)
    return calls, lists
calls, lists = read(t); assert calls == ''.join(parts); print(t); print(lists); print(ringout.report(calls))
got = set(ends); import itertools
want = {''.join(p) for p in itertools.permutations('234567') if p[4] in '67' and p[5] in '67' and sum(p[i] > p[j] for i in range(6) for j in range(i + 1, 6)) % 2 == 0}; assert got == want and len(got) == 24
if len(sys.argv) > 1: open(sys.argv[1], 'w').write(t + '\nThe same, one letter for each lead (p = plain, b = bob, s = single), one line for each part:\n\n' + '\n'.join(parts) + '\n\nCheck: python3 figures.py\n')
