"""python3 known.py KNOWN FINDS... : KNOWN has figures that people know (lines of JSON with p, c, steps, name); how often did the search come upon each of them, right way up or upside down?"""
import json, sys
from pictures import looks, equal
K = [json.loads(l) for l in open(sys.argv[1]) if l[0] == '{']; D = [json.loads(l) for f in sys.argv[2:] for l in open(f) if l[0] == '{']; G = [looks(d['p']) for d in D]
for k in K:
    A = looks(k['p']); L = sorted(((equal(A, x), d['c'], '; '.join(d['steps'])) for d, x in zip(D, G)), reverse=True)
    hit = [x for x in L if x[0] >= 0.95]; print(k.get('name', '; '.join(k['steps'])), k['c'], 'crossings: found', len(hit), 'times; nearest', [(round(a, 2), c, t) for a, c, t in L[:2]])
print(len(D), 'finds')
