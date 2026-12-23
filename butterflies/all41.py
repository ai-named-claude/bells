"""Every symmetric treble-dodging Minor method (treble 1212 3434 5656 ...), any places, whose bells never stay more than MAXB
blows in one place, true in the plain course of 5 leads, with a Plain Bob lead head. Then: which are Surprise?"""
import sys, itertools, methods as M
MAXB=int(sys.argv[1]) if len(sys.argv)>1 else 2
LH={'135264','156342','164523','142635'}
ALL=[]
for r in range(0,7,2):
    for c in itertools.combinations(range(1,7),r):
        i=1; ok=True
        while i<=6:
            if i in c: i+=1
            elif i+1<=6 and i+1 not in c: i+=2
            else: ok=False; break
        if ok: ALL.append(''.join(map(str,c)))
T=[1,2,1,2,3,4,3,4,5,6,5,6,6]     # treble's place in rows 0..12
T[2],T[3]=1,2
def moves(ch):
    m=list(range(7)); f={int(x) for x in ch}; i=1
    while i<=6:
        if i in f: i+=1
        else: m[i],m[i+1]=i+1,i; i+=2
    return m
MV={c:moves(c) for c in ALL}
CH=[[c for c in ALL if MV[c][T[i]]==T[i+1]] for i in range(12)]
print('changes to choose from at each step',[len(c) for c in CH])
found=[]; nodes=0
def apply(r,ch):
    r=list(r); m=MV[ch]; return tuple(r[m[i+1]-1] for i in range(6))
def go(i,row,blow,note):
    global nodes; nodes+=1
    if i==12: finish(note); return
    for ch in CH[i]:
        f={int(x) for x in ch}
        nb=[1]*7
        for p in f: nb[p]=blow[p]+1
        if any(nb[p]>MAXB for p in f): continue
        go(i+1,None,nb,note+[ch])
def blows(rs):
    """longest stay of a bell in one place, course taken as a ring"""
    best=0; n=len(rs)-1
    for b in range(1,7):
        p=[r.index(b) for r in rs[:-1]]; run=1
        for k in range(1,2*n):
            run=run+1 if p[k%n]==p[(k-1)%n] else 1
            if run>=n: break
            best=max(best,run)
    return best
def finish(note):
    for le in ('12','16'):
        lead=note+note[-2::-1]+[le]
        r=(1,2,3,4,5,6); one=[r]
        for ch in lead: r=apply(r,ch); one.append(r)
        if ''.join(map(str,r)) not in LH: continue
        rs=M.course(lead)
        if len(rs)!=121 or len(set(map(tuple,rs[:-1])))!=120: continue
        if blows(rs)>MAXB: continue
        found.append(tuple(lead))
start=[1]*7
go(0,None,start,[])
# internal places when the treble passes from 1-2 to 3-4 (change 4) and from 3-4 to 5-6 (change 8)
inner=lambda ch:bool(set(ch)&set('2345'))
sur=[l for l in found if inner(l[3]) and inner(l[7])]; tb=[l for l in found if not inner(l[3]) and not inner(l[7])]
lib=M.load(); famous={tuple(lib[n.replace(' ','').lower()]):n for n in M.TABLE}
print('nodes',nodes,'methods',len(found),'surprise',len(sur),'treble bob',len(tb),'delight',len(found)-len(sur)-len(tb))
print('famous among surprise',sum(l in famous for l in sur),'of',len(famous))
name={tuple(v):k for k,v in lib.items()}
for l in sur:
    if l not in famous: print('extra',[x or '-' for x in l[:12]],l[-1],name.get(l))
