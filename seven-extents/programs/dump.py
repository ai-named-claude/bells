"""dump.py OUT : the leads of the 147 as rows 0..719, one line per lead: sort, how many of the 147 methods have it, 1 if in course, 24 rows.
Half leads that ring the same rows (x.34.x and 34.x.34) and methods that differ in the lead end only are one sort: 74 sorts, 60 leads each. Also OUT.names: sort | the half leads, and classes.txt beside it: S, 4D, 3D or TB for every sort."""
import sys, itertools, collections, setup as S, methods as M
R=[p for p in itertools.permutations((1,2,3,4,5,6))]; RI={r:i for i,r in enumerate(R)}
def odd(p): return sum(p[a]>p[b] for a in range(6) for b in range(a+1,6))%2
fam=collections.defaultdict(list)
for c in S.KINDS:
    f=M.lead(c,'12'); fam[tuple(sorted({tuple(sorted(RI[r] for r in M.rows(f,h)[:24])) for h in R[:120]}))].append(c)
print(len(fam),'sorts',sorted(collections.Counter(map(len,fam.values())).items())); assert all(len(k)==60 for k in fam)
with open(sys.argv[1],'w') as g, open(sys.argv[1]+'.names','w') as h:
    print(60*len(fam),len(fam),file=g)
    for k,(places,cs) in enumerate(fam.items()):
        print(k,'|',*('.'.join(c) for c in cs),file=h)
        for rows in places:
            lead=[R[q] for q in rows if R[q][0]==1]; assert len(lead)==4          # rows with the treble leading: first and last row of the lead have one parity, the two others the other
            c=cs[0]; f=M.lead(c,'12'); head=[r for r in lead if tuple(sorted(RI[x] for x in M.rows(f,r)[:24]))==rows]; assert len(head)==2 and odd(head[0])==odd(head[1])
            print(k,sum(S.NEED[c] for c in cs),1-odd(head[0]),*rows,file=g)
import os
o=[]
for cs in fam.values(): p=cs[0]; o.append({(1,1):'S',(1,0):'4D',(0,1):'3D',(0,0):'TB'}[p[3]=='14',p[7]=='36'])
open(os.path.join(os.path.dirname(sys.argv[1]),'classes.txt'),'w').write(' '.join(o))
