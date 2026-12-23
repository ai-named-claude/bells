"""Of the 104 combinations of 13 kinds below, 4 above and 2 lead ends: what rules out those that are not among the 41?"""
import methods as M
from collections import Counter
lib=M.load(); K=lambda n:n.replace(' ','').lower(); LH={'135264','156342','164523','142635'}
def stay(rs):
    n=len(rs)-1; best=0
    for b in range(1,7):
        p=[r.index(b) for r in rs[:-1]]
        for k in range(n):
            j=1
            while p[(k+j)%n]==p[k]: j+=1
            best=max(best,j)
    return best
famous={tuple(lib[K(n)]) for n in M.TABLE}; c=Counter(); seven=[]
for b in sorted({v[1] for v in M.TABLE.values()}):
    src=lib[K(b)]; lo=M.halves(src)[0]; rs=M.rows(src)
    for a in sorted({v[2] for v in M.TABLE.values()}):
        hi=M.halves(lib[K(a)])[1]
        L=[]
        for i in range(23):
            p,q=rs[i].index(1)+1,rs[i+1].index(1)+1; L.append(lo[i]+(str(p) if p==q else '')+hi[i])
        for le in ('12','16'):
            X=tuple(L)+(le,); co=M.course(list(X)); head=''.join(map(str,co[24])); s=stay(co)
            k='short' if len(co)!=121 else 'irregular' if head not in LH else 'stay %d'%s
            c[k,X in famous]+=1
            if k=='stay 4': seven.append((b,a,le))
print(sum(c.values()),dict(c)); print(seven)
