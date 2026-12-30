"""weigh.py DIR CLASSES CALLS E WORKERS SECONDS OUT : the most different methods in E whole extents (E = 0: the fewest extents that hold all), with a proof.
Every method g gets a whole number w(g) from 0 to 1000 ("weight").  If no extent that can be rung in one round block has methods of more than V together, then E extents hold at most  E*V/1000 + sum of (1000-w(g))/1000  methods,
and at least  sum of w(g) / V  extents are needed for all.  The weights come from a linear program over the blocks found so far; then all extents of DIR/extents-CLASSES.txt (complete, all.cpp) are asked by a complete solver (OR-tools)
for a block with more points than the program thinks possible.  When none has one, the limit is proved.  There is room: when v methods are found and the program allows v and a bit, only extents with so many points are asked for that the limit would reach v+1 (or, for E = 0, fall below v extents).  At the end whole numbers of blocks are chosen (again complete).
A method that is in the list with a 2nds and with a 6ths place lead end counts only if it has a lead that ends without a call (CONV=pairs, the custom; CONV=none: no such rule)."""
import os, sys, collections, functools, time, random, math, multiprocessing as mp, join as J
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
D,C,calls,E,WORK,SEC,OUT=sys.argv[1],sys.argv[2],tuple(sys.argv[3].split(',')),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]),sys.argv[7]; L=J.L; G=list(J.NAMES); NO={g:i for i,g in enumerate(G)}; T0=time.time()
cl=open('classes.txt').read().split(); SORT={i:k for k,hs in J.HALF.items() for i,g in enumerate(G) if g[0] in hs}; assert len(SORT)==147; MINE=[i for i in range(147) if C=='all' or cl[SORT[i]] in C.split('+')]
PLAIN={i for i,g in enumerate(G) if os.environ.get('CONV','pairs')=='pairs' and (g[0],{'12':'16','16':'12'}[g[1]]) in J.NAMES}
def counts(b): return frozenset(g for g,_,c in b if g not in PLAIN or c==G[g][1])
@functools.lru_cache(None)
def arrows(j): return [(NO[g],h,J.ap(e,c),c) for g,h,e in J.ways(j) for c in dict.fromkeys((g[1],)+calls) if J.ap(e,c)!=h]      # a lead that leads back to its own beginning is no way on
X=[]
for l in open(f'{D}/extents-{C}.txt'):
    k,*ext=l.rstrip('\n').split('|')
    for e in ext: X.append(tuple(map(int,e.split())))
X=sorted(set(X)); BYS=collections.defaultdict(list)
for i in MINE: BYS[SORT[i]].append(i)
CNT=[sorted(collections.Counter(L[j][0] for j in e).items()) for e in X]
def limit(cnt,w): return sum(sum(sorted((w[i] for i in BYS[k]),reverse=True)[:n]) for k,n in cnt)
class Enough(cp_model.CpSolverSolutionCallback):
    """when there is a block, four more seconds for a better one"""
    def __init__(self): super().__init__(); self.t=None
    def on_solution_callback(self): self.t=self.t or self.wall_time; self.wall_time>self.t+4 and self.stop_search()
def ask(leads,w,more,sec=300,quick=0):
    """a block with more than `more` points: (points, methods, block); None: there is none"""
    m=cp_model.CpModel(); use=collections.defaultdict(list); out=collections.defaultdict(list); heads={h for j in leads for _,h,_,_ in arrows(j)}; A=[]; V=[]
    for j in leads:
        mine=[]
        for g,h,t,c in arrows(j):
            if t in heads: x=m.new_bool_var(''); mine.append(x); (g not in PLAIN or c==G[g][1]) and use[g].append(x); out[h,t].append(x); V.append((x,g,h,t,c))
        if not mine: return None
        m.add_exactly_one(mine)
    Y={}
    for g,xs in use.items(): Y[g]=y=m.new_bool_var(''); m.add(sum(xs)>=y)
    if sum(w[g] for g in Y)<=more: return None
    no={h:i for i,h in enumerate(sorted(heads))}; A=[(no[h],no[h],m.new_bool_var('')) for h in heads]
    for (h,t),xs in out.items(): z=m.new_bool_var(''); m.add(sum(xs)==z); A.append((no[h],no[t],z))
    m.add_circuit(A); f=sum(w[g]*y for g,y in Y.items()); m.add(f>=more+1); m.maximize(f); s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=quick or 6; r=s.solve(m)
    if quick and r not in (2,4): return None                                     # only looking around
    if r not in (2,4,cp_model.INFEASIBLE): s.parameters.max_time_in_seconds=sec; r=s.solve(m,Enough())
    if r==cp_model.INFEASIBLE: return None
    if r not in (2,4): return 'time'
    nxt={h:(g,c,t) for x,g,h,t,c in V if s.value(x)}; h=min(nxt); b=[]
    for _ in range(30): g,c,t=nxt[h]; b.append((g,h,c)); h=t
    assert h==b[0][1] and len({x[1] for x in b})==30; return round(s.objective_value),counts(b),b,r==cp_model.OPTIMAL
def job(a): i,w,more,*q=a; return i,ask(X[i],w,more,300,*q)
def lp(P):
    s=pywraplp.Solver.CreateSolver('GLOP'); x=[s.NumVar(0,s.infinity(),'') for _ in P]; rows={}
    if E:
        y={g:s.NumVar(0,1,'') for g in MINE}; top=s.Add(sum(x)<=E)
        for g in MINE: rows[g]=s.Add(y[g]-sum(v for v,p in zip(x,P) if g in p)<=0)
        s.Maximize(sum(y.values())); assert s.Solve()==0; return s.Objective().Value(),{g:min(1000,max(0,round(1000*rows[g].dual_value()))) for g in MINE}
    for g in MINE: rows[g]=s.Add(sum((v for v,p in zip(x,P) if g in p),slack(s,g))>=1)
    s.Minimize(sum(x)+sum(1000*z for z in SL)); assert s.Solve()==0; o=s.Objective().Value(); return o,{g:min(1000,max(0,round(1000*rows[g].dual_value()))) for g in MINE}
SL=[]
def slack(s,g): z=s.NumVar(0,1,''); SL.append(z); return z
def whole(P,sec=60):
    m=cp_model.CpModel(); x=[m.new_int_var(0,2,'') for _ in P]; y={g:m.new_bool_var('') for g in MINE}
    for g in MINE: m.add(sum(v for v,p in zip(x,P) if g in p)>=y[g])
    if E: m.add(sum(x)<=E); m.maximize(sum(y.values()))
    else:
        for g in MINE: m.add(y[g]==1)
        m.minimize(sum(x))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=sec; s.parameters.num_workers=WORK; r=s.solve(m)
    return (round(s.objective_value),[i for i,v in enumerate(x) for _ in range(s.value(v))]) if r in (2,4) else (None,[])
if __name__=='__main__':
    pool=mp.Pool(WORK); P=[]; B=[]; rnd=random.Random(1); print(D,C,'extents',len(X),'methods',len(MINE),flush=True)
    def take(rs):
        n=0
        for i,r in rs:
            assert r!='time'
            if r and r[1] not in seen: seen.add(r[1]); P.append(r[1]); B.append((i,r[2])); n+=1
        return n
    seen=set(); start=[]; kinds=collections.defaultdict(list); has=collections.defaultdict(set)      # to begin with: chance weights, for extents of the kinds that are not part of another kind (counted by sorts)
    for i,c in enumerate(CNT): kinds[tuple((k,min(n,len(BYS[k]))) for k,n in c)].append(i)
    for q in kinds:
        for k,n in q:
            for z in range(1,n+1): has[k,z].add(q)
    top=[q for q in sorted(kinds) if len(set.intersection(*(has[k,z] for k,z in q)))==1]; print('kinds of extents',len(kinds),'not part of another',len(top),flush=True)
    for q in top:
        for i in rnd.sample(kinds[q],min(len(kinds[q]),max(1 if len(top)>500 else 2,30*WORK // len(top)))): start.append((i,{g:rnd.randrange(300,1000) for g in range(147)},0,1 if len(top)>500 else 4))
    for i in rnd.sample(range(len(X)),min(len(X),60*WORK)): start.append((i,{g:rnd.randrange(1,1000) for g in range(147)},0,3))
    for f in os.environ.get('WARM','').split():                                # blocks of earlier results
        for l in open(f):
            if l.startswith('block'):
                b=[(int(a),tuple(map(int,h)),c) for a,h,c in (x.split(',') for x in l.split()[1:])]
                if all(c in calls or c==G[g][1] for g,h,c in b): take([(-1,(0,counts(b),b,False))])
    print('blocks to begin with',len(P),flush=True)
    take(pool.map(job,start,chunksize=4)); print(f'{time.time()-T0:.0f} s blocks after the start',len(P),flush=True); proved=False; never=[]
    while True:                                                               # methods that no block has yet: is there one?
        lack=[g for g in MINE if not any(g in p for p in P) and g not in never]
        if not lack: break
        w={g:int(g in lack) for g in range(147)}; todo=[(i,w,0) for i,c in enumerate(CNT) if limit(c,w)]; new=0; asked=0
        while asked<len(todo) and not new: rs=pool.map(job,todo[asked:asked+30*WORK],chunksize=2); asked+=30*WORK; new=take(rs)
        if not new: never+=lack
    MINE[:]=[g for g in MINE if g not in never]; print('in no extent that can be rung:',[f'{G[g]}' for g in never] and [J.NAMES[G[g]] for g in never],flush=True)
    for rnd_no in range(1,1000):
        SL.clear(); o,w=lp(P); w={g:w.get(g,0) for g in range(147)}; vals=max(sum(w[g] for g in p) for p in P); v,ch=whole(P,10); tight=vals
        if v and E: vals=max(vals,(1000*(v+1)-1-sum(1000-w[g] for g in MINE))//E)                              # room: the limit stays below v+1
        elif v and v>1: vals=max(vals,(sum(w[g] for g in MINE)-1)//(v-1))                                         # room: more than v-1 extents are needed
        lim=sorted(((limit(c,w),i) for i,c in enumerate(CNT)),reverse=True); todo=[(i,w,vals) for l,i in lim if l>vals]
        # first the extents that promise most; go on through all when nothing is found
        new=0; asked=0; step=max(60*WORK,len(todo)//20)
        while asked<len(todo) and new<20: rs=pool.map(job,todo[asked:asked+step],chunksize=4); asked+=step; new+=take(rs)
        if new:                                                               # look around: other weights near these, few seconds each
            best=[i for l,i in lim if l>vals*.9][:400]; take(pool.map(job,[(i,{g:max(0,min(1000,round(w[g]*rnd.uniform(.6,1.4))+rnd.randrange(60))) for g in range(147)},0,3) for i in (best if len(best)<30*WORK else rnd.sample(best,30*WORK))],chunksize=2))
        bound=(E*vals+sum(1000-w[g] for g in MINE))/1000 if E else sum(w[g] for g in MINE)/vals
        print(f'{time.time()-T0:.0f} s round {rnd_no}: linear {o:.3f}, found {v}, highest {tight}, with room {vals}, to ask {len(todo)} of {len(X)}, new blocks {new}, all {len(P)}',flush=True)
        if not new: proved=True; break
        if time.time()-T0>SEC: break
    v,ch=whole(P); assert not proved or v is None or (int(bound+1e-9)==v if E else math.ceil(bound-1e-9)==v),(bound,v)
    print('PROVED limit' if proved else 'no proof, linear',f'{bound:.3f}','| in no extent',len(never),'| found',v,'| methods in each',[len(P[i]) for i in ch],flush=True)
    with open(OUT,'w') as f:
        print('never',*never,file=f); print('weights',*(f'{g}:{w[g]}' for g in MINE),'highest',vals,'proved' if proved else 'open',file=f)
        for i in ch: print('block',*(f'{g},{"".join(map(str,h))},{c}' for g,h,c in B[i][1]),file=f)
