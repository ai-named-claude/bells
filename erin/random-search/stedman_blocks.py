"""stedman_blocks.py FILE [PEALS_OUT] : takes weak solutions of Stedman Triples from gpu_stedman.py (840 starts in a line), finds the calls, counts round blocks, and turns Q-sets (rings with three starts and three successors) to get one block.
A Q-set turn is a 3-cycle, so the parity of the number of blocks is fixed; only odd ones can become a peal. PEALS_OUT: one file per peal for peal_check.py ("start call" in a line)."""
import collections, itertools, os, random, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gpu_stedman as g
rows, cl, six, ring, *_ = g.tables('none'); ID = {r: i for i, r in enumerate(rows)}


def blocks(nx):
    seen, sizes = set(), []
    for s in nx:
        if s in seen: continue
        k = 0
        while s not in seen: seen.add(s); s = nx[s]; k += 1
        sizes.append(k)
    return sizes


def work(line):
    u = {ID[x] for x in line.split()}; nx, q, prof = {}, [], collections.Counter()
    if len(u) != 840 or any(sum(x in u for x in k) != 1 for k in six): return None
    for t in ring:
        o, i = [j for j in range(3) if t[j] in u], [j for j in range(3) if t[3 + j] in u]
        w = [c for c in itertools.product((0, 1), repeat=len(o)) if sorted((x - y) % 3 for x, y in zip(o, c)) == i]       # calls that lead the starts to the successors
        if not w: return None
        if len(o) == 3: q.append(t); prof['Q'] += 1
        else: prof[len(o), sum(w[0])] += 1
        for x, y in zip(o, w[0]): nx[t[x]] = t[3 + (x - y) % 3]
    n = len(blocks(nx)); best, start = n, n
    if n % 2 and q:                                                                      # odd: turn Q-sets at random, keep what does not make more blocks
        rg = random.Random(line)
        for tries in range(2 + 3 * len(q)):
            t = rg.choice(q); old = [nx[x] for x in t[:3]]; b = nx[t[0]] == t[3]
            for j in range(3): nx[t[j]] = t[3 + (j - b) % 3]
            m = len(blocks(nx))
            if m <= best: best = m
            else:
                for x, y in zip(t[:3], old): nx[x] = y
            if best == 1: break
    peal = None
    if best == 1:
        s = min(nx); peal = []
        for _ in range(840): peal.append((rows[s], 'p' if g_plain[s] == nx[s] else 'b')); s = nx[s]
    return n, best, len(q), sum(k[1] * v for k, v in prof.items() if k != 'Q'), peal


g_plain = [0] * 5040
for t in ring:
    for j in range(3): g_plain[t[j]] = t[3 + j]
if __name__ == '__main__':
    L = sorted({' '.join(sorted(l.split())) for l in open(sys.argv[1])}); print('different solutions', len(L)); random.Random(1).shuffle(L); L = L[:int(os.environ.get('MAX', 4000))]
    with ProcessPoolExecutor(12) as ex: R = list(ex.map(work, L, chunksize=20))
    print('checked', len(L), 'wrong', sum(r is None for r in R)); R = [r for r in R if r]
    print('blocks as found:', sorted(collections.Counter(r[0] for r in R).items())); print('Q-sets:', sorted(collections.Counter(r[2] for r in R).items()))
    print('odd ones, fewest blocks after turning Q-sets:', sorted(collections.Counter(r[1] for r in R if r[0] % 2).items()))
    P = [r[4] for r in R if r[4]]; print('peals', len(P), 'bobs', sorted(collections.Counter(sum(c == 'b' for _, c in p) for p in P).items()))
    for n, p in enumerate(P[:200] if len(sys.argv) > 2 else []): open('%s.%03d' % (sys.argv[2], n), 'w').write('\n'.join(' '.join(x) for x in p) + '\n')
