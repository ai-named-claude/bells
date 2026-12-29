"""local.py CHANGES (137, or 1a7 and 3b5 with a = 345, b = 147) : why a palindromic extent with these changes may be impossible. A folded line has two ends, each a turning change. A place that needs a turning change however the rest goes: count them; three are too many.
dead ends: classes with only one change that leads on.  crowded: classes whose neighbours all have one turning change and only two others (without an end there all three neighbours would need all their ways out)."""
import sys, subprocess, os, collections
from groups import *
L=groups(); ch=sys.argv[1]; me=os.path.dirname(os.path.abspath(__file__))
for i,((n,e,t),k,m,h) in enumerate(L):
    if h is None: continue
    x=subprocess.run([sys.executable,'-B',me+'/fold.py',str(i),ch],capture_output=True,text=True).stdout.split('\n'); N,g,nn,np,_=map(int,x[0].split())
    rows=[list(map(int,l.split())) for l in x[1+g+3:1+g+3+N]]; assert len(rows)==N and all(len(r)==3*np for r in rows)
    T=[[tuple(r[3*p:3*p+3]) for p in range(np)] for r in rows]; turning=[[p for p in range(np) if T[v][p][0]==v and T[v][p][2]>=nn] for v in range(N)]
    lost=[[p for p in range(np) if T[v][p][0]==v and T[v][p][2]<nn] for v in range(N)]; on=[np-len(turning[v])-len(lost[v]) for v in range(N)]
    dead=[v for v in range(N) if on[v]<2]; names=collections.Counter(''.join(ch[p] for p in turning[v]) for v in dead)
    forced=[on[v]==2 for v in range(N)]                       # without an end here both ways on are used
    crowded=[v for v in range(N) if v not in dead and sum(forced[T[v][p][0]] for p in range(np) if T[v][p][0]!=v)>=3]
    near=[T[v][p][0] for v in crowded for p in range(np)]; shared=len(near)-len(set(near))
    print('%d parts %-10s classes %4d, turning changes %d, dead ends %d %s, crowded %d%s'%(n,t or '-',N,sum(map(len,turning)),len(dead),dict(names) or '',len(crowded),' (they share %d neighbours)'%shared if crowded else ''))
