"""shares_stedman.py SECONDS_TOTAL SECONDS_EACH GROUPS OUTDIR SEED [SPLIT] : attempt 11, second way. Like chance_stedman.py, but what is drawn at random is not the weights: it is the wanted mixture of the seven allowed ring patterns
(any mixture that adds up to 840 sixes on 1680 rings; nothing about the known peals goes in), and tune.py finds weights that make the random state look like that. Mixtures that brought sets are varied again in SPLIT (default 0.5) of the cases.
OUTDIR/log, OUTDIR/odd, OUTDIR/peal.NNN as in chance_stedman.py."""
import collections, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import gpu, tune
import stedman_blocks as sb


def draw(rg):
    while True:                                                                         # rings with 3, 2, 1 starts: any way to place 840 starts, then plain, bob, mixed by chance
        q = rg.choice((0, 1)) * 280 * rg.random() ** 3; d = (840 - 3 * q) / 2 * rg.random() ** 1.5; s = 840 - 3 * q - 2 * d; e = 1680 - q - d - s
        if e < 0: continue
        a = rg.random(); u = sorted((rg.random(), rg.random())); return [e, s * a, s * (1 - a), d * u[0], d * (1 - u[1]), d * (u[1] - u[0]), q]


def vary(p, rg):
    import math
    x = [max(v, 1) * math.exp(rg.gauss(0, .35)) for v in p[1:]]; f = 840 / (x[0] + x[1] + 2 * (x[2] + x[3] + x[4]) + 3 * x[5]); x = [v * f for v in x]; return [1680 - sum(x)] + x


def main():
    total, each, groups, out, seed = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]); split = float(sys.argv[6]) if len(sys.argv) > 6 else .5; os.makedirs(out, exist_ok=True)
    rg = random.Random(seed); pool = ProcessPoolExecutor(8); t = tune.Tuner('none', groups); t0 = time.time(); good = []; count = collections.Counter(); n = 0

    def sort(n, p, f, head):
        L = []
        if os.path.exists(f): L = sorted({' '.join(sorted(l.split())) for l in open(f)}); os.remove(f)
        random.Random(n).shuffle(L); L = L[:1200]; R = [(l, r) for l, r in zip(L, pool.map(sb.work, L, chunksize=25)) if r]; odd = [(l, r) for l, r in R if r[0] % 2]
        for l, r in odd:
            open(out + '/odd', 'a').write(f'{r[0]} {r[1]} {r[2]} {r[3]} {l}\n')
            if r[4]: count['peals'] += 1; open(f"{out}/peal.{count['peals']:03d}", 'w').write('\n'.join(' '.join(x) for x in r[4]) + '\n')
        count['sets'] += len(R); count['odd'] += len(odd); count['mixtures with sets'] += bool(R); count['mixtures with odd ones'] += bool(odd)
        if R: good.append((p, 1 + 20 * len(odd) / len(R) + (30 / min(r[1] for _, r in odd) if odd else 0)))
        line = f"{head} | sets {len(R)} blocks {min((r[0] for _, r in R), default='-')} | odd {len(odd)} as found {min((r[0] for _, r in odd), default='-')} turned {min((r[1] for _, r in odd), default='-')} | peals {count['peals']}"
        print(line, flush=True); open(out + '/log', 'a').write(line + '\n')

    with ThreadPoolExecutor(1) as ex:
        while time.time() - t0 < total:
            stop = gpu.halt()
            if stop: print('stopped:', stop); break
            n += 1; new = not good or rg.random() > split; p = draw(rg) if new else vary(rg.choices(good, [w for _, w in good])[0][0], rg); f = f'{out}/z{n:04d}'
            T, (d, w, sh, bad) = t.tune(p, rg.uniform(2.1, 2.8), 7); moves, hits = t.search(T, each, f, 8, .8, 1.15, 1200)
            ex.submit(sort, n, p, f, f"{time.strftime('%H:%M')} {n}{'' if new else '+'} mixture {' '.join('%d' % x for x in p)} (off by {d:.2f}) W {' '.join(map(str, list(w.values())[:7]))} | {' '.join(map(str, hits))} | {moves:.1e}")
    print('mixtures', n, dict(count)); pool.shutdown()


if __name__ == '__main__': main()
