#!/usr/bin/env python3
"""The same count as times.py (rule "wait"), by the lengths of the intervals d1, d2, ... between two moments.
Candle i goes out at the end of interval i and burns one hour in all:  sum over j<=i of e_ij d_j = 1,  e_ij in {0,1,2}, e_ii in {1,2}.
So d_i = (1 - x) / (1 or 2) with x < 1 any sum of earlier intervals, each taken 0, 1 or 2 times. X = the set of these x is all one must
remember of the past, and beside it the set of the sums d1 + ... + di.   intervals.py N"""
import sys, time
def bits(x):
    while x: b = x & -x; yield b.bit_length() - 1; x ^= b
def count(n):
    U = 1 << n; mask = (1 << U) - 1                    # unit 1/2^n hour; X as a number whose bit x says that x can be had, x < 1 hour
    level = {1: 1}; T = 0; sizes = []
    for i in range(1, n + 1):
        nxt = {}
        for X, S in level.items():
            D = set()
            for x in bits(X): D.add(U - x); D.add((U - x) // 2)
            for d in D:
                s = S << d; T |= s
                if i < n:
                    Y = (X | X << d | X << 2 * d) & mask
                    nxt[Y] = nxt.get(Y, 0) | s
        level = nxt; sizes.append(len(level))
    return T, sizes
if __name__ == '__main__':
    for n in range(1, int(sys.argv[1]) + 1):
        t0 = time.time(); T, z = count(n); U = 1 << n
        gap = next(m for m in range(U, n * U + 2) if not T >> m & 1)
        print(n, bin(T).count('1'), f'first gap after the hour {gap}/{U}', 'sets', z, '%.1f s' % (time.time() - t0), flush=True)
