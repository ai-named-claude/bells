"""ring.py : reads peals.txt (bells, plain lead head, place at the lead end, calling) and rings each from rounds, lead by lead. Shares nothing with table.py and few.cpp. M, W, H: call the next time a bob there would turn 23456 into 43652, 52436, 42356
(when the tenors are home again); with s the call is a single (1234 instead of 14). A lead is known by its lead head; no lead may come twice, forwards or backwards."""
import sys, os
B='1234567890ET'
def change(row,places):
    r=list(row); i=0; n=len(r)
    while i<n:
        if B[i] in places: i+=1
        else: r[i],r[i+1]=r[i+1],r[i]; i+=2
    return ''.join(r)
def ring(n,lh,end,calling):
    rounds=B[:n]; tail=rounds[6:]; plain='1'+(B[n-1] if end!='2' else '2'); le=change(lh,plain)                 # lead end of the first lead; the same bells move in every lead
    def lead(h,call): e=''.join(h[B.index(x)] for x in le); return e,change(e,call)
    def home(h):                                                                                                  # the row of this course with the tenors home
        for _ in range(n-1):
            if h[6:]==tail: return h[1:6]
            h=lead(h,plain)[1]
        return None
    want={'M':'43652','W':'52436','H':'42356'}; h=rounds; heads=[]; ends=set(); log=[]
    for c in calling.split():
        kind='14' if c[-1]!='s' else '1234'; here=home(h); k=0
        while True:
            e,after=lead(h,'14'); d=home(after); goal=''.join(here[int(x)-2] for x in want[c[0]])
            heads.append(h); ends.add(e); k+=1
            if d==goal: h=change(e,kind); break
            h=change(e,plain)
            if k>n-1: return None
        log.append(home(h))
    while h!=rounds:
        heads.append(h); e,h=lead(h,plain); ends.add(e)
        if len(heads)>3000: return None
    good=len(set(heads))==len(heads)==len(ends) and not set(heads)&ends
    return len(heads),len(heads)*4*n,good,log
if __name__=='__main__':
    f=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'peals.txt'); bad=n=0
    for l in open(f):
        if l[0]=='#' or not l.strip(): continue
        b,lh,end,calling=l.strip().split(' ',3); r=ring(int(b),lh,end,calling); n+=1; ok=bool(r and r[2]); bad+=not ok
        print(b,'bells',lh,'place',end,'|',len(calling.split()),'calls,','%d leads, %d changes, %s'%(r[0],r[1],'true' if r[2] else 'FALSE') if r else 'does not come round','|',calling)
    print(n,'callings,',bad,'wrong')
