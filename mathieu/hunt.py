"""hunt.py SEED SECONDS MIDDLE : a true round block of all 95,040 rows, x at every other change, bell 1 plain hunting throughout, in 11 equal parts.
With bell 1 in places 2 to 5 the change that is not x has to be 18ET, in 8 to 11 it has to be 125T (or bell 1 would not hunt). In 6-7 both would do; MIDDLE (a = 125T, b = 18ET) fixes it for good.
So half a lead is always the same, and at the lead and at the back there is a choice. The rows there hang together in eights (125T and 18ET in turn): each eight has to be all 125T or all 18ET.
Folded by a renaming of order 11 that keeps bell 1: 90 + 90 eights. Looks for a setting with a single block."""
import sys, random, time, math
from m12 import *
seed,sec,mid=int(sys.argv[1]),float(sys.argv[2]),sys.argv[3]; rg=random.Random(seed); PN={'x':X,'a':A_,'b':B_}
R=reach(); g=min(r for r in R if r[0]==0 and cycles(r)==(11,1)); G=[I]
for _ in range(10): G.append(mul(g,G[-1]))
half=['x','b','x','b','x',mid,'x','a','x','a','x']                # bell 1 from place 1 to place 12
ends=[r for r in R if r[0]==0 or r[11]==0]; rep={}; reps=[]
for r in ends:
    if r in rep: continue
    for k,h in enumerate(G): rep[mul(h,r)]=(len(reps),k)            # row = g^k (representative)
    reps.append(r)
n=len(reps); assert n==1440
def go(r,w):
    for p in w: r=then(r,PN[p])
    return r
chain=[rep[go(r,half if r[0]==0 else half[::-1])] for r in reps]    # the other end of the half lead
turn={p:[rep[then(r,PN[p])] for r in reps] for p in 'ab'}
eight=[-1]*n; ne=0
for v in range(n):
    if eight[v]<0:
        q=[v]; eight[v]=ne
        for u in q:
            for p in 'ab':
                w=turn[p][u][0]
                if eight[w]<0: eight[w]=ne; q.append(w)
        assert len(q)==8; ne+=1
assert ne==180
ta,tb,cw,ck=[t[0] for t in turn['a']],[t[0] for t in turn['b']],[c[0] for c in chain],None
def blocks(s):                                                      # number of folded blocks
    seen=bytearray(n); c=0
    for v in range(n):
        if seen[v]: continue
        c+=1; u=v
        while not seen[u]:
            seen[u]=1; u=cw[u]; seen[u]=1; u=tb[u] if s[eight[u]] else ta[u]
    return c
def word(s):                                                        # ring it: from bell 1 at lead, just after the lead end, until the first row comes back
    start=next(r for r in reps if r[0]==0); r=start; w=[]
    while True:
        up=r[0]==0; h=half if up else half[::-1]; r=go(r,h); p='ab'[s[eight[rep[r][0]]]]; r=then(r,PN[p]); w+=h+[p]
        if r==start: return ''.join(w)
if __name__=='__main__':
    s=[rg.randrange(2) for _ in range(ne)]; e=blocks(s); best=e; t0=time.time(); it=0; T0,T1=1.5,0.15
    print('starts with',e,'folded blocks',flush=True)
    while time.time()-t0<sec:
        it+=1; T=T0*(T1/T0)**((time.time()-t0)/sec); i=rg.randrange(ne); s[i]^=1; f=blocks(s)
        if f<=e or rg.random()<math.exp((e-f)/T): e=f
        else: s[i]^=1
        if e<best: best=e; print(it,best,flush=True)
        if e==1:
            w=word(s); print('one folded block, rung length',len(w),flush=True)
            if len(w)==95040: open('found-%s-%d.txt'%(mid,seed),'w').write(w+'\n'); break
    print('done',it,'tries, best',best)
