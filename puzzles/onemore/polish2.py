"""polish.py : takes the best arrangement (BEST line) for T, N and improves it: heights free, order fixed, minimise the width with SLSQP over the points themselves. Prints width and least distance."""
import sys,re,numpy as np
from scipy.optimize import linprog
T=float(sys.argv[1]); f=sys.argv[2]; N=int(sys.argv[3])
l=[x for x in open(f) if x.startswith('BEST')][-1]; P=np.array([tuple(map(float,p.split(','))) for p in re.findall(r'\(([^)]*)\)',l)])[:N]; n=len(P); assert n==N
best=None
I0,J0=np.triu_indices(n,1); st=(np.abs(P[I0,0]-P[J0,0])<2e-3)&(np.abs(np.abs(P[I0,1]-P[J0,1])-1)<2e-3)      # one above the other, exactly 1 apart: heights fixed at whole numbers
fix=set(I0[st])|set(J0[st]); fix={int(i) for i in fix if abs(P[i,1]-round(P[i,1]))<2e-3}; S=set(zip(I0[st].tolist(),J0[st].tolist()))
for i in fix: P[i,1]=round(P[i,1])
P[:,1]=np.clip(P[:,1],0,T)
for it in range(400):                                   # sequence of linear programs with a trust region
    x,y=P[:,0],P[:,1]; I,J=np.triu_indices(n,1); k=(np.abs(x[I]-x[J])<1.6)&np.array([not((int(i),int(j)) in S and int(i) in fix and int(j) in fix) for i,j in zip(I,J)]); I,J=I[k],J[k]; dx,dy=x[I]-x[J],y[I]-y[J]; d2=dx*dx+dy*dy; m=len(I)
    from scipy.sparse import csr_matrix
    r=np.arange(m); A=csr_matrix((np.concatenate([-2*dx,2*dx,-2*dy,2*dy]),(np.tile(r,4),np.concatenate([I,J,n+I,n+J]))),shape=(m,2*n+1)); b=d2-1-6e-7
    B=csr_matrix((np.concatenate([np.ones(n),-np.ones(n)]),(np.tile(np.arange(n),2),np.concatenate([np.arange(n),np.full(n,2*n)]))),shape=(n,2*n+1))
    from scipy.sparse import vstack
    R=vstack([A,B]); rhs=np.concatenate([b,-x]); tr=0.05*0.96**it if it<300 else 1e-8
    bd=[(max(-tr,-x[i]),tr) for i in range(n)]+[(0,0) if i in fix else (max(-tr,-y[i]),min(tr,T-y[i])) for i in range(n)]+[(0,None)]
    c=np.zeros(2*n+1); c[-1]=1; s=linprog(c,A_ub=R,b_ub=rhs,bounds=bd,method='highs')
    if s.status!=0: continue
    P=P+np.column_stack([s.x[:n],s.x[n:2*n]])
x,y=P[:,0],P[:,1]; I,J=np.triu_indices(n,1); d=np.sqrt((x[I]-x[J])**2+(y[I]-y[J])**2); print(N,'points: width %.7f'%(x.max()-x.min()),'least distance %.9f'%d.min()); print('BEST',' '.join('(%.10f,%.10f)'%tuple(p) for p in P))
