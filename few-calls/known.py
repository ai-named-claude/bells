"""known.py : rings compositions from the thread of September 2009 in my model (lead by lead) and compares length and course heads with what stood in the letters."""
import sys
from table import *
def play(n,s,end,text,want=None):
    cs,calls,P,out,lh=make(n,'both',str(s),end); I=tuple(range(n)); e=swaps({1,end},n); C={'b':swaps({1,4},n),'s':swaps({1,2,3,4},n)}; le=mul(lh,e); L=n-1
    h=I; i=0; seen=[]; heads=[]                                                    # i: how many leads of the course have been rung
    def lead(p):
        nonlocal h,i
        seen.append(h); h=mul(mul(h,le),p); i=(i+1)%L
    for row in text:
        m,want_head=row[:3],row[3]
        for x,q in zip(m,'MWH'):
            for c in x:                                                             # 'b', 's', 'bb' ...
                k=P['MWH'.index(q)]
                while i!=k: lead(e)
                r=mul(mul(h,le),C[c]); lead(C[c])
                # the place in the new course
                d=[h]
                while d[-1][6:]!=I[6:]: d.append(mul(mul(d[-1],le),e))
                i=(L-(len(d)-1))%L; now=''.join(B[y] for y in d[-1][1:6])
        heads.append((now,want_head))
    while h!=I:
        lead(e)
        if len(seen)>2000: break
    print(len(seen),'leads',len(seen)*4*n,'changes, true',len(set(seen))==len(seen),'| calls',sum(len(x) for r in text for x in r[:3]),'| course heads',all(a==b for a,b in heads),heads if not all(a==b for a,b in heads) else '')
if __name__=='__main__':
    pullin=[('b','b','b','65432'),('','b','','36452'),('b','b','','54263'),('b','b','','62345'),('b','b','','43526'),('b','','b','65324'),('b','bb','b','45236'),('','b','b','23456')]
    sadd=[('','b','','52436'),('b','','b','64235'),('','b','','36245'),('b','b','','42563'),('bb','','bb','24365'),('','b','','62345'),('b','','bb','25346'),('','b','bb','23456')]
    for s in (10,1): print('steps',s); play(12,s,12,pullin); play(12,s,12,sadd)
    from ring import ring                                                           # Mark Davies, 17 July 2016: 5280 of Bristol Maximus with 11 calls; the course heads after calls 2, 6, 10 and 11
    r=ring(12,'1795E3T20486','T','H W M H W W M M H W M'); print('Bristol',r[0],'leads',r[1],'changes, true',r[2],'| course heads',[r[3][i] for i in (1,5,9,10)]==['54326','32465','63254','23456'])
