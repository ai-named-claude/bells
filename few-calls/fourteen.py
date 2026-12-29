"""fourteen.py : why 14 calls are not enough in Mx Maximus. Counting (the way Philip Saddleton did it in 2009) leaves only one case, and that case is small enough to try everything."""
import itertools
from table import make, B
cs,calls,P,out,lh=make(12,'both','10',12); L=11; I=tuple(range(12))
e=[out[0][2*len(calls)*q+1] for q in range(3)]; assert all(line[2*len(calls)*q+2*t+1]==e[q] for line in out for q in range(3) for t in range(2))
gap=[[(P[r]-e[q])%L+1 for r in range(3)] for q in range(3)]
print('leads from call to call:'); [print('  from',a,' '.join('to %s %2d'%(b,gap[i][j]) for j,b in enumerate('MWH'))) for i,a in enumerate('MWH')]
def longest(k):                                                      # the most leads in k calls that lead back to the first one
    m=0
    for z in range(3):
        best=[0 if q==z else -999 for q in range(3)]
        for _ in range(k): best=[max(best[q]+gap[q][r] for q in range(3)) for r in range(3)]
        m=max(m,best[z])
    return m
for k in range(11,18): print(k,'calls: at most',longest(k),'leads,',48*longest(k),'changes')
assert longest(13)<105<=longest(14)
orders=set()                                                         # the cyclic orders of 14 calls with 105 leads or more
def go(w,s):
    if s+longest_from[14-len(w)]<105: return
    if len(w)==15:
        if w[0]==w[-1]: c=w[1:]; orders.add(min(c[i:]+c[:i] for i in range(14)))
        return
    for r in range(3): go(w+(r,),s+gap[w[-1]][r])
longest_from=[0]; f=[0]*3
for _ in range(15): f=[max(gap[q][r]+f[r] for r in range(3)) for q in range(3)]; longest_from.append(max(f))
for q in range(3): go((q,),0)
# where a call takes 23456: from the table, then as a renaming of the bells
to={(q,t):cs[out[0][2*(q*2+t)]][0] for q in range(3) for t in range(2)}
mul=lambda a,b: tuple(a[x] for x in b)
show=lambda c:''.join(B[x] for x in c[1:6])
print('one call takes 23456 to:',', '.join('MWH'[q]+('' if t==0 else 's')+' '+show(c) for (q,t),c in to.items()))
print(len(orders),'orders of 14 calls are long enough')
ever=set()
for o in sorted(orders):
    w=''.join('MWH'[q] for q in o); i=(w*2).index('HWM'); w=(w*2)[i:i+14]; o=['MWH'.index(x) for x in w]; n=sum(gap[a][b] for a,b in zip(o,o[1:]+o[:1]))
    r=I
    for q in o: r=mul(r,to[q,0])
    ends={I}
    for q in o: ends={mul(c,to[q,t]) for c in ends for t in range(2)}
    all_=0; homes=0                                                   # once more, choice by choice
    for t in itertools.product(range(2),repeat=14):
        c=I
        for q,x in zip(o,t): c=mul(c,to[q,x])
        all_+=1; homes+=c==I
    assert (I in ends)==(homes>0)
    print(' ',w,n,'leads, with bobs only 23456 becomes',show(r),'| bobs and singles:',all_,'ways,',len(ends),'different course ends,',homes,'come round')
