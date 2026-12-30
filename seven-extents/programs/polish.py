"""polish.py RESULT OUT TITLE SECONDS WORKERS : the extents of a result of lazy.py once more, the same methods in each, with as few calls as possible (bobs before singles), written so that people can read them.
A method that is in the list with a 2nds and with a 6ths place lead end counts only if it has a lead that ends without a call; each extent keeps every method that counts in it."""
import sys, collections, multiprocessing as mp, join as J
from ortools.sat.python import cp_model
RES,OUT,TITLE,SEC,WORK=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]); G=list(J.NAMES); NO={g:i for i,g in enumerate(G)}; COST={'14':100,'1234':103}
CALLS=sys.argv[6].split(','); PLAIN={i for i,g in enumerate(G) if (g[0],{'12':'16','16':'12'}[g[1]]) in J.NAMES}
def counts(b): return {g for g,_,c in b if g not in PLAIN or c==G[g][1]}
def lead(h,g): return tuple(sorted(J.RI[r] for r in J.M.rows(J.M.lead(G[g][0],'12'),h)[:24]))
IDX={l[3:]:j for j,l in enumerate(J.L)}
def again(block): return tidy(block,True) or tidy(block,False)                                                                       # first without any method that does not count
def tidy(block,strict):
    leads=[IDX[lead(h,g)] for g,h,c in block]; want=counts(block); may=want if strict else {g for g,_,_ in block}; m=cp_model.CpModel(); out=collections.defaultdict(list); use=collections.defaultdict(list); V=[]; heads={h for j in leads for _,h,_ in J.ways(j)}; old={(g,h):c for g,h,c in block}
    for j in leads:
        mine=[]
        for g,h,e in J.ways(j):
            i=NO[g]
            if i not in may: continue
            for c in dict.fromkeys([g[1]]+CALLS):
                t=J.ap(e,c)
                if t in heads and t!=h: x=m.new_bool_var(''); mine.append(x); (i not in PLAIN or c==g[1]) and use[i].append(x); out[h,t].append(x); V.append((x,i,h,t,c,0 if c==g[1] else COST.get(c,107))); m.add_hint(x,old.get((i,h))==c)
        if not mine: return None
        m.add_exactly_one(mine)
    for i in want: m.add_at_least_one(use[i])
    no={h:i for i,h in enumerate(sorted(heads))}; A=[(no[h],no[h],m.new_bool_var('')) for h in heads]
    for (h,t),xs in out.items(): z=m.new_bool_var(''); m.add(sum(xs)==z); A.append((no[h],no[t],z))
    m.add_circuit(A); m.minimize(sum(k*x for x,_,_,_,_,k in V)); s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=SEC; r=s.solve(m)
    if strict and r==cp_model.INFEASIBLE: return None
    assert r in (2,4),r
    nxt={h:(g,c,t) for x,g,h,t,c,_ in V if s.value(x)}; h=min(nxt); b=[]
    for _ in range(30): g,c,t=nxt[h]; b.append((g,h,c)); h=t
    assert h==b[0][1] and len({x[1] for x in b})==30 and counts(b)>=want; return b,r==cp_model.OPTIMAL
def text(b):
    k=next((i for i,(g,h,c) in enumerate(b) if b[i-1][2]!=G[b[i-1][0]][1]),0); b=b[k:]+b[:k]; row=(1,2,3,4,5,6); o=[]                       # begin after a call
    for i,(g,h,c) in enumerate(b): o.append(f'{i+1:2} | {"".join(map(str,row))} | {J.NAMES[G[g]]}'+(f' | {c}' if c!=G[g][1] else '')); row=J.ap(J.M.rows(J.M.lead(G[g][0],'12'),row)[23],c)
    assert row==(1,2,3,4,5,6); return o
if __name__=='__main__':
    B=[[(int(a),tuple(map(int,h)),c) for a,h,c in (x.split(',') for x in l.split()[1:])] for l in open(RES) if l.startswith('block')]
    with mp.Pool(WORK) as p: R=p.map(again,B,chunksize=1)
    R.sort(key=lambda x:-len(counts(x[0]))); seen=set()
    with open(OUT,'w') as f:
        print('#',TITLE,file=f); print('# number | first row of the lead | method | change at the lead end, if it is a call:  14 is a bob, 1234 and all others are singles',file=f)
        for n,(b,best) in enumerate(R):
            s=counts(b); no={g for g,_,_ in b}-s; c=collections.Counter(x for g,_,x in b if x!=G[g][1]); new=len(s-seen); seen|=s
            print(f'\n# extent {n+1}: {len(s)} methods, {new} of them new'+(f' ({", ".join(J.NAMES[G[g]] for g in no)} not counted: called at every lead)' if no else '')+'; calls: '+(', '.join(f'{v} x {k}' for k,v in sorted(c.items())) or 'none')+(' (the fewest for these leads and methods)' if best else ''),file=f); print(*text(b),sep='\n',file=f)
    print(OUT,'extents',len(R),'methods',len(seen),'calls',sum(x!=G[g][1] for b,_ in R for g,_,x in b),'proved',sum(b for _,b in R))
