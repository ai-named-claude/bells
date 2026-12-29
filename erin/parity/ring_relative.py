"""ring_relative.py FILE [d P] : walks the sets of FILE (lines "d P" and 840 start numbers) row by row, taking the calls that stand behind the starts (c...), or else at each joint the first legal choice. Rows only; the numbers are those of small.py.
A six = three even rows that differ by turning the first three bells. From the start r of a six the two calls lead to rP and rB, with B = the inverse of d, then P."""
import sys
from check_odd import EV, mul, inv, num, T
def walk(line):
    w=line.split(); given=next((x[1:] for x in w if x[0]=='c'),None); w=[x for x in w if x[0].isdigit()]; d,P=(tuple(int(c)-1 for c in x) for x in w[:2]); B=mul(inv(d),P); S={num[int(x)] for x in w[2:]}; assert len(S)==840
    opt={r:[(c,mul(r,q)) for c,q in (('P',P),('B',B)) if mul(r,q) in S] for r in S}; to={}; used=set(); joint={}
    for r in S: joint.setdefault(frozenset((r,mul(r,d),mul(mul(r,d),d))),[]).append(r)
    q=0
    for rs in joint.values():
        W=[]
        def rec(i,got,ch):
            if i==len(rs): W.append(ch); return
            for c,y in opt[rs[i]]:
                if y not in got: rec(i+1,got|{y},ch+[(rs[i],c,y)])
        rec(0,frozenset(),[]); assert W; q+=len(W)>1
        for r,c,y in W[0]: to[r]=(c,y)
    if given:                                            # the calls stand in the file: take those, and only if they are legal
        assert len(given)==840
        for x,c in zip(w[2:],given): r=num[int(x)]; o=dict(opt[r]); assert c in o; to[r]=(c,o[c])
        assert len({y for c,y in to.values()})==840
    r=min(S); first=r; rows=[]; calls=''
    while True:
        rows+=[r,mul(r,T),mul(mul(r,T),T)]; c,r=to[r]; calls+=c
        if r==first: break
    return rows,calls,q
if __name__=='__main__':
    for l in open(sys.argv[1]):
        if len(sys.argv)>3 and l.split()[:2]!=sys.argv[2:4]: continue
        rows,calls,q=walk(l); print(l[:15],'first block:',len(calls),'sixes,',len(rows),'even rows,',len(set(rows)),'different, all even',set(rows)<=set(EV),'| Q-sets',q,'| P',calls.count('P'),'B',calls.count('B'),'| TRUE PEAL' if len(set(rows))==len(rows)==2520 else '')
        if len(set(rows))==len(rows)==2520 and '-v' in sys.argv: print(calls)
