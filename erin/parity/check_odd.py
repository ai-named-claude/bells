"""check_odd.py SETS : checks sets from walk.cpp from the definition, with rows and no table: every even row in exactly one six, every joint can be called, k for EVERY setting tried is odd (Q-sets change it by 0 or 2),
and no setting-independent course of plains only or bobs only. python3 check_odd.py odd.sets [how many]"""
import sys, random
from itertools import permutations
from collections import Counter
EV=[p for p in permutations(range(7)) if sum(p[i]>p[j] for i in range(7) for j in range(i+1,7))%2==0]
mul=lambda r,p: tuple(r[i] for i in p)
def inv(p):
    q=[0]*7
    for i,v in enumerate(p): q[v]=i
    return tuple(q)
T=(1,2,0,3,4,5,6)
num=[]; seen=set()                                    # small.py's numbers: sixes in the order of their least row
for r in EV:
    if r not in seen: s=mul(r,T); u=mul(s,T); seen|={r,s,u}; num+=[r,s,u]
def check(line):
    w=line.split(); d,P=(tuple(int(c)-1 for c in x) for x in w[:2]); B=mul(inv(d),P); S={num[int(x)] for x in w[2:]}; assert len(S)==840
    rows=Counter(x for r in S for x in (r,mul(r,T),mul(mul(r,T),T))); assert len(rows)==2520 and set(rows.values())=={1}
    # joints: a start r can go to rP or rB, if that row is a start. Follow the choices: matchings joint by joint
    pred={}; opts={}
    for r in S: opts[r]=[(c,y) for c,y in (('p',mul(r,P)),('b',mul(r,B))) if y in S]; assert opts[r]
    joints={}
    for r in S: joints.setdefault(min(r,mul(r,d),mul(mul(r,d),d)),[]).append(r)
    ways=[]
    for q,rs in joints.items():
        W=[]
        def rec(i,got,ch):
            if i==len(rs): W.append(dict(ch)); return
            for c,y in opts[rs[i]]:
                if y not in got: rec(i+1,got|{y},ch+[(rs[i],(c,y))])
        rec(0,frozenset(),[]); assert W; ways.append(W)
    assert all(len(W)==(2 if len(W[0])==3 else 1) for W in ways)
    rg=random.Random(1); ks=set(); forced={r:c for W in ways if len(W)==1 for r,(c,y) in W[0].items()}
    for _ in range(20):
        to={}
        for W in ways: to.update(rg.choice(W))
        assert len({y for c,y in to.values()})==840; left=set(S); k=0
        while left:
            k+=1; x=next(iter(left))
            while x in left: left.remove(x); x=to[x][1]
        ks.add(k)
    pure=0
    for M,c in ((P,'p'),(B,'b')):
        for r in S:
            x=r; ok=True
            while ok:
                ok=x in S and forced.get(x)==c; x=mul(x,M)
                if x==r: break
            pure+=ok
    return ks,pure,sum(len(W)==2 for W in ways)
if __name__=='__main__':
    L=open(sys.argv[1]).read().split('\n')[:-1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 20; random.Random(3).shuffle(L); good=0
    for l in L[:n]:
        ks,pure,q=check(l); good+=all(k%2 for k in ks) and pure==0
        if good<=int(sys.argv[3] if len(sys.argv)>3 else 4): print(l[:15],'k over 20 settings',sorted(ks),'sixes in forced pure courses',pure,'Q-sets',q)
    print('checked',min(n,len(L)),'odd and free of forced pure courses:',good)
