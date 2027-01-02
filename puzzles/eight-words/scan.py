"""Which orders of 'Tot tibi sunt dotes, Virgo, quot sidera caelo' are hexameters?
Quantities: L long, S short, X either.  tibi = S X, Virgo = L X (the o may be shortened).
No word begins with a vowel (V is a consonant), so nothing is elided; 'sunt' and 'Tot','quot' are long
by position before a consonant.  At the end of the line the last syllable is free."""
from itertools import permutations
W={'Tot':'L','tibi':'SX','sunt':'L','dotes':'LL','Virgo':'LX','quot':'L','sidera':'LSS','caelo':'LL'}
N=list(W)
def scans(order, words=W):
    """all ways to read the line: lists of six feet, D = dactyl, S = spondee (last foot always S)"""
    syl=''.join(words[w] for w in order)
    n=len(syl)
    out=[]
    def go(i,feet):
        if len(feet)==5:
            if n-i==2 and syl[i] in 'LX': out.append(''.join(feet)+'S')
            return
        if i+2<=n and syl[i] in 'LX' and syl[i+1] in 'LX': go(i+2,feet+['S'])
        if i+3<=n and syl[i] in 'LX' and syl[i+1] in 'SX' and syl[i+2] in 'SX': go(i+3,feet+['D'])
    go(0,[])
    return out
if __name__=='__main__':
    from collections import Counter
    c=Counter(); tot=0; fifth=0; multi=0
    for p in permutations(N):
        s=scans(p)
        if s:
            tot+=1
            if len(s)>1: multi+=1
            if any(x[4]=='D' for x in s): fifth+=1
            c[tuple(s)]+=1
    print('scan at all',tot,' with a dactyl in the fifth foot',fifth,' more than one reading',multi)
    for k,v in c.most_common(40): print(v,k)
