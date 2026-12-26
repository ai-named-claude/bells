"""Counts all full boards for a box with a SAT solver: find one, forbid it, again.  Written apart from boxes.cpp.   unique.py N Q R B N K"""
import itertools,subprocess,sys
n=int(sys.argv[1]); box=dict(zip('QRBNK',map(int,sys.argv[2:7]))); kinds='QRBNK'; C=[(y,x) for y in range(n) for x in range(n)]; assert sum(box.values())==n*n
v={(k,c):i+1 for i,(k,c) in enumerate(itertools.product(kinds,C))}; nv=len(v); cl=[]
def fight(k,a,b):
    y,x=abs(a[0]-b[0]),abs(a[1]-b[1]); line=y==0 or x==0; dia=y==x
    return {'Q':line or dia,'R':line,'B':dia,'N':sorted((y,x))==[1,2],'K':y<2 and x<2}[k]
for c in C:
    cl.append([v[k,c] for k in kinds]); cl+=[[-v[k,c],-v[l,c]] for k,l in itertools.combinations(kinds,2)]
for a,b in itertools.combinations(C,2): cl+=[[-v[k,a],-v[k,b]] for k in kinds if fight(k,a,b)]
for k in kinds:                       # at most box[k] of each kind; the board is full, so then exactly
    xs=[v[k,c] for c in C]; m=box[k]; prev=[None]*(m+1)
    for i,x in enumerate(xs):
        cur=[nv+j+1 for j in range(m)]; nv+=m
        if m: cl.append([-x,cur[0]])
        for j in range(m):
            if i: cl.append([-prev[j],cur[j]])
            if i and j: cl.append([-x,-prev[j-1],cur[j]])
        if i and m: cl.append([-x,-prev[m-1]])
        if not m: cl.append([-x])
        prev=cur
found=[]
while True:
    open('u.cnf','w').write(f'p cnf {nv} {len(cl)}\n'+''.join(' '.join(map(str,c+[0]))+'\n' for c in cl)); r=subprocess.run(['cadical','-q','-t','300','u.cnf'],capture_output=True,text=True)
    if r.returncode!=10: print('then',{20:'no more',0:'time out'}.get(r.returncode,r.returncode)); break
    s={int(t) for l in r.stdout.splitlines() if l[:1]=='v' for t in l.split()[1:]}; b=''.join(next(k for k in kinds if v[k,c] in s) for c in C); assert all(b.count(k)==box[k] for k in kinds)
    found.append(b); cl.append([-v[k,c] for k,c in zip(b,C)])
    if len(found)>40: break
print(len(found),'boards'); print('\n'.join(' '.join(found[0][i*n:i*n+n]) for i in range(n)) if found else '')
