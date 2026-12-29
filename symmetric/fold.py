"""fold.py GROUP CHANGES : writes the folded graph for mash.cpp. GROUP is the number of the line in groups.py (0 to 19), CHANGES for example 1357 or 137; a stands for 345 and b for 147.
GROUP 14x: fourteen sections of 360, every second one with left and right exchanged. That cannot be with triple changes only (groups.py), but it can with 3, 5 and 147.
Points: classes of rows under the group. From the representative R of a class the change p leads to b(R') : table of R', the name of the same change seen from R', and b."""
import sys
from groups import *
L=groups(); (n,e,t),k,m,h=((14,1,(7,)),None,((1,2,3,4,5,6,0),1),None) if sys.argv[1]=='14x' else L[int(sys.argv[1])]; ch=sys.argv[2]
assert all(set(FL[c] for c in ch)==set(ch) or not x for x in [e or (k or 0)>0]), 'with left and right exchanged the changes have to be a set that is its own mirror image'
P.update(EVEN); C=[power(m,j) for j in range(n)]; G=C+([] if h is None else [comp(h,x) for x in C]); ix={g:i for i,g in enumerate(G)}; assert len(ix)==len(G)
where={}; R=[]
for r in itertools.permutations(range(7)):
    if r in where: continue
    for i,g in enumerate(G):
        q=act(g,r); assert q not in where; where[q]=(len(R),i)
    R.append(r)
assert len(R)*len(G)==5040
print(len(R),len(G),n,len(ch),1 if h else 0)
for a in G: print(*[ix[comp(a,b)] for b in G])
print(*[order(a) if i<n else 0 for i,a in enumerate(G)]); print(*[a[1] for a in G])
print(ch)
for v,r in enumerate(R):
    row=[]
    for c in ch:
        w,b=where[mul(r,P[c])]; c2=FL[c] if G[b][1] else c; assert act(G[b],mul(R[w],P[c2]))==r
        row+=[w,ch.index(c2),b]
    print(*row)
