"""python3 reduce.py FINDS OUT WORKERS ID ID ... : shorter recipes for the chosen finds (line numbers of the sheet), each in its own browser."""
import json, os, sys, concurrent.futures as F
H = os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0, H+'..'); from run import run
f, out, W, ids = sys.argv[1], sys.argv[2], int(sys.argv[3]), list(map(int, sys.argv[4:])); D = [json.loads(l) for l in open(f) if l[0] == '{']; src = open(H+'reduce.js', encoding='utf-8').read()
def one(i):
    d = D[i]
    try: return run('const SECONDS=36,FINDS='+json.dumps([{'id': i, 'steps': d['steps']}])+';\n'+src, ('string.js', 'figures.js', 'words.js'))
    except BaseException as e: return f'# {i}: {e}'
with F.ThreadPoolExecutor(W) as X, open(out, 'a') as o:
    for r in X.map(one, ids):
        o.write(r.strip()+'\n'); o.flush()
        for l in r.splitlines():
            if l[:1] == '{': d = json.loads(l); print(d['id'], d['was'], '->', len(d['steps']), 'same', d['same'], 'crossings', d['c'], '' if d['done'] else '(not finished)', ' | '.join(d['steps']))
            else: print(l[:300])
