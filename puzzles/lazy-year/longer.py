# Could a plan that only repeats after two, three, ... years be lazier than 1158 a year?  A[i][j] = fewest pieces from solution i of 1 January to solution j of the next one.
# The least average over all cycles (Karp's theorem) answers it for all lengths at once.
import numpy as np, sys
from fractions import Fraction
N='LNPUVYZR'; X=[l.strip() for l in open(sys.argv[1])]; assert len(X)==59787; LN=[31,28,31,30,31,30,31,31,30,31,30,31]; names=[(m,d) for m in range(12) for d in range(1,LN[m]+1)]; by={n:[] for n in names}
for s in X:
    e=[i for i,c in enumerate(s) if c=='.']
    if e[0]<12<=e[1] and (e[0],e[1]-11) in by: by[e[0],e[1]-11].append(s)
M=[np.array([[sum(1<<i for i,c in enumerate(s) if c==p) for p in N] for s in by[n]],dtype=np.int64) for n in names]
A=None
for k in range(365):
    c=(M[k][:,None,:]!=M[(k+1)%365][None,:,:]).sum(2); A=c if A is None else (A[:,:,None]+c[None,:,:]).min(1)
n=len(A); print('solutions of 1 January',n,'ring',A.diagonal().min(),'cheapest 365 nights from any to any',A.min())
D=[np.zeros(n,dtype=np.int64)]
for k in range(n): D.append((D[-1][:,None]+A).min(0))
best=min(max(Fraction(int(D[n][v]-D[k][v]),n-k) for k in range(n)) for v in range(n)); print('least average of any repeating plan, per year:',best)
