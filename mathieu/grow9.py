"""grow9.py SEED SECONDS : what grow.py does, for the Caters, folded fifteen to one (168 courses, sets of five calls). It starts from a small loop along which the direction turns round, either two courses and two sets, or one set that cuts one course twice.
Prints: seed, tries, most courses reached, courses reached on average. It has never reached all 168."""
import random, sys, itertools, time, collections
seed,sec=int(sys.argv[1]),float(sys.argv[2]); sys.argv=['caters.py','hh5h','2']
from caters import *
# courses: closed lines of plain leads; name every row with bell 0 in place index 5 or 6 (treble beside 6-7)
def full(r):                                      # one plain course as the list of rows beside the call place
    out=[]; x=r
    while True:
        y=then(x,'5'); out+=[x,y]; x,_=chain(y)
        if x==r: return out
place={}; n=0; rows=[q[:5]+(0,)+q[5:] for q in itertools.permutations(range(1,9))]; ev=lambda r: sum(r[i]>r[j] for i in range(9) for j in range(i+1,9))%2==0
rows=[r for r in rows if ev(r)]; assert len(rows)==20160
for r in rows:
    if r in place: continue
    c=full(r)
    for k,h in enumerate(G):
        for i,y in enumerate(c):
            z=mul(h,y); assert z not in place; place[z]=(n,k,i%2)
    n+=1
sets=[]; seen=set()
for r in rows:
    if r in seen: continue
    q=[r]
    while len(q)<10: q.append(then(q[-1],'1' if len(q)%2 else '5'))
    assert then(q[-1],'5')==r
    for h in G: seen.update(mul(h,y) for y in q)
    sets.append([place[q[j]] for j in range(1,10,2)])
full5=[s for s in sets if len({c for c,_,_ in s})==5]
if seed==1: print(n,'courses',len(sets),'sets,',len(full5),'with five different courses',flush=True)
F=[{c for c,_,_ in s} for s in full5]; D=[{c:(k,d) for c,k,d in s} for s in full5]; good=[]; al=0
for s,t in itertools.combinations(range(len(F)),2):
    X=sorted(F[s]&F[t])
    if len(X)!=2: continue
    a,b=X; al+=1
    if (D[s][a][1]!=D[t][a][1])!=(D[s][b][1]!=D[t][b][1]): good.append((s,t))
of=[[] for _ in range(n)]
for i,f in enumerate(F):
    for c in f: of[c].append(i)
twice=[]
for s in sets:
    c=[x for x,_,_ in s]; d=[x for x in set(c) if c.count(x)==2]
    if len(set(c))==4 and len(d)==1 and len({e for x,_,e in s if x==d[0]})==2: twice.append(set(c))
start=[F[s]|F[t] for s,t in good]+twice; rg=random.Random(seed); H=collections.Counter(); t0=time.time(); N=0
while time.time()-t0<sec:
    N+=1; J=rg.choice(start);  cnt=[0]*len(F)
    for c in J:
        for u in of[c]: cnt[u]+=1
    can=[u for u in range(len(F)) if cnt[u]==1]
    while can:
        u=can[rg.randrange(len(can))]; new=F[u]-J; J=J|new
        for c in new:
            for v in of[c]:
                cnt[v]+=1
        can=[v for v in {*can,*(v for c in new for v in of[c])} if cnt[v]==1]
    H[len(J)]+=1
    if len(J)==n: print('all courses reached',flush=True)
if seed==1: print(al,'loops of two courses and two sets,',len(good),'turn;',len(twice),'sets that cut one course twice and turn')
print(seed,N,max(H),sum(a*b for a,b in H.items())/N)
