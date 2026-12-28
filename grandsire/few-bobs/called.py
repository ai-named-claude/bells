"""called.py : Grandsire Triples with every lead called, bobs and ordinary singles as you like. The lead heads that can come up, and why there are so few. Plain Python, at once."""
from classes import lead
def pairs(h): return {frozenset((h[1], h[2])), frozenset((h[3], h[5])), frozenset((h[4], h[6]))}   # the bells in 2nds and 3rds, 4ths and 6ths, 5ths and 7ths
seen, todo, rows = {'1234567'}, ['1234567'], set()
while todo:
    h = todo.pop()
    for call in 'bs':
        r, e = lead(h, call); rows |= set(r); assert pairs(e) == pairs(h)
        if e not in seen: seen.add(e); todo.append(e)
assert len(seen) == 24 and len(rows) == 336 and pairs(lead('1234567', 'p')[1]) != pairs('1234567')
print('from rounds, every lead called:', len(seen), 'lead heads,', len(rows), 'rows, always the pairs', ' '.join(sorted(''.join(sorted(p)) for p in pairs('1234567')))); print(*sorted(seen))
