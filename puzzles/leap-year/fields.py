"""Day fields to search:   python3 fields.py > fields.txt ; ./leap fields.txt 2 30,13 2 THREADS > hits.txt
31 squares in rows of 5 to 11; 5 x 7 without a tetromino; 4 x 8 without a square; 4 x 7 with three more squares beside it.  Left out: fields with a symmetry, and fields in which some open day would cut off a corner of one or two squares."""
def norm(S): a=min(y for y,x in S); b=min(x for y,x in S); return tuple(sorted((y-a,x-b) for y,x in S))
def syms(S): return [norm({(x,y) if g&4 else (y,x) for y,x in ((-y if g&1 else y,-x if g&2 else x) for y,x in S)}) for g in range(8)]
def ok(S):
    for w in S:
        R=set(S)-{w}
        while R:
            q=[R.pop()]; n=1
            while q:
                y,x=q.pop()
                for p in((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                    if p in R: R.discard(p); q.append(p); n+=1
            if n<3: return False
    return True
def fields():
    seen=set(); R={(y,x) for y in range(5) for x in range(7)}; Q={(y,x) for y in range(4) for x in range(8)}
    L=[{((d+o)//w,(d+o)%w) for d in range(31)} for w in (7,6,8,5,9,10,11) for o in range(w)]
    L+=[R-{(y+a,x+b) for a,b in t} for T in ('####','###/#','###/.#','##/##','##/.##') for t in sorted(set(syms([(a,b) for a,r in enumerate(T.split('/')) for b,c in enumerate(r) if c=='#']))) for y in range(5) for x in range(7)]+[Q-{q} for q in sorted(Q)]
    B={(y,x) for y in range(4) for x in range(7)}; near=lambda S:sorted({(y+a,x+b) for y,x in S for a,b in((0,1),(1,0),(0,-1),(-1,0))}-S)
    L+=[B|{a,b,c} for a in near(B) for b in near(B|{a}) for c in near(B|{a,b})]
    for S in L:
        if len(S)!=31: continue
        S=norm(S); k=min(syms(S))
        if k in seen: continue
        seen.add(k)
        if len(set(syms(S)))==8 and ok(S): yield S
def show(S): return '\n'.join(''.join('#' if (y,x) in S else '.' for x in range(max(x for y,x in S)+1)) for y in range(max(y for y,x in S)+1))
if __name__=='__main__': print('\n\n'.join(show(S) for S in fields()))
