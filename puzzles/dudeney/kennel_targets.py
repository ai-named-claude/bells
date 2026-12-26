"""Knight's strings of 20 dogs on the upper four rows of the 5 x 5 kennels: how far from 1..20 (sum of distances).   python3 kennel_targets.py [all > FILE]     all: every string as a line of 25 numbers, the input for kennel.cpp"""
from targets import paths
c=[(y,x) for y in range(5) for x in range(5)]
adj={i:[j for j,b in enumerate(c) if {abs(a[0]-b[0]),abs(a[1]-b[1])}=={1,2}] for i,a in enumerate(c)}
P=paths(adj,20,set(range(20)))
res=[]
for p in P:
    q=[0]*25
    for i,x in enumerate(p): q[x]=i+1
    s=sum(abs(c[i][0]-c[x][0])+abs(c[i][1]-c[x][1]) for i,x in enumerate(p))
    res.append((s,tuple(q)))
res.sort()
if __name__=='__main__':
    import collections, sys
    if sys.argv[1:]==['all']:
        for s,q in res: print(*q)
        sys.exit()
    print(len(P),'strings'); print(sorted(collections.Counter(s for s,_ in res).items()))
    his=(1,18,9,14,5,8,13,4,19,10,17,2,11,6,15,12,7,16,3,20,0,0,0,0,0)
    print('his string:',[s for s,q in res if q==his], res[0])
