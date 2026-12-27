"""build.py : puts rhymes.txt, the games and counting.js into page.html -> index.html. All numbers in the text that can be computed are computed or checked here."""
import html, json, os, sys
from math import lcm
H = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path[:0] = [H + '..']
from out import order
from levels import judge
def put(s, a, b): assert s.count(a) == 1, (a, s.count(a)); return s.replace(a, b)
R = []
for l in open(H + '../rhymes.txt', encoding='utf-8'):
    if l[0] == '#': continue
    no, where, title, text = [x.strip() for x in l.split(' | ')]; R.append(dict(no=no, where='' if where == '?' else where, title=title, lines=text.split(' / ')))
words = lambda r: [y for x in r['lines'] for w in x.split(' ') for y in w.split('|')]; K = [len(words(r)) for r in R]; assert K == sorted(K) and len(R) == 12, K
GAMES = [(4, (7, 8), (3,)), (5, (15, 17), (2,)), (6, (8, 12), (4,)), (8, (12, 18), (8,)), (6, (20, 21), (1, 6)), (7, (8, 15, 23), (6, 7)), (9, (7, 13, 23), (2, 7, 8))]
for n, c, last in GAMES: a, w, b = judge(n, c, last); assert w; print(f'game: {n} children, rhymes {c}, last {last}: {w} ways, by chance {float(a):.4f}, only careful {float(b):.4f}')
t = open(H + 'page.html', encoding='utf-8').read(); js = open(H + 'counting.js', encoding='utf-8').read()
js = put(js, 'RHYMEDATA', json.dumps(R, ensure_ascii=False)); js = put(js, 'LEVELDATA', json.dumps([dict(n=n, rhymes=[K.index(k) for k in c], last=list(l)) for n, c, l in GAMES]))
L = lcm(*range(1, 10)); assert L == 2520; fair = [0] * 9; un = [0] * 9
for k in range(1, L + 1):
    fair[order(9, k)[1] - 1] += 1; ring = list(range(9))
    while len(ring) > 1: ring.pop((k - 1) % len(ring))
    un[ring[0]] += 1
assert set(fair) == {280} and un == un[::-1] and min(un) == un[4], (fair, un); print(fair, un)
td = lambda a: ''.join(f'<td>{x}</td>' for x in a)
t = put(t, 'UNFAIRROW', td(un)); t = put(t, 'FAIRROW', td(fair)); t = put(t, 'FAIRHEAD', ''.join(f'<th>{i}</th>' for i in range(1, 10)))
# what the text says about 12, 13 and the endings
assert all(order(n, 12) == (list(range(n, 1, -1)), 1) and order(n, 13) == (list(range(1, n)), n) for n in (2, 3, 4)) and K[2:4] == [12, 13]
assert not [p for p in range(1, 13) if all(order(n, k)[1] != p for k in K for n in range(max(2, p), 13))], 'a safe place'
assert all(order(n, 13)[1] != 1 for n in range(2, 13)) and all(whole % 6 == 0 for whole in (18 - 12, 6))
# n = 2200: the chance of being it is (1 - q)/2183, q the chance of going out in the first 17 rounds (README), so the spread is that of the 17th child divided by 2183
least, most, total = 27055690919333967831923922042776502071453, 27055690919333967831923922042776502085118, lcm(*range(2184, 2201)); part = total * 2183 / ((most - least) * 2200); assert 4.25e39 < part < 4.45e39, part
t = put(t, 'ITNUMBER', '4' + ',<wbr>000' * 13)
t = put(t, 'BOOK', ''.join(f'<div>{"<br>".join(html.escape(x.replace("|", "")) for x in r["lines"])}<br><span class="dim">{k} words. {r["where"] + ", " if r["where"] else ""}{"Page 1" if r["no"][0] == "p" else "no. " + r["no"] if r["where"] else "No. " + r["no"]}{", the first four lines" if r["no"] == "605" else ""}</span></div>' for r, k in zip(R, K)))
t = put(t, 'SCRIPT', js); open(H + 'index.html', 'w', encoding='utf-8').write(t); print('index.html', len(t) // 1000, 'kB')
