"""Dudeney 355, "Checkmate!": what were the last moves?  Every way back is tried: White's last move, Black's move before it, White's move before that.   python3 last_move.py
Position (read from the picture): White Kg8 Bb1 a2 f6 g5 h4, Black Kg6 h5; Black is mated."""
F='abcdefgh'; S=lambda s:(F.index(s[0]),int(s[1])-1); N=lambda p:F[p[0]]+str(p[1]+1)
WHITE={S('g8'):'K',S('b1'):'B',S('a2'):'P',S('f6'):'P',S('g5'):'P',S('h4'):'P'}; BLACK={S('g6'):'k',S('h5'):'p'}
KI=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]; KN=[(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]
on=lambda f,r:0<=f<8 and 0<=r<8
def attacked(b,sq,white):
    """is sq attacked by White (or Black)?"""
    side=str.isupper if white else str.islower; f,r=sq
    for d in KN:
        if b.get((f+d[0],r+d[1]),'.') in ('N' if white else 'n'): return True
    for df in (-1,1):
        if b.get((f+df,r+(-1 if white else 1)),'.')==('P' if white else 'p'): return True
    for i,d in enumerate(KI):
        x,y,n=f+d[0],r+d[1],1
        while on(x,y):
            c=b.get((x,y))
            if c:
                if side(c):
                    c=c.upper()
                    if (n==1 and c=='K') or c=='Q' or (c=='R' and i%2==0) or (c=='B' and i%2==1): return True
                break
            x+=d[0]; y+=d[1]; n+=1
    return False
king=lambda b,w:[q for q,c in b.items() if c==('K' if w else 'k')][0]
def back(b,white,must_ep=None):
    """all positions before the last move of the given side: (before, text, en passant file needed for that move or None)"""
    out=[]; own=[(q,c) for q,c in b.items() if c.isupper()==white]; up=1 if white else -1; P='P' if white else 'p'
    if must_ep is not None:      # the last move has to be the double step on this file
        r0,r2=(1,3) if white else (6,4); q=(must_ep,r2)
        if b.get(q)==P and (must_ep,r0) not in b and (must_ep,(r0+r2)//2) not in b:
            z=dict(b); del z[q]; z[(must_ep,r0)]=P; out.append((z,N((must_ep,r0))+'-'+N(q),None,''))
        return check(out,white)
    prey=['']+list('qrbnp' if white else 'QRBNP')
    for q,c in own:
        f,r=q; C=c.upper(); src=[]
        if C in 'KN':
            for d in (KI if C=='K' else KN): src.append(((f+d[0],r+d[1]),c,None))
        if C in 'QRB':
            for i,d in enumerate(KI):
                if (C=='R' and i%2) or (C=='B' and i%2==0): continue
                x,y=f+d[0],r+d[1]
                while on(x,y) and (x,y) not in b: src.append(((x,y),c,None)); x+=d[0]; y+=d[1]
        if C=='P':
            src.append(((f,r-up),c,False))
            if r==(3 if white else 4) and (f,r-up) not in b: src.append(((f,r-2*up),c,False))
            for df in (-1,1): src.append(((f+df,r-up),c,True))
        if C in 'QRBN' and r==(7 if white else 0):
            src.append(((f,r-up),P,False))
            for df in (-1,1): src.append(((f+df,r-up),P,True))
        for s,was,cap in src:
            if not on(*s) or s in b or (was in 'Pp' and s[1] in (0,7)): continue
            for v in prey:
                if (cap is True and not v) or (cap is False and v): continue
                if v in ('p','P') and v and r in (0,7): continue
                z=dict(b); del z[q]; z[s]=was
                if v: z[q]=v
                out.append((z,was+N(s)+('x'+v if v else '-')+N(q)+(c if was!=c else ''),None,''))
            if cap and was==P and c==P and r==(5 if white else 2) and (f,r-up) not in b and (f,r+up) not in b:   # en passant
                z=dict(b); del z[q]; z[s]=P; z[(f,r-up)]='p' if white else 'P'; out.append((z,was+N(s)+'x'+N(q)+' e.p.',f,''))
    return check(out,white)
def check(out,white):
    """before the move it is this side's turn: the other king may not stand in check"""
    return [(z,t,e) for z,t,e,_ in out if not attacked(z,king(z,not white),white)]
end={**WHITE,**BLACK}
def mate(b):
    k=king(b,False)
    if not attacked(b,k,True): return False
    for d in KI:
        q=(k[0]+d[0],k[1]+d[1])
        if on(*q) and not (b.get(q,'.').islower() and b.get(q)):
            z=dict(b); del z[k]; z[q]='k'
            if not attacked(z,q,True): return False
    return True     # the pawn h5 cannot help: it neither takes nor steps between
assert mate(end)
one=back(end,True); print('last move of White:',[t for _,t,_ in one])
for z,t,e in one:
    two=back(z,False,e); print(' after',t,'Black before that:',[x for _,x,_ in two])
    for y,u,e2 in two: print('   and White before that:',[x for _,x,_ in back(y,True,e2)])
# control: without the rule that the other king may not stand in check there are many
import builtins
_a=attacked; attacked=lambda *a:False; print('control, without the rule about check:',len(back(end,True)),'last moves')
