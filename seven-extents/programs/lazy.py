"""lazy.py DIR CLASSES CALLS E WORKERS SECONDS OUT : the most methods in E whole extents (E = 0: the fewest extents for all), exact, from above.
A kind of extent is written as a vector: how many different methods it can give at most from each sort of lead.  An integer program (SCIP) chooses the best E kinds.  For each chosen kind all its extents are asked (OR-tools) whether they can be
rung in one round block with that many methods.  If none can, the smallest part of the vector is looked for that no extent at all can give, every kind with this part loses one method in one sort of the part (in all ways), and the program chooses again.  When every chosen kind can be rung, the value is the limit.
A method that is in the list with a 2nds and with a 6ths place lead end counts only if it has a lead that ends without a call (CONV=pairs, the custom; CONV=all: every method; CONV=none: no such rule).
COUNT=S counts only the Surprise methods, whatever else stands in the extents (CLASSES=all).
At the end the names are looked at (two extents may give the same method of a sort): blocks for the chosen kinds with other weights, and a complete choice among all blocks found."""
import os, sys, collections, functools, time, random, multiprocessing as mp, join as J
from ortools.sat.python import cp_model
from ortools.linear_solver import pywraplp
D,C,calls,E,WORK,SEC,OUT=sys.argv[1],sys.argv[2],tuple(sys.argv[3].split(',')),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]),sys.argv[7]; L=J.L; G=list(J.NAMES); NO={g:i for i,g in enumerate(G)}; T0=time.time()
cl=open('classes.txt').read().split(); SORT={i:k for k,hs in J.HALF.items() for i,g in enumerate(G) if g[0] in hs}; COUNT=os.environ.get('COUNT',C); MINE=[i for i in range(147) if COUNT=='all' or cl[SORT[i]] in COUNT.split('+')]; NEED=collections.Counter(SORT[i] for i in MINE)
CONV=os.environ.get('CONV','pairs'); HAVE=set(J.NAMES); PLAIN={i for i,g in enumerate(G) if CONV=='all' or CONV=='pairs' and (g[0],{'12':'16','16':'12'}[g[1]]) in HAVE}      # these count only with a lead that ends without a call
@functools.lru_cache(None)
def arrows(j): return [(NO[g],h,J.ap(e,c),c) for g,h,e in J.ways(j) for c in dict.fromkeys((g[1],)+calls) if J.ap(e,c)!=h]
class Enough(cp_model.CpSolverSolutionCallback):
    def __init__(self): super().__init__(); self.t=None
    def on_solution_callback(self): self.t=self.t or self.wall_time; self.wall_time>self.t+1 and self.stop_search()
def ask(a):
    """leads, wanted {sort: methods}, weights or None: a block, None (there is none) or 'time'"""
    leads,want,w,sec=a; m=cp_model.CpModel(); use=collections.defaultdict(list); out=collections.defaultdict(list); heads={h for j in leads for _,h,_,_ in arrows(j)}; V=[]
    for j in leads:
        mine=[]
        for g,h,t,c in arrows(j):
            if t in heads: x=m.new_bool_var(''); mine.append(x); out[h,t].append(x); V.append((x,g,h,t,c)); (g not in PLAIN or c==G[g][1]) and use[g].append(x)
        if not mine: return None
        m.add_exactly_one(mine)
    per=collections.defaultdict(list); Y={}
    for g,xs in use.items(): Y[g]=y=m.new_bool_var(''); m.add(sum(xs)>=y); per[SORT[g]].append(y)
    for k,n in want.items():
        if len(per[k])<n: return None
        m.add(sum(per[k])>=n)
    no={h:i for i,h in enumerate(sorted(heads))}; A=[(no[h],no[h],m.new_bool_var('')) for h in heads]
    for (h,t),xs in out.items(): z=m.new_bool_var(''); m.add(sum(xs)==z); A.append((no[h],no[t],z))
    m.add_circuit(A)
    if w: m.maximize(sum(w[g]*y for g,y in Y.items()))
    s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=sec; r=s.solve(m,Enough())
    if r==cp_model.INFEASIBLE: return None
    if r not in (2,4): return 'time'
    nxt={h:(g,c,t) for x,g,h,t,c in V if s.value(x)}; h=min(nxt); b=[]
    for _ in range(30): g,c,t=nxt[h]; b.append((g,h,c)); h=t
    assert h==b[0][1] and len({x[1] for x in b})==30; return b
def program(A,sec=300):
    s=pywraplp.Solver.CreateSolver('SCIP'); s.SetTimeLimit(int(sec*1000)); s.SetNumThreads(1); x=[s.IntVar(0,E or 20,'') for _ in A]; K=sorted(NEED); y={k:s.NumVar(0 if E else NEED[k],NEED[k],'') for k in K}
    rows={k:s.Constraint(0,s.infinity()) for k in K}
    for k in K: rows[k].SetCoefficient(y[k],-1)
    for v,a in zip(x,A):
        for k,n in a: rows[k].SetCoefficient(v,n)
    if E: s.Add(sum(x)<=E); s.Maximize(sum(y.values()))
    else: s.Minimize(sum(x))
    r=s.Solve(); assert r==pywraplp.Solver.OPTIMAL,r; return round(s.Objective().Value()),[i for i,v in enumerate(x) for _ in range(round(v.solution_value()))]
def whole(P):
    m=cp_model.CpModel(); x=[m.new_int_var(0,E or 20,'') for _ in P]; y={g:m.new_bool_var('') for g in MINE}
    for g in MINE: m.add(sum(v for v,p in zip(x,P) if g in p)>=y[g])
    if E: m.add(sum(x)<=E); m.maximize(sum(y.values()))
    else: m.add_bool_and(list(y.values())); m.minimize(sum(x))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=60; s.parameters.num_workers=WORK; r=s.solve(m); return (round(s.objective_value),[i for i,v in enumerate(x) for _ in range(s.value(v))]) if r in (2,4) else (None,[])
if __name__=='__main__':
    ext=collections.defaultdict(list)
    for l in open(f'{D}/extents-{C}.txt'):
        k,*es=l.rstrip('\n').split('|'); v=tuple(sorted((a,min(b,NEED[a])) for a,b in (map(int,x.split('x')) for x in k.split()) if a in NEED))
        if not v: continue
        for e in es: ext[v].append(tuple(map(int,e.split())))
    rnd=random.Random(1); has=collections.defaultdict(set); block={}; LIM=300; BUDGET=float(os.environ.get('BUDGET','5'))
    for v in ext:
        for k,n in v:
            for z in range(1,n+1): has[k,z].add(v)
    def above(v): return set.intersection(*(has[k,n] for k,n in v))                                                          # kinds of extents that have at least this
    def under(u,w): d=dict(w); return all(d.get(k,0)>=z for k,z in u)
    global refute
    def refute(a):
        """a kind: a block that gives it, or the part of it that no extent gives; and whether a question stayed without answer"""
        v,seed=a; q=random.Random(seed); t0=[0.]
        def can(u,most=None):
            es=[e for w in sorted(above(u)) for e in ext[w]]; q.shuffle(es); late=[]
            if most and len(es)>most: return 'many'
            for e in es:
                if most and time.time()-t0[0]>BUDGET: return 'many'
                b=ask((e,dict(u),None,1 if most else 3))
                if b=='time': late.append(e)
                elif b: return b
            for e in late:
                if most: return 'many'
                b=ask((e,dict(u),None,120))
                if b=='time': return 'time'
                elif b: return b
        b=can(v)
        if b: return v,b,None
        t0[0]=time.time(); u=v; order=list(v); q.shuffle(order)
        for x in order:                                                          # leave out what is not needed for the refusal
            t=tuple(y for y in u if y!=x)
            if t and can(t,LIM) is None: u=t
        for x in list(u):
            while x[1]>1:
                y=(x[0],x[1]-1); t=tuple(y if z==x else z for z in u)
                if can(t,LIM) is None: u=t; x=y
                else: break
        return v,None,u
    pool=mp.Pool(WORK)
    A=[v for v in sorted(ext) if len(above(v))==1]; print(D,C,'kinds',len(ext),'not part of another',len(A),flush=True); slow=[]; good=[]; cuts=[]; n=0
    def known(v): return v in block or any(under(v,g) for g in good)
    while True:
        n+=1; val,ch=program(A); K={A[i] for i in ch}; bad=[v for v in sorted(K) if not known(v)]
        if n%10==1 or not bad: print(f'{time.time()-T0:.0f} s round {n}: limit {val}, chosen {len(ch)}, not yet known {len(bad)}, kinds {len(A)}, cuts {len(cuts)}, no answer {len(slow)}',flush=True)
        if not bad or time.time()-T0>SEC: break
        more=[v for v in A if v not in K and not known(v)]; rnd.shuffle(more); more.sort(key=lambda v:-sum(z for _,z in v)+rnd.random()*4); new=[]
        for v,b,u in pool.imap_unordered(refute,[(v,rnd.randrange(10**9)) for v in bad+more[:max(0,(-len(bad))%WORK)]],chunksize=1):
            if b=='time': slow.append(v); block[v]=None
            elif b: block[v]=b; c=collections.Counter(SORT[g] for g in {g for g,_,c in b if g not in PLAIN or c==G[g][1]}); good.append(tuple(sorted((k,z) for k,z in c.items() if k in NEED)))
            else: new.append(u)
        for u in sorted(new):
            cuts.append(u); hit=[w for w in A if under(u,w)]; S=set(A)-set(hit)
            for w in hit:
                d=dict(w)
                for k,z in u: S.add(tuple(sorted((a,b) for a,b in {**d,k:z-1}.items() if b)))
            S.discard(()); A=sorted(S)
        if new and len(A)<8000:
            by=sorted(A,key=lambda v:-sum(z for _,z in v)); keep=[]; idx=collections.defaultdict(list)
            for v in by:
                if not any(under(v,w) for w in idx[v[0][0]]):
                    keep.append(v)
                    for k,_ in v: idx[k].append(v)
            A=sorted(keep)
    done=not bad; kinds=sorted({A[i] for i in ch}); P=[]; B=[]; got=(None,[])
    if done:
        for t in range(30):                                                    # names
            miss=[g for g in MINE if not got[1] or not any(g in P[i] for i in got[1])]; js=[]
            for v in kinds:
                es=[e for u in sorted(above(v)) for e in ext[u]]
                for e in rnd.sample(es,min(len(es),6 if t<3 else 16)): js.append((e,dict(v),{g:rnd.randrange(1,50)+(200 if g in miss else 0) for g in range(147)},8))
            for g in miss if t else ():                                        # and any extents with room for a method that is still missing
                es=[e for v in sorted(ext) if any(k==SORT[g] for k,_ in v) for e in ext[v]]
                for e in rnd.sample(es,min(len(es),max(4,60//len(miss)))): js.append((e,{},{h:rnd.randrange(1,20)+(2000 if h==g else 200 if h in miss else 0) for h in range(147)},8))
            for b in pool.map(ask,js,chunksize=1):
                if b and b!='time': P.append(frozenset(g for g,_,c in b if g not in PLAIN or c==G[g][1])); B.append(b)
            got=whole(P); print(f'{time.time()-T0:.0f} s names: blocks {len(P)}, found {got[0]} of {val}',flush=True)
            if got[0]==val: break
    print('LIMIT' if done and not slow else 'limit so far (not sharp)',val,'| no answer for',len(slow),'| found',got[0],'| methods in each',[len(P[i]) for i in got[1]],flush=True)
    with open(OUT,'w') as f:
        print('limit',val,'sharp' if done else 'open',file=f)
        for i in got[1]: print('block',*(f'{g},{"".join(map(str,h))},{c}' for g,h,c in B[i]),file=f)
