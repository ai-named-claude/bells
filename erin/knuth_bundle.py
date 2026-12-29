"""knuth_bundle.py FOLDER OUT : FOLDER holds the unpacked bundle https://cs.stanford.edu/~knuth/programs/weak-erin.tgz . Rings each of its solution files (*.txt) from the place notation, counts the round
blocks and the symmetries, and writes the 840 starts as one line to OUT/NAME.starts . Then `classify KINDS OUT/*.starts` (programs/classify.cpp) names the kind; KINDS has one kind to a line, starts only:
    grep -v '^#' kinds60.txt | sed 's/[pb]\\b//g' > KINDS                                   By Claude, an AI, 29 December 2026."""
import sys, os, collections, itertools
SWAPS = {'3': (0, 3, 5), '1': (1, 3, 5), 'p': (0, 2, 4), 'b': (0, 2, 5)}                    # which neighbours change places
def go(r, c):
    r = list(r)
    for a in SWAPS[c]: r[a], r[a + 1] = r[a + 1], r[a]
    return ''.join(r)
def even(r): return sum(r[j] > r[i] for i in range(7) for j in range(i)) % 2 == 0
def back(s):                                                                                # the same six backwards, bells 1 and 2 exchanged to make it even again
    for x in '31313': s = go(s, x)
    return s.translate(str.maketrans('12', '21'))
EVEN = [''.join(g) for g in itertools.permutations('1234567') if even(g)]
folder, out = sys.argv[1:]; os.makedirs(out, exist_ok=True); files = sorted(f for f in os.listdir(folder) if f.endswith('.txt')); assert files
for f in files:
    blocks = []; cur = []
    for l in open(os.path.join(folder, f)):
        l = l.strip(); assert sorted(l) == list('1234567') and even(l), (f, l)
        if cur and l == cur[0]: blocks.append(cur); cur = []                                # a block ends with its first row again
        else: cur.append(l)
    assert not cur, f
    rows = []; bobs = 0; starts = []
    for c in blocks:
        for a, b in zip(c, c[1:] + c[:1]):                                                  # a six from its first row: five changes, then plain or bob must give b
            r = a; rows.append(r)
            for x in '31313': r = go(r, x); rows.append(r)
            call = [k for k in 'pb' if go(r, k) == b]; assert len(call) == 1, (f, a, b)
            bobs += call == ['b']; starts.append(a)
    assert len(starts) == 840 and len(rows) == len(set(rows)) == 5040, f
    S = set(starts); B = [back(s) for s in S]; T = [str.maketrans('1234567', g) for g in EVEN]
    sym = sum(all(s.translate(t) in S for s in S) for t in T); rev = sum(all(s.translate(t) in S for s in B) for t in T)
    sizes = ' '.join('%d*%d' % (n, l) for l, n in sorted(collections.Counter(map(len, blocks)).items()))
    print('%-26s %3d blocks %-40s %3d bobs, 5040 different rows, symmetries %d + %d backwards' % (f, len(blocks), sizes, bobs, sym, rev), flush=True)
    open(os.path.join(out, f[:-4] + '.starts'), 'w').write(' '.join(sorted(S)) + '\n')
