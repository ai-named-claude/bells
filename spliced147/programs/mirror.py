"""Only leads that go into themselves when the five bells are reflected (3<->6, 4<->5; together with the part ends the group of the pentagon, 10 elements). Rows in 72 classes."""
import setup as S, collections
G={1:1,2:2,3:6,6:3,4:5,5:4}
g=[S.RI[S.orbit(tuple(G[x] for x in r))] for r in S.ROWS]; assert all(g[g[i]]==i for i in range(144)); print('row classes fixed by the reflection',sum(g[i]==i for i in range(144)))
cl=sorted({tuple(sorted({i,g[i]})) for i in range(144)}); CI={x:i for i,c in enumerate(cl) for x in c}; print('classes',len(cl))
KEEP=[j for j,(c,k,h) in enumerate(S.LEADS) if tuple(sorted(g[r] for r in k))==k]
per=collections.Counter(S.LEADS[j][0] for j in KEEP); print('leads kept',len(KEEP),'per kind',collections.Counter(per.values()))
def odd(p): return sum(p[a]>p[b] for a in range(6) for b in range(a+1,6))%2
print('even among them',sum(not odd(S.LEADS[j][2][0]) for j in KEEP))
def vec(j):
    v=[0]*len(cl)
    for r in S.LEADS[j][1]: v[CI[r]]+=1
    assert all(x%2==0 for x in v); return [x//2 for x in v]
V={j:vec(j) for j in KEEP}; print('entries',collections.Counter(x for v in V.values() for x in v))
