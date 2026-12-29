"""All treble dodging Minor methods with double changes and x, no bell more than two blows in one
place, symmetrical, true plain course, Plain Bob lead heads.  How many are there of each kind?"""
import itertools, collections
S={'x':(1,0,3,2,5,4),'12':(0,1,3,2,5,4),'14':(0,2,1,3,5,4),'16':(0,2,1,4,3,5),
   '34':(1,0,2,3,5,4),'36':(1,0,2,4,3,5),'56':(1,0,3,2,4,5)}
OPT=[['x','36','34','56']]*3+[['14','16']]+[['x','12','56']]*3+[['36','16']]+[['x','12','34','14']]*3+[['56','36','16']]
def ap(r,c): return tuple(r[i] for i in S[c])
R=(1,2,3,4,5,6)
PB={(1,3,5,2,6,4),(1,5,6,3,4,2),(1,6,4,5,2,3),(1,4,2,6,3,5)}
def lead(half,le):
    full=list(half)+list(half[:-1][::-1])+[le]
    return full
def rows(full,start=R):
    out=[start]
    for c in full: out.append(ap(out[-1],c))
    return out
def main():
    found=[]
    def rec(i,ch,rs):
        # at most two blows in one place
        if len(rs)>=3:
            a,b,c=rs[-3:]
            if any(a[k]==b[k]==c[k] for k in range(6)): return
        if len(set(rs))<len(rs): return
        if i==12:
            for le in ('12','16'):
                f=lead(ch,le); r=rows(f)
                if len(set(r[:24]))<24: continue
                cyc=r+rows(f,r[-1])[1:3]
                if any(cyc[j][k]==cyc[j+1][k]==cyc[j+2][k] for j in range(len(cyc)-2) for k in range(6)): continue
                if r[-1] not in PB: continue
                # course
                h=R; seen=set(); ok=True
                for _ in range(5):
                    q=rows(f,h)
                    for x in q[:-1]:
                        if x in seen: ok=False
                        seen.add(x)
                    h=q[-1]
                if ok and h==R: found.append((tuple(ch),le,r[-1]))
            return
        for c in OPT[i]:
            rec(i+1,ch+[c],rs+[ap(rs[-1],c)])
    rec(0,[],[R])
    return found
if __name__=='__main__':
    f=main()
    print(len(f))
    kind=collections.Counter()
    for ch,le,lh in f:
        a=ch[3]=='14'; b=ch[7]=='36'      # an internal place made while the treble crosses
        kind[(a,b,le)]+=1
    for k,v in sorted(kind.items()): print(k,v)
    xs=collections.Counter()
    for ch,le,lh in f:
        xs[tuple('x' if ch[j]=='x' else 'w' for j in (0,2,4,6,8,10))]+=1
    for k,v in sorted(xs.items(),key=lambda t:-t[1])[:30]: print(k,v)
