"""general.py K LAST CELLFILE UPPERFILE OUT [SECONDS]: for j = 1 ... LAST a width that any j points at least 1 apart in a strip of height K-1 need.
Each j has its own search (squeeze with POINTS=j and WIDTH=an explicit arrangement's width), pruned only with the bounds for fewer points: whatever is cut off cannot be a shortest arrangement of j points."""
import os,subprocess,sys
K,last,cells,upper,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5]; sec=sys.argv[6] if len(sys.argv)>6 else '100'; U=10**6
up={}
for f in upper.split(','):
    for l in open(f):
        t=l.split()
        if t and t[0].isdigit(): j=int(t[0]); up[j]=min(up.get(j,1e9),float(t[1]))
for j in range(max(up)-1,0,-1): up[j]=min(up[j],up.get(j+1,1e9))
G=[int(x) for x in open(out).read().split()] if os.path.exists(out) else []
for j in range(len(G)+1,last+1):
    W=int(up[j]*U)+2
    b=max([G[j-2]] + [G[a-1]+G[j-a] for a in range(2,j)]) if j>1 else 0          # a points, then j-a+1 points, one in common
    r=subprocess.run(['./squeeze',str(K),'2',sec,cells],capture_output=True,text=True,env=dict(os.environ,GENERAL=out,POINTS=str(j),WIDTH=str(W))); t=r.stdout.split()
    if 'impossible' in r.stdout: raise SystemExit(f'{j} points in {W}: called impossible, but there is an arrangement: something is wrong. '+r.stdout)
    v=int(t[1+1]) if t and t[0]=='W' else 0
    G.append(max(b,min(v,W))); open(out,'w').write('\n'.join(map(str,G))+'\n'); print(j,'needs at least %.6f'%(G[-1]/U),'known %.6f'%up[j],r.stdout.strip()[:70],flush=True)
