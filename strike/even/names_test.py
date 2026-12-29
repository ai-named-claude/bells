"""names_test.py [LAST] : the whole induction on names alone, from invented runs on 8 bells that satisfy what the text asks for, up to LAST bells (40)."""
import sys, random, time
from plan import *
even, odd = Gadget('gadget-one.txt'), Gadget('gadget-two.txt'); print('gadgets checked:', even.pieces, 'piece,', len(even.joins), 'inner joins;', odd.pieces, 'pieces,', len(odd.joins), 'inner joins, link', odd.link)
def start(seed=0):
    """8 bells, invented: a run for each quiet symbol and one for the gadget, any rows (only the last four matter to the plan)"""
    R = random.Random(seed); sites = {}
    for s in range(8):
        o = [x for x in range(8) if x != s]; R.shuffle(o); r = o[:4]+o[4:6]+[s]+o[6:]; sites[s] = tuple(r)
    o = list(range(8)); R.shuffle(o); sites['X0'] = tuple(o); e = o[-4:]; B = list(range(8)); 
    while True:
        R.shuffle(B)
        if B[4+POS] not in e: break
    return dict(n=8, sites=sites, B=tuple(B), X0='X0'), {s: s for s in range(8)}
def run(last, seed=0, say=False):
    st, X = start(seed)
    while st['n'] < last:
        n = st['n']; s = Step(gadget=odd if (n+2) % 4 == 0 else even, **{k: v for k, v in st.items() if k != 'special'}, special=st.get('special') if (n+2) % 4 == 0 else None); s.place(X)
        deg = {}; 
        for tri, ids, t in s.at:
            for q in ids: deg[q] = deg.get(q, 0)+1
        if say: print(f'{n} -> {n+2}: {len(s.mu)} courses, {len(s.joins)} joins of three, one block; every bell is a mark; at most {max(deg.values())} joins at a course')
        st, X = s.result()
if __name__ == '__main__':
    last = int(sys.argv[1]) if len(sys.argv) > 1 else 40; t = time.time(); run(last, 0, True)
    for seed in range(1, 21): run(18, seed)
    print('20 other starts up to 18 bells: all fit.', round(time.time()-t, 1), 's')
