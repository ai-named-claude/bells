"""tray.stl and pieces.stl for a 3D printer, in millimetres.   python3 print3d.py
Squares of 22 mm, bars of 3 mm.  The three fields keep their shape: the months move 3 mm to the right, the days 3 mm down, and that makes room for the bars everywhere.
The pieces are 0.25 mm smaller on every side and stand 1 mm out of the tray."""
from tray import TRAY, WHERE, FIELD
U,BAR,RIM,FLOOR,WALL,CLEAR,THICK=22,3,3,2,5,0.25,6
P=['###','###','##/#','##/##','##/##','###/##','###/##','###/#.#','####/##.#','###/..##/..#/..#']
def solid(rects,xs,ys):
    """closed surface over the grid xs, ys: rects(i,j) = height of the column over that grid rectangle (0 = nothing).  Faces are split at the same lines everywhere."""
    nx,ny=len(xs)-1,len(ys)-1; h=lambda i,j: rects(i,j) if 0<=i<nx and 0<=j<ny else 0; T=[]
    levels=sorted({h(i,j) for i in range(nx) for j in range(ny)}|{0})
    def quad(a,b,c,d): T.append((a,b,c)); T.append((a,c,d))
    for i in range(nx):
        for j in range(ny):
            z=h(i,j)
            if not z: continue
            x0,x1,y0,y1=xs[i],xs[i+1],ys[j],ys[j+1]; quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)); quad((x0,y0,0),(x0,y1,0),(x1,y1,0),(x1,y0,0))
            for di,dj,a,b in ((1,0,(x1,y0),(x1,y1)),(-1,0,(x0,y1),(x0,y0)),(0,1,(x1,y1),(x0,y1)),(0,-1,(x0,y0),(x1,y0))):
                w=h(i+di,j+dj)
                for lo,hi in zip(levels,levels[1:]):
                    if w<=lo and hi<=z: quad((*a,lo),(*b,lo),(*b,hi),(*a,hi))
    return T
def check(T):
    """every edge belongs to two triangles that run along it in opposite directions; returns the volume"""
    E={}
    for t in T:
        for a,b in zip(t,t[1:]+t[:1]): E[a,b]=E.get((a,b),0)+1
    assert all(n==1 and E.get((b,a))==1 for (a,b),n in E.items()),'not closed'
    return sum(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]) for a,b,c in T)/6
def write(name,T):
    with open(name,'w') as f:
        f.write('solid leap\n')
        for a,b,c in T:
            u=[b[i]-a[i] for i in range(3)]; v=[c[i]-a[i] for i in range(3)]; n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]; l=sum(x*x for x in n)**.5
            f.write('facet normal %g %g %g\nouter loop\n'%tuple(x/l for x in n)+''.join('vertex %g %g %g\n'%p for p in (a,b,c))+'endloop\nendfacet\n')
        f.write('endsolid leap\n')
# ---- the tray; y runs down the page, so it is mirrored at the end to look right from above
SHIFT={'year':(0,0),'month':(0,BAR),'day':(BAR,0)}                                                  # (down, right)
ROOM=[]                                                                                            # the squares of the three fields: (x0,y0,x1,y1)
for f,names in FIELD.items():
    for n in names: y,x=WHERE[n]; dy,dx=SHIFT[f]; ROOM.append((x*U+dx,y*U+dy,x*U+dx+U,y*U+dy+U))
W=H=7*U+BAR
def tray():
    cells={(round(x0),round(y0)) for x0,y0,_,_ in ROOM}; xs=sorted({-RIM,W+RIM}|{v for r in ROOM for v in (r[0],r[2])}); ys=sorted({-RIM,H+RIM}|{v for r in ROOM for v in (r[1],r[3])})
    inside=lambda x,y: any(a<=x<c and b<=y<d for a,b,c,d in ROOM)
    free=sum((xs[i+1]-xs[i])*(ys[j+1]-ys[j]) for i in range(len(xs)-1) for j in range(len(ys)-1) if inside((xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2)); assert free==49*U*U
    T=solid(lambda i,j: FLOOR if inside((xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2) else FLOOR+WALL,xs,ys); v=check(T); assert abs(v-((W+2*RIM)*(H+2*RIM)*(FLOOR+WALL)-49*U*U*WALL))<1e-6
    for a in range(len(ROOM)):                                                                       # squares of different fields are at least a bar apart
        for b in range(a):
            p,q=ROOM[a],ROOM[b]; gap=max(p[0]-q[2],q[0]-p[2],p[1]-q[3],q[1]-p[3]); assert gap>=(0 if (a<6)==(b<6) and (a<18)==(b<18) else BAR),(p,q)
    return T
def piece(s,X,Y):
    c={(x,y) for y,r in enumerate(s.split('/')) for x,k in enumerate(r) if k=='#'}; w=max(x for x,y in c)+1; h=max(y for x,y in c)+1
    cut=lambda n: sorted({v for i in range(n+1) for v in (i*U-CLEAR,i*U+CLEAR) if 0<v<n*U}); xs,ys=cut(w),cut(h)
    def inside(i,j):   # a point belongs to the piece if everything nearer than CLEAR does
        x,y=(xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2; return all((int((x+a)//U),int((y+b)//U)) in c for a in (-CLEAR,0,CLEAR) for b in (-CLEAR,0,CLEAR))
    T=solid(lambda i,j: THICK if inside(i,j) else 0,xs,ys); v=check(T); ring=sum((x+a,y+b) not in c for x,y in c for a,b in ((0,1),(1,0),(0,-1),(-1,0)))*U
    corners=sum(1 if n==1 else -1 if n==3 else 0 for n in ((((x,y) in c)+((x-1,y) in c)+((x,y-1) in c)+((x-1,y-1) in c)) for x in range(w+1) for y in range(h+1)))
    assert abs(v-THICK*(len(c)*U*U-CLEAR*ring+corners*CLEAR*CLEAR))<1e-6,(s,v); return [tuple((p[0]+X,p[1]+Y,p[2]) for p in t) for t in T],w*U,h*U
def pieces():
    T=[]; y=0
    stand=lambda s: '/'.join(''.join(row[i] if i<len(row) else '.' for row in reversed(s.split('/'))) for i in range(max(map(len,s.split('/')))))   # a quarter turn
    for row in ((9,8,0),(5,6,7,1),(2,3,4)):
        x=0; high=0
        for i in row: t,w,h=piece(P[i] if i in (9,2,3,4) else stand(P[i]),x,y); T+=t; x+=w+4; high=max(high,h)
        y+=high+4; print('   row of',len(row),'width',x-4)
    print('   height',y-4); return T
if __name__=='__main__':
    turn=lambda T: [tuple((p[0],-p[1],p[2]) for p in (t[0],t[2],t[1])) for t in T]                    # mirrored, and the triangles turned round again
    for name,T in (('tray.stl',tray()),('pieces.stl',pieces())):
        T=turn(T); v=check(T); write(name,T); X=[[p[k] for t in T for p in t] for k in range(3)]; print(name,len(T),'triangles, closed,',round(v/1000,1),'cm3,',' x '.join('%g'%(max(x)-min(x)) for x in X),'mm')
