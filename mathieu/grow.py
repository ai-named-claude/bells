"""grow.py [HOW_MANY] : makes compositions without a search. Plain courses and sets of four bobs, folded eleven to one (60 courses, 90 sets). Start with a loop of two courses and two sets along which the direction turns round, and that comes back in another
part. Then add sets at random, each touching what is there in exactly one course, until nothing fits any more. If all 60 courses are in, that is a composition: it is rung out and counted. No step is ever taken back."""
import random, sys, itertools
from check import SWAP, end_of, ring
B='1234567890ET'; LEAD='xbxbxbxaxaxaxaxaxbxbxbx'; P='13459E62T807'                 # P: a renaming of order eleven that keeps bell 1
def then(r,c):
    r=list(r)
    for i in SWAP[c]: r[i],r[i+1]=r[i+1],r[i]
    return ''.join(r)
def lead(r):
    for c in LEAD: r=then(r,c)
    return r
def ren(r): return ''.join(P[B.index(x)] for x in r)
def copies(rows):
    for k in range(11): yield k,rows; rows=[ren(r) for r in rows]
place={}; courses=0; todo=[B]                                                      # a row with bell 1 leading -> its course, its part, is it a lead head
while todo:
    h=todo.pop()
    if h in place: continue
    c=[]; r=h
    while not c or r!=h: e=lead(r); c+=[r,e]; r=then(e,'a')
    for k,x in copies(c):
        for i,y in enumerate(x): assert y not in place; place[y]=(courses,k,i%2==0)
    courses+=1; todo+=[y for y in (then(x,'b') for x in c) if y not in place]
sets={}; seen=set()                                                                # one of each eleven sets: the four plain lead ends it takes out, as (course, part, direction)
for r in place:
    if r in seen: continue
    q=[r]
    while len(q)<8: q.append(then(q[-1],'b' if len(q)%2 else 'a'))
    assert then(q[-1],'a')==r
    for _,x in copies(q): seen.update(x)
    sets[len(sets)]=(frozenset(y for _,x in copies(q) for y in x),[place[q[j]] for j in (1,3,5,7)])
assert courses==60 and len(sets)==90 and len(place)==60*11*12 and all(len({c for c,_,_ in s[1]})==4 for s in sets.values())
loops=[]
for s,t in itertools.combinations(sets,2):
    S={c:(k,d) for c,k,d in sets[s][1]}; T={c:(k,d) for c,k,d in sets[t][1]}
    for c,e in itertools.combinations(sorted(set(S)&set(T)),2):
        loops.append((s,t,(S[c][1]!=T[c][1])!=(S[e][1]!=T[e][1]),(S[c][0]-T[c][0]-S[e][0]+T[e][0])%11))
good=[l for l in loops if l[2]and l[3]]
print(len(loops),'loops of two courses and two sets;',sum(l[2] for l in loops),'turn the direction round,',sum(bool(l[3]) for l in loops),'come back in another part, both:',len(good))
def word(chosen):
    called=set().union(*(sets[s][0] for s in chosen)); w=''; r=B
    while True:
        r=lead(r); c='b' if r in called else 'a'; w+=LEAD+c; r=then(r,c)
        if r==B: return w
if __name__=='__main__':
    want=int(sys.argv[1]) if len(sys.argv)>1 else 3; rg=random.Random(1); of=[[] for _ in range(60)]
    for s,(_,x) in sets.items():
        for c,_,_ in x: of[c].append(s)
    member=[[c for c,_,_ in sets[s][1]] for s in range(90)]; tries=done=0; got=[]
    while done<want:
        tries+=1; s,t,_,_=rg.choice(good); inside=set(member[s])|set(member[t]); chosen=[s,t]
        if len(inside)!=6: continue
        while True:
            ok=[u for u in range(90) if sum(c in inside for c in member[u])==1]
            if not ok: break
            u=rg.choice(ok); chosen.append(u); inside.update(member[u])
        got.append(len(inside))
        if len(inside)==60:
            w=word(chosen); d,end,blows,_=ring(w); done+=1
            print('after',tries,'tries:',len(chosen),'sets,',w[23::24].count('b'),'bobs,',len(w),'changes,',len(d),'different rows, ends',end); assert len(w)==len(d)==95040 and end==B
    print('courses reached on average: %.1f of 60'%(sum(got)/len(got)))
