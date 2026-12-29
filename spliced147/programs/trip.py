"""trip.py SET OUT TITLE [calls] [seconds] [workers] : the leads of one part, given as sets of rows, become one block in five equal parts with as few calls as possible (a complete solver, OR-tools).
SET: a json list of [anything, rows], rows = 24 numbers of setup.ROWS (rows up to the part end); or a text file 'half lead, first row, last row' (unpack.py).
Methods that ring the same rows may change places: a method only has to stand on rows that it can ring.  Every lead can be rung from either end; after it comes the method's own lead end, a bob 14 or a single 1234.
Rows up to the part end with the treble leading are 24 points.  Wanted: as many arrows into every point as out of it, everything that is visited in one piece, a part end that is not rounds.
Methods that differ only in the lead end (2nds or 6ths place) must each have a lead without a call, as is the custom (PLAIN=0: not asked for).
calls: 14 (bobs only) or 14,1234.  OUT is written with the names (names.txt), one line per lead, ready for page/check.py."""
import os, sys, json, collections, random, setup as S, methods as M
from ortools.sat.python import cp_model
SW=dict(M.S); SW['1234']=(0,1,2,3,5,4); ap=lambda r,c: tuple(r[i] for i in SW[c])
def point(r):
    o=S.orbit(r); x=tuple(r)
    for t in range(5):
        if x==o: return o,t                                                     # turned t times the row becomes the point
        x=tuple(S.C[b] for b in x)
NAMES={}; PLAIN=os.environ.get('PLAIN','1')=='1'
for l in open('names.txt'):
    if l[0]!='#': n,k,h,e,_=l.rstrip('\n').split(' | '); NAMES[tuple(h.split('.')),e]=n+' '+k
def read(p):
    """the rows of the leads, and the methods that must be there"""
    back={v:k for k,v in NAMES.items()}
    if p.endswith('.json'): d=json.load(open(p)); return [tuple(k) for _,k in d],{back[n] for n,_ in d}
    out=[]; halves=set()
    for l in open(p): h,a,e=l.split(); h=tuple(h.split('.')); halves.add(h); out.append(tuple(sorted(S.RI[S.orbit(r)] for r in M.rows(M.lead(h,'12'),tuple(map(int,a)))[:24])))
    return out,{k for k in NAMES if k[0] in halves}
def main(path,out,title,calls=('14','1234'),sec=120,nw=8,seed=1):
    places,must=read(path); places=collections.Counter(places); arcs=[]                             # (method, rows, first point, change, next point, turn)
    for (ch,e) in sorted(must):
        for h in S.HEADS:
            rs=M.rows(M.lead(ch,'12'),h); key=tuple(sorted(S.RI[S.orbit(r)] for r in rs[:24]))
            if key in places:
                for c in (e,)+calls: q,t=point(ap(rs[23],c)); arcs.append(((ch,e),key,h,c if c in calls else '',q,t))
    m=cp_model.CpModel(); n=sum(places.values()); X=[m.new_int_var(0,places[a[1]],'') for a in arcs]; meth=sorted(must); pts=sorted({a[2] for a in arcs}|{a[4] for a in arcs})
    for k in places: m.add(sum(x for x,a in zip(X,arcs) if a[1]==k)==places[k])
    two={g for g in meth if (g[0],{'12':'16','16':'12'}[g[1]]) in must}                # methods with a 2nds and a 6ths place variant: by custom each needs a lead that ends without a call
    for g in meth: m.add(sum(x for x,a in zip(X,arcs) if a[0]==g and not (g in two and PLAIN and a[3]))>=1)
    for p in pts: m.add(sum(x for x,a in zip(X,arcs) if a[2]==p)==sum(x for x,a in zip(X,arcs) if a[4]==p))
    q=m.new_int_var(-500,500,''); t=m.new_int_var(1,4,''); m.add(sum(x*a[5] for x,a in zip(X,arcs))==5*q+t)
    # in one piece: from a root a tree of used arrows leads to every point that is visited
    seen={p:m.new_bool_var('') for p in pts}; root={p:m.new_bool_var('') for p in pts}; deep={p:m.new_int_var(0,24,'') for p in pts}; m.add_exactly_one(root.values()); tree=collections.defaultdict(list); pair=collections.defaultdict(list)
    for x,a in zip(X,arcs): pair[a[2],a[4]].append(x)
    for p in pts: s=sum(x for x,a in zip(X,arcs) if a[2]==p); m.add(s>=seen[p]); m.add(s<=n*seen[p]); m.add_implication(root[p],seen[p])
    for (a,b),xs in pair.items():
        if a!=b: v=m.new_bool_var(''); m.add(sum(xs)>=v); m.add(deep[b]>=deep[a]+1).only_enforce_if(v); tree[b].append(v)
    for p in pts: m.add(sum(tree[p])+root[p]==seen[p])
    m.minimize(sum(x for x,a in zip(X,arcs) if a[3])); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=sec; s.parameters.num_workers=nw; s.parameters.random_seed=seed; r=s.solve(m)
    print(path,n,'leads |',s.status_name(r),'calls',s.objective_value if r in (2,4) else None,'at least',s.best_objective_bound,round(s.wall_time),'s',flush=True)
    if r not in (cp_model.OPTIMAL,cp_model.FEASIBLE): return None
    use=[a for x,a in zip(X,arcs) for _ in range(s.value(x))]; rnd=random.Random(seed)
    for _ in range(300):                                                       # an Euler trip; if two leads of one method follow each other, another one
        go=collections.defaultdict(list)
        for a in use: go[a[2]].append(a)
        for v in go.values(): rnd.shuffle(v)
        start=S.orbit((1,2,3,4,5,6)); start=start if go[start] else use[0][2]; st=[(start,None)]; trip=[]
        while st:
            p,a=st[-1]
            if go[p]: b=go[p].pop(); st.append((b[4],b))
            else: st.pop(); trip.append(a)
        trip=[a for a in trip[::-1] if a]; assert len(trip)==n; same=sum(a[0]==b[0] for a,b in zip(trip,trip[1:]+trip[:1]))
        if not same: break
    # begin with rounds: rename the bells so that the first row is 123456
    ren={b:i+1 for i,b in enumerate(trip[0][2])}; row=(1,2,3,4,5,6); lines=[]; ends=[]
    for part in range(5):
        for i,a in enumerate(trip):
            if part==0: lines.append(f'{i+1:3} | {"".join(map(str,row))} | {NAMES[a[0]]}'+({'14':' | -','1234':' | s','':''}[a[3]]))
            rs=M.rows(M.lead(a[0][0],'12'),row); row=ap(rs[23],a[3] or a[0][1])
        ends.append(''.join(map(str,row)))
    assert ends[-1]=='123456' and len(set(ends))==5,ends
    with open(out,'w') as f:
        print('#',title,file=f); print('# One part of five; ring it five times. Part ends:',', '.join(ends),file=f); print("# number | first row of the lead | method | call at the lead end:  - is a bob (14), s a single (1234), nothing is the method's own lead end",file=f); print(*lines,sep='\n',file=f)
    print('  written',out,'| two leads of one method together:',same,flush=True); return s.objective_value
if __name__=='__main__':
    a=sys.argv; main(a[1],a[2],a[3],tuple((a[4] if len(a)>4 else '14,1234').split(',')),float(a[5]) if len(a)>5 else 120,int(a[6]) if len(a)>6 else 8)
