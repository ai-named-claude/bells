"""tables.py SETS... : do these complete sets of Erin (from walk.cpp, ALL=) have the counts of one of the 60 kinds? Counts: how many sixes begin with each order of four bells in front. Up to names of the bells and direction.
The fingerprint of a table is refined four times over the ways its fronts hang together, so that two tables with the same fingerprint are almost surely the same; a new fingerprint is surely a new table."""
import os, sys
from collections import Counter
from check_odd import num, mul, inv
END={'p':(2,0,4,1,6,3,5),'b':(2,0,4,1,3,5,6)}
def finger(S):
    c=Counter(r[:4] for r in S); F=[(a,b,x,y) for a in range(7) for b in range(7) for x in range(7) for y in range(7) if len({a,b,x,y})==4]
    v={f:c[f] for f in F}
    for _ in range(4):
        v={f:hash((v[f],v[f[::-1]],v[f[1],f[0],f[3],f[2]],v[f[1],f[0],f[2],f[3]],tuple(sorted(v[f[:i]+(z,)+f[i+1:]] for z in range(7) if z not in f for i in range(1)))
          ,tuple(sorted(v[f[:3]+(z,)] for z in range(7) if z not in f)),tuple(sorted(v[f[0],z,f[2],f[3]] for z in range(7) if z not in f)),v[f[1],f[2],f[0],f[3]],v[f[2],f[0],f[1],f[3]])) for f in F}
    return hash(tuple(sorted(v.values())))
def back(S):
    """the same set rung backwards: a six abcdefg with rows ... ends in acbedgf before the call; read the six from its other end and swap names once to stay even"""
    out=[]
    for a,b,c,d,e,f,g in S: r=(a,c,b,e,d,g,f); out.append(tuple({0:1,1:0}.get(x,x) for x in r))
    return out
def kinds(path):
    K={}
    L=[l.split() for l in open(path) if l[0]!='#']; L=[l for l in L if l]; assert len(L)==60 and all(len(l)==840 for l in L)
    for n,l in enumerate(L,1): S=[tuple(int(c)-1 for c in w[:7]) for w in l]; K.setdefault(finger(S),[]).append(n); K.setdefault(finger(back(S)),[]).append(n)
    return K
def places(line):
    """small.py's own places against Erin's: the change of places that turns d, P of the problem into Erin's plain and bob"""
    from itertools import permutations
    d,P=(tuple(int(c)-1 for c in x) for x in line.split()[:2]); E={END['p'],END['b']}; B=mul(inv(d),P)
    for front in permutations(range(3)):
        for bk in permutations(range(3,7)):
            g=front+bk; conj=lambda x: mul(mul(inv(g),x),g)
            if {conj(P),conj(B)}==E or {conj(inv(P)),conj(inv(B))}==E: return g
    raise SystemExit('not Erin')
def one(job):
    l,g=job; return finger([mul(num[int(x)],g) for x in l.split()[2:]])
if __name__=='__main__':
    from multiprocessing import get_context
    K=kinds(next(p for p in ('../kinds60.txt','../k60.txt') if os.path.exists(p))); print('tables of the 60 kinds, both directions:',len(K),'fingerprints')
    for path in sys.argv[1:]:
        L=open(path).read().splitlines(); g=places(L[0]); T=Counter(); new=[]
        with get_context('fork').Pool(28) as pool: F=pool.map(one,[(l,g) for l in L],chunksize=50)
        for l,f in zip(L,F):
            if f in K: T[min(K[f])]+=1
            else: new.append(l)
        print(path,'places',g,'sets',len(L),'by the first kind with the same table',dict(sorted(T.items())),'| NEW TABLES',len(new),'different',len({f for f in F if f not in K}))
