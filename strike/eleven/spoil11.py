"""spoil11.py FILE CHECKER : plants eight mistakes in a good list of changes (two bytes each); the checker (the compiled check11) must refuse every one. Needs 80 MB of disk for each in turn."""
import array, os, subprocess, sys
C = array.array('H', open(sys.argv[1], 'rb').read()); N = len(C); i = 10000003; near = lambda a, b: (a << 1 | a >> 1) & b
def spoil(k):
    c = C[:]
    if k == 1: del c[i]                                                                     # a change is missing
    if k == 2: j = next(j for j in range(i, N) if c[j] != c[j+1]); c[j], c[j+1] = c[j+1], c[j]
    if k == 3: c[i] ^= 1                                                                    # swap 1 too much or too few
    if k == 4: c[-1] ^= 1                                                                   # only the end is wrong
    if k == 5: j = next(j for j in range(i, N) if c[j] & 256); c[j] ^= 256                  # one of the joining swaps forgotten
    if k == 6: j = next(j for j in range(i, N) if c[j] & 4); c[j] |= 8                      # two swaps with a common place
    if k == 7: c[i:i+50] = c[i:i+50][::-1]
    if k == 8:                                                                              # 1 m 1 -> 1m m 1m: the same four rows in another order with the same ends, only m comes one change too near to a swap before
        j = next(j for j in range(i, N) if c[j] == c[j+2] == 1 and not c[j+1] & 3 and near(c[j-11], c[j+1])); c[j] |= c[j+1]; c[j+2] |= c[j+1]
    return c
for k in range(9):
    f = 'spoiled.bin'; open(f, 'wb').write(spoil(k).tobytes()); r = subprocess.run([os.path.abspath(sys.argv[2]), f, '11', '12'], capture_output=True, text=True).stdout.strip().split('\n'); os.unlink(f)
    print(k, 'as it is:' if k == 0 else 'mistake planted:', next((l for l in r if l.startswith('BAD')), r[-1]), '|', r[0][:140], flush=True)
