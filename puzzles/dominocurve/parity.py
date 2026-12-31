#!/usr/bin/env python3
"""parity.py : tests the steps of the proof that no order 2, 6, 10, 14 ... has a motif (README.md).
1. Colour the cells like a chessboard, the lower left one black.  In every covering of an n x 2n rectangle the number of dominoes
   whose lower left cell is white is the same: n*n/2 for even n, n(n-1)/2 for odd n.
2. The short step of a diagonal, walked from a black point to a white one, is +1 exactly if the lower left cell is black, whichever diagonal it is.
3. For every motif the number of short steps that go down or to the left is n(n-1)/2 mod 2 by adding up the way, and by 1 and 2
   it is the number of white dominoes plus the number of steps that start in a white point.
Coverings for the larger orders come from random flips; motifs are all those of orders 1, 3, 4, 5.  PLANT=1..3 spoils one step each."""
import os,random,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from brute import coverings,choices,ends
P=int(os.environ.get('PLANT','0')); random.seed(1); bad=0; seen=[0,0,0]
def white(cov): return sum((x+y)%2 for x,y,h in cov)
def expect(n): return (n*n//2 if n%2==0 else n*(n-1)//2)+(P==1)
def flips(n,k):
    cov={(x,y,1) for y in range(n) for x in range(0,2*n,2)}
    for _ in range(k):
        x,y,h=random.choice(sorted(cov)) if n<4 else random.sample(LIST:=list(cov),1)[0]
        a,b=((x,y,1),(x,y+1,1)) if h else ((x,y,0),(x+1,y,0))
        if b in cov: cov-={a,b}; cov|={(x,y,0),(x+1,y,0)} if h else {(x,y,1),(x,y+1,1)}
    return cov
for n in range(1,6):
    for c in coverings(n): seen[0]+=1; bad+=white(c)!=expect(n)
for n in range(6,13):
    for _ in range(20):
        c=flips(n,4000); seen[0]+=1; cells=[q for x,y,h in c for q in ((x,y),(x+h,y+1-h))]
        assert len(set(cells))==2*n*n==len(cells); bad+=white(c)!=expect(n)
for x in range(4):
    for y in range(4):
        for h in (0,1):
            for s in (0,1):
                a,b=ends((x,y,h),s)
                if sum(a)%2: a,b=b,a
                seen[1]+=1; bad+=((b[1]-a[1] if h else b[0]-a[0])==1)!=((x+y)%2==(P==2))
def trail(es,S):
    adj={}
    for i,(a,b) in enumerate(es): adj.setdefault(a,[]).append((i,b)); adj.setdefault(b,[]).append((i,a))
    used=set(); st=[(S,None)]; out=[]
    while st:
        v,_=st[-1]
        while adj[v] and adj[v][-1][0] in used: adj[v].pop()
        if adj[v]: i,w=adj[v].pop(); used.add(i); st.append((w,i))
        else: out.append(st.pop()[0])
    return out[::-1]
for n in (1,3,4,5):
    for c in coverings(n):
        for _,es in choices(c,n):
            t=trail(es,(0,0)); assert len(t)==n*n+1 and t[0]==(0,0) and t[-1]==(2*n,n)
            back=sum((q[1]-p[1] if abs(q[0]-p[0])==2 else q[0]-p[0])<0 for p,q in zip(t,t[1:]))
            seen[2]+=1; bad+=back%2!=(n*(n-1)//2+(P==3))%2; bad+=back%2!=(white(c)+n*n//2)%2
assert seen[2]==1+1+8+20 and seen[1]==64
print("coverings, diagonals, motifs looked at:",seen); print("all right" if not bad else f"WRONG in {bad} places"); sys.exit(bad>0)
