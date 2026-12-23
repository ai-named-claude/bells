import random, methods as M
lib=M.load(); K=lambda n:n.replace(' ','').lower()
# control: change one random entry of the table, does the test notice?
def errs(T):
    n=0
    for name,(le,b,a) in T.items():
        L=lib[K(name)]; lo,hi=M.halves(L)
        n+= L[-1]!={'2':'12','6':'16'}[le] or M.halves(lib[K(b)])[0]!=lo or M.halves(lib[K(a)])[1]!=hi
    return n
random.seed(1); hit=0
names=list(M.TABLE); belows=sorted({v[1] for v in M.TABLE.values()}); aboves=sorted({v[2] for v in M.TABLE.values()})
for t in range(300):
    T=dict(M.TABLE); x=random.choice(names); v=list(T[x]); c=t%3
    v[c]=random.choice([y for y in ((['2','6'],belows,aboves)[c]) if y!=v[c]]); T[x]=tuple(v); hit+=errs(T)==1
print('table as printed:',errs(M.TABLE),'errors; planted errors noticed:',hit,'of 300')
# all 104 combinations
LH={'135264','156342','164523','142635'}
def join(lo,hi):
    out=[]
    for p,q in zip(lo,hi): out.append(p+q)
    return out
have={}
for n in names: have[tuple(lib[K(n)])]=n
anyname={tuple(v):k for k,v in lib.items()}
res={}
for b in belows:
    lo=M.halves(lib[K(b)])[0]
    for a in aboves:
        hi=M.halves(lib[K(a)])[1]
        for le in ('12','16'):
            L=join(lo,hi)
            # when the treble itself makes a place it belongs to neither half: take it from the method that lends the part below
            src=lib[K(b)]
            rs=M.rows(src)
            for i in range(23):
                p,q=rs[i].index(1)+1,rs[i+1].index(1)+1
                if p==q: L[i]=lo[i]+str(p)+hi[i]
            L=tuple(L)+(le,)
            try: c=M.course(list(L))
            except Exception as e: res.setdefault('impossible',[]).append((b,a,le)); continue
            n=len(c)-1; d=len({tuple(r) for r in c[:-1]}); head=''.join(map(str,c[24]))
            kind='41' if L in have else 'false' if d<n else 'short course' if n!=120 else 'irregular' if head not in LH else 'OTHER'
            res.setdefault(kind,[]).append((b,a,le,head,n,d,anyname.get(L)))
for k,v in res.items(): print(k,len(v))
for k,v in res.items():
    if k!='41': print(k,v[:12])
