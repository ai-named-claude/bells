"""roth_check.py : makes every figure of roth.js in the slow model with the page's own steps, lays it into Roth's drawing (lead.js, as the page does) and compares all crossings, passes and finger loops with the tracing (same.py), and before and after with the bracket. Then the same with one crossing of the drawing turned, which must fail."""
import json, os, random, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H+'/..']
from run import run; from same import same, crossings; from bracket import code; from sheets import D, drawn
SHEETS = json.load(open(H+'/../roth/sheets.json')); F = ('string.js', 'figures.js', 'words.js', 'lead.js', 'roth.js', 'back/gauss.js')
JS = '''const w=ROTH[KEY][3],s=typeof w=='string'?sayAll(w.split(';')).steps.slice(1):w,f=new Figure(),A=OPEN_A.slice();if(ROTH[KEY][5])A.splice(2,2,A[3],A[2]);for(const m of [...A,...s.flatMap(x=>x[1])])doStep(f,m);
const a=gauss(f),r=lead(f,SHAPE);say(JSON.stringify([a,gauss(f),r]));'''
def one(k): return json.loads(run(f'const KEY={k!r},SHAPE={json.dumps(SHEETS[k])};\n'+JS, F))
def turned(line, n):
    return ' '.join(t if t[0] == 'e' or t[1:-1] != n else ('u' if t[0] == 'o' else 'o')+n+('-' if t[-1] == '+' else '+') for t in line.split())
if __name__ == '__main__':
    bad = 0; random.seed(3); K = set(run("say(Object.keys(ROTH).join(' '))", ('roth.js',)).split()); assert K == set(D) == set(SHEETS), K ^ set(D)
    with ThreadPoolExecutor(12) as X: R = dict(zip(D, X.map(one, D)))
    for k, (a, b, r) in R.items():
        d = drawn(*D[k]); n = random.choice([t[1:-1] for t in d.split() if t[0] == 'o']); w = turned(d, n); good = [same(b, d), code(a) == code(d), code(b) == code(d), not same(b, w), code(b) != code(w)]; bad += not all(good)
        print(k, 'as drawn' if all(good) else 'BAD '+str(good), f'{crossings(d)} crossings, {crossings(a)} when made; off by at most {r["worst"]}')
    print(len(R), 'figures', 'BAD '+str(bad) if bad else 'ALL GOOD'); sys.exit(bool(bad))
