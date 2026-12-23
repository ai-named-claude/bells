"""chance_stedman.py SECONDS_TOTAL SECONDS_EACH GROUPS OUTDIR SEED : attempt 11, a control. Looks for a bobs-only peal of Stedman Triples from chance alone: no symmetry, no known set.
Random weights for the seven allowed patterns; those that brought odd sets (or sets with few blocks) are varied again. Every set is checked, odd ones get their Q-sets turned (stedman_blocks.work).
OUTDIR/log: one line for each weighting. OUTDIR/odd: the odd sets. OUTDIR/peal.NNN: peals for peal_check.py. Stops when the machine is busy or paused."""
import array, collections, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import stedman_blocks as sb
import gpu, tune
START = [(0, 2, 1, 2, 2, 2, 0), (1, 2, 2, 2, 1, 2, 0), (0, 2, 2, 2, 2, 2, 2)]                # weights of the first exploration that brought few blocks or an odd set; B = 5, T about 1.9
SD = (.25, .5, .5, .7, .7, .7, .8)


def main():
    total, each, groups, out, seed = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]); os.makedirs(out, exist_ok=True)
    rg = random.Random(seed); pool = ProcessPoolExecutor(10); t = tune.Tuner('none', groups); t0 = time.time(); good = [([x / 1.9 for x in w], 1.0) for w in START]; count = collections.Counter(); n = 0

    def sort(n, h, f, head):
        L = []
        if os.path.exists(f): L = sorted({' '.join(sorted(l.split())) for l in open(f)}); os.remove(f)
        rg2 = random.Random(n); rg2.shuffle(L); L = L[:1500]; R = [(l, r) for l, r in zip(L, pool.map(sb.work, L, chunksize=25)) if r]; odd = [(l, r) for l, r in R if r[0] % 2]
        for l, r in odd:
            open(out + '/odd', 'a').write(f'{r[0]} {r[1]} {r[2]} {r[3]} {l}\n')                  # blocks as found, after turning, Q-sets, bobs outside them
            if r[4]: count['peals'] += 1; open(f"{out}/peal.{count['peals']:03d}", 'w').write('\n'.join(' '.join(x) for x in r[4]) + '\n')
        count['sets'] += len(R); count['odd'] += len(odd)
        if R: good.append((h, .02 + min(r[0] for _, r in R) ** -1 + 30 * len(odd) / len(R) + (3 / min(r[1] for _, r in odd) if odd else 0)))
        line = f"{head} | sets {len(R)} blocks {min((r[0] for _, r in R), default='-')} | odd {len(odd)} as found {min((r[0] for _, r in odd), default='-')} turned {min((r[1] for _, r in odd), default='-')} | peals {count['peals']}"
        print(line, flush=True); open(out + '/log', 'a').write(line + '\n')

    with ThreadPoolExecutor(1) as ex:
        while time.time() - t0 < total:
            stop = gpu.halt()
            if stop: print('stopped:', stop); break
            n += 1; old = rg.choices(good, [w for _, w in good])[0][0] if rg.random() < .8 else good[rg.randrange(3)][0]; h = [v + rg.gauss(0, s * rg.choice((.3, .6, 1))) for v, s in zip(old, SD)]
            m = min(h); h = [v - m for v in h]; T = t.B / rg.uniform(2.3, 2.9); w = t.weights(h, T); t.c.build(w); t.c.renew(array.array('I', [0xFFFFFFFF]) * (32 * groups)); f = f'{out}/z{n:04d}'
            moves, hits = t.search(T, each, f, 8, .72, 1.2, 1500); ex.submit(sort, n, h, f, f"{time.strftime('%H:%M')} {n} W {' '.join(map(str, list(w.values())[:7]))} T {T:.2f} | {' '.join(map(str, hits))} | {moves:.1e}")
    print('weightings', n, dict(count)); pool.shutdown()


if __name__ == '__main__': main()
