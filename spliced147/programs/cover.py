"""cover.py CLASSES LEADS mirror|all highs|cpsat SECONDS OUT [workers] : a set of LEADS leads for one part of five that holds all the work of the CLASSES (S, 4D, 3D, TB, joined with +) and rings
each of the 144 kinds of rows equally often, or n and n+1 times.  A complete solver: "infeasible" means that there is none.   Example:  python3 cover.py S 41 mirror highs 900 set.json
Methods that ring the same rows wherever they stand are one sort.  mirror: only sets that go into themselves when the circle 2>3>4>5>6 of the part end is turned over (3 and 6, 4 and 5 change places).
Written by the second reader of the page (another instance of Claude), tidied up.  OUT: a json list of [method, rows], input for trip.py."""
import sys, json, collections, time, setup as S, methods as M
names={}
for l in open('names.txt'):
    if l[0]!='#': n,k,h,e,_=l.rstrip('\n').split(' | '); names[n+' '+k]=tuple(h.split('.'))
cls=lambda c: {(1,1):'S',(1,0):'4D',(0,1):'3D',(0,0):'TB'}[c[3]=='14',c[7]=='36']
G={1:1,2:2,3:6,6:3,4:5,5:4}; MIR=[S.RI[S.orbit(tuple(G[b] for b in r))] for r in S.ROWS]
want=sys.argv[1].split('+'); L=int(sys.argv[2]); mirror=sys.argv[3]=='mirror'; how=sys.argv[4]; sec=float(sys.argv[5]); out=sys.argv[6]; nw=int(sys.argv[7]) if len(sys.argv)>7 else 4
fam=collections.defaultdict(list)
for n,c in names.items():
    if cls(c) in want: fam[tuple(sorted({tuple(sorted(S.RI[S.orbit(r)] for r in M.rows(M.lead(c,'12'),h)[:24])) for h in S.HEADS}))].append(n)
F=list(fam.items()); need=[len(v) for _,v in F]; spare=L-sum(need); lo,hi=L//6,-(-L//6); V=[(f,p) for f,(ps,_) in enumerate(F) for p in ps]; at={v:i for i,v in enumerate(V)}
rows=[[] for _ in range(144)]
for i,(f,p) in enumerate(V):
    for r in p: rows[r].append(i)
sym=[(i,at[f,tuple(sorted(MIR[x] for x in p))]) for i,(f,p) in enumerate(V)] if mirror else []; sym=[(i,j) for i,j in sym if i<j]; t=time.time(); X=None
assert spare>=0
if how=='cpsat':
    from ortools.sat.python import cp_model
    m=cp_model.CpModel(); v=[m.new_int_var(0,need[f]+spare,'') for f,_ in V]; m.add(sum(v)==L)
    for f in range(len(F)): m.add(sum(v[i] for i,(g,_) in enumerate(V) if g==f)>=need[f])
    for r in rows: m.add_linear_constraint(sum(v[i] for i in r),lo,hi)
    for i,j in sym: m.add(v[i]==v[j])
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=sec; s.parameters.num_workers=nw; r=s.solve(m); say=s.status_name(r)
    if r in (cp_model.OPTIMAL,cp_model.FEASIBLE): X=[s.value(x) for x in v]
else:
    import numpy as np
    from scipy.optimize import milp, LinearConstraint, Bounds
    n=len(V); A=[]; a=[]; b=[]
    def con(items,l,h):
        z=np.zeros(n)
        for i,c in items: z[i]+=c
        A.append(z); a.append(l); b.append(h)
    con([(i,1) for i in range(n)],L,L)
    for f in range(len(F)): con([(i,1) for i,(g,_) in enumerate(V) if g==f],need[f],np.inf)
    for r in rows: con([(i,1) for i in r],lo,hi)
    for i,j in sym: con([(i,1),(j,-1)],0,0)
    r=milp(np.zeros(n),constraints=LinearConstraint(np.array(A),a,b),integrality=np.ones(n),bounds=Bounds([0]*n,[need[f]+spare for f,_ in V]),options={'time_limit':sec}); say=r.message
    if r.x is not None: X=[round(x) for x in r.x]
print(*sys.argv[1:4],'|',sum(need),'methods',len(F),'sorts, rows',lo,'to',hi,'times:',say[:60],round(time.time()-t,1),'s')
if X:
    assert sum(X)==L and all(lo<=sum(X[i] for i in r)<=hi for r in rows) and all(sum(X[i] for i,(g,_) in enumerate(V) if g==f)>=need[f] for f in range(len(F))); ks=[]          # in whole numbers
    for f,(_,ns) in enumerate(F):
        ps=[p for i,(g,p) in enumerate(V) if g==f for _ in range(X[i])]; ks+=[(ns[k%len(ns)],p) for k,p in enumerate(ps)]
    json.dump(ks,open(out,'w')); print('  written',out)
