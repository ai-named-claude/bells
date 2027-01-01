"""The question of three_places.py a third time, written by a second reader (another instance of me) from the text alone: one variable for each way to begin a six and one for each call at its end. Lists all rules.
python3 three_places_third.py set|ord SOLVER SECONDS PLACES...      PLACES like 147. set: the order of the bells in the places doesn't matter; ord: it does (then only the first set)"""
import sys,subprocess,time
from itertools import permutations,combinations
def ch(r,stay):
    r=list(r);i=0
    while i<7:
        if i+1==stay: i+=1;continue
        r[i],r[i+1]=r[i+1],r[i];i+=2
    return tuple(r)
def par(r): return sum(r[i]>r[j] for i in range(7) for j in range(i+1,7))%2
def last(r):
    for c in (3,1,3,1,3): r=ch(r,c)
    return r
B=tuple(range(1,8))
sixes={}   # back four in order -> three even heads
for back in permutations(B,4):
    fr=[b for b in B if b not in back]
    hs=[f+back for f in permutations(fr) if par(f+back)==0]; assert len(hs)==3
    sixes[back]=hs
assert len(sixes)==840
n=0;X={}
for s,hs in sixes.items():
    for h in hs: n+=1;X[h]=n
succ={h:{7:ch(last(h),7),5:ch(last(h),5)} for h in X}
assert all(v in X for d in succ.values() for v in d.values())
def run(P,mode,solver,lim,anchor):
    t0=time.time();nv=n;L={};cl=[]
    key=(lambda h:tuple(sorted(h[p-1] for p in P))) if mode=='set' else (lambda h:tuple(h[p-1] for p in P))
    for h in X:
        k=key(h)
        if k not in L: nv+=1;L[k]=nv
    for hs in sixes.values():
        cl.append([X[h] for h in hs]); cl+=[[-X[a],-X[b]] for a,b in combinations(hs,2)]
    # edge variables: E[h,c] <-> X[h] & (L==bob iff c==5)
    E={}
    for h in X:
        l=L[key(h)]
        for c in (7,5):
            nv+=1;E[h,c]=nv; s=l if c==5 else -l
            cl+=[[-nv,X[h]],[-nv,s],[nv,-X[h],-s]]
            cl.append([-nv,X[succ[h][c]]])
    # every head is reached (surjective on 840 = bijective)
    pre={h:[] for h in X}
    for h in X:
        for c in (7,5): pre[succ[h][c]].append(E[h,c])
    for h,es in pre.items():
        assert len(es)==2
        cl.append([-X[h]]+es); cl.append([-es[0],-es[1]])
    if anchor: cl.append([X[B]])
    rules=[];st=None
    while True:
        left=lim-(time.time()-t0)
        if left<1: st='open';break
        txt=f"p cnf {nv} {len(cl)}\n"+"".join(" ".join(map(str,c))+" 0\n" for c in cl)
        a=[solver,"-q",f"--time={int(left)}"] if solver=="kissat" else [solver,"-q","-t",str(int(left))]
        o=subprocess.run(a,input=txt,capture_output=True,text=True)
        if o.returncode==20: st='all';break
        if o.returncode!=10: st='open';break
        m={int(y) for l in o.stdout.splitlines() if l.startswith('v') for y in l[1:].split()}
        S=[h for h in X if X[h] in m]; assert len(S)==840
        lst=sorted(k for k in L if L[k] in m)
        rules.append(lst)
        assert {succ[h][5 if key(h) in lst else 7] for h in S}==set(S)
        rem=set(S);bl=0
        while rem:
            bl+=1;x=next(iter(rem))
            while x in rem: rem.discard(x);x=succ[x][5 if key(x) in lst else 7]
        cl.append([-L[k] if L[k] in m else L[k] for k in L])
        last_bl=bl
        if mode=='ord': break
    def plane(l): return len(l)==7 and all(len(set(a)&set(b))==1 for a,b in combinations(l,2))
    print(mode,''.join(map(str,P)),solver,st,"rules",len(rules),"planes",sum(plane(r) for r in rules) if mode=='set' else '', "blocks",last_bl if rules else '',f"{time.time()-t0:.1f}s",flush=True)
    return rules
if __name__=="__main__":
    mode,solver,lim=sys.argv[1],sys.argv[2],float(sys.argv[3])
    for w in sys.argv[4:]:
        r=run(tuple(map(int,w)),mode,solver,lim,anchor=(mode=='ord'))
        if w=='147' and mode=='set': print(r)
