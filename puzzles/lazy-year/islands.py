import struct, collections, sys
X=[l.strip() for l in open('pos.txt')]; num={s:i for i,s in enumerate(X)}; N=len(X)
def graph(k):
    b=open(f'g{k}.bin','rb').read(); w=memoryview(b).cast('I'); G=[]; p=0
    for _ in range(N): n=w[p]; G.append(w[p+1:p+1+n]); p+=1+n
    assert p==len(w); return G
def comps(G):
    c=[-1]*N; out=[]
    for s in range(N):
        if c[s]<0:
            c[s]=len(out); q=[s]
            for a in q:
                for b in G[a]:
                    if c[b]<0: c[b]=c[s]; q.append(b)
            out.append(q)
    return c,out
M=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']; LN=[31,29,31,30,31,30,31,31,30,31,30,31]
def date(s):
    e=[i for i,c in enumerate(s) if c=='.']
    return (e[0],e[1]-11) if e[0]<12<=e[1] and e[1]-11<=LN[e[0]] else None
def f(*r): return ''.join(r)
fig2a=f('VVVPPN','Y.VPPN','YYV.PNN','YZLLLLN','YZZZULU','RRRZUUU','RRR'); fig2b=f('LLLLPP','L.YPPP','UUY.NZZ','UYYNNZV','UUYNZZV','RRRNVVV','RRR')
fig8a=f('LLNVVV','.LNZZV','.LNNZVY','ULUNZZY','UUUPPYY','RRRPPPY','RRR'); fig8b=f('LLZVVV','.LZZZV','.LNNZVY','ULUNNNY','UUUPPYY','RRRPPPY','RRR')
for k in (1,2,3):
    G=graph(k); c,o=comps(G); big=max(range(len(o)),key=lambda i:len(o[i])); sz=collections.Counter(map(len,o))
    dates=collections.Counter(date(X[i]) for i in o[big]); dates.pop(None,None)
    print('K',k,'components',len(o),'big',len(o[big]),'%.2f%%'%(100*len(o[big])/N),'dates in the big one',len(dates),'least',min(dates.values()),'outside',N-len(o[big]),'of them with a date',sum(date(X[i]) is not None for i in range(N) if c[i]!=big))
    print('   sizes',sorted(sz.items()))
    for n,s in (('2a',fig2a),('2b',fig2b),('8a',fig8a),('8b',fig8b)): i=num[s]; print('   fig',n,'component of',len(o[c[i]]),'big' if c[i]==big else '','degree',len(G[i]),[num[x]==j for j in G[i] for x in (fig8a,fig8b)] if n[0]=='8' and k<3 else '')
    if k==2: c2,o2,big2=c,o,big
    d=max(range(N),key=lambda i:len(G[i])); print('   greatest degree',len(G[d]),'how many',sum(len(G[i])==len(G[d]) for i in range(N)),X[d],date(X[d]))
    if k==3:
        direct=set(); 
        for i in range(N):
            if c2[i]!=big2 and any(c2[j]==big2 for j in G[i]): direct.add(c2[i])
        print('islands of K=2 with a 3-swap straight into the big one',len(direct),'of',len(o2)-1); rest=[q for n,q in enumerate(o2) if n!=big2 and n not in direct]
        for q in rest: print('   not:',len(q),[X[i] for i in q], {len(o2[c2[j]]) for i in q for j in G[i]})
