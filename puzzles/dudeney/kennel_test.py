"""Test for kennel.cpp: positions made by random walks of LENGTH moves must be found within LENGTH (a miss would mean a wrong bound), positions whose true
distance d is known from plain breadth first search must be found in d and not in d-2.   python3 kennel_test.py walks COUNT LENGTH SEED | bfs DEPTH COUNT"""
import sys,random
NB=[[j for j in (i-5,i+5,i-1 if i%5 else -1,i+1 if i%5<4 else -1) if 0<=j<25] for i in range(25)]
goal=tuple(range(1,21))+(0,)*5
def steps(p):
    for b in range(25):
        if p[b]==0:
            for e in NB[b]:
                if p[e]: q=list(p); q[b],q[e]=q[e],0; yield tuple(q)
if sys.argv[1]=='walks':
    n,L,s=map(int,sys.argv[2:5]); random.seed(s)
    for _ in range(n):
        p,old=goal,None
        for _ in range(L):
            q=random.choice([x for x in steps(p) if x!=old]); old,p=p,q
        print(*p)
else:
    D,n=int(sys.argv[2]),int(sys.argv[3]); random.seed(5); seen={goal}; layer=[goal]
    for d in range(1,D+1):
        new=set()
        for p in layer:
            for q in steps(p):
                if q not in seen: new.add(q)
        seen|=new; layer=sorted(new)
        if d==D: 
            for p in random.sample(layer,n): print(*p)
