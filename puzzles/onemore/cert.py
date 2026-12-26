"""cert.py T W FILE : rounds to 1/10^9, checks everything in whole numbers."""
import sys,re
T,W=int(sys.argv[1]),int(sys.argv[2]); l=[x for x in open(sys.argv[3]) if x.startswith('BEST')][-1]; Q=10**9; P=[tuple(round(float(v)*Q) for v in p.split(',')) for p in re.findall(r'\(([^)]*)\)',l)]
m=min(x for x,y in P); P=[(x-m,y) for x,y in P]; assert all(0<=x<=W*Q and 0<=y<=T*Q for x,y in P),(max(x for x,y in P)/Q); d=min((a[0]-b[0])**2+(a[1]-b[1])**2 for i,a in enumerate(P) for b in P[:i]); assert d>=Q*Q,(d-Q*Q)/Q/Q
print(len(P),'points in',W,'x',T,': all right; room to spare in length',(W*Q-max(x for x,y in P))/Q)
open(f'coins-{T+1}x{W+1}.txt','w').write('\n'.join(f'{x/Q:.9f} {y/Q:.9f}' for x,y in sorted(P))+'\n')
