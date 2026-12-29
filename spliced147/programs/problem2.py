"""problem2.py NAME LEADS mirror|mirror-even|all SEED OUT : any group of methods (names as in groups.py) as input for slots.cpp. LEADS per part; every row LEADS/6 times, or n and n+1 times (then slots with OFF=1).
all: every lead in any of its 12 places. mirror: sets that go into themselves under the reflection. The spare leads are chosen so that the equations can be solved in whole numbers (if rows must come equally often)."""
import sys, random, json, collections, itertools, contextlib, io, setup as S, pairs as Q
def sel(name,c): return name=='all' or {(1,1):'S',(1,0):'4D',(0,1):'3D',(0,0):'TB'}[c[3]=='14',c[7]=='36'] in name.split('+')
name,leads,mode,seed,out=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),sys.argv[5]; r=random.Random(seed)
K=[c for c in S.KINDS if sel(name,c)]; spare=leads-sum(S.NEED[c] for c in K); assert spare>=0; ext=leads//6; off=leads%6>0
def odd(p): return sum(p[a]>p[b] for a in range(6) for b in range(a+1,6))%2
ODD={j for j,l in enumerate(S.LEADS) if odd(l[2][0])}; even='even' in mode; mode=mode.replace('-even','')
by=collections.defaultdict(list)
for j,l in enumerate(S.LEADS): by[l[0]].append(j)
if mode=='mirror':
    n=72; vec=Q.half; fine=lambda o:not even or not ODD&set(o); slots=[[(o,vec(o)) for o in Q.OPT[c] if fine(o)] for c in K]; one=lambda c:[((j,),vec((j,))) for j in Q.MIR[c] if fine((j,))]
else:
    n=144
    def vec(js):
        v=[0]*144
        for j in js:
            for x in S.LEADS[j][1]: v[x]+=1
        return tuple(v)
    one=lambda c:[((j,),vec((j,))) for j in by[c]]; slots=[one(c) for c in K for _ in range(S.NEED[c])]
if spare:
    if off: sp=[r.choice(K) for _ in range(spare)]
    else:
        H=Q.hnf([tuple(a-b for a,b in zip(v,s[0][1])) for s in slots for o,v in s[1:]],n); base=[sum(s[0][1][i] for s in slots) for i in range(n)]; miss=Q.red([ext-b for b in base],H,n); R={c:Q.red(one(c)[0][1],H,n) for c in K}
        cl=collections.defaultdict(list)
        for c in K: cl[R[c]].append(c)
        ks=list(cl); fit=[]
        for t in itertools.combinations_with_replacement(range(len(ks)),spare):
            if Q.red([sum(ks[i][z] for i in t) for z in range(n)],H,n)==miss: fit.append(t)
        print(name,leads,mode,'rank',len(H),'classes',len(ks),'choices of classes that fit',len(fit),file=sys.stderr)
        if not fit: print('no spare leads fit: impossible',file=sys.stderr); sys.exit(1)
        t=r.choice(fit); sp=[r.choice(cl[ks[i]]) for i in t]
    slots+=[one(c) for c in sp]
elif not off:
    H=Q.hnf([tuple(a-b for a,b in zip(v,s[0][1])) for s in slots for o,v in s[1:]],n); base=[sum(s[0][1][i] for s in slots) for i in range(n)]
    if any(Q.red([ext-b for b in base],H,n)): print(name,leads,mode,'no solution in whole numbers: impossible',file=sys.stderr); sys.exit(1)
with open(out,'w') as f:
    print(n,ext,len(slots),file=f)
    for s in slots:
        print(len(s),file=f)
        for o,v in s: print(*v,file=f)
json.dump([o for s in slots for o,v in s],open(out+'.txt','w'))
