"""Writes what the page needs: the 1022 lines of 1617 and the ring as one letter a step."""
import json
LET=dict(Tot='T',tibi='t',sunt='s',dotes='d',Virgo='V',quot='q',sidera='S',caelo='c')
E=[''.join(LET[w] for w in l.split()[2:]) for l in open('book-1617.txt')]; assert len(E)==1022
L=open('ring.txt').read().split(); assert len(set(L))==3312 and L[0]=='TtsdVqSc'
PAIR=[(i,i+1) for i in range(7)]+[(i,i+2) for i in range(6)]
s='';jump=[]
for p,q in zip(L,L[1:]+L[:1]):
    d=[i for i in range(8) if p[i]!=q[i]]
    if len(d)==2: s+=chr(97+PAIR.index(tuple(d)))
    else: s+='z'; jump.append(q)
# back again, from the letters alone
x=L[0]; got=[]; J=iter(jump)
for c in s:
    got.append(x)
    if c=='z': x=next(J)
    else:
        i,j=PAIR[ord(c)-97]; l=list(x); l[i],l[j]=l[j],l[i]; x=''.join(l)
assert got==L and x==L[0]
if __name__=='__main__': print(len(s),s[:60],jump,s.count('z'))
DATA={'BOOK':''.join(E),'RING':s,'JUMP':jump}
