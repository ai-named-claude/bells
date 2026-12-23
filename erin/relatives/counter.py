"""counter.py : why 'one left or two right' has no round through all towns. Each of the six families of roads (five-fold symmetry) gets a number 0, 1, 2. Claim: at a stop, look at the number of the road on your right. Going to the next stop, by L or by RR, it goes up by 1 (modulo 3)
if the next stop is one of the ten middle towns b, c, and stays the same if it is an outer or inner town a, d. Ten middle towns: a full round goes up by 10, which is not 0 modulo 3. Tried here on all 60 states and both moves; prints all numberings that work, for all sixteen games."""
import itertools
from graphcheck import N, move, turn
from weak import STATES
def family(x, y):
    x, y = sorted((x, y)); f = x[0] + y[0]
    return f if f != 'bc' else 'bc' if x[1] == y[1] else 'cb'                              # b_i-c_i and b_i-c_(i-1)
FAM = ('aa', 'ab', 'bc', 'cb', 'cd', 'dd')
def right(s): return family(s[1], turn(*s)[1])
def works(w, p, b, v): return all((w[right(y)] - w[right(s)] - v[y[1][0]]) % 3 == 0 for s in STATES for y in (move(s, p), move(s, b)))
if __name__ == '__main__':
    v = dict(a=0, b=1, c=1, d=0)
    for i in range(1, 5):
        for j in range(1, 5):
            ok = [w for w in itertools.product(range(3), repeat=6) if w[0] == 0 and works(dict(zip(FAM, w)), 'L' * i, 'R' * j, v)]
            if ok: print(f'L{i} R{j}', [dict(zip(FAM, w)) for w in ok])
