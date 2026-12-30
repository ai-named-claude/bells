"""close.py DIR CLASSES CALLS E WORKERS RESULT GOAL OUT : can E whole extents hold GOAL methods?  For the case that the weights of weigh.py leave a gap.
Let w(g) be the weights in RESULT (0 to 1000), W(S) the sum over a set S of methods, V the greatest W of any extent.  E extents with sets S1 ... SE hold at most  sum of (1000-w(g)) + W(S1) + ... + W(SE)  thousandths of a method.
So with GOAL methods every single one of the sets has  W(S) >= 1000 GOAL - sum of (1000-w(g)) - (E-1) V.  This program lists, for every extent of the complete list, all greatest sets of methods with at least that weight
(solver: one more set that is not part of those found, until there is none), and then asks for the best choice of E among them (solver, complete).  V comes out of the same questions and is checked at the end."""
import os, sys, collections, time, multiprocessing as mp
D,C,calls,E,WORK,RES,GOAL,OUT=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6],int(sys.argv[7]),sys.argv[8]
sys.argv=['weigh.py',D,C,calls,str(E),str(WORK),'1',OUT]; import weigh as Y; from ortools.sat.python import cp_model; T0=time.time()
w=collections.defaultdict(int)
for l in open(RES):
    if l.startswith('weights'): w.update({int(a):int(b) for a,b in (x.split(':') for x in l.split()[1:] if ':' in x)})
MINE=Y.MINE; REST=sum(1000-w[g] for g in MINE)
def ask(a):
    """all greatest sets of methods with weight >= low that this extent can have, each with a block"""
    i,low=a; leads=Y.X[i]; found=[]; old=[]
    while True:
        m=cp_model.CpModel(); use=collections.defaultdict(list); out=collections.defaultdict(list); V=[]; heads={h for j in leads for _,h,_,_ in Y.arrows(j)}
        for j in leads:
            mine=[]
            for g,h,t,c in Y.arrows(j):
                if t in heads: x=m.new_bool_var(''); mine.append(x); (g not in Y.PLAIN or c==Y.G[g][1]) and use[g].append(x); out[h,t].append(x); V.append((x,g,h,t,c))
            if not mine: return i,found
            m.add_exactly_one(mine)
        y={}
        for g,xs in use.items(): y[g]=m.new_bool_var(''); m.add(sum(xs)>=y[g])
        if sum(w[g] for g in y)<low: return i,found
        no={h:k for k,h in enumerate(sorted(heads))}; A=[(no[h],no[h],m.new_bool_var('')) for h in heads]
        for (h,t),xs in out.items(): z=m.new_bool_var(''); m.add(sum(xs)==z); A.append((no[h],no[t],z))
        m.add_circuit(A); m.add(sum(w[g]*v for g,v in y.items())>=low)
        for S,_ in found:
            r=[v for g,v in y.items() if g not in S]
            if not r: return i,found
            m.add_at_least_one(r)
        m.maximize(sum((w[g]*10+1)*v for g,v in y.items())); s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=5; r=s.solve(m)
        if r==cp_model.UNKNOWN: s.parameters.max_time_in_seconds=600; r=s.solve(m,Y.Enough())
        if r==cp_model.INFEASIBLE: return i,found
        assert r in (cp_model.OPTIMAL,cp_model.FEASIBLE),('no answer',i,s.status_name(r))
        nxt={h:(g,c,t) for x,g,h,t,c in V if s.value(x)}; h=min(nxt); b=[]
        for _ in range(30): g,c,t=nxt[h]; b.append((g,h,c)); h=t
        S=Y.counts(b); assert h==b[0][1] and len({x[1] for x in b})==30 and sum(w[g] for g in S)>=low; found.append((S,b))
if __name__=='__main__':
    top=max(int(l.split()[l.split().index('highest')+1]) for l in open(RES) if l.startswith('weights')); lims=[Y.limit(c,w) for c in Y.CNT]
    while True:
        low=1000*GOAL-REST-(E-1)*top; todo=[i for i,l in enumerate(lims) if l>=low]; print(f'highest {top}, every set of a {GOAL} has weight {low} or more; extents to ask {len(todo)} of {len(Y.X)}',flush=True); sets={}
        with mp.Pool(WORK) as p:
            for n,(i,f) in enumerate(p.imap_unordered(ask,[(i,low) for i in todo],chunksize=2)):
                for S,b in f: sets.setdefault(S,b)
                if n%max(1,len(todo)//10)==0: print(f'{time.time()-T0:.0f} s asked {n+1}, sets {len(sets)}',flush=True)
        high=max((sum(w[g] for g in S) for S in sets),default=0)
        if high<=top: break
        top=high                                                              # a heavier extent than the weights promised: once more with the true highest
    keep=[S for S in sorted(sets,key=lambda S:(-len(S),sorted(S))) if not any(S<T for T in sets)]; print(f'{time.time()-T0:.0f} s sets {len(sets)}, not part of another {len(keep)}, highest {high}',flush=True)
    m=cp_model.CpModel(); x=[m.new_int_var(0,E,'') for _ in keep]; y=[]; m.add(sum(x)<=E)
    for g in MINE: v=m.new_bool_var(''); y.append(v); m.add(sum(a for a,S in zip(x,keep) if g in S)>=v)
    m.add(sum(y)>=GOAL); m.maximize(sum(y)); s=cp_model.CpSolver(); s.parameters.num_workers=WORK; s.parameters.max_time_in_seconds=900; r=s.solve(m)
    print(f'{time.time()-T0:.0f} s',f'{GOAL} methods in {E} extents:',{cp_model.OPTIMAL:'YES',cp_model.FEASIBLE:'YES',cp_model.INFEASIBLE:'IMPOSSIBLE'}.get(r,'no answer'),s.objective_value if r in (2,4) else '',flush=True)
    if r in (2,4):
        with open(OUT,'w') as f:
            for a,S in zip(x,keep):
                for _ in range(s.value(a)): print('block',*(f'{g},{"".join(map(str,h))},{c}' for g,h,c in sets[S]),file=f)
