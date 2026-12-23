"""wide.py MAP SECONDS_TOTAL SECONDS_EACH GROUPS OUTDIR SEED [SPREAD] : like explore.py, with weights drawn from a wider range, and without starting the card anew each time.
The weights are drawn as natural units h (a normal number for each of the seven allowed patterns; middle and width as in the calibration with the 60 kinds, times SPREAD, default 1.1), a constant and a price for each start taken out (they change nothing), strength of the punishment 1.9 to 2.5 (eight temperatures; the calibration had nearly all its hits there).
OUTDIR/log: weights, hits per temperature, kinds. OUTDIR/news: anything that is not one of the 60 kinds. OUTDIR/finds: up to 200 solutions of each weighting. Needs the compiled sortkinds and the 60 solutions, one in a line, as kinds.txt."""
import os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import gpu, tune
path, total, each, groups, out, seed = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5], int(sys.argv[6]); spread = float(sys.argv[7]) if len(sys.argv) > 7 else 1.1
rg = random.Random(seed); os.makedirs(out, exist_ok=True); t = tune.Tuner(path, groups); t0 = time.time(); REF = (.26, .24, .26, .06, .08, .07, .03); ST = tune.STARTS; MEAN, SD = (.06, -.03, -.11, .35, .1, -.11, -.07), (.25, .48, .35, .9, 1.15, .8, 1.8); seen = {}; inw = {}
NOVEL = float(os.environ.get('NOVEL', 0)); good = []                                   # NOVEL: this share of the settings is a small change of an earlier one that brought rare kinds
if NOVEL and os.path.exists('novel.txt'):                                              # lines: weights, T, kinds (from earlier runs)
    for l in open('novel.txt'): x = l.split('|'); good.append(([float(v) for v in x[0].split()], {int(k) for k in x[1].split()}))



def kinds(n, head, f, h=None):
    k = '-'
    if os.path.exists(f):
        L = open(f).read().split('\n')[:-1]
        if L:
            random.Random(n).shuffle(L); L = L[:200]; open(f, 'w').write('\n'.join(L) + '\n')
            s = subprocess.run(['./sortkinds', 'kinds.txt', '6', f + '.new', f], capture_output=True, text=True).stdout
            K = {int(a): int(b) for a, b in re.findall(r'^kind (\d+): (\d+)', s, re.M)}; k = ' '.join(f'{a}:{b}' for a, b in K.items()) or 'NO ANSWER ' + s[-100:]
            for a, b in K.items(): seen[a] = seen.get(a, 0) + b; inw[a] = inw.get(a, 0) + 1
            if h and K: good.append((h, set(K)))
            if 'NEW' in s: k = 'NEW ' + k; open(out + '/news', 'a').write(head + '\n' + s + open(f + '.new').read() + '\n')
            open(out + '/finds', 'a').write('\n'.join(L) + '\n')
        for x in (f, f + '.new'):
            if os.path.exists(x): os.remove(x)
    print(head + ' | ' + k, flush=True); open(out + '/log', 'a').write(head + ' | ' + k + '\n')


n = 0
with ThreadPoolExecutor(1) as ex:
    while time.time() - t0 < total:
        stop = gpu.halt()
        if stop: print('stopped:', stop); break
        n += 1; mu = 2.2; h = [rg.gauss(m, spread * v) for m, v in zip(MEAN, SD)]; old = None
        if good and rg.random() < NOVEL:
            many = {}
            for _, K in list(good):
                for q in K: many[q] = many.get(q, 0) + 1
            G = list(good); old, K = rg.choices(G, [max(1 / many[q] for q in K) for _, K in G])[0]; h = [v + rg.gauss(0, .35 * w) for v, w in zip(old, SD)]
        s = sum(REF); k = sum(a * b for a, b in zip(REF, ST)) / s; m = sum(a * b for a, b in zip(REF, h)) / s
        a = sum(q * v * (y - k) for q, v, y in zip(REF, h, ST)) / sum(q * (y - k) ** 2 for q, y in zip(REF, ST)); h = [v - m - a * (y - k) for v, y in zip(h, ST)]
        T = t.B / mu; w = t.weights(h, T); t.c.build(w); t.c.heat([T]); t.c.renew(__import__('array').array('I', [0xFFFFFFFF]) * (32 * groups)); f = f'{out}/z{n:04d}'
        moves, hits = t.search(T, each, f, 8, .88, 1.16, 3000)
        ex.submit(kinds, n, f"{time.strftime('%H:%M')} {n}{'+' if old else ''} W {' '.join(map(str, w.values()))} T {T:.2f} | {' '.join(map(str, hits))} | {moves:.1e}", f, h)
print('weightings', n, 'kinds', len(seen), '| kind:solutions/weightings', ' '.join(f'{k}:{seen[k]}/{inw[k]}' for k in sorted(seen)))
