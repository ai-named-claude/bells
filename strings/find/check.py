"""python3 check.py CLUSTERS OUT WORKERS [LEAST-FIELDS] : makes every different find once more with the engine of today, four to a browser."""
import json, os, sys, concurrent.futures as F
H = os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0, H+'..'); from run import run; from pictures import looks, equal
r = lambda f: open(H+f, encoding='utf-8').read(); s = r('search.js'); look = s[s.index('// the string as black cells'):s.index('const count =')]; src = r('../tests/tools.js').replace("'use strict';", '')+look+r('check.js')
C = [json.loads(l) for l in open(sys.argv[1])]; low = int(sys.argv[4]) if len(sys.argv) > 4 else 5; C = [c for c in C if c['n'] >= low and c['c'] <= 75]; L = [';'.join(c['steps']) for c in C]; T = {';'.join(c['steps']): c['times'] for c in C}
def one(a):
    for k in range(2):
        try: return run('const LIST='+json.dumps(a)+';\n'+src, ('string.js', 'figures.js', 'words.js'))
        except BaseException as e: err = str(e)
    return '# '+err+' '+json.dumps(a)
n = ok = 0; K = []
with F.ThreadPoolExecutor(int(sys.argv[3])) as X:
    for t in X.map(one, [L[i:i+4] for i in range(0, len(L), 4)]):
        for l in t.splitlines():
            if l[:1] != '{': print(l[:200]); continue
            d = json.loads(l); n += 1
            if 'error' in d: print('error', d['error'], d['L']); continue
            d['times'] = T[d['L']]; good = d['plain'] and d['sym'][0] >= 0.93 and d['n'] >= low; ok += good
            if not d['plain']: print('NOT PLAIN', d['L'])
            if not good: continue
            A = looks(d['p'])
            for e in K:
                if equal(A, e['g']) >= 0.95 and abs(e['c']-d['c']) <= 3:
                    d['times'] += e['times']; e.update(d, g=A) if len(d['steps']) < len(e['steps']) else e.update(times=d['times']); break
            else: K.append({**d, 'g': A})
for d in K: del d['g']
open(sys.argv[2], 'w').write(''.join(json.dumps(d)+'\n' for d in K)); print(len(L), 'made again', n, 'good', ok, 'different', len(K))
