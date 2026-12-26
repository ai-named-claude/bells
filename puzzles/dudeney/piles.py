"""Dudeney 385: "When there are four vacant spaces you can pile four cards in seven moves, with only three spaces you can pile them in nine moves,
and with two spaces you cannot pile more than two cards."   A run of N cards lies on a card that stays; S spaces are free; the run is to stand on one of the spaces.
Shortest way for every N and S, by breadth first search.   python3 piles.py"""
def fewest(n,s):
    start=('B',)*0; on=tuple(list(range(1,n))+['base'])   # card i (0 = lowest value) lies on on[i]
    goal=tuple(list(range(1,n))+['space']); seen={on}; layer=[on]; d=0
    while layer:
        if goal in layer: return d
        new=[]
        for p in layer:
            used=set(x for x in p if x!='space'); free=s-p.count('space'); top=[i for i in range(n) if i not in used]
            for i in top:
                to=[]
                if free: to.append('space')
                if i+1<n and i+1 in top: to.append(i+1)
                if i==n-1 and 'base' not in used: to.append('base')
                for t in to:
                    if t==p[i]: continue
                    q=p[:i]+(t,)+p[i+1:]
                    if q not in seen: seen.add(q); new.append(q)
        layer=new; d+=1
    return None
if __name__=='__main__':
    print('cards '+' '.join(f'{n:4d}' for n in range(1,10)))
    for s in range(1,6): print(f'{s} spaces',' '.join(f'{fewest(n,s) or "-":>4}' for n in range(1,10)))
    assert fewest(4,4)==7 and fewest(4,3)==9 and fewest(2,2)==3 and fewest(3,2) is None
