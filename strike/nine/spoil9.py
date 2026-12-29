"""spoil9.py FILE : plants mistakes in a good list of changes; the checker must refuse every one"""
import sys, os, tempfile
from concurrent.futures import ProcessPoolExecutor
from check9 import main
C = [int(x) for x in open(sys.argv[1]).read().split()] if len(sys.argv) > 1 else []
def spoil(k):
    c = list(C); i = 100003
    if k == 1: del c[i]
    if k == 2: c[i], c[i+1] = c[i+1], c[i]; 
    if k == 3: c[i] ^= 128
    if k == 4: c = c[:-1]+[c[-1] ^ 128]
    if k == 5: j = next(j for j in range(i, len(c)) if c[j] & 64); c[j] ^= 64
    if k == 6: c = c+c[:1]
    if k == 7:                                                         # a round block that is a true reversal of a piece: rows repeat or the end is wrong
        c[i:i+50] = c[i:i+50][::-1]
    if k == 8: c = [m if m != 1 else 5 for m in c]
    if k == 9:                                                         # 8 m 8 -> 8m m 8m: the same four rows in another order with the same ends, where m now comes one change too near to a swap six changes before
        near = lambda a, b: (a << 1 | a >> 1) & b
        j = next(j for j in range(i, len(c)-10) if c[j] == c[j+2] == 128 and not c[j+1] & 192 and near(c[j-5], c[j+1])); c[j] |= c[j+1]; c[j+2] |= c[j+1]
    return c
def run(k):
    f = tempfile.NamedTemporaryFile('w', delete=False, dir='.'); f.write(' '.join(map(str, spoil(k)))); f.close(); r = main(f.name, 6); os.unlink(f.name); return k, r
if __name__ == '__main__':
    with ProcessPoolExecutor(8) as e:
        for k, r in e.map(run, range(10)): print(k, r)
    print('and with D = 7 asked of the good one:', main(sys.argv[1], 7))
