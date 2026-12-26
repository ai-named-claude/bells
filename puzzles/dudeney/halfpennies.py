"""Dudeney 429, "Placing Halfpennies": 5 by 3 inches, coins of one inch; each coin exactly an inch from the one before it (centres 2 inches apart), no two coins touch.
He places 13.  Centres lie in a rectangle 4 by 2.  First question: how far apart can N points in it be at best?  If not more than 1, N coins cannot be placed without touching.
python3 halfpennies.py N STARTS SEED [chain]     chain: with the condition that each centre is 2 from the one before"""
import sys, numpy as np
from scipy.optimize import minimize
n,starts,seed=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); chain=len(sys.argv)>4
rng=np.random.default_rng(seed); I,J=np.triu_indices(n,1); W,H=4.0,2.0
def cons(v):
    p=v[:-1].reshape(n,2); d=p[I]-p[J]; return (d**2).sum(1)-v[-1]**2
def jac(v):
    p=v[:-1].reshape(n,2); d=2*(p[I]-p[J]); m=len(I); A=np.zeros((m,2*n+1)); r=np.arange(m)
    A[r,2*I]=d[:,0]; A[r,2*I+1]=d[:,1]; A[r,2*J]=-d[:,0]; A[r,2*J+1]=-d[:,1]; A[:,-1]=-2*v[-1]; return A
def ceq(v):
    p=v[:-1].reshape(n,2); d=p[1:]-p[:-1]; return (d**2).sum(1)-4
def jeq(v):
    p=v[:-1].reshape(n,2); d=2*(p[1:]-p[:-1]); A=np.zeros((n-1,2*n+1))
    for k in range(n-1): A[k,2*k+2:2*k+4]=d[k]; A[k,2*k:2*k+2]=-d[k]
    return A
g=np.zeros(2*n+1); g[-1]=-1; b=[(0,W),(0,H)]*n+[(0,2)]; best=0; tops=[]
for s in range(starts):
    p=np.empty((n,2)); p[0]=rng.random(2)*(W,H)
    for k in range(1,n):
        if not chain: p[k]=rng.random(2)*(W,H); continue
        for _ in range(200):            # a step of 2 that stays inside, far from the others if possible
            c=[]
            for _ in range(12):
                a=rng.random()*2*np.pi; q=p[k-1]+2*np.array([np.cos(a),np.sin(a)])
                if 0<=q[0]<=W and 0<=q[1]<=H: c.append((min(np.hypot(*(p[:k]-q).T)),tuple(q)))
            if c: p[k]=max(c)[1]; break
        else: p[k]=rng.random(2)*(W,H)
    v=np.append(p.ravel(),.5); C=[{'type':'ineq','fun':cons,'jac':jac}]+([{'type':'eq','fun':ceq,'jac':jeq}] if chain else [])
    r=minimize(lambda v:-v[-1],v,jac=lambda v:g,bounds=b,constraints=C,method='SLSQP',options={'maxiter':300,'ftol':1e-10})
    bad=max(0,-cons(r.x).min()); 
    if chain: bad=max(bad,abs(ceq(r.x)).max())
    if bad<1e-7: tops.append(r.x[-1])
    if bad<1e-7 and r.x[-1]>best+1e-6: best=r.x[-1]; sol=r.x[:-1].reshape(n,2)
tops.sort(reverse=True); print(n,'points','chain' if chain else '','starts',starts,'seed',seed,'good',len(tops),'best least distance %.5f'%best,'top',np.round(tops[:5],4)); print(np.round(sol,4).tolist())
