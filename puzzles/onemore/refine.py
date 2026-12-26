"""refine.py T N START_HEIGHTS_FILE [SLACK [ROUNDS]] : adaptive heights: solve with a list of heights, keep the base and the ones used, add neighbours at a shrinking step, again."""
import subprocess, sys, re, os
SH=tuple(map(int,os.environ.get('SH','-2,-1,1,2').split(',')))
T=float(sys.argv[1]); N=sys.argv[2]; base=[float(x) for x in open(sys.argv[3]).read().split()]; slack=sys.argv[4] if len(sys.argv)>4 else '0.62'; rounds=int(sys.argv[5]) if len(sys.argv)>5 else 14
def norm(a):
    L=[]
    for v in sorted(min(T,max(0.0,v)) for v in a):
        if not L or v-L[-1]>1e-9: L.append(v)
    return L
def solve(h):
    o=subprocess.run(['./heights',N,slack,str(T)]+['%.11f'%v for v in h],capture_output=True,text=True).stdout.splitlines(); w={int(l.split()[0]):float(l.split()[1]) for l in o if l[0].isdigit()}
    P=[tuple(map(float,p.split(','))) for p in re.findall(r'\(([^)]*)\)',o[-1])]; return w[int(N)],P,w
h=norm(base+[T-v for v in base]); eps=1/40; best=9e9
for r in range(rounds):
    w,P,_=solve(h); used=sorted({round(y,4) for x,y in P}); use=[v for v in h if any(abs(v-u)<6e-5 for u in used)]
    if w<best-1e-9:
        best=w; keep=P
        if len(sys.argv)>6: open(sys.argv[6],'w').write('BEST '+' '.join('(%.4f,%.4f)'%p for p in keep)+'\n')
    print(r,'%.7f'%w,len(h),'heights,',len(use),'used, step %.5f'%eps,flush=True)
    core=[0.0,T]; h=norm(use+core+[T-v for v in use]+[v+s*eps for v in use for s in SH]); eps*=.6
print('BEST %.7f'%best,' '.join('(%.4f,%.4f)'%p for p in keep))
