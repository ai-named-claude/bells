"""Dudeney 429, second program. First packings (N centres in 4 by 2, all more than 1 apart), spread over all such packings by random pulls; then in each packing all routes
through all coins whose steps are within DELTA of 2; then the coins are moved until every step is exactly 2 and the least distance is as large as possible.
   python3 halfpennies2.py N PACKINGS SEED DELTA"""
import sys, numpy as np
from scipy.optimize import minimize
n,packs,seed,delta=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); rng=np.random.default_rng(seed); I,J=np.triu_indices(n,1); r=np.arange(len(I)); W,H=4.,2.
def sq(v): p=v[:2*n].reshape(n,2); d=p[I]-p[J]; return d,(d**2).sum(1)
def jac(v,last):
    d=2*sq(v)[0]; A=np.zeros((len(I),len(v))); A[r,2*I]=d[:,0]; A[r,2*I+1]=d[:,1]; A[r,2*J]=-d[:,0]; A[r,2*J+1]=-d[:,1]
    if last: A[:,-1]=-2*v[-1]
    return A
g=np.zeros(2*n+1); g[-1]=-1; bt=[(0,W),(0,H)]*n+[(0,2)]
def spread(v): return minimize(lambda v:-v[-1],v,jac=lambda v:g,bounds=bt,constraints=[{'type':'ineq','fun':lambda v:sq(v)[1]-v[-1]**2,'jac':lambda v:jac(v,1)}],method='SLSQP',options={'maxiter':200,'ftol':1e-9}).x
def pull(p,c): return minimize(lambda v:c@v,p,jac=lambda v:c,bounds=bt[:-1],constraints=[{'type':'ineq','fun':lambda v:sq(v)[1]-1.0005,'jac':lambda v:jac(v,0)}],method='SLSQP',options={'maxiter':200,'ftol':1e-7}).x
def exact(v,path):
    P=np.array(path); a,b=P[:-1],P[1:]
    def f(v): p=v[:2*n].reshape(n,2); d=p[a]-p[b]; return (d**2).sum(1)-4
    def jf(v):
        p=v[:2*n].reshape(n,2); d=2*(p[a]-p[b]); A=np.zeros((n-1,2*n+1)); k=np.arange(n-1); A[k,2*a]=d[:,0]; A[k,2*a+1]=d[:,1]; A[k,2*b]=-d[:,0]; A[k,2*b+1]=-d[:,1]; return A
    s=minimize(lambda v:-v[-1],np.append(v,.98),jac=lambda v:g,bounds=bt,constraints=[{'type':'ineq','fun':lambda v:sq(v)[1]-v[-1]**2,'jac':lambda v:jac(v,1)},{'type':'eq','fun':f,'jac':jf}],method='SLSQP',options={'maxiter':200,'ftol':1e-9})
    return (s.x[-1],s.x[:-1]) if abs(f(s.x)).max()<1e-6 and (sq(s.x)[1]-s.x[-1]**2).min()>-1e-6 else (0,None)
def routes(D,cap):
    ok=abs(D-2)<delta; nb=[sorted(np.nonzero(ok[i])[0],key=lambda j:abs(D[i,j]-2)) for i in range(n)]; out=[]; cnt=[0]
    def go(p,used):
        cnt[0]+=1
        if len(out)>=cap or cnt[0]>200000: return
        if len(p)==n:
            if p[0]<p[-1]: out.append(list(p))
            return
        left=[x for x in range(n) if not used>>x&1]
        if sum(1 for x in left if not any(y!=x and (not used>>y&1 or y==p[-1]) for y in nb[x]))>0: return
        for y in nb[p[-1]]:
            if not used>>y&1: go(p+[int(y)],used|1<<int(y))
    for s in range(n): cnt[0]=0; go([s],1<<s)
    return out
if __name__=='__main__':
    best=0; made=tried=withr=0; tops=[]
    while made<packs:
        v=spread(np.append((rng.random((n,2))*(W,H)).ravel(),.5))
        if v[-1]<1.0005: continue
        p=v[:-1]
        for _ in range(6):
            made+=1; q=pull(p,rng.normal(size=2*n))
            if sq(q)[1].min()<1.0: continue
            p=q; X=q.reshape(n,2); D=np.hypot(X[:,None,0]-X[None,:,0],X[:,None,1]-X[None,:,1]); R=routes(D,40); withr+=bool(R)
            R.sort(key=lambda w:sum((D[a,b]-2)**2 for a,b in zip(w,w[1:])))
            for w in R[:6]:
                tried+=1; t,s=exact(q,w); tops.append(t)
                if t>best+1e-6: best=t; print('best %.5f'%t,[tuple(map(float,np.round(s.reshape(n,2)[i],4))) for i in w],flush=True)
    tops.sort(reverse=True); print(n,'coins: packings',made,'with a route',withr,'routes made exact',tried,'best least distance %.5f'%best,'top',[round(float(t),4) for t in tops[:6]])
