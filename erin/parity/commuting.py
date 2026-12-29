"""commuting.py OUT.cnf : the relative 4235167 5261473, whose calls commute. Its starts fall apart into 280 pieces of nine. Is there a complete set without a forced course that uses one piece in full?
Writes the question for a solver (one full piece given; all pieces are alike, any even change of names takes one into any other). Clauses: one start per six; in each piece one of the choices that pieces.py lists as free of forced courses."""
import sys, itertools
from check_odd import EV,mul,inv,num
from pieces import piece,choices,judge
d,P=(tuple(int(c)-1 for c in x) for x in ('4235167','5261473')); B=mul(inv(d),P); R=piece(P,B); assert len(R)==9
out,pl,bo=choices(d,P,B,R); free=set()
for on,ways in out:
    k,pure=judge(on,ways,pl,bo)
    if not pure: free.add(on)
print('free choices in a piece',len(free),'sizes',sorted(len(x) for x in free))
ix={r:i+1 for i,r in enumerate(num)}; C=[]
for z in range(840): C.append([3*z+1,3*z+2,3*z+3]); C+=[[-(3*z+a),-(3*z+b)] for a,b in ((1,2),(1,3),(2,3))]
seen=set(); n=0
for r in EV:
    if r in seen: continue
    p=[mul(r,g) for g in R]; seen|=set(p); n+=1
    for m in range(512):
        on=frozenset(i for i in range(9) if m>>i&1)
        if on not in free: C.append([-ix[p[i]] if i in on else ix[p[i]] for i in range(9)])
assert n==280
first=[mul(tuple(range(7)),g) for g in R]; full=[[ix[x]] for x in first]
for name,extra in (('.full',full),('',[])):
    with open(sys.argv[1]+name,'w') as f: print('p cnf 2520',len(C)+len(extra),file=f); [print(*c,0,file=f) for c in C+extra]
