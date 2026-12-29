"""layouts.py: rings the known layouts and extents that the control of the searches is led along (90 lines each: first row and kind of the eight, then the call at its end)."""
import os
from minor import ring, F, B, X
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KIND, END = {'q': F, 's': B, 'sx': X}, {'p': '36', 'b': '34', 's': '3456'}
for name, calls in (('layouts-bs.txt', 'pbs'), ('extents-bsx.txt', 'pbs')):
    lines = open(name).read().split(); assert len(lines) % 90 == 0 and lines; sizes = []
    for i in range(0, len(lines), 90):
        eights = {(l[:6], l[6]): (l[6:-1], l[-1]) for l in lines[i:i+90]}; assert len(eights) == 90; rows = set(); blocks = 0; todo = set(eights)
        while todo:
            at = start = min(todo); blocks += 1
            while True:
                todo.remove(at); kind, call = eights[at]; assert call in calls
                r = ring(tuple(int(c)-1 for c in at[0]), KIND[kind]); rows |= set(r); n = ring(r[-1], [END[call]])[-1]
                at = (''.join(str(x+1) for x in n), 's' if at[1] == 'q' else 'q')
                if at == start: break
        assert len(rows) == 720; sizes.append(blocks)
    kinds = sorted({l[6:-1] for l in lines})
    print(f'{name}: {len(sizes)} layouts, every row once in each; round blocks: {sorted(set(sizes))}; kinds of eight: {" ".join(kinds)}')
