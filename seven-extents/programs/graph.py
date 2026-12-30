"""graph.py CALLS OUT : for every lead the leads that can come after or before it (own lead ends of its methods, and the calls), then the 120 ways to rename the working bells as permutations of the leads"""
import sys, itertools, join as J
calls=sys.argv[1].split(','); at={}; L=J.L
for j in range(len(L)):
    for g,h,e in J.ways(j): at.setdefault(h,set()).add(j)
nb=[set() for _ in L]
for j in range(len(L)):
    for g,h,e in J.ways(j):
        for c in [g[1]]+calls:
            for x in at.get(J.ap(e,c),()): nb[j].add(x); nb[x].add(j)
no={l[3:]:j for j,l in enumerate(L)}; assert len(no)==len(L)
with open(sys.argv[2],'w') as f:
    for s in nb: print(len(s),*sorted(s),file=f)
    for p in itertools.permutations((2,3,4,5,6)):
        q=(0,1)+p; m=[J.RI[tuple(q[b] for b in r)] for r in J.R]; print(*(no[tuple(sorted(m[x] for x in l[3:]))] for l in L),file=f)
print('neighbours',min(map(len,nb)),max(map(len,nb)))
