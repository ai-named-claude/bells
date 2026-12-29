"""check.py FILE : rings each word of 5040 changes from rounds (1 3 5 7 = the place made, a = 345, b = 147) and reads its symmetries off the notation alone. Shares nothing with groups.py or mash.cpp."""
import sys
S={'1':(1,3,5),'3':(0,3,5),'5':(0,2,5),'7':(0,2,4),'a':(0,5),'b':(1,4)}; F={'1':'7','7':'1','3':'5','5':'3','a':'a','b':'b'}
def ring(w):
    r=list('1234567'); seen=set()
    for c in w:
        seen.add(''.join(r))
        for a in S[c]: r[a],r[a+1]=r[a+1],r[a]
    return len(seen),''.join(r)
def finds(p,w,upto):                                                  # all k below upto with w turned by k equal to p
    ww=w+w; k=ww.find(p); out=[]
    while 0<=k<upto: out.append(k); k=ww.find(p,k+1)
    return out
def symmetries(w):
    f=''.join(F[c] for c in w); n=len(w)
    return len(finds(w,w,n)),len(finds(f,w,n)),len(finds(w[::-1],w,n)),len(finds(f[::-1],w,n))
def part_end(w,n):                                                    # n equal parts: the cycles of the row at the first part end
    r=ring(w[:len(w)//n])[1]; todo=set(range(7)); c=[]
    while todo:
        i=min(todo); k=0
        while i in todo: todo.remove(i); i=int(r[i])-1; k+=1
        c.append(k)
    return tuple(sorted((k for k in c if k>1),reverse=True))
if __name__=='__main__':
    for l in open(sys.argv[1]):
        w=l.strip()
        if not w or w[0]=='#':
            if w: print(w[2:])
            continue
        d,end=ring(w); a,b,c,e=symmetries(w)
        print(len(w),'changes,',d,'different rows, ends',end,'| the same after a shift: %d, shift and left-right: %d, backwards: %d, backwards and left-right: %d'%(a,b,c,e),'| part end',part_end(w,a) if a>1 else '-','| '+', '.join('%s: %d'%({'a':'345','b':'147'}.get(x,x),w.count(x)) for x in '1357ab' if x in w))
