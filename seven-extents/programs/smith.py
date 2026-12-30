"""smith.py DIR : the task of Richard Smith (ringing-theory, September 2010) as input for all.cpp: only leads that begin and end in course, methods that are lead splices or lead-end variants of each other counted as one.
Smith found 75 kinds of methods and 4,614 plans up to rotation, 396 of them with Surprise only."""
import sys, itertools, collections, os
import methods as M
R=list(itertools.permutations((1,2,3,4,5,6))); RI={r:i for i,r in enumerate(R)}
def odd(p): return sum(p[a]>p[b] for a in range(6) for b in range(a+1,6))%2
half=sorted({tuple(l.split(' | ')[2].split('.')) for l in open('names.txt') if l[0]!='#'}); fam=collections.defaultdict(list)
for h in half:
    f=M.lead(h,'12'); s=set()
    for r in R[:120]:
        if not odd(r): q=M.rows(f,r)[:24]; s.add((tuple(sorted(RI[x] for x in q)),tuple(sorted((RI[q[0]],RI[q[23]])))))
    fam[tuple(sorted(s))].append(h)
D=sys.argv[1]; os.makedirs(D,exist_ok=True); leads=[(k,rows) for k,(s,_) in enumerate(sorted(fam.items(),key=lambda x:x[1])) for rows,_ in s]; no={l:i for i,l in enumerate(leads)}; print('half leads',len(half),'kinds',len(fam),'leads',len(leads))
cls=[{(1,1):'S',(1,0):'4D',(0,1):'3D',(0,0):'TB'}[h[0][3]=='14',h[0][7]=='36'] for _,h in sorted(fam.items(),key=lambda x:x[1])]; open(D+'/classes.txt','w').write(' '.join(cls))
with open(D+'/sorts.txt','w') as f:
    print(len(leads),len(fam),file=f)
    for k,rows in leads: print(k,1,1,*rows,file=f)
with open(D+'/graph.txt','w') as f:
    for _ in leads: print(len(leads),*range(len(leads)),file=f)
    even=[p for p in itertools.permutations((2,3,4,5,6)) if not odd((1,)+p)]
    for p in even+even: q=(0,1)+p; m=[RI[tuple(q[b] for b in r)] for r in R]; print(*(no[k,tuple(sorted(m[x] for x in rows))] for k,rows in leads),file=f)
