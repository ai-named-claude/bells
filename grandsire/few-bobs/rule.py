"""rule.py : checks the table of README.md. For each of the 21 ways that classes.py finds: is a lead plain exactly if the table says so, looking only at its lead head? All 360 leads of each way are looked at.
Then the third line once more by hand, without classes.py's search. Plain Python, 15 seconds."""
from classes import ROWS, lead, name, search, layout
def in_course(x): return sum(x[i] > x[j] for i in range(7) for j in range(i+1, 7)) % 2 == 0
found, _ = search(); lines = {}
for Z in found:
    words, call = layout(Z); assert len(call) == 360; plain = {h for h in call if call[h] == 'p'}; fits = []
    for bell in ('any', *'234567'):
        for course in ('any', 'in', 'out of'):
            if {h for h in call if (bell == 'any' or h[4] == bell) and (course == 'any' or in_course(h) == (course == 'in'))} == plain: fits.append((bell, course))
    if not plain: assert not fits; fits = [('no', 'any')]
    if len(plain) == 360: fits = [('any', 'in' if all(map(in_course, call)) else 'out of' if not any(map(in_course, call)) else '??')]
    assert len(fits) == 1; lines[fits[0]] = (len(plain), 360-len(plain), len(words), sorted({w: words.count(w) for w in words}.items()))
assert sorted(lines) == sorted([('no', 'any'), ('any', 'in'), ('any', 'out of')]+[(b, c) for b in '234567' for c in ('any', 'in', 'out of')])
for (bell, course), (p, s, b, kinds) in sorted(lines.items()): print(f'plain when {bell} bell is in 5ths at the lead head' + (f' and the lead head is {course} course' if course != 'any' else '')+f': {p} plain leads, {s} singles, {b} round blocks:', ' and '.join(f'{n} times {w}' for w, n in kinds))
for b in '234567':                                                         # the third line of the table by hand
    heads = [x for x in ROWS if x.index(b)+1 in (3, 5, 6)]; rows, to = set(), {5: 3, 3: 6, 6: 5}; assert len(heads) == 360
    for h in heads:
        at = h.index(b)+1; got, e = lead(h, 'p' if at == 5 else 's'); rows |= set(got); assert e.index(b)+1 == to[at]
        if at == 5:
            x, had = h, []
            for c in 'psspsspss': had.append(x); x = lead(x, c)[1]
            assert x == h and len(set(had)) == 9
    assert len(rows) == 5040
print('these are all 21')
