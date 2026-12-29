"""slow.py : the same question for short lengths, by a search written in another way: no table of courses, whole rows, lead by lead. Compares with the numbers of few.cpp (written down below): fewest calls, possible lengths, number of blocks (one for each place to begin)."""
import functools
B='1234567890ET'
def change(row,places):                                              # its own way of making a change: find the places first, then swap what is left in pairs
    n=len(row); left=[i for i in range(n) if B[i] not in places]; out=list(row)
    for a,b in zip(left[::2],left[1::2]): assert b==a+1; out[a],out[b]=row[b],row[a]
    return ''.join(out)
WANT={(8,1,'2',30):((6,[35],18),(6,[35,42],147)),(8,6,'8',30):((9,[30,37],120),(8,[36,43],1116)),(8,3,'8',34):((7,[35],7),(7,[35],189)),(10,8,'0',40):((9,[45],18),(8,[44,53],1116)),
      (12,10,'T',45):((9,[53],18),(8,[52,63],1116)),(12,9,'T',45):((7,[53],7),(6,[47],54)),(12,5,'T',45):((7,[47],7),(6,[45],74)),(8,2,'8',34):((8,[38,45],64),(7,[35],504)),(10,5,'0',40):((7,[40],21),(6,[42],213))}
def slow(n,s,end,need,kinds):
    rounds=B[:n]; tail=rounds[6:]; h=rounds
    for i in range(s*n):                                             # s leads of Plain Bob
        h=change(change(h,''),'1'+B[n-1] if (i+1)%n else '12')
    plain='12' if end=='2' else '1'+end; le=change(h,plain)
    step=functools.lru_cache(None)(lambda h,p: change(''.join(h[B.index(x)] for x in le),p))
    @functools.lru_cache(None)
    def home(h):                                                     # 23456 of this course when the tenors are home, None if they are not together
        for _ in range(n-1):
            if h[6:]==tail: return h[1:6]
            h=step(h,plain)
    @functools.lru_cache(None)
    def may(h): a,b=home(h),home(step(h,'14')); return b is not None and any(b==''.join(a[int(x)-2] for x in t) for t in ('43652','52436','42356'))
    for k in range(1,20):
        count=0; lengths=set()
        def go(h,used,j,start):
            nonlocal count
            while h not in used:
                used=used|{h}
                if may(h):
                    for p in kinds:
                        g=step(h,p)
                        if j+1==k:
                            if g==start and len(used)>=need: count+=1; lengths.add(len(used))
                        elif len(used)+(n-1)*(k-j-1)>=need and g not in used: go(g,used,j+1,start)
                h=step(h,plain)
        h=rounds; starts=set()
        for _ in range(n-1):
            if may(h): starts.add(step(h,'14'))                          # the lead that follows a bob: a block is cut there
            h=step(h,plain)
        assert len(starts)==3
        for x in starts: go(x,frozenset(),0,x)
        if count: return k,sorted(lengths),count
if __name__=='__main__':
    for a,(x,y) in WANT.items(): assert slow(*a,('14',))==x and slow(*a,('14','1234'))==y,a; print('%d bells, lead head of %d leads of Plain Bob, place %s, at least %d leads: bobs'%a,x,'bobs and singles',y)
    print('18 cases agree')
