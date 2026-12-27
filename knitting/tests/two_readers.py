"""two_readers.py KNITDIR : every row of the six books that the Python readers understand is given to the page's reader as well, in the author's words. Both must see the same number of loops used and left."""
import json, os, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); K = sys.argv[1]+'/'
import lambert, mee, riego2, rows as R0, book
from lambert import ORD, clause_ops
from rows import Odd, use, left
from jsrun import run
out = []; r = lambda f: open(K+f+'.txt', encoding='utf-8').read()
for b in ('33502', '58180'):
    for title, head, RR in lambert.sections(r(b)):
        for k, x in RR:
            try: c = lambert.count(x)
            except Odd: continue
            if c == ('plain',) or c[0] == 'as' or re.search('same as', x): continue
            out.append([b, title, k, re.split(r'(?i)[;,.]? *(?:commence again|these|this|the pattern|n\.b)\b', re.sub(r'\s+', ' ', x.replace('_', '').replace('--', '—')))[0], c[0], c[1]])
L = r('36669').split('\n')[369:1700]
for title, t in riego2.sections(L):
    t = re.sub(r'\s+', ' ', t); m = list(re.finditer(r'((?:\d+(?:st|nd|rd|th)(?:, | and |, and )?)+) (?:rows?|rounds?)--', t))
    for i, x in enumerate(m):
        raw = t[x.end(): m[i+1].start() if i+1 < len(m) else len(t)]; s = riego2.norm(raw); s = re.split(r'(?i)[;.,] *(?:repeat (?:the|these|this)|commence|finish|in all|work until|these|cast off)\b', s)[0].strip(' .;,')
        if re.fullmatch(r'(?i)(plain|purl)', s) or re.search(r'(?i)same as|^as ', s): continue
        try:
            e = re.split(r'(?i)[,;]? *(?:repeat from \*|repeat)?[,;]? *at (?:the )?end of (?:the |every |these )?rows?,?|[,;] *repeat(?: from \*)?', s); body = lambert.plain(e[0]); pre, unit = body.split('*', 1) if '*' in body else ('', body); P, U = clause_ops(pre), clause_ops(unit)
        except Odd: continue
        raw = re.sub(r'(?i)^(?:black and white|green|blue|scarlet|white|colou?red|shaded wool),? ', '', re.split(r'(?i)[;.,] *(?:repeat (?:the|these|this)|commence|finish|in all|work until|these|cast off)\b', raw)[0]); out.append(['36669', title, [int(q) for q in re.findall(r'\d+', x[1])][0], raw.replace('from mark', 'from *'), [use(P), left(P)], [use(U), left(U)]])
import dillmont
for fig, d in dillmont.patterns(r('20776')).items():
    for k, s in d.items():
        s = re.sub(r'^(?:[Ww]ith (?:the )?(?:coarse|fine) thread|8 times): ?', '', re.sub(r'\[A\]|\*', '', s)).strip(' .;,')
        try: u, l = dillmont.count(s)
        except ValueError: continue
        if u or l: out.append(['20776', f'fig. {fig}', k, s, [0, 0], [u, l]])
print('rows', len(out))
JS = '''let same=0,no=[],un=[];for(const [b,t,k,s,p,u] of DATA){let r;try{r=Knit.read(s)}catch(e){un.push([b,t,k,e.message,s.slice(0,110)]);continue}
if(!r.unit){un.push([b,t,k,'no unit',s.slice(0,90)]);continue}const ok=r.pre.some(q=>Knit.use(q)==p[0]&&Knit.left(q)==p[1])&&r.unit.some(q=>Knit.use(q)==u[0]&&Knit.left(q)==u[1]);
ok?same++:no.push([b,t,k,'python',p,u,'page',r.pre.map(q=>[Knit.use(q),Knit.left(q)]),r.unit.map(q=>[Knit.use(q),Knit.left(q)]),s.slice(0,200)])}
say('the same',same,'different',no.length,'not read by the page',un.length);no.forEach(x=>say('DIFFERENT',x));un.forEach(x=>say('not read',x))'''
print(run(JS, json.dumps(out)))
