#!/usr/bin/env python3
"""The 41 regular Surprise Minor methods: notation from the CCCBR library (mslibs/S6, 2026-12-22), and a test of the table
"41 Surprise Minor methods" (sm_41methods.pdf, Rev 1.3, 9 May 2013; read off its picture) against that notation."""
import re, sys, os
T = """Allendale 2 Allendale Norwich|Alnwick 2 London Carlisle|Annables London 6 Cunecastre Norwich|Bamborough 2 Bamborough Norwich
Bacup 6 Bamborough Norwich|Berwick 6 Beverley Cambridge|Beverley 2 Beverley Cambridge|Bourne 2 Bourne Cambridge
Cambridge 2 Cambridge Cambridge|Canterbury 6 London Carlisle|Carlisle 2 Cambridge Carlisle|Chester 2 Beverley Carlisle
Coldstream 2 Allendale London|Cunecastre 2 Cunecastre London|Durham 2 Wells Cambridge|Hexham 6 Surfleet Cambridge
Hull 6 Bourne Cambridge|Ipswich 2 Ipswich Cambridge|Kelso 2 Bamborough London|Lightfoot 2 London Norwich
Lincoln 2 Westminster London|London 2 London London|Morpeth 6 Wells Carlisle|Munden 2 Surfleet Carlisle
Netherseale 2 Cunecastre Norwich|Newcastle 2 Wells Carlisle|Norfolk 6 Ipswich Cambridge|Northumberland 2 Ipswich Carlisle
Norwich 6 Norwich Norwich|Primrose 6 Cambridge Cambridge|Rossendale 6 London Norwich|Sandiacre 2 Bourne Carlisle
Stamford 6 Wells Norwich|Surfleet 2 Surfleet Cambridge|Warkworth 6 Warkworth Norwich|Wearmouth 2 Wells Norwich
Wells 2 Wells London|Westminster 2 Westminster Norwich|Whitley 6 Ipswich Carlisle|Wooler 6 Bourne Carlisle|York 2 London Cambridge"""
TABLE = {}
for e in re.split(r'[|\n]', T):
    *name, le, below, above = e.split(); TABLE[' '.join(name)] = (le, below, above)
assert len(TABLE) == 41

def full(tok, n=6):
    """'3' -> '36': the library leaves out places in 1sts and last that can be inferred"""
    if tok == '-': return ''
    p = [int(c) for c in tok]
    if (p[0]-1) % 2: p = [1]+p
    if (n-p[-1]) % 2: p = p+[n]
    for a, b in zip(p, p[1:]): assert (b-a) % 2 == 1, tok
    return ''.join(map(str, p))

HERE = os.path.dirname(os.path.abspath(__file__))
def load(path=None):
    path = path or next(p for p in (HERE+'/lib-S6.txt', HERE+'/notation-41.txt') if os.path.exists(p))     # the whole library file, or its 41 lines
    lib = {}
    for l in open(path):
        m = re.match(r'(\w+) (\w+) ([&+])(\S+)', l)
        if not m or m[3] != '&': continue
        toks = [full(t) for t in re.findall(r'-|\d+', m[4])]
        end = '12' if m[2][-1] in 'abcdef' else '16'
        lib[m[1].lower()] = toks+toks[-2::-1]+[end]
    return lib

def rows(note, n=6):
    r = list(range(1, n+1)); out = [r[:]]
    for ch in note:
        fixed = {int(c) for c in ch}; i = 1
        while i <= n:
            if i in fixed: i += 1
            else: r[i-1], r[i] = r[i], r[i-1]; i += 2
        out.append(r[:])
    return out

def course(lead):
    note = []
    while True:
        note += lead; rs = rows(note)
        if rs[-1] == rs[0]: return rs

def halves(lead):
    """places made below and above the treble, change by change"""
    rs = rows(lead); lo = []; hi = []
    for i, ch in enumerate(lead):
        a, b = rs[i].index(1)+1, rs[i+1].index(1)+1
        lo.append(''.join(c for c in ch if int(c) < min(a, b))); hi.append(''.join(c for c in ch if int(c) > max(a, b)))
    return tuple(lo[:-1]), tuple(hi[:-1])     # without the lead end, which the table gives apart

if __name__ == '__main__':
    lib = load(); print(len(lib), 'symmetric methods in the library file')
    bad = 0; lows = {}; highs = {}
    for name, (le, below, above) in TABLE.items():
        k = name.replace(' ', '').lower()
        if k not in lib: print('NOT IN LIBRARY', name); bad += 1; continue
        L = lib[k]; rs = course(L)
        n = len(rs)-1; dif = len({tuple(r) for r in rs[:-1]})
        lo, hi = halves(L); lows[lo] = lows.get(lo, [])+[name]; highs[hi] = highs.get(hi, [])+[name]
        msg = []
        if (n, dif) != (120, 120): msg.append('rows %d different %d' % (n, dif))
        if L[-1] != {'2': '12', '6': '16'}[le]: msg.append('lead end %s, table %s' % (L[-1], le))
        if below.lower() in lib and halves(lib[below.lower()])[0] != lo: msg.append('below is not '+below)
        if above.lower() in lib and halves(lib[above.lower()])[1] != hi: msg.append('above is not '+above)
        if below.lower() not in lib or above.lower() not in lib: msg.append('named part not in library')
        if msg: bad += 1; print(name, msg, [x or 'x' for x in L[:12]])
    print(len(TABLE), 'methods,', bad, 'that differ;', len(lows), 'kinds below,', len(highs), 'kinds above')
    for h, v in highs.items(): print('above', [x or '-' for x in h[:12]], len(v), v)
    for h, v in lows.items(): print('below', [x or '-' for x in h[:12]], len(v), v)
