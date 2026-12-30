"""all.py : runs the tests of the engine for the six figures of the book and two found ones, side by side. The page has its own test, page_test.py."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
T = os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0, os.path.dirname(T[:-1])); from run import run
FIGS = ['osage', 'stars', 'ribs', 'dogs', 'spear', 'mouse']; tools = open(T+'tools.js', encoding='utf-8').read()
KNOTS = '''const knot=(X,n=120)=>{const f=new Figure(); for(const g in f.pegs) f.pegs[g].on=false; f.p=[...Array(n).keys()].map(i=>X(2*Math.PI*i/n)); f.v=f.p.map(()=>[0,0,0]); return f;};
const a=alexander(knot(t=>[2*Math.sin(t)+4*Math.sin(2*t),2*Math.cos(t)-4*Math.cos(2*t),-Math.sin(3*t)])),b=alexander(knot(t=>[(4+2*Math.cos(2*t))*Math.cos(3*t),(4+2*Math.cos(2*t))*Math.sin(3*t),2*Math.sin(4*t)])),c=alexander(knot(t=>[4*Math.sin(2*t)+Math.sin(5*t),3*Math.cos(3*t)+Math.cos(4*t),t],400));
say('known knots: trefoil',a.atMinus1,'figure eight',b.atMinus1,'a tangled plain loop',c.atMinus1,a.atMinus1==3&&b.atMinus1==5&&!a.plain&&!b.plain&&c.plain?'good':'BAD');'''
jobs = [('', KNOTS)]+[(k, open(T+t+'.js', encoding='utf-8').read()) for t in ('plain', 'lap', 'anylap', 'planted', 'shaken') for K in FIGS if (t, K) != ('lap', 'mouse') for k in ([K+':1e-10', K+':1e-7', K+':1e-4'] if (t, K) in (('shaken', 'ribs'), ('shaken', 'stars')) else [K])]+[('mouse', open(T+'mouse.js', encoding='utf-8').read())]
# found figures whose string passed through itself while the meshes were opened, before the repair of 27 December 2026 (a tight turn round another strand closed up)
TIGHT = ['2 takes 5f;5 takes 1f over 2n 2f;3 takes 2f_;slip 2;drop 5;1 takes 3f over 2n 2f;drop 3', '5 takes 2n;3 takes 5f^;slip 5;drop 1;drop 5;5 takes 3n']
jobs += [(k, open(T+'tight.js', encoding='utf-8').read()) for k in TIGHT]
# what is undone again must leave no trace
jobs += [('%dx5' % s, open(T+'undo.js', encoding='utf-8').read()) for s in range(1, 13)]
def one(j):
    try: return run(f'const KEY={j[0]!r};\n'+tools+j[1], ('string.js', 'figures.js', 'words.js'))
    except SystemExit as e: return f'BAD {j[0]} {j[1][:60]!r}: {e}'
with ThreadPoolExecutor(8) as ex: out = list(ex.map(one, jobs))
print('\n'.join(out)); bad = [o for o in out if 'BAD' in o or 'ERROR' in o]
u = [l.split() for o in out for l in o.splitlines() if l.startswith('undo')]; print('undone', sum(int(x[2]) for x in u), 'different', sum(int(x[4]) for x in u)); n = [o.split() for o in out if ' planted ' in o]; print('planted', sum(int(x[2]) for x in n), 'noticed', sum(int(x[4]) for x in n)); print('ALL GOOD' if not bad and len(out) == 43 else 'BAD'); sys.exit(bool(bad))
