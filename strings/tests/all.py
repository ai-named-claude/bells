"""all.py : runs the tests of the engine for all six figures, side by side. The page has its own test, page_test.py."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
T = os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0, os.path.dirname(T[:-1])); from run import run
FIGS = ['osage', 'stars', 'ribs', 'dogs', 'spear', 'mouse']; tools = open(T+'tools.js', encoding='utf-8').read()
KNOTS = '''const knot=(X,n=120)=>{const f=new Figure(); for(const g in f.pegs) f.pegs[g].on=false; f.p=[...Array(n).keys()].map(i=>X(2*Math.PI*i/n)); f.v=f.p.map(()=>[0,0,0]); return f;};
const a=alexander(knot(t=>[2*Math.sin(t)+4*Math.sin(2*t),2*Math.cos(t)-4*Math.cos(2*t),-Math.sin(3*t)])),b=alexander(knot(t=>[(4+2*Math.cos(2*t))*Math.cos(3*t),(4+2*Math.cos(2*t))*Math.sin(3*t),2*Math.sin(4*t)])),c=alexander(knot(t=>[4*Math.sin(2*t)+Math.sin(5*t),3*Math.cos(3*t)+Math.cos(4*t),t],400));
say('known knots: trefoil',a.atMinus1,'figure eight',b.atMinus1,'a tangled plain loop',c.atMinus1,a.atMinus1==3&&b.atMinus1==5&&!a.plain&&!b.plain&&c.plain?'good':'BAD');'''
jobs = [('', KNOTS)]+[(k, open(T+t+'.js', encoding='utf-8').read()) for t in ('plain', 'lap', 'planted', 'shaken') for k in FIGS if (t, k) != ('lap', 'mouse')]+[('mouse', open(T+'mouse.js', encoding='utf-8').read())]
with ThreadPoolExecutor(8) as ex: out = list(ex.map(lambda j: run(f'const KEY={j[0]!r};\n'+tools+j[1]), jobs))
print('\n'.join(out)); bad = [o for o in out if 'BAD' in o or 'ERROR' in o]
n = [o.split() for o in out if ' planted ' in o]; print('planted', sum(int(x[2]) for x in n), 'noticed', sum(int(x[4]) for x in n)); print('ALL GOOD' if not bad and len(out) == 25 else 'BAD'); sys.exit(bool(bad))
