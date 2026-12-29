"""loop.py [CASES] : tests the rule about trees and loops on random cases that have nothing to do with bells.
Closed lines ("courses") of random lengths; random sets of k of their steps, each step taken in a random direction. Calling a set: its k steps p1->q1, ..., pk->qk are taken out and q1-p2, q2-p3, ..., qk-p1 put in.
Draw a point for each course and each set, and a link for each step of a set. The sets are chosen so that everything hangs together with at most one loop. The rule:
 no loop: one line. One loop: one line if the direction turns round along the loop, otherwise two."""
import random, sys, collections
def case(rnd):
    k=rnd.choice((3,4,5)); S=rnd.randrange(2,9); loop=rnd.random()<.8; n=S*(k-1)+1-loop; L=[rnd.randrange(5*S+10,9*S+20) for _ in range(n)]     # long enough that a free step can always be found
    start=[]; t=0
    for l in L: start.append(t); t+=l
    used=set(); sets=[]; joined=[0]; new=list(range(1,n)); rnd.shuffle(new)
    def step(c):                                                     # a step of course c not used yet and not next to a used one
        while True:
            i=rnd.randrange(L[c]); a,b=start[c]+i,start[c]+(i+1)%L[c]
            if a not in used and b not in used: used.update((a,b)); return (a,b,1) if rnd.random()<.5 else (b,a,-1)
    extra=rnd.randrange(S) if loop else -1
    for s in range(S):
        c=[rnd.choice(joined)]+([rnd.choice(joined)] if s==extra else [])
        while len(c)<k: c.append(new.pop())
        joined+=[x for x in c if x not in joined]; rnd.shuffle(c)
        sets.append([step(x)+(x,) for x in c])
    assert not new
    nb=collections.defaultdict(list)
    for c in range(n):
        for i in range(L[c]): a,b=start[c]+i,start[c]+(i+1)%L[c]; nb[a].append(b); nb[b].append(a)
    for s in sets:
        for a,b,_,_ in s: nb[a].remove(b); nb[b].remove(a)
        for i in range(k): q=s[i][1]; p=s[(i+1)%k][0]; nb[q].append(p); nb[p].append(q)
    seen=set(); lines=0
    for v in range(t):
        if v in seen: continue
        lines+=1; todo=[v]; seen.add(v)
        for x in todo:
            for y in nb[x]:
                if y not in seen: seen.add(y); todo.append(y)
    # direction: give every course one so that all sets are cut in their own direction; does it work?
    way={0:1}; ok=True; go=True
    while go:
        go=False
        for s in sets:
            known=[way[c]*d for _,_,d,c in s if c in way]
            if known:
                for _,_,d,c in s:
                    if c not in way: way[c]=known[0]*d; go=True
    for s in sets: ok&=len({way[c]*d for _,_,d,c in s})==1
    return loop,ok,lines
if __name__=='__main__':
    rnd=random.Random(1); C=collections.Counter(case(rnd) for _ in range(int(sys.argv[1]) if len(sys.argv)>1 else 4000))
    for (l,ok,n),m in sorted(C.items()): print('one loop,' if l else 'no loop, ','the direction turns round along it:' if l and not ok else 'the direction stays the same:' if l else '','%d line%s, %d times'%(n,'s' if n>1 else '',m)); assert n==(2 if l and ok else 1)
