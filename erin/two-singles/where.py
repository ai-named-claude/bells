"""Two singles (567) in Erin Triples. Between them the sixes are rung backwards; read forwards, the peal is two paths with plain and bob only: one begins at the start u = 1234567, the other at uX = 2143567 (X: the first two pairs exchanged);
one ends with the six that starts with v, the other with the six v' whose last row is that of v, times X. All 840 sixes are used. Which v do the equations allow (each six once, at each ring as many ends as starts)?
In a container with numpy: python3 where.py"""
import numpy as np
from itertools import permutations
pl=lambda s:s[2]+s[0]+s[4]+s[1]+s[6]+s[3]+s[5]; bo=lambda s:s[2]+s[0]+s[4]+s[1]+s[3]+s[5]+s[6]; X=lambda u:u[1]+u[0]+u[3]+u[2]+u[4:]
ev=[''.join(p) for p in permutations('1234567') if sum(p[i]>p[j] for i in range(7) for j in range(i,7))%2==0]; N={s:i for i,s in enumerate(ev)}
pb={bo(s):s for s in ev}
clump={}
for s in ev: clump.setdefault(s[3:],len(clump))
ring={}; n=0; into={}
for s in ev:
    if s in ring: continue
    a=s; b=pb[pl(a)]; c=pb[pl(b)]; assert pb[pl(c)]==a
    for x in (a,b,c): ring[x]=n; into[pl(x)]=n
    n+=1
assert n==840 and len(clump)==840
A=np.zeros((1680,2520),dtype=np.int64)
for s in ev: A[clump[s[3:]],N[s]]+=1; A[840+ring[s],N[s]]+=1; A[840+into[s],N[s]]-=1
u='1234567'; cand=[]
prevX=lambda v: pb[X(bo(v))]                      # the six whose last row is that of v, times X: all calls keep X
R=[]
for v in ev:
    w=prevX(v); b=np.zeros(1680,dtype=np.int64); b[:840]=1
    # sum over ends used in the ring (without v, v') = sum over starts used (without u, uX)
    for x in (v,w): b[840+ring[x]]+=1
    for x in (u,X(u)): b[840+into[x]]-=1
    # u, uX must be starts and v, w starts of their sixes: they may not share a six in different ways
    R.append(b)
R=np.array(R).T
ok=np.ones(len(ev),bool)
for p in (2,3,5,1000003):
    M=np.concatenate([A,R],axis=1)%p; r=0
    for c in range(2520):
        z=np.nonzero(M[r:,c])[0]
        if len(z)==0: continue
        z=z[0]+r
        if z!=r: M[[r,z]]=M[[z,r]]
        M[r]=M[r]*pow(int(M[r,c]),-1,p)%p
        o=np.nonzero(M[:,c])[0]; o=o[o!=r]; M[o]=(M[o]-M[o,c][:,None]*M[r])%p; r+=1
        if r==1680: break
    good=~(M[r:,2520:]%p).any(axis=0); print('mod',p,'rank',r,'allowed v:',good.sum(),flush=True); ok&=good
import collections
for i in np.nonzero(ok)[0]:
    v=ev[i]; end=None
    s=v
    for q in (3,1,3,1,3):
        t=list(s); j=0
        while j<7:
            if j+1==q: j+=1
            else: t[j],t[j+1]=t[j+1],t[j]; j+=2
        s=''.join(t)
    back=s[4:]; same={i:x for i,x in enumerate(back) if u[4+i]==x}
    print('v',v,"v'",prevX(v),'last row',s,'then plain',pl(v),'bob',bo(v),'| singles over',back,'and',u[4:],'same bell in',[('5ths','6ths','7ths')[i] for i in same], '| ordinary joint' if u in (pl(v),bo(v)) or X(u) in (pl(v),bo(v)) else '')
