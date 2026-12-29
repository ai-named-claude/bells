"""The covering problem in five equal parts.  A lead is known by the rows it holds; the part end is the
five-cycle 2->3->4->5->6->2 on the bells.  Rows and leads are counted per part."""
import itertools, collections
import methods as M, the147
C={1:1,2:3,3:4,4:5,5:6,6:2}
def orbit(r):
    out=[tuple(r)]
    for _ in range(4): out.append(tuple(C[x] for x in out[-1]))
    return min(out)
ROWS=sorted({orbit(r) for r in itertools.permutations(range(1,7))}); RI={r:i for i,r in enumerate(ROWS)}
HEADS=sorted({orbit((1,)+p) for p in itertools.permutations((2,3,4,5,6))})
T=the147.the()
NEED=collections.Counter(m[0] for m in T)          # how many of the 147 have these rows (lead ends 12 and 16)
KINDS=sorted(NEED)
def leads(ch):
    """the different leads per part: {rows: [heads]}"""
    f=M.lead(ch,'12'); out={}
    for h in HEADS:
        rs=M.rows(f,h)[:24]
        k=tuple(sorted(RI[orbit(r)] for r in rs)); out.setdefault(k,[]).append(h)
    return out
LEADS=[(ch,k,tuple(hs)) for ch in KINDS for k,hs in leads(ch).items()]
if __name__=='__main__':
    print(len(ROWS),len(HEADS),len(KINDS),len(LEADS),collections.Counter(len(set(k)) for _,k,_ in LEADS),collections.Counter(len(h) for _,_,h in LEADS))
    assert len(ROWS)==144 and len(HEADS)==24 and len(KINDS)==96
