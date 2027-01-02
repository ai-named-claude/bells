"""The poem read from the page: 24 different orders, neighbours only, the order of Plain Bob Minimus, and line 25 is line 1 again."""
import re, os, itertools
t = open(os.path.dirname(os.path.abspath(__file__)) + '/page.html', encoding='utf-8').read()
BOB = '1234 2143 2413 4231 4321 3412 3142 1324 1342 3124 3214 2341 2431 4213 4123 1432 1423 4132 4312 3421 3241 2314 2134 1243 1234'.split()   # written down by hand
assert len(set(BOB)) == 24
for lang, words, lines in re.findall(r"(en|de):\{words:\[(.*?)\],lines:`(.*?)`", t, re.S):
    w = [x.strip("'").lower() for x in words.split(',')]; rows = [''.join(str(w.index(x) + 1) for x in re.findall(r'\w+', l.lower())) for l in lines.split('\n')]
    bad = [(i + 1, l, r, b) for i, (l, r, b) in enumerate(zip(lines.split('\n'), rows, BOB)) if r != b]
    print(lang, len(rows), 'lines, different', len(set(rows)), 'as Plain Bob Minimus', rows == BOB, bad); assert set(rows) == set(map(''.join, itertools.permutations('1234')))
    # where a sentence begins there is a capital, and nowhere else (German: Glocken always)
    s = lines.replace('\n', ' ').split(' '); start = True
    for x in s:
        cap = x[0].isupper(); want = start or x.lower().startswith('glocken')
        if cap != want: print('   capital?', x)
        start = x[-1] in '.!?'
