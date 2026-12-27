import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rows import *; from book import *
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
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
    go('Chantilly lace edging', 698, 814, 21)
    go('Point lace edging', 870, 981, 12, fix={21: 'Knit 2, make 1, (knit 2 together twice), make 1, knit 3 together, make 1, knit 3, make 1, knit 3 together, make 1, knit 2 together, knit 2', 27: 'Knit 2, make 1, knit 2 together, knit 1, make 1, knit 2 together, make 1, knit 3 together, make 1, knit 2 together, knit 2'})
    go('Collar, Malines lace', 982, 1060, 476, top=24)
    go('Manchette, band', 815, 836, 81, top=13)
    go('Manchette, pattern', 838, 866, 121, top=8)
    go('Anti-macassar, Venetian (without 6 edge stitches each side: 121 = 12 for each pattern and one over)', 1087, 1160, 121, top=22)
    go('Centre for Shetland shawl', 1316, 1407, 271, top=16)
    go('Border for Shetland shawl', 1409, 1470, 748, top=22)
    go('Chemisette, point', 1546, 1585, 7, top=14)
    go("Baby's cap", 1698, 1732, 177, top=10)
    go('Arabesque', 1811, 1945, 12*20+1, top=36)
    go('Lace edging, 8 for a pattern', 2007, 2052, 482, top=17)
    go('Lace edging, 19 for a pattern', 2054, 2106, 1027, top=20)
