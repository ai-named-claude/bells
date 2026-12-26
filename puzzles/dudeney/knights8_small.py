"""Second, plain program for "Exchanging the knights" on boards 5 rows high: breadth first from one end, no bounds, no tricks. python3 knights8_small.py WIDTH"""
import sys
W=int(sys.argv[1]); H=5; N=W*H
K=[0]*N
for a in range(N):
    for b in range(N):
        if {abs(a//W-b//W),abs(a%W-b%W)}=={1,2}: K[a]|=1<<b
row=(1<<W)-1; start=(row<<(W*4),row); goal=(row,row<<(W*4)); mir=[a//W*W+W-1-a%W for a in range(N)]
def flip(m):
    r=0
    while m: l=m&-m; r|=1<<mir[l.bit_length()-1]; m^=l
    return r
seen=[{start},set()]; layer=[start]; d=0; total=1
while layer:
    if goal in layer: print(W,'wide:',d,'moves,',total,'positions'); break
    t=d%2; new=set()
    for s in layer:
        own,foe=s[t],s[1-t]; occ=own|foe; m=own
        att=0; f=foe
        while f: l=f&-f; att|=K[l.bit_length()-1]; f^=l
        while m:
            l=m&-m; m^=l; q=K[l.bit_length()-1]&~occ&~att
            while q:
                x=q&-q; q^=x; o=own^l|x; z=(o,foe) if t==0 else (foe,o)
                if z in seen[1-t]: continue
                y=(flip(z[0]),flip(z[1]))
                if y in seen[1-t]: continue
                new.add(z); seen[1-t].add(z)
    layer=new; d+=1; total+=len(new)
else: print(W,'wide: impossible,',total,'positions')
