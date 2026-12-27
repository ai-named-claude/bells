"""build.py : puts everything into one file, index.html. The small pictures of the finished figures are made by the figures themselves (ends.json, kept until a figure changes)."""
import hashlib, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))+'/'; r = lambda f: open(H+f, encoding='utf-8').read()
sum_ = hashlib.sha256((r('string.js')+r('figures.js')).encode()).hexdigest()[:16]; E = json.loads(r('ends.json')) if os.path.exists(H+'ends.json') else {}
if E.get('of') != sum_:
    from concurrent.futures import ThreadPoolExecutor
    from run import run
    JS = '''const F=FIGURES[%r],f=new Figure(); let p; for(const [t,L] of F.steps){ for(const s of L) doStep(f,s); if(F.trick&&f.crossings().length) p=f.p; } for(const s of F.end) doStep(f,s); if(!F.trick) p=f.p; OUT.push(JSON.stringify(p.map(a=>a.map(x=>+x.toFixed(2)))));'''
    keys = ['osage', 'ribs', 'spear', 'dogs', 'stars', 'mouse']
    with ThreadPoolExecutor(6) as ex: E = {'of': sum_, 'ends': dict(zip(keys, map(json.loads, ex.map(lambda k: run(JS % k), keys))))}
    open(H+'ends.json', 'w').write(json.dumps(E, separators=(',', ':')))
code = '\n'.join(r(f).replace("'use strict';", '') for f in ('string.js', 'figures.js', 'stage.js')); assert '</script' not in code+r('page.js')
page = r('page.html')
for a, b in (('/*CODE*/', "'use strict';\n"+code), ('/*ENDS*/', json.dumps(E['ends'], separators=(',', ':'))), ('/*PAGE*/', r('page.js'))): assert page.count(a) == 1, a; page = page.replace(a, b)
open(H+'index.html', 'w', encoding='utf-8').write(page); print('index.html', len(page.encode())//1000, 'kB')
