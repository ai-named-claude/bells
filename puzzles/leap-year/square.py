"""All ways to lay a month field (from a list of shapes) and the 2 x 3 year field into a 7 x 7 square so that the 31 other squares can be the day field."""
import sys, collections
def parse(s): return [(y,x) for y,r in enumerate(s.split('/')) for x,c in enumerate(r) if c=='#']
def norm(S): a=min(y for y,x in S); b=min(x for y,x in S); return tuple(sorted((y-a,x-b) for y,x in S))
def syms(S): return sorted({norm({(x,y) if g&4 else (y,x) for y,x in ((-y if g&1 else y,-x if g&2 else x) for y,x in S)}) for g in range(8)})
def comps(R):
    R=set(R); out=[]
    while R:
        q=[R.pop()]; n=1
        while q:
            y,x=q.pop()
            for p in((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                if p in R: R.discard(p); q.append(p); n+=1
        out.append(n)
    return out
SQ={(y,x) for y in range(7) for x in range(7)}
turn=[lambda y,x:(y,x),lambda y,x:(6-y,x),lambda y,x:(y,6-x),lambda y,x:(6-y,6-x),lambda y,x:(x,y),lambda y,x:(6-x,y),lambda y,x:(x,6-y),lambda y,x:(6-x,6-y)]
def canon(D): return min(tuple(sorted(t(y,x) for y,x in D)) for t in turn)
def fields(shapes):
    out={}
    for s in shapes:
        for m in syms(parse(s)):
            for oy in range(7):
                for ox in range(7):
                    M={(y+oy,x+ox) for y,x in m}
                    if not M<=SQ: continue
                    for h,w in((2,3),(3,2)):
                        for yy in range(8-h):
                            for xx in range(8-w):
                                Y={(yy+i,xx+j) for i in range(h) for j in range(w)}
                                if Y&M: continue
                                D=frozenset(SQ-M-Y); k=canon(D)
                                if k in out: continue
                                if len(comps(D))>1 or any(min(comps(D-{w}))<3 for w in D): out[k]=None; continue
                                n=norm(D); S=syms(D)
                                if len(S)<8: out[k]=None; continue
                                out[k]=sum((y+a,x+b) not in D for y,x in D for a,b in((0,1),(1,0),(0,-1),(-1,0)))
    return sorted((p,k) for k,p in out.items() if p is not None)
if __name__=='__main__':
    shapes=sys.argv[2:]; F=fields(shapes); print(len(F),collections.Counter(p for p,k in F))
    open(sys.argv[1],'w').write('\n\n'.join('\n'.join(''.join('#' if (y,x) in set(k) else '.' for x in range(7)) for y in range(7)) for p,k in F)+'\n')
