"""python3 cluster.py OUT FINDS... : equal pictures together (also upside down), how often each came, the shortest recipe of each. Only figures that are the same left and right."""
import json, sys
from pictures import looks, equal
D = []; tried = 0
for f in sys.argv[2:]:
    for l in open(f):
        if l[0] == '{':
            d = json.loads(l)
            if d['sym'][0] >= 0.93: D.append(d)
        elif l.startswith('# seed') and 'tried' in l: tried += int(l.split()[4])
C = []
for d in D:
    A = looks(d['p'])
    for c in C:
        if abs(c['c']-d['c']) <= 3 and equal(A, c['g']) >= 0.95:
            c['times'] += 1
            if len(d['steps']) < len(c['steps']): c.update({k: d[k] for k in ('steps', 'end', 'p', 'pegs', 'c', 'n', 'sym', 'slack', 'len', 'areas', 'tight')}); c['g'] = A
            break
    else: C.append({**d, 'times': 1, 'g': A})
for c in C: del c['g']
C.sort(key=lambda c: -c['times'])
open(sys.argv[1], 'w').write(''.join(json.dumps(c)+'\n' for c in C)); print('tried', tried, 'symmetric finds', len(D), 'different', len(C), 'most often', [c['times'] for c in C[:12]])
