#!/usr/bin/env python3
"""build.py TOUCHES : page.html + years.js + a file with touches (one line each, see ../ring.py) -> index.html. Every touch is rung before it goes in."""
import os, sys
MORE = '5001 and 5003 grew from two other palindromes for 5002, and 5014 from 5016, by way of another 5012. The last one was 5009. It took the longest way: from 5022 to 5018, to 5007 and there.'          # a sentence on the numbers found last
H = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, H + '..'); import ring
T = {}
for l in open(sys.argv[1]):
    w = l.split()
    if len(w) != 4 or not w[0].isdigit(): continue
    n = int(w[0]); rows, used = ring.ring(n, w[1] == '1', int(w[2]), w[3]); assert len(rows) == len(set(rows)) == n and rows[-1] == '1234567' and used == len(w[3]), n
    cost = lambda c: c.count('b') + 10 * c.count('s')
    if n not in T or cost(w[3]) < cost(T[n][2]): T[n] = (w[1], w[2], w[3])
SMALL = [*range(1, 50), 51, 52, 53, 55, 57, 58, 59, 61, 64, 67, 89, 96, 97, 99, 108]; TOP = [5005, 5008, 5011, 5013, 5015, 5017, 5019, 5020, 5021, *range(5023, 5040)]; NO = SMALL + TOP
assert len(TOP) == 26 and not set(NO) & set(T), set(NO) & set(T); OPEN = [n for n in range(1, 5041) if n not in T and n not in NO]
def spans(a):
    out = []
    for n in a:
        if out and out[-1][1] == n - 1: out[-1][1] = n
        else: out.append([n, n])
    return out
AB = 'abcdefghijklmnopqrstuvwxyzA'
def pack(k, at, c): cut = -len(c) % 3; c += 'p' * cut; return f'{k}{at}{cut}' + ''.join(AB[9 * 'pbs'.index(c[i]) + 3 * 'pbs'.index(c[i+1]) + 'pbs'.index(c[i+2])] for i in range(0, len(c), 3))
data = ' '.join(pack(*T[n]) if n in T else '' for n in range(5041)); js = open(H + 'years.js', encoding='utf-8').read(); t = open(H + 'page.html', encoding='utf-8').read()
def put(s, a, b): assert s.count(a) == 1, (a, s.count(a)); return s.replace(a, b)
words = 'no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen'.split(); js = put(js, 'TOUCHES', data); js = put(js, 'IMPOSSIBLE', ' '.join(f'{a}-{b}' if b > a else str(a) for a, b in spans(NO)))
top = [n for n in OPEN if n >= 5000]; mid = [n for n in OPEN if n < 5000]; num = lambda k: words[k] if k < 16 else str(k)
low = [n for n in OPEN if n < 5000]; yes = [n for n in range(5000, 5040) if n in T]; assert len(yes) + len(top) == 14 and {5000, 5002, 5004, 5006, 5007, 5010, 5012, 5016, 5018, 5022} <= set(yes), 'the text tells how these were found'
def listed(a): a = [str(x) for x in a]; return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]
link = [f'<a href="#{n}" class="best">{n}</a>' for n in yes]
t = put(t, 'TOPTEXT', f'But they are there. {"All" if not top else num(len(yes)).capitalize()} of the fourteen numbers that the two laws leave can be rung: {listed(link)}.'.replace('All of the fourteen numbers that the two laws leave can', 'All fourteen numbers that the two laws leave can'))
t = put(t, 'INTROOPEN', ', and for one I don’t know.' if len(OPEN) == 1 else ', and for a few I don’t know.' if OPEN else '. For all the others there is a touch here.'); t = put(t, 'OPENKEY', '<span style="--c:var(--open)">I don’t know</span>' if OPEN else '')
t = put(t, 'MOREGREW', MORE)
must = [2027, 5040, *range(1800, 2028)]; gone = [n for n in must if n not in T]; print('still missing for publishing:', len(gone), gone[:5]) if gone else print('ready to publish')
t = put(t, 'OPENTEXT', f'For {listed(top)} I know neither a touch nor a reason against one.' if top else 'So the question of 2006 has its full answer: 26 of the 40 lengths can’t be had, and 14 can.')
upto = min(low) - 1 if low else 4999; t = put(t, 'MIDDLE', f'All from 109 to {upto} can be rung' + (f'. For {low[0]} I know neither a touch nor a reason against one; it is yellow.' if len(low) == 1 and upto == 4998 else f'. Of the {num(4999 - upto)} above, up to 4999, I have found {num(4999 - upto - len(low))} so far; the others are yellow.' if low else '.'))
sing = {n: T[n][2].count('s') for n in T}; assert all((n - k) % 2 == 0 for n, k in sing.items()); least = sum(k < 2 for k in sing.values()); num0 = lambda k: 'none' if k == 0 else num(k); far = max((k, n) for n, k in sing.items() if n < 5000); top5 = T[5000][2]
t = put(t, 'WORD4500', f'{num0(sing[4500])} and {T[4500][2].count("b")}'); assert sing[4998] <= 24; t = put(t, 'WORD4998', num0(sing[4998])); t = put(t, 'LEAST', f'Every change swaps three pairs of bells, only a single swaps two. So an odd number of changes needs an odd number of singles. {least} of the {len(T)} touches here have the fewest there can be, none or one. '
  + f'Near the end it gets hard: the best that I have for 5000 changes has {top5.count("s")} singles and {top5.count("b")} bobs.')
t = put(t, 'SCRIPT', js); open(H + 'index.html', 'w', encoding='utf-8').write(t)
print('index.html', len(t) // 1000, 'kB; touches', len(T), 'impossible', len(NO), 'open', len(OPEN), ' '.join(f'{a}-{b}' if b > a else str(a) for a, b in spans(OPEN))[:600])
