"""tree.py [OUT.svg] : what the 880 bobs of m12-880.txt do. Rings the word; two plain courses, or two sets of bobs, that differ only by a part end count as one. Dots: plain courses. Squares: sets of four bobs."""
import sys, math, collections
from check import SWAP, end_of
B='1234567890ET'; w=open('m12-880.txt').read().strip(); LEAD='xbxbxbxaxaxaxaxaxbxbxbx'; part=8640; assert len(w)==part; P=end_of(w); w*=11
def then(r,c):
    r=list(r)
    for i in SWAP[c]: r[i],r[i+1]=r[i+1],r[i]
    return ''.join(r)
def ren(r): return ''.join(P[B.index(x)] for x in r)                # the same row one part later
def lead(r):
    for c in LEAD: r=then(r,c)
    return r
def kind(rows):                                                      # the name of a set of rows, the same for all eleven parts
    best=None; rows=list(rows)
    for _ in range(11):
        m=min(rows)
        if best is None or m<best: best=m; at=rows.index(m)
        rows=[ren(r) for r in rows]
    return best,at
course={}; head={}                                                   # head: is this row a lead head if every course is rung in the direction that makes its least row one?
def course_of(h):                                                    # h: a lead head
    if h not in course:
        c=[]; r=h
        while not c or r!=h: e=lead(r); c+=[r,e]; r=then(e,'a')          # lead heads and lead ends: the same twelve rows if the course is rung backwards
        k,at=kind(c)
        for i,x in enumerate(c): course[x]=k; head[x]=(i+at)%2==0
    return course[h]
links=[]; sets=collections.Counter(); h=B
for i in range(0,len(w),24):
    assert w[i:i+23]==LEAD; e=lead(h)
    if w[i+23]=='b' and i<part:
        q=[e]
        while len(q)<8: q.append(then(q[-1],'b' if len(q)%2 else 'a'))   # the lead ends that hang together with this bob
        assert then(q[-1],'a')==e; k=kind(q)[0]; sets[k]+=1
        if sets[k]==1: links+=[(k,course_of(q[j]),head[q[j]]) for j in (1,3,5,7)]        # the four plain lead ends that this set of bobs replaces
    course_of(h)
    h=then(e,w[i+23])
dots=sorted(set(course.values())); squares=sorted(sets); assert len(links)==80 and set(sets.values())=={4}
print(len(dots),'plain courses,',len(squares),'sets of four bobs,',len(links),'links')
turn={('s',s,'d',d):x for s,d,x in links}; assert len(turn)==80; links=[l[:2] for l in links]
N=[('s',x) for x in squares]+[('d',x) for x in dots]; adj=collections.defaultdict(list)
for s,d in links: adj['s',s].append(('d',d)); adj['d',d].append(('s',s))
seen={N[0]}; q=[N[0]]
for x in q:
    for y in adj[x]:
        if y not in seen: seen.add(y); q.append(y)
assert len(seen)==len(N); print('hangs together; loops:',len(links)-len(N)+1)
deg={x:len(adj[x]) for x in N}; todo=[x for x in N if deg[x]==1]; ring=set(N)
for x in todo:
    ring.discard(x)
    for y in adj[x]:
        if y in ring:
            deg[y]-=1
            if deg[y]==1: todo.append(y)
loop=[sorted(ring)[0]]
while len(loop)<len(ring): loop.append(next(y for y in adj[loop[-1]] if y in ring and y not in loop))
print('the loop:',len(loop)//2,'courses and as many sets; the direction turns round along it:',sum(turn.get(x+y,turn.get(y+x)) for x,y in zip(loop,loop[1:]+loop[:1]))%2==1)
if len(sys.argv)>1:
    pos={}; parent={}
    def leaves(x,p): c=[y for y in adj[x] if y!=p and y not in ring]; return max(1,sum(leaves(y,x) for y in c))
    total=sum(leaves(x,None) for x in loop); a=0; R0=70; STEP=62
    def place(x,p,a0,a1,r):
        m=(a0+a1)/2; pos[x]=(r*math.cos(m),r*math.sin(m)); c=[y for y in adj[x] if y!=p and y not in ring]; n=sum(leaves(y,x) for y in c); a=a0
        for y in c: b=a+(a1-a0)*leaves(y,x)/n; parent[y]=x; place(y,x,a,b,r+STEP); a=b
    for x in loop: b=a+2*math.pi*leaves(x,None)/total; place(x,None,a,b,R0); a=b
    K=sorted(pos); L=[(('s',s),('d',d)) for s,d in links]            # springs along the links, everything else pushes away
    for it in range(700):
        F={x:[0,0] for x in K}; T=9*(1-it/700)+.3
        for i,x in enumerate(K):
            for y in K[i+1:]:
                dx,dy=pos[x][0]-pos[y][0],pos[x][1]-pos[y][1]; q=dx*dx+dy*dy+1; f=2600/q
                F[x][0]+=f*dx/q**.5; F[x][1]+=f*dy/q**.5; F[y][0]-=f*dx/q**.5; F[y][1]-=f*dy/q**.5
        for x,y in L:
            dx,dy=pos[x][0]-pos[y][0],pos[x][1]-pos[y][1]; q=math.hypot(dx,dy)+.01; f=(q-30)*.12
            F[x][0]-=f*dx/q; F[x][1]-=f*dy/q; F[y][0]+=f*dx/q; F[y][1]+=f*dy/q
        for x in K:
            a,b=F[x]; q=math.hypot(a,b)+.01; s=min(q,T)/q; pos[x]=(pos[x][0]+a*s,pos[x][1]+b*s)
    x0,x1,y0,y1=[f(p[i] for p in pos.values()) for i in (0,1) for f in (min,max)]; x0-=14; y0-=14; W,H=x1-x0+14,y1-y0+14
    if H>W: pos={k:(y,x) for k,(x,y) in pos.items()}; x0,y0,W,H=y0,x0,H,W
    o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.0f %.0f %.0f %.0f">'%(x0,y0,W,H),'<rect x="%.0f" y="%.0f" width="100%%" height="100%%" fill="#fcfcfb"/>'%(x0,y0)]
    for x,y in L:
        (a,b),(u,v)=pos[x],pos[y]; on=x in ring and y in ring; o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"/>'%(a,b,u,v,'#b4532a' if on else '#8a8880',3 if on else 1.6))
    for (k,n),(x,y) in sorted(pos.items()): o.append('<circle cx="%.1f" cy="%.1f" r="6" fill="#1c5cab"/>'%(x,y) if k=='d' else '<rect x="%.1f" y="%.1f" width="11" height="11" fill="#d9822b"/>'%(x-5.5,y-5.5))
    open(sys.argv[1],'w').write('\n'.join(o)+'\n</svg>\n')
