"""danaher.py DIR WORKERS : a check of the complete list.  John Danaher (ringing-theory, 29 December 2015) counted 1,133 maximal sets of methods that admit an extent, with bobs (14) and the singles 1234, 1236, 1256, 1456,
lead splices and lead-end variants taken as one method (75 kinds).  Here the same number from DIR/extents-all.txt: which sets of kinds does an extent have that can be joined into one round block, and which of them are part of no other?
Then the fewest of these sets that have all 75 kinds together (Danaher, 10 January 2016: 17)."""
import sys, collections, itertools, multiprocessing as mp, join as J
from ortools.sat.python import cp_model
D,WORK=sys.argv[1],int(sys.argv[2]); L=J.L; CALLS=('14','1234','1236','1256','1456'); KIND={}; WAYS=[]
for j in range(len(L)):                                                       # a kind: the sort and the pair of rows with which the lead begins and ends
    by=collections.defaultdict(set)
    for g,h,e in J.ways(j): by[frozenset((h,e))].add(g[0])
    WAYS.append(by)
NAME={}; FIRST={}                                                             # half lead -> kind, from the first lead of every sort
for j in range(len(L)): FIRST.setdefault(L[j][0],j)
for k,j in FIRST.items():
    for ends,gs in WAYS[j].items():
        for g in gs: NAME.setdefault(g,(k,[]))[1].append(tuple(sorted(ends)))
NAME={g:(k,tuple(sorted(x))) for g,(k,x) in NAME.items()}
KINDS=sorted(set(NAME.values())); NO={g:KINDS.index(x) for g,x in NAME.items()}; OF=collections.defaultdict(set)
for g,x in NAME.items(): OF[x[0]].add(NO[g])
def ask(a):
    leads,want=a; m=cp_model.CpModel(); arr=[]; heads=set()
    for j in leads: heads|={h for _,h,_ in J.ways(j)}
    out=collections.defaultdict(list); use=collections.defaultdict(list); V=[]
    for j in leads:
        mine=[]; seen=set()
        for g,h,e in J.ways(j):
            q=NO[g[0]]
            if q not in want: continue
            for c in (g[1],)+CALLS:
                t=J.ap(e,c)
                if t in heads and t!=h and (q,h,t) not in seen: seen.add((q,h,t)); x=m.new_bool_var(''); mine.append(x); use[q].append(x); out[h,t].append(x)
        if not mine: return False
        m.add_exactly_one(mine)
    for q in want:
        if not use[q]: return False
        m.add_at_least_one(use[q])
    no={h:i for i,h in enumerate(sorted(heads))}; A=[(no[h],no[h],m.new_bool_var('')) for h in heads]
    for (h,t),xs in out.items(): z=m.new_bool_var(''); m.add(sum(xs)==z); A.append((no[h],no[t],z))
    m.add_circuit(A); s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=60; r=s.solve(m); assert r in (2,3,4); return r!=3
if __name__=='__main__':
    print('kinds',len(KINDS),flush=True); S=collections.defaultdict(list)
    for l in open(f'{D}/extents-all.txt'):
        k,*es=l.rstrip('\n').split('|'); n=[tuple(map(int,x.split('x'))) for x in k.split()]
        for T in itertools.product(*([c for z in range(1,min(b,len(OF[a]))+1) for c in itertools.combinations(sorted(OF[a]),z)] for a,b in n)): S[frozenset(x for c in T for x in c)]+=[tuple(map(int,e.split())) for e in es]
    print('sets of kinds',len(S),'extents',sum(map(len,S.values())),flush=True); todo=sorted(S,key=lambda T:(-len(T),sorted(T))); yes=[]; no=0; at={T:0 for T in S}
    with mp.Pool(WORK) as p:
        for size in range(max(map(len,S)),0,-1):
            left=[T for T in todo if len(T)==size and not any(T<=Y for Y in yes)]
            while left:
                js=[(e,T) for T in left for e in S[T][at[T]:at[T]+4]]; own=[T for T in left for e in S[T][at[T]:at[T]+4]]; got={T for T,r in zip(own,p.map(ask,js,chunksize=4)) if r}; yes+=sorted(got,key=sorted)
                for T in left: at[T]+=4
                no+=sum(T not in got and at[T]>=len(S[T]) for T in left); left=[T for T in left if T not in got and at[T]<len(S[T])]
            print(size,'maximal so far',len(yes),'cannot be joined',no,flush=True)
    print('maximal sets that admit an extent:',len(yes),'(Danaher: 1133)')
    m=cp_model.CpModel(); x=[m.new_bool_var('') for _ in yes]
    for q in range(len(KINDS)): m.add_at_least_one(v for v,T in zip(x,yes) if q in T)
    m.minimize(sum(x)); s=cp_model.CpSolver(); s.parameters.num_workers=WORK; s.parameters.max_time_in_seconds=60; r=s.solve(m); print('fewest extents for all 75 kinds:',round(s.objective_value),'proved' if r==cp_model.OPTIMAL else f'at least {s.best_objective_bound}','(Danaher: 17)')
