"""Bernoulli's table of 1713 and Wallis's two sums of 1693, asked of the program."""
import itertools
from collections import Counter
def feet(x,changed):
    "feet of the order x; changed: Virgo = long short and tibi = short long, else Virgo long long and tibi short short"
    w={'T':'L','s':'L','q':'L','d':'LL','c':'LL','S':'LSS','V':'LS' if changed else 'LL','t':'SL' if changed else 'SS'}
    syl=''.join(w[c] for c in x); own=''.join(c*len(w[c]) for c in x)
    i=0;f='';last=''
    for k in range(5):
        if syl[i:i+2]=='LL': i+=2; f+='S'
        elif syl[i:i+3]=='LSS': last=own[i+2]; i+=3; f+='D'
        else: return None
    # last foot: long and a free syllable
    return (f+'S',last) if len(syl)-i==2 and syl[i]=='L' and f[4]=='D' else None
A={};B={}
for x in map(''.join,itertools.permutations('TtsdVqSc')):
    r=feet(x,False)
    if r: A[x]=r
    r=feet(x,True)
    if r: B[x]=r
ALL={**A,**B}
if __name__=='__main__':
    print('all',len(ALL),'| tibi short short:',len(A),'| Virgo tibi as long short short long:',len(B),'| both',len(set(A)&set(B)))
    s=Counter(); t=Counter(); split=Counter()
    for x,(f,last) in ALL.items():
        if last=='S': s[x[x.index('S')+1:]]+=1
        else: t[x[x.index('t')+1:]]+=1
    print('fifth foot sidera:',sum(s.values()),dict(s)); print('fifth foot with tibi:',sum(t.values()),dict(t))
