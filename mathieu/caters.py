"""caters.py METHOD PLACE [SETTING OUT] : in-course extent of Caters (181,440 rows) with the changes 1, 5 and 9 only, bell 1 plain hunting, in 15 equal parts. Folded tables for touch.cpp, or a setting rung out.
METHOD: four letters for bell 1 between 1-2, 3-4, 6-7, 8-9: h (hunting: 9, 9, 1, 1) or 5. (Between 2-3, 4-5, 5-6, 7-8 there is no choice.) PLACE 0 to 3: at which of the four the calls are; a call exchanges h and 5."""
import sys, itertools
I=tuple(range(9)); PN={'1':(0,2,1,4,3,6,5,8,7),'9':(1,0,3,2,5,4,7,6,8),'5':(1,0,3,2,4,6,5,8,7)}
def then(r,p): return tuple(r[i] for i in PN[p])
def mul(g,r): return tuple(g[x] for x in r)
g=(0,2,3,4,5,1,7,8,6); G=[I]
for _ in range(14): G.append(mul(g,G[-1]))
method,place=sys.argv[1],int(sys.argv[2]); spots=[(0,1),(2,3),(5,6),(7,8)]; plain=[('9' if i<2 else '1') if c=='h' else '5' for i,c in enumerate(method)]
fixed={(0,0):'1',(1,2):'1',(3,4):'1',(4,5):'9',(6,7):'9',(8,8):'9'}; fixed.update({s:p for s,p in zip(spots,plain)})
def step(r,up):                                                      # one change in the direction bell 1 is going, no call
    a=r.index(0); b=a+1 if up else a-1
    if b in (-1,9): b=a; up=not up
    p=fixed[min(a,b),max(a,b)]; s=then(r,p); assert s.index(0)==b; return s,up,p
def nodes():
    lo,hi=spots[place]; rep={}; reps=[]
    for q in itertools.permutations(range(1,9)):
        if sum(q[i]>q[j] for i in range(8) for j in range(i+1,8))%2: continue
        for a in (lo,hi):
            r=q[:a]+(0,)+q[a:]
            if a%2: r=list(r); x=[i for i in range(9) if i!=a][:2]; r[x[0]],r[x[1]]=r[x[1]],r[x[0]]; r=tuple(r)   # keep it in course
            if r in rep: continue
            for k,h in enumerate(G): rep[mul(h,r)]=(len(reps),k)
            reps.append(r)
    return rep,reps
def chain(r):                                                        # from a node away from the call place until bell 1 is back beside it
    lo,hi=spots[place]; up=r.index(0)==hi; w=[]
    while True:
        r,up,p=step(r,up); w.append(p)
        if r.index(0) in (lo,hi): return r,w
if __name__=='__main__':
    rep,reps=nodes(); n=len(reps); assert n*15==40320
    ha={'0':'9','1':'9','2':'1','3':'1'}[str(place)]; ch=[rep[chain(r)[0]] for r in reps]; ta=[rep[then(r,ha)] for r in reps]; tb=[rep[then(r,'5')] for r in reps]
    comp=[-1]*n; nc=0
    for v in range(n):
        if comp[v]<0:
            q=[v]; comp[v]=nc
            for u in q:
                for w in (ta[u][0],tb[u][0]):
                    if comp[w]<0: comp[w]=nc; q.append(w)
            nc+=1
    if len(sys.argv)<4:
        print(n,nc,15,int(method[place]=='5'))
        for v in range(n): print(*ch[v],*ta[v],*tb[v],comp[v])
    else:
        s=[int(x) for x in open(sys.argv[3]).read().strip()]; assert len(s)==nc; r=start=reps[0]; w=[]
        while True:
            r,x=chain(r); w+=x; p='5' if s[comp[rep[r][0]]] else ha; r=then(r,p); w.append(p)
            if r==start: break
        assert len(w)==181440,len(w); r=start; at=[]
        for p in w: at.append(r.index(0)); r=then(r,p)
        i=next(i for i in range(1,len(w)) if at[i-1]==at[i]==0); w=w[i:]+w[:i]                                      # begin where bell 1 leaves the lead
        open(sys.argv[4],'w').write(''.join(w)+'\n')
