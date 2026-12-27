"""check.py : do the movements of the found figures, as the page writes them down for hands, really give these figures?
Two models that have nothing in common but the rules make every figure: string.js, a string in space that is pulled tight, and tangle.hpp, which only knows crossings. After every movement both figures get two numbers (a key and a bracket, bracket.hpp) that don't depend on the drawing; all must agree.
Needs clang++. If it lives in a container, CLANG holds the words that go before "bash -c ...", with {dir} for the folder."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0, H+'..')
from run import run
F = ('string.js', 'figures.js', 'words.js', 'found.js'); P = 12
JS = open(H+'gauss.js').read()+'''
const all=[...Object.values(FOUND).map(f=>f[1]),...WILD].filter((_,i)=>i%PARTS==KEY);
for(const r of all){const f=new Figure(),S=sayAll(r.split(';')).steps.slice(1),L=[];openingA(f);for(const [t,M] of S)for(const m of M){doStep(f,m);L.push(m.replace(' close',''));say(L.join(';')+'\\t'+gauss(f));}}'''
with ThreadPoolExecutor(P) as X: out = '\n'.join(X.map(lambda k: run(f'const KEY={k},PARTS={P};\n'+JS, F), range(P)))+'\n'
want = set(run("for(const f of Object.values(FOUND))say(f[1]);for(const w of WILD)say(w)", F).split('\n')); d = tempfile.mkdtemp(dir=os.environ.get('TMPDIR'))
for f in ('tangle.hpp', 'recipe.hpp', 'bracket.hpp', 'agree.cpp'): shutil.copy(H+f, d)
print(*[l for l in out.split('\n') if l.startswith('ERROR')], sep='\n', end=''); open(d+'/in', 'w').write(out); pre = os.environ.get('CLANG', '').format(dir=d); cmd = 'clang++ -O2 -std=c++20 -o agree agree.cpp && ./agree < in > out'
subprocess.run(pre.split()+['bash', '-c', cmd] if pre else ['bash', '-c', cmd], cwd=d, check=True)
R = [l.split('\t') for l in open(d+'/out').read().splitlines()]; whole = [r for r in R if r[0] in want]; bad = [r[0] for r in whole if r[1] != r[2]]
print(len(whole), 'figures,', len(R), 'positions,', 'different:', bad or 'none', 'missing:', sorted(want-{r[0] for r in whole}) or 'none'); shutil.rmtree(d); sys.exit(bool(bad) or not want or {r[0] for r in whole} != want)
