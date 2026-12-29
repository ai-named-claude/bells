"""m12.py : the rows on twelve bells that x, 125T and 18ET can reach (the Mathieu group M12), and what a true round block of all of them without three blows in one place can look like."""
import collections, sys
B='1234567890ET'
def change(p):                                                    # places made -> which places the new row takes its bells from
    r=list(range(12)); i=0; made=['1234567890ET'.index(c) for c in p] if p!='x' else []
    while i<12:
        if i in made: i+=1
        else: assert i+1 not in made; r[i],r[i+1]=r[i+1],r[i]; i+=2
    return tuple(r)
X,A_,B_=change('x'),change('125T'),change('18ET'); F=tuple(range(11,-1,-1)); I=tuple(range(12))
def then(r,p): return tuple(r[i] for i in p)                       # row r, change p
def mul(g,r): return tuple(g[x] for x in r)                        # bells renamed by g
def reach():
    seen={I}; q=[I]
    for r in q:
        for p in (X,A_,B_):
            s=then(r,p)
            if s not in seen: seen.add(s); q.append(s)
    return q
def cycles(g):
    t=[]; s=set()
    for i in range(12):
        if i not in s:
            n=0
            while i not in s: s.add(i); i=g[i]; n+=1
            t.append(n)
    return tuple(sorted(t,reverse=True))
def power(p,k):
    r=I
    for _ in range(k): r=then(r,p)
    return r
def order(p):
    k=1; r=p
    while r!=I: r=then(r,p); k+=1
    return k
if __name__=='__main__':
    R=reach(); S=set(R); print(len(R),'rows; left-right exchange is one of them:',F in S)
    print('turned left to right, x stays x:',mul(F,then(X,F))==X or then(F,then(X,F)) and tuple(F[X[F[i]]] for i in range(12))==X,'and 125T becomes 18ET:',tuple(F[A_[F[i]]] for i in range(12))==B_)
    print('order of x.125T',order(then(X,A_)),' x.18ET',order(then(X,B_)),' 125T.18ET',order(then(A_,B_)))
    c=collections.Counter(cycles(r) for r in R); print({k:v for k,v in sorted(c.items(),reverse=True)})
