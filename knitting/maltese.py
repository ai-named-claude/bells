import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rows import *; from book import *
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
def edge(o, n):
    """The first n stitches used of a row: can they be cut off there, and how many do they leave? (make 1 at the cut: both readings)"""
    u = l = 0; res = []
    for a, b, w in o+[(0, 0, '')]:
        if u == n: res.append(l)
        if u > n: break
        if u < n < u+a and a == b: res.append(l+n-u); break
        u += a; l += b
    return res
def go(name, a, b, n0, same={}, fix={}, top=99):
    print('==', name, 'cast on', n0); R = [(k, t) for k, t in rows(section(L, a, b)) if k <= top]; seen = {}; S = {n0}
    print('   rows', [k for k, _ in R])
    for k, t in R:
        t = fix.get(k, t)
        m = re.match(r'(?:The )?same as (?:the )?(\d+)\w+\.?$', t.strip(' .'), re.I)
        if m: t = seen[int(m[1])]
        seen[k] = t
        try: r = read(t)
        except Odd as e: print(f'   {k:3} NOT READ  {e}'); continue
        T = {}
        for n in S:
            for l, x, how in fit(r, n): T.setdefault(l, []).append((n, x, how))
        if T: print(f'   {k:3} ok  {sorted(S)} -> {sorted(T)}', '' if r['kind'] == 'plain' or not r['unit'] else list(T.values())); S = set(T)
        else:
            u = use(r['pre'])+use(r['unit']) if r['kind'] == 'row' else 0; l = left(r['pre'])+left(r['unit']) if r['kind'] == 'row' else 0
            print(f'   {k:3} ** has {sorted(S)}, uses {u}, leaves {l}' if not r['unit'] else f'   {k:3} ** has {sorted(S)}: before {use(r["pre"])}, unit uses {use(r["unit"])} leaves {left(r["unit"])}, ends {[(h, use(x or []), use(y)) for h, x, y in r["ends"]]}, times {r["times"]}')
            if not r['unit']: S = {l}
if __name__ == '__main__':
    P = [(k, t) for k, t in rows(section(L, 1163, 1314))]; seen = {}
    print('== Anti-macassar, Maltese Cross: stitches of the unit (used, left)'); prev = None
    for k, t in P:
        m = re.match(r'(?:Same )?as (\d+)\w+', t.strip(' .;'), re.I)
        if m: t = seen[int(m[1])]
        seen[k] = t; c = clean(t); c = re.sub(r'[;,.] *repeat.*$', '', c)
        try: o = ops(c)
        except Odd as e: print('  ', k, 'NOT READ', e); continue
        print('  ', k, (use(o), left(o)), '' if prev in (None, use(o)) else f'** row before left {prev}', '| edge 15:', edge(o, 15)); prev = left(o)
