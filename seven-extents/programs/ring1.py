"""ring1.py SORTS RESULT OUT TITLE [calls] [seconds] [workers] : a set of leads (dump.py, refill.cpp) becomes one true round block in one part, with as few calls as can be found (OR-tools).
Every lead can be rung from either end, as any method that rings its rows; after it comes the method's own lead end, a bob 14 or a single 1234. The 120 rows with the treble leading are the points.
Wanted: as many arrows into every point as out of it, all in one piece, and as many different methods as the set allows."""
import sys, collections, random, itertools, setup as S, methods as M
from ortools.sat.python import cp_model
SW=dict(M.S); SW['1234']=(0,1,2,3,5,4); ap=lambda r,c: tuple(r[i] for i in SW[c])
R=[p for p in itertools.permutations((1,2,3,4,5,6))]; RI={r:i for i,r in enumerate(R)}
NAMES={}
for l in open('names.txt'):
    if l[0]!='#': n,k,h,e,_=l.rstrip('\n').split(' | '); NAMES[tuple(h.split('.')),e]=n+' '+k
def PAIR(g): return (g[0],{'12':'16','16':'12'}[g[1]]) in NAMES                  # a method with a 2nds and a 6ths place variant counts only with a lead that ends without a call
def main(sorts,res,out,title,calls=('14','1234'),sec=120,nw=8,seed=1):
    L=[tuple(map(int,l.split())) for l in open(sorts)][1:]; half={}
    for l in open(sorts+'.names'): k,h=l.split(' | '); half[int(k)]=[tuple(x.split('.')) for x in h.split()]
    sol=collections.Counter(int(x) for x in open(res).read().split(':')[1].split()); need={l[0]:l[1] for l in L}; have=collections.Counter()
    for j,v in sol.items(): have[L[j][0]]+=v
    want=sum(min(have[k],need[k]) for k in need); arcs=[]
    for j in sol:
        for (ch,e) in NAMES:
            if ch not in half[L[j][0]]: continue
            for h in R:
                if h[0]!=1 or RI[h] not in L[j][3:]: continue
                rs=M.rows(M.lead(ch,'12'),h)
                if tuple(sorted(RI[r] for r in rs[:24]))!=L[j][3:]: continue
                for c in (e,)+calls: arcs.append(((ch,e),j,h,c if c in calls else '',ap(rs[23],c)))
    n=sum(sol.values()); print(n,'leads',want,'methods wanted',len(arcs),'arrows',flush=True)
    m=cp_model.CpModel(); X=[m.new_int_var(0,sol[a[1]],'') for a in arcs]; pts=sorted({a[2] for a in arcs}|{a[4] for a in arcs}); by=collections.defaultdict(list); count=collections.defaultdict(list); lead=collections.defaultdict(list); O=collections.defaultdict(list); I=collections.defaultdict(list); pair=collections.defaultdict(list)
    for x,a in zip(X,arcs): by[a[0]].append(x); lead[a[1]].append(x); (a[3]=='' or not PAIR(a[0])) and count[a[0]].append(x); O[a[2]].append(x); I[a[4]].append(x); pair[a[2],a[4]].append(x)
    for j,v in sol.items(): m.add(sum(lead[j])==v)
    Y={g:m.new_bool_var('') for g in by}
    for g in by: m.add(sum(count[g])>=Y[g])
    m.add(sum(Y.values())>=want)
    seen={p:m.new_bool_var('') for p in pts}; root={p:m.new_bool_var('') for p in pts}; deep={p:m.new_int_var(0,60,'') for p in pts}; m.add_exactly_one(root.values()); tree=collections.defaultdict(list)
    for p in pts: m.add(sum(O[p])==sum(I[p])); m.add(sum(O[p])>=seen[p]); m.add(sum(O[p])<=n*seen[p]); m.add_implication(root[p],seen[p])
    for (a,b),xs in pair.items():
        if a!=b: v=m.new_bool_var(''); m.add(sum(xs)>=v); m.add(deep[b]>=deep[a]+1).only_enforce_if(v); tree[b].append(v)
    for p in pts: m.add(sum(tree[p])+root[p]==seen[p])
    m.minimize(sum(x for x,a in zip(X,arcs) if a[3])); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=sec; s.parameters.num_workers=nw; s.parameters.random_seed=seed; r=s.solve(m)
    print(s.status_name(r),'calls',s.objective_value if r in (2,4) else None,'at least',s.best_objective_bound,round(s.wall_time),'s',flush=True)
    if r not in (cp_model.OPTIMAL,cp_model.FEASIBLE): return None
    use=[a for x,a in zip(X,arcs) for _ in range(s.value(x))]; rnd=random.Random(seed); best=None
    for _ in range(3000):                                                      # an Euler trip with few places where one method follows itself
        go=collections.defaultdict(list)
        for a in use: go[a[2]].append(a)
        for v in go.values(): rnd.shuffle(v)
        start=(1,2,3,4,5,6); start=start if go[start] else use[0][2]; st=[(start,None)]; trip=[]
        while st:
            p,a=st[-1]
            if go[p]: b=go[p].pop(); st.append((b[4],b))
            else: st.pop(); trip.append(a)
        trip=[a for a in trip[::-1] if a]; assert len(trip)==n; same=sum(a[0]==b[0] for a,b in zip(trip,trip[1:]))
        if best is None or same<best[0]: best=(same,trip)
    same,trip=best; ren={b:i+1 for i,b in enumerate(trip[0][2])}; row=(1,2,3,4,5,6); lines=[]
    for i,a in enumerate(trip):
        lines.append(f'{i+1:3} | {"".join(map(str,row))} | {NAMES[a[0]]}'+({'14':' | -','1234':' | s','':''}[a[3]])); row=ap(M.rows(M.lead(a[0][0],'12'),row)[23],a[3] or a[0][1])
    assert row==(1,2,3,4,5,6)
    with open(out,'w') as f:
        print('#',title,file=f); print("# number | first row of the lead | method | call at the lead end:  - is a bob (14), s a single (1234), nothing is the method's own lead end",file=f); print(*lines,sep='\n',file=f)
    c=collections.Counter(a[3] for a in trip); print('written',out,'|',len({a[0] for a in trip}),'methods,',len({a[0] for a in trip if a[3]=='' or not PAIR(a[0])}),'of them count, bobs',c['14'],'singles',c['1234'],'| one method after itself',same); return s.objective_value
if __name__=='__main__':
    a=sys.argv; main(a[1],a[2],a[3],a[4],tuple((a[5] if len(a)>5 else '14,1234').split(',')),float(a[6]) if len(a)>6 else 120,int(a[7]) if len(a)>7 else 6)
