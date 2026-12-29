"""collect.py DIR : makes peals.txt and the tables in README.md from the results of few.cpp (files r.tBELLS.CALLS.STEPS.PLACE in DIR). Every calling is turned so that it starts from rounds and rung by ring.py."""
import re, sys, os
from ring import ring, B
from table import make
D=sys.argv[1]; out=[]; tab={}; short={}
def best(f):                                                          # the number of calls, the lengths, one calling for the shortest
    t=open(f).read().split('\n'); r=[]; last=0
    for i,l in enumerate(t):
        m=re.match(r'(\d+) calls: (\d+) blocks',l)
        if not m: continue
        last=int(m[1])
        if int(m[2]): r.append((last,[int(x) for x in re.findall(r'(\d+) leads =',l)],t[i+1].split(':')[1].split()))
    return r,last
for n in (12,10,8):
    for e in (2,n):
        for s in range(1,n-1):
            if n==10 and s%3==0: continue
            for c in ('bob','both'):
                f='%s/r.t%d.%s.%d.%d'%(D,n,c,s,e)
                if not os.path.exists(f): continue
                r,last=best(f); lh=''.join(B[i] for i in make(n,'bob',str(s),e)[4]); lh=lh; tab.setdefault((n,e,s,lh),{})
                if not r: tab[n,e,s,lh][c]=(None,last+1,None); continue
                k,leads,w=r[0]; w=[x[0]+('s' if x[1:]=='s' else '') for x in w]; got=None
                for v in sorted((w[i:]+w[:i] for i in range(k)),key=lambda v:['MWH'.index(x[0])*2+len(x)-1 for x in v]):     # of all places to begin, the first in the order M, W, H
                    q=ring(n,lh,'2' if e==2 else B[n-1],' '.join(v))
                    if q and q[2] and q[0]==min(leads): got=' '.join(v); break
                assert got,f; tab[n,e,s,lh][c]=(k,[x*4*n for x in leads],got); out.append((n,lh,'2' if e==2 else B[n-1],got,k,min(leads)*4*n))
for r in tab.values():                                                # a calling with bobs only is also one with bobs and singles
    if 'both' in r and r['both'][0] is None and r['bob'][0] is not None and r['both'][1]>=r['bob'][0]: r['both']=r['bob']
seen=set(); L=['# bells, plain lead head, place made at the lead end, calling from rounds (made by collect.py)']
for n,lh,e,w,k,l in out:
    x='%d %s %s %s'%(n,lh,e,w)
    if x not in seen: seen.add(x); L.append(x)
open('peals.txt','w').write('\n'.join(L)+'\n')
CODE={12:'a b c c1 c2 d2 d1 d e f g h j j1 j2 k2 k1 k l m',10:'a b c c1 d1 d e f g h j j1 k1 k l m',8:'a b c d e f g h j k l m'}
T=[]
for (n,e,s,lh),r in tab.items():
    code=CODE[n].split()[(0 if e==2 else n-2)+s-1]
    def cell(x): return '' if x is None else '%d or more'%x[1] if x[0] is None else '**%d** (%s)'%(x[0],', '.join('%d'%y for y in x[1]))
    T.append((n,'| %s | %s | %s | %s | %s | %s |'%(lh,code,'2nds' if e==2 else {12:'12ths',10:'10ths',8:'8ths'}[n],cell(r.get('bob')),cell(r.get('both')),(r.get('bob') or (0,0,''))[2] or '')))
w='';
for n in (12,10,8):
    if n!=8: w+='\n### %s\n\n| lead head | code | lead end | bobs only | with singles | a calling with bobs only |\n|---|---|---|---|---|---|\n'%{12:'Maximus, 5040 changes or more',10:'Royal, 5000 changes or more'}[n]+'\n'.join(x[1] for x in T if x[0]==n)+'\n'
    else: w+='\n### Major, 5024 changes or more\n\n| lead head | code | lead end | bobs only | a calling |\n|---|---|---|---|---|\n'+'\n'.join('|'.join(c for i,c in enumerate(x[1].split('|')) if i!=5) for x in T if x[0]==n)+'\n'
r=open('README.md').read(); a,b='<!-- tables -->\n','<!-- end of tables -->'; i=r.index(a)+len(a); j=r.index(b); open('README.md','w').write(r[:i]+w+'\n'+r[j:])
print(len(out),'callings')
