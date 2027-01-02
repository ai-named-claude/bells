# The laziest year (numpy).  python3 lazy.py POS OUT : for every limit "never more than M pieces in a night" the least sum for the ring of 365 days,
# then the plan that is written out: least sum, then the cheapest 29 February beside it, then the least sum of squares.
import numpy as np, sys, collections
N='LNPUVYZR'; X=[l.strip() for l in open(sys.argv[1])]; assert len(X)==59787
LN=[31,29,31,30,31,30,31,31,30,31,30,31]; names=[(m+1,d) for m in range(12) for d in range(1,LN[m]+1)]; by={n:[] for n in names}
for s in X:
    e=[i for i,c in enumerate(s) if c=='.']; k=(e[0]+1,e[1]-11)
    if k in by: by[k].append(s)
mask={n:np.array([[sum(1<<i for i,c in enumerate(s) if c==p) for p in N] for s in by[n]],dtype=np.int64) for n in names}
cost=lambda a,b:(mask[a][:,None,:]!=mask[b][None,:,:]).sum(2).astype(np.int64)
days=[n for n in names if n!=(2,29)]; D=len(days); assert D==365
INF=10**12
def ring(C):
    A=C[0]
    for c in C[1:]: A=(A[:,:,None]+c[None,:,:]).min(1)
    return A.diagonal()
base=[cost(days[k],days[(k+1)%D]) for k in range(D)]
for M in range(8,0,-1):
    r=ring([np.where(c<=M,c,INF) for c in base]).min(); print('never more than',M,'pieces:',int(r) if r<INF else 'impossible',flush=True)
    if r>=INF: break
feb=days.index((2,28)); via=(cost((2,28),(2,29))[:,:,None]+cost((2,29),(3,1))[None,:,:]); way=via.argmin(1); via=via.min(1)
def plan(limit):
    C=[np.where(c<=limit,c*10**9+c*c,INF*10**4) for c in base]; C[feb]=C[feb]+via*10**6
    r=ring(C); s=int(r.argmin()); T=[np.full(len(by[days[0]]),INF*10**5)]; T[0][s]=0; F=[]
    for c in C: Z=T[-1][:,None]+c; F.append(Z.argmin(0)); T.append(Z.min(0))
    at=s; w=[s]
    for f in reversed(F): at=int(f[at]); w.append(at)
    w=w[::-1]; assert w[0]==w[-1]==s
    out=[(days[k],by[days[k]][w[k]],int(base[k][w[k],w[k+1]])) for k in range(D)]
    f29=by[(2,29)][way[w[feb],w[feb+1]]]; x=int(via[w[feb],w[feb+1]]); tot=sum(o[2] for o in out)
    print('limit',limit,'sum',tot,'leap year',tot-out[feb][2]+x,'nights',sorted(collections.Counter(o[2] for o in out).items()),'optimal starts',int((r//10**9==r.min()//10**9).sum()))
    return out,f29
for L in (8,7,6,5):
    try: o,f=plan(L)
    except AssertionError: print('limit',L,'no'); continue
    with open(f'{sys.argv[2]}.{L}','w') as g:
        for (m,d),s,c in o:
            g.write(f'{m:02d}-{d:02d} {s} {c}\n')
            if (m,d)==(2,28): g.write(f'02-29 {f} -\n')
