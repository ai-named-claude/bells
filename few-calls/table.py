"""table.py BELLS CALLS LEADHEAD ENDPLACE : the courses of a method on an even number of bells, tenors together (7 to the tenor in their places at the course head), as a table for few.cpp.
CALLS: bob, single or both (14 and 1234). LEADHEAD: a rounds-like row, or a number s: the lead head of s leads of Plain Bob. ENDPLACE: 2 or n, the place made at a plain lead end.
Everything is worked out with whole rows. Of the calls that keep the tenors together, M, W and H are used, named by what a bob does to 23456: 43652, 52436, 42356."""
import sys
B='1234567890ET'
def swaps(places,n):
    r=[]; i=0
    while i<n:
        if i+1 in places: r.append(i); i+=1
        else: assert i+2 not in places and i+1<n; r+=[i+1,i]; i+=2
    return tuple(r)
def mul(r,p): return tuple(r[i] for i in p)
def make(n,calls,lh,end):
    I=tuple(range(n)); pb=I
    for k in range(n): pb=mul(pb,swaps((),n)); pb=mul(pb,swaps({1,n} if k<n-1 else {1,2},n))   # a lead of Plain Bob, rung out
    r=I
    if lh.lstrip('-').isdigit():
        for _ in range(int(lh)%(n-1)): r=mul(r,pb)
        lh=r
    else: lh=tuple(B.index(c) for c in lh)
    end=swaps({1,end},n); le=mul(lh,end); C={'b':swaps({1,4},n),'s':swaps({1,2,3,4},n)}; calls={'bob':'b','single':'s','both':'bs'}[calls]
    nxt=lambda h,p: mul(mul(h,le),p)
    def course(h):
        c=[h]
        while (x:=nxt(c[-1],end))!=h: c.append(x)
        assert len(c)==n-1
        for i,x in enumerate(c):
            if x[6:]==I[6:]: return c[i:]+c[:i]
        return None
    first=course(I); pos={}
    for i,h in enumerate(first):
        d=course(nxt(h,C['b']))
        if d: pos[''.join(B[x] for x in d[0][1:6])]=i
    assert set(pos)>={'43652','52436','42356'},pos; P=[pos['43652'],pos['52436'],pos['42356']]
    cs=[first]; no={h:(0,i) for i,h in enumerate(first)}; out=[]; q=0
    while q<len(cs):
        c=cs[q]; q+=1; line=[]
        for i in P:
            for k in calls:
                h=nxt(c[i],C[k])
                if h not in no:
                    d=course(h); assert d
                    for j,y in enumerate(d): assert y not in no; no[y]=(len(cs),j)
                    cs.append(d)
                line+=no[h]
        out.append(line)
    assert not {mul(h,le) for h in no}&set(no),'a lead could be rung backwards'
    return cs,calls,P,out,lh
if __name__=='__main__':
    n=int(sys.argv[1]); cs,calls,P,out,lh=make(n,sys.argv[2],sys.argv[3],int(sys.argv[4]))
    print(len(cs),len(calls),*P,n-1); print('\n'.join(' '.join(map(str,l)) for l in out)); print('lead head',''.join(B[i] for i in lh))
