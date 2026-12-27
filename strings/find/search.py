"""python3 search.py OUT SECONDS WORKERS FIRST-SEED ROUNDS : many browsers at once, each with its own seed; the finds go to OUT as lines of JSON."""
import sys, os, concurrent.futures as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..'); from run import run
out, sec, W, first, rounds = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); src = open(H+'/search.js', encoding='utf-8').read()
def one(s):
    try: return run(f'const SEED={s},SECONDS={sec};\n'+src)
    except BaseException as e: return f'# seed {s}: {type(e).__name__} {e}'
with F.ThreadPoolExecutor(W) as X, open(out, 'a', encoding='utf-8') as o:
    for r in X.map(one, range(first, first+W*rounds)): o.write(r.strip()+'\n'); o.flush()
