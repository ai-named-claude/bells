"""ringable.py p7.txt : which of the 261 problems can be rung, with every bell moving at most one place in a change?
A way on = a six on the front three with places 3 and 1 in turn (slow: 3.1.3.1.3, quick: 1.3.1.3.1), or the same with the back four at rest (plain hunting on three: 34567 and 14567), and then ANY one change.
The two ways of a problem may use different sixes. Where both work the back four alike, a six has the same six rows whichever way it is rung, and every complete set gives all 5040 rows."""
import itertools, sys
from neighbours import names, mul, inv
def change(sw):
    p=list(range(7))
    for i in sw: p[i-1],p[i]=p[i],p[i-1]
    return tuple(p)
ALL=[s for n in range(4) for s in itertools.combinations(range(1,7),n) if all(b-a>1 for a,b in zip(s,s[1:]))]
place=lambda s: ''.join(str(i) for i in range(1,8) if i not in s and i-1 not in s)
WAYS={}
for behind in ((4,6),()):
    for first in (1,2):
        front=[first,3-first]*3; inner=[(front[i],)+behind for i in range(5)]; r=tuple(range(7))
        for s in inner: r=mul(r,change(s))
        for c in ALL:
            if len(c)%2: WAYS['.'.join(place(s) for s in inner)+' then '+place(c)]=(mul(r,change(c)),behind)
if __name__=='__main__':
    probs=[tuple(l.split()[1:3]) for l in open(sys.argv[1]) if l.startswith('problem')]; assert len(probs)==261; print(len(WAYS),'ways on'); found={}
    for (a,(X,f)),(b,(Y,g)) in itertools.combinations(WAYS.items(),2):
        d=mul(X,inv(Y))
        if X==Y or sum(d[i]==i for i in range(7))!=4: continue
        N=names(X,Y)
        for p in probs:
            if p in N: found.setdefault(p,[]).append((a+'  or  '+b,f==g))
    for p,W in sorted(found.items()):
        print(' '.join(p),'' if any(t for w,t in W) else ' (the back four differ: odd rows may come twice)')
        for w,t in W: print('     ',w)
