"""build.py : puts everything into one file, index.html. The small pictures of the finished figures are made by the figures themselves (ends.json, kept until a figure changes)."""
import base64, hashlib, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))+'/'; r = lambda f: open(H+f, encoding='utf-8').read()
SHEETS = {k: dict(v, img='data:image/png;base64,'+base64.b64encode(open(H+f'roth/{k}.png', 'rb').read()).decode()) for k, v in json.loads(r('roth/sheets.json')).items()}
sum_ = hashlib.sha256((r('string.js')+r('figures.js')+r('words.js')+r('found.js')+r('lead.js')+r('roth.js')+r('roth/sheets.json')).encode()).hexdigest()[:16]; E = json.loads(r('ends.json')) if os.path.exists(H+'ends.json') else {}
if E.get('of') != sum_:
    from concurrent.futures import ThreadPoolExecutor
    from run import run
    JS = '''const F=FIGURES[%r],f=new Figure(); let p; for(const [t,L] of F.steps){ for(const s of L) doStep(f,s); if(F.trick&&f.crossings().length) p=f.p; } for(const s of F.end) doStep(f,s); if(!F.trick) p=f.p; OUT.push(JSON.stringify(p.map(a=>a.map(x=>+x.toFixed(2)))));'''
    keys = ['osage', 'ribs', 'spear', 'dogs', 'stars', 'mouse']
    with ThreadPoolExecutor(6) as ex: E = {'of': sum_, 'ends': dict(zip(keys, map(json.loads, ex.map(lambda k: run(JS % k), keys))))}
    # the found ones: the picture without the points that lie on straight pieces
    MF = '''const L=FOUND[%r][1].split(';'),s=sayAll(L),f=new Figure(); for(const [t,M] of s.steps) for(const m of M) doStep(f,m); for(const m of endOf(s.held)) doStep(f,m);\n'''
    MR = '''const K=%r,w=ROTH[K][3],s=typeof w=='string'?sayAll(w.split(';')).steps.slice(1):w,f=new Figure(),A=OPEN_A.slice(); if(ROTH[K][5]) A.splice(2,2,A[3],A[2]); for(const m of [...A,...s.flatMap(x=>x[1])]) doStep(f,m); lead(f,SHAPE);\n'''
    THIN = '''const thin=(p,e)=>{ if(p.length<3) return p; const a=p[0],b=p[p.length-1],d=[0,1,2].map(i=>b[i]-a[i]),q=d[0]*d[0]+d[1]*d[1]+d[2]*d[2]||1e-9; let m=0,k=0; for(let i=1;i<p.length-1;i++){ const t=Math.max(0,Math.min(1,[0,1,2].reduce((s,j)=>s+(p[i][j]-a[j])*d[j],0)/q)),r=Math.hypot(...[0,1,2].map(j=>p[i][j]-a[j]-t*d[j])); if(r>m){m=r;k=i;} } return m<e?[a,b]:[...thin(p.slice(0,k+1),e).slice(0,-1),...thin(p.slice(k),e)]; };
      const n=f.p.length,h=n>>1; OUT.push(JSON.stringify([...thin(f.p.slice(0,h+1),0.035).slice(0,-1),...thin([...f.p.slice(h),f.p[0]],0.035).slice(0,-1)].map(a=>a.map(x=>+x.toFixed(2)))));'''
    import re; found = re.findall(r'^  (\w+): \[', r('found.js'), re.M); FILES = ('string.js', 'figures.js', 'words.js', 'found.js')
    with ThreadPoolExecutor(6) as ex: E['ends'].update(zip(found, map(json.loads, ex.map(lambda k: run(MF % k+THIN, FILES), found)))); E['ends'].update(zip(['roth-'+k for k in SHEETS], map(json.loads, ex.map(lambda k: run('const SHAPE='+json.dumps({x: SHEETS[k][x] for x in ('corners', 'ways')})+';'+MR % k+THIN, (*FILES, 'roth.js', 'lead.js')), SHEETS))))
    open(H+'ends.json', 'w').write(json.dumps(E, separators=(',', ':')))
code = '\n'.join(r(f).replace("'use strict';", '') for f in ('string.js', 'figures.js', 'words.js', 'found.js', 'lead.js', 'roth.js', 'stage.js')); assert '</script' not in code+r('page.js')
page = r('page.html')
for a, b in (('/*CODE*/', "'use strict';\n"+code), ('/*ENDS*/', json.dumps(E['ends'], separators=(',', ':'))), ('/*SHEETS*/', json.dumps(SHEETS, separators=(',', ':'))), ('/*TOMAHAWKS*/', 'data:image/png;base64,'+base64.b64encode(open(H+'roth/tomahawks.png', 'rb').read()).decode()), ('/*PAGE*/', r('page.js'))): assert page.count(a) == 1, a; page = page.replace(a, b)
open(H+'index.html', 'w', encoding='utf-8').write(page); print('index.html', len(page.encode())//1000, 'kB')
