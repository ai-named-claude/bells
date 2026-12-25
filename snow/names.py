"""Which flakes have a name? Reads the Central Council's method library (CCCBR_methods.xml, methods.cccbr.org.uk) and keeps the names of
those methods on seven bells that are flakes (at most 4 blows).   python3 -I names.py CCCBR_methods.xml OUT.json"""
import json, sys, os, re
import xml.etree.ElementTree as ET
from itertools import product
here = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '.'
src = open(os.path.join(here, 'count.py')).read().split("if __name__")[0]
argv, sys.argv = sys.argv, ['x', '3']; exec(src); sys.argv = argv
names, seen, stage7 = {}, 0, 0
def parse(pn):
    """'3.1.7,2'-like notation to a list of sets of places; a comma: each part is read back after its last change."""
    out = []
    for part in pn.split(','):
        blocks = [b for b in re.split(r'(-|x)|\.', part) if b]
        ch = [set() if b in '-x' else {'1234567890'.index(c) + 1 for c in b} for b in blocks]
        out += ch + ch[-2::-1] if ',' in pn else ch
    return out
def swaps(places):
    a, i = [], 1
    while i <= 7:
        if i in places: i += 1
        elif i == 7 or i + 1 in places: return None
        else: a.append(i); i += 2
    return tuple(a)
it = ET.iterparse(argv[1]); stage = None
for ev, el in it:
    tag = el.tag.split('}')[-1]
    if tag != 'methodSet': continue
    get = lambda e, t: next((x for x in e.iter() if x.tag.split('}')[-1] == t), None)
    props = get(el, 'properties'); st = get(props, 'stage') if props is not None else None
    if st is None or st.text != '7': el.clear(); continue
    for m in el.iter():
        if m.tag.split('}')[-1] != 'method': continue
        stage7 += 1
        t, n = get(m, 'title'), get(m, 'notation')
        if t is None or n is None: continue
        ch = parse(n.text); s = [swaps(c) for c in ch]
        if len(s) != 14 or None in s: continue
        r = tuple(range(7)); rows = [r]
        for c in s:
            if c not in P: P[c] = perm(c)
            r = mul(r, c); rows.append(r)
        # the treble hunts, the lead reads the same backwards about the half lead (change 7) and the lead end (change 14)
        if [x.index(0) for x in rows[:14]] != [0, 1, 2, 3, 4, 5, 6, 6, 5, 4, 3, 2, 1, 0] or s[:6] != s[7:13][::-1]: continue
        seen += 1; h = rows.pop()
        if order(h) != 6 or blows(s) > 4: continue
        full, g = set(rows), h
        for _ in range(5): full |= {tuple(g[x] for x in q) for q in rows}; g = tuple(h[x] for x in g)
        if len(full) == 84: names['|'.join(''.join(map(str, c)) for c in s[:7] + s[13:])] = t.text
    el.clear()
json.dump(names, open(argv[2], 'w'), indent=0, ensure_ascii=False)
print('methods on seven bells', stage7, '| symmetric with a plainly hunting treble', seen, '| flakes', len(names)); print(sorted(names.values())[:40])
