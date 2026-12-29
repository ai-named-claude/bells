"""neighbours.py : which relatives come out of Erin's own sixes? From a start abcdefg the plain leads to caebgdf, the bob to caebdfg, and the third connection at the same joint is caebfgd.
Turns the front three of the new start by 0, 1 or 2 steps, takes two of the three connections as the calls, and looks the pair up among the 261 problems of small.py (names d P)."""
from itertools import permutations
W=lambda s: tuple('abcdefg'.index(c) for c in s)
mul=lambda r,p: tuple(r[i] for i in p)
def inv(p):
    q=[0]*7
    for i,v in enumerate(p): q[v]=i
    return tuple(q)
TURN=(1,2,0,3,4,5,6); CALL={'plain':W('caebgdf'),'bob':W('caebdfg'),'third':W('caebfgd')}
G=[f+b for f in permutations(range(3)) for b in permutations(range(3,7))]            # changes of places that keep sixes
def names(X,Y):
    """all names (d, P) of the pair of calls {X, Y}: places renamed, calls exchanged, read backwards. d takes one call to the other: P = d B"""
    out=set()
    for X,Y in ((X,Y),(Y,X),(inv(X),inv(Y)),(inv(Y),inv(X))):
        d=mul(X,inv(Y))
        for g in G: c=lambda x: ''.join(str(i+1) for i in mul(mul(inv(g),x),g)); out.add((c(d),c(X)))
    return out
if __name__=='__main__':
    known=[('1235647',p) for p in ('2371564','2371456','1273456','1273564')]
    for n in range(3):
        t=(0,1,2,3,4,5,6)
        for _ in range(n): t=mul(t,TURN)
        for a,b in (('plain','bob'),('bob','third'),('plain','third')):
            A,B=(mul(CALL[x],t) for x in (a,b)); N=names(A,B); print('front turned by',n,' calls',a,'and',b,'->',[' '.join(k) for k in known if k in N] or 'another')
