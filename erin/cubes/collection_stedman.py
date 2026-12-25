"""collection_stedman.py PAGE.html OUTDIR : nos. 92 (Colin Wyld) and 93 (Andrew Johnson and Philip Saddleton) of Philip Saddleton's collection of 1999, the first two bobs-only peals of Stedman Triples, read from the page by the coordinates of the dashes (pdftotext -bbox -f 34 -l 34 stedman.pdf).
Every course has 20 sixes; every printed course end is compared. The peal is rung and written for stedman_numbers.py (start of each six, q or s, b or p)."""
import collections, html, re, sys
W = [(float(m[1]), float(m[2]), html.unescape(m[3])) for m in re.finditer(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">(.*?)</word>', open(sys.argv[1]).read())]
def swap(r, *p):
    l = list(r)
    for i in p: l[i - 1], l[i] = l[i], l[i - 1]
    return ''.join(l)
ONE, THREE = (2, 4, 6), (1, 4, 6); INSIDE = {'q': (ONE, THREE, ONE, THREE, ONE), 's': (THREE, ONE, THREE, ONE, THREE)}; END = {'p': (1, 3, 5), 'b': (1, 3, 6)}
def six(r, t):
    R = [r]
    for c in INSIDE[t]: R.append(swap(R[-1], *c))
    return R
heads = sorted(x for x, y, w in W if w == '1' and 75 < y < 77); starts = sorted((x, y) for x, y, w in W if w == '2314567' and 70 < y < 80)
for no, (x0, y0) in zip((92, 93), starts):
    c1 = min(h for h in heads if h > x0); ends = sorted((y, w) for x, y, w in W if abs(x - x0) < 1 and re.fullmatch('[1-7]{7}', w) and y > y0)
    best = None
    for t0 in 'qs':
        for off in (0, 1):                      # is call n made before or after six n?
            r = '2314567'; t = t0; path = []; ok = 0; todo = []
            cs = []
            for y, w in ends:
                d = {round((x - c1) / 12.0) + 1 for x, yy, ww in W if ww == '-' and abs(yy - y) < 2 and c1 - 3 < x < c1 + 12 * 20}
                cs.append((w, ''.join('b' if n in d else 'p' for n in range(1, 21))))
            for w, c in cs:
                for z in c:
                    n = swap(r, *END[z]); t2 = 's' if t == 'q' else 'q'; path.append((n, t2, z)); r = six(n, t2)[-1]; t = t2
                ok += r == w
            if best is None or ok > best[0]: best = (ok, t0, path, r, cs)
    ok, t0, path, r, cs = best; rows = collections.Counter(q for n, t, z in path for q in six(n, t)); print('no.', no, 'courses', len(cs), 'course ends right', ok, 'sixes', len(path), 'different rows', len(rows), 'round', r == '2314567', 'bobs', sum(c.count('b') for w, c in cs))
    even = lambda r: sum(r[i] > r[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0; T = str.maketrans('12', '21')
    with open(f'{sys.argv[2]}/st{no}.txt', 'w') as f:
        for k, (n, t, z) in enumerate(path): f.write((n if even(n) else n.translate(T)) + t + ' ' + path[(k + 1) % len(path)][2] + '\n')
