"""join.py : can an extent (30 leads that cover every row once) be rung as one round block?  Points are the 120 rows with the treble leading; an arrow is a lead of a method from one of its heads, followed by the method's own lead end, a bob or a single.
Every lead once, in one circle, and with as many different methods as the leads allow.  A complete solver (OR-tools) says yes with the fewest calls, or no.
  python3 join.py CLASSES CALLS SECONDS PART OF  < extents-CLASSES.txt : for the sets of extents whose number leaves PART when divided by OF, tries all kept extents until one can be joined."""
import sys, itertools, collections, functools, methods as M
from ortools.sat.python import cp_model
SW=dict(M.S); SW.update({'1234':(0,1,2,3,5,4),'1236':(0,1,2,4,3,5),'1256':(0,1,3,2,4,5),'1456':(0,2,1,3,4,5)}); ap=lambda r,c: tuple(r[i] for i in SW[c])
R=[p for p in itertools.permutations((1,2,3,4,5,6))]; RI={r:i for i,r in enumerate(R)}
NAMES={}
for l in open('names.txt'):
    if l[0]!='#': n,k,h,e,_=l.rstrip('\n').split(' | '); NAMES[tuple(h.split('.')),e]=n+' '+k
L=[tuple(map(int,l.split())) for l in open('sorts.txt')][1:]; HALF={}; NEED={l[0]:l[1] for l in L}
for l in open('sorts.txt.names'): k,h=l.split(' | '); HALF[int(k)]=[tuple(x.split('.')) for x in h.split()]
@functools.lru_cache(None)
def ways(j):
    """(method, head, row at the end) for lead j"""
    out=[]
    for (ch,e) in NAMES:
        if ch in HALF[L[j][0]]:
            f=M.lead(ch,'12')
            for q in L[j][3:]:
                if R[q][0]==1:
                    rs=M.rows(f,R[q])[:24]
                    if tuple(sorted(RI[r] for r in rs))==L[j][3:]: out.append(((ch,e),R[q],rs[23]))
    assert out; return out
def join(leads,calls=('14','1234'),sec=5,seed=1,few=True):
    """None: impossible, 'time': no answer; else the block [(method, head, change), ...] and a proof flag"""
    m=cp_model.CpModel(); arc={}; use=collections.defaultdict(list); out=collections.defaultdict(list); X=[]; heads={h for j in leads for _,h,_ in ways(j)}
    for j in leads:
        mine=[]
        for g,h,e in ways(j):
            for c in (g[1],)+tuple(calls):
                t=ap(e,c)
                if t not in heads or t==h: continue
                x=m.new_bool_var(''); X.append((x,g,h,c,t)); mine.append(x); use[g].append(x); out[h,t].append(x)
        if not mine: return None
        m.add_exactly_one(mine)
    cnt=collections.Counter(L[j][0] for j in leads); per=collections.defaultdict(list)
    for g,xs in use.items():
        y=m.new_bool_var(''); m.add(sum(xs)>=y); per[next(k for k in cnt if g[0] in HALF[k])].append(y)
    for k,n in cnt.items(): m.add(sum(per[k])>=min(n,NEED[k]))
    no={h:i for i,h in enumerate(sorted(heads))}; A=[]
    for (h,t),xs in out.items():
        z=m.new_bool_var(''); m.add(sum(xs)==z); A.append((no[h],no[t],z))
    for h in heads: A.append((no[h],no[h],m.new_bool_var('')))                     # not visited
    m.add_circuit(A)
    if few: m.minimize(sum(x for x,g,h,c,t in X if c in calls))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=sec; s.parameters.num_workers=1; s.parameters.random_seed=seed; r=s.solve(m)
    if r==cp_model.INFEASIBLE: return None
    if r not in (2,4): return 'time'
    nxt={h:(g,c,t) for x,g,h,c,t in X if s.value(x)}; h=min(nxt); b=[]
    for _ in range(30): g,c,t=nxt[h]; b.append((g,h,c)); h=t
    assert len(set(b))==30 and h==b[0][1]; return b,r==cp_model.OPTIMAL
def key(s): return tuple((int(a),int(b)) for a,b in (x.split('x') for x in s.split()))
if __name__=='__main__':
    C,calls,sec,part,of=sys.argv[1],tuple(sys.argv[2].split(',')),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); stat=collections.Counter()
    for i,l in enumerate(open(f'extents-{C}.txt')):
        if i%of!=part: continue
        k,*ext=l.rstrip('\n').split('|'); ext=sorted({tuple(sorted(map(int,e.split()))) for e in ext}); res='no'; t=0
        for e in ext:
            t+=1; b=join(e,calls,sec,few=False)
            if b=='time': res='time'
            elif b: res='yes'; print('yes',k.strip(),'|',*e,'| tried',t,flush=True); break
        else: print(res,k.strip(),'| tried',t,'of',len(ext),flush=True)
