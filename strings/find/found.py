"""python3 found.py CLUSTERS REDUCED NAMES : writes ../found.js. NAMES: lines "key | name | number in REDUCED's id"; everything else that is good enough goes to WILD, unnamed."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))+'/'; C = [json.loads(l) for l in open(sys.argv[1])]; R = {}
for l in open(sys.argv[2]):
    if l[0] == '{': d = json.loads(l); R[d['id']] = d if d['id'] not in R or len(d['steps']) <= len(R[d['id']]['steps']) else R[d['id']]
N = [[x.strip() for x in l.split('|')] for l in open(sys.argv[3]) if l.strip() and l[0] != '#']; used = {int(n[2]) for n in N}
def fine(i, c): return i not in used and c['n'] >= 6 and c['c'] <= 60 and c['slack'] < 8 and c['n']-0.5*(c['c']+1-c['n']) > 1 and len(c['steps']) <= 8
W = sorted((c for i, c in enumerate(C) if fine(i, c)), key=lambda c: json.dumps(c['steps']))
out = "'use strict';\n/* found.js: figures that came out of random movements (find/search.js). Movements after Opening A. Made by find/found.py. */\nconst FOUND = {\n"
out += ''.join(f"  {k}: [{json.dumps(n)}, {json.dumps(';'.join(R[int(i)]['steps']))}],\n" for k, n, i in N)+'};\nconst WILD = [\n'+''.join('  '+json.dumps(';'.join(c['steps']))+',\n' for c in W)+'];\n'
open(H+'../found.js', 'w').write(out); print(len(N), 'with a name,', len(W), 'without')
