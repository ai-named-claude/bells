"""Lead sets that go into themselves under the reflection: a method that is there once stands in a mirror place (4 of 12), a kind that is there twice (lead ends 12 and 16) stands in two mirror places
or in a place and its mirror image (4 pairs).  Is there a solution in whole numbers, bounds left out?  For which spare leads?"""
import contextlib, io, collections, itertools, setup as S
with contextlib.redirect_stdout(io.StringIO()): import mirror as X
def full(j):
    v=[0]*72
    for r in S.LEADS[j][1]: v[X.CI[r]]+=1
    return v                                     # counts rows of both halves of a class: 24 entries, a class is full at 50
MIR=collections.defaultdict(list); GEN=collections.defaultdict(list); byrows={}
for j,(c,k,h) in enumerate(S.LEADS): byrows[(c,k)]=j
for j,(c,k,h) in enumerate(S.LEADS):
    q=byrows[(c,tuple(sorted(X.g[r] for r in k)))]
    if q==j: MIR[c].append(j)
    elif q>j: GEN[c].append((j,q))
assert all(len(MIR[c])==4 and len(GEN[c])==4 for c in S.KINDS)
def half(js): 
    v=[0]*72
    for j in js:
        for r in S.LEADS[j][1]: v[X.CI[r]]+=1
    assert all(x%2==0 for x in v); return tuple(x//2 for x in v)
OPT={}
for c in S.KINDS:
    if S.NEED[c]==1: OPT[c]=[(j,) for j in MIR[c]]
    else: OPT[c]=list(itertools.combinations_with_replacement(MIR[c],2))+GEN[c]
def hnf(gens,n=72):
    H={}
    for g in gens:
        g=list(g)
        for c in range(n):
            if g[c]==0: continue
            if c not in H:
                if g[c]<0: g=[-x for x in g]
                H[c]=g; g=None; break
            h=H[c]
            while g[c]:
                q=h[c]//g[c]; h=[x-q*y for x,y in zip(h,g)]; h,g=g,h
            if h[c]<0: h=[-x for x in h]
            H[c]=h
        for c in sorted(H,reverse=True):
            for d in H:
                if d<c and H[d][c]:
                    q=H[d][c]//H[c][c]
                    if q: H[d]=[x-q*y for x,y in zip(H[d],H[c])]
    return H
def red(v,H,n=72):
    v=list(v)
    for c in sorted(H):
        q=v[c]//H[c][c]
        if q: v=[x-q*y for x,y in zip(v,H[c])]
    return tuple(v)
def lattice():
    mv=[]
    for c in S.KINDS:
        o=[half(x) for x in OPT[c]]; mv+=[tuple(a-b for a,b in zip(v,o[0])) for v in o[1:]]
    return hnf(mv)
def fits(H,ext=25):
    base=[0]*72
    for c in S.KINDS: base=[a+b for a,b in zip(base,half(OPT[c][0]))]
    miss=red([ext-b for b in base],H); R={c:red(half((MIR[c][0],)),H) for c in S.KINDS}
    cl=collections.defaultdict(list)
    for c in S.KINDS: cl[R[c]].append(c)
    ks=list(cl); out=[]
    for t in itertools.combinations_with_replacement(range(len(ks)),3):
        s=[sum(ks[i][z] for i in t) for z in range(72)]
        if red(s,H)==miss: out.append([cl[ks[i]] for i in t])
    return cl,out
if __name__=='__main__':
    H=lattice(); print('rank',len(H),'pivots',sorted(collections.Counter(H[c][c] for c in H).items()))
    cl,out=fits(H); print('classes of kinds',len(cl),sorted(map(len,cl.values())),'three mirror spares that fit',len(out),[ [len(x) for x in t] for t in out][:20])
