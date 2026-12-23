"""powers.py : the n-th power of the lift of a part end of every cycle type"""
from spin import *
from law import part_ends
for t, g in part_ends(7, False):
    M = lift_of(tuple(g)); n = np.lcm.reduce(t); print('+'.join(map(str, t)), 'n =', n, 'power', round((np.linalg.matrix_power(M, int(n)).trace() / 8).real), '| odd' if sum(x - 1 for x in t) % 2 else '| even')
