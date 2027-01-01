"""The same 526 questions as place_maps.py, in other clauses: no variables for the calls, but the 17 legal patterns at each of the 840 joints.
Written by a second reader (another instance of Claude) from the words of README.md alone.
python3 second_encoding.py hex WORKERS kissat|cadical        mixed, mixedodd: every block may be read either way; plant: a control"""
import sys,subprocess,time
from itertools import permutations,combinations,product
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
mode,W,solver=sys.argv[1],int(sys.argv[2]),sys.argv[3]
CH={3:(1,0,2,4,3,6,5),1:(0,2,1,4,3,6,5),7:(1,0,3,2,5,4,6),5:(1,0,3,2,4,6,5)}
comp=lambda r,p: tuple(r[i] for i in p)
def last(r):
    for c in (3,1,3,1,3): r=comp(r,CH[c])
    return r
par=lambda r: sum(r[i]>r[j] for i in range(7) for j in range(i+1,7))%2
R=list(permutations(range(7)))
U=[r for r in R if par(r)==0] if mode in('hex','plant') else R
num={r:i+1 for i,r in enumerate(U)}
cl=[]
S6=defaultdict(list)
for r in U:
    # the six as a set of rows, named by the least of them
    s=[r]; 
    for c in (3,1,3,1,3): s.append(comp(s[-1],CH[c]))
    S6[min(s)].append(num[r])
assert len(S6)==840
for v in S6.values():
    cl.append(v); cl+=[[-a,-b] for a,b in combinations(v,2)]
# hexagons (Q-sets): sources and targets; allowed patterns from perfect matchings, no call variables
T={r:(comp(last(r),CH[7]),comp(last(r),CH[5])) for r in U}
F=defaultdict(list)
for r,(a,b) in T.items(): F[a].append(r);F[b].append(r)
seen=set();nh=0
for r in U:
    if r in seen: continue
    so=[r];ta=[]
    while True:
        new=[t for s in so for t in T[s] if t not in ta]
        ta+=list(dict.fromkeys(new))
        ns=[s for t in ta for s in F[t] if s not in so]
        if not ns: break
        so+=list(dict.fromkeys(ns))
    assert len(so)==3==len(ta); seen|=set(so);nh+=1
    names=[num[s] for s in so]+[num[t] for t in ta]
    ok=set()
    for c in product((None,0,1),repeat=3):
        tt=[T[s][k] for s,k in zip(so,c) if k is not None]
        if len(set(tt))==len(tt): ok.add(tuple(int(k is not None) for k in c)+tuple(int(t in tt) for t in ta))
    for p in product((0,1),repeat=6):
        if p not in ok:
            lits=[-n if b else n for n,b in zip(names,p)]
            if len(set(map(abs,lits)))<6:
                d={}
                if any(d.setdefault(abs(l),l)!=l for l in lits): continue
                lits=list(d.values())
            cl.append(lits)
print('hexagons',nh,'allowed patterns',len(ok),'clauses',len(cl),flush=True)
body=''.join(' '.join(map(str,c))+' 0\n' for c in cl)
one=tuple(range(7))
def groups(odd):
    seen=set();out=[]
    for k in R:
        if k==one or k in seen or par(k)!=odd: continue
        p=[k]
        while comp(p[-1],k)!=one: p.append(comp(p[-1],k))
        o=len(p)+1
        if o in(2,3,5,7): seen|=set(p);out.append((o,k))
    return out
def ask(job):
    o,k=job
    ex=''.join(f'-{i} {num[comp(r,k)]} 0\n' for r,i in num.items())
    t=f'p cnf {len(U)} {len(cl)+len(U)}\n'+body+ex
    cmd=['kissat','-q','--time=50'] if solver=='kissat' else ['cadical','-q','-t','50']
    r=subprocess.run(cmd,input=t,capture_output=True,text=True)
    m=None
    if r.returncode==10:
        m={int(x) for l in r.stdout.splitlines() if l.startswith('v') for x in l[1:].split()}
        S={q for q,i in num.items() if i in m}
        assert len(S)==840 and {comp(q,k) for q in S}==S
    return o,k,r.returncode
G=groups(1 if mode=='mixedodd' else 0)
print(mode,solver,'groups',sorted(Counter(o for o,_ in G).items()),flush=True)
t0=time.time();res=Counter()
with ThreadPoolExecutor(W) as ex:
    for o,k,c in ex.map(ask,G):
        res[o,c]+=1
        if c!=20: print(' ',c,o,''.join(str(i+1) for i in k),flush=True)
print(mode,sorted(res.items()),f'{time.time()-t0:.0f} s')
