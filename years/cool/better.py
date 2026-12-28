#!/usr/bin/env python3
"""better.py SYSTEM FOLDER WORKERS SECONDS LOW HIGH : touches with fewer singles and bobs for all lengths from LOW to HIGH, with weave.cpp (compiled as FOLDER/weave).
FOLDER/best.lines: the best touch of every length so far (one line each, see ../ring.py); it is read at the start and written again after every run. Each worker picks the length with the worst touch among 400 (each try without much gain makes it count less), starts from touches
of about that length with rounds in the same place, and weaves for 45 seconds (150 above 4900). Every new touch is rung (../ring.py) before it counts. Score: bobs + 10 x singles"""
import sys, os, random, subprocess, threading, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..')); import ring
from toset_fun import Sets
sysf, D, P, sec, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); T = Sets(sysf); best = {}; lock = threading.Lock(); t0 = time.time(); stat = {}; tried = {}
score = lambda c: c.count('b') + 10 * c.count('s')
def true(w): rows, used = ring.ring(int(w[0]), w[1] == '1', int(w[2]), w[3]); return len(rows) == len(set(rows)) == int(w[0]) and rows[-1] == '1234567' and used == len(w[3])
def add(l):
    w = l.split()
    if len(w) != 4 or not w[0].isdigit(): return 0
    n = int(w[0]); s = score(w[3])
    if n in best and best[n][0] <= s: return 0
    assert true(w), l[:60]
    with lock:
        if n in best and best[n][0] <= s: return 0
        gain = best[n][0] - s if n in best else 9999; tried[n] = 0 if gain > 300 else tried.get(n, 0); best[n] = (s, l.strip())
    return gain
def save():
    with lock: L = [best[n][1] for n in sorted(best)]
    f = f'{D}/best.lines'; g = f'{f}.{threading.get_ident()}'; open(g, 'w').write('\n'.join(L) + '\n'); os.replace(g, f)
def work(i):
    rnd = random.Random(i * 7919 + int(t0)); k = 0
    while time.time() - t0 < sec:
        k += 1; tag = f'{D}/w{i}'; keys = [n for n in best if lo <= n <= hi]; n0 = max(rnd.sample(keys, min(400, len(keys))), key=lambda n: (best[n][0] - n * .1) * .6 ** tried.get(n, 0)); tried[n0] = tried.get(n0, 0) + 1
        w0 = T.way(best[n0][1]); near = [n for n in best if abs(n - n0) <= 72 and n >= lo - 60]; same = [n for n in near if T.way(best[n][1]) == w0]; pin = rnd.random() < .5 or n0 > 4940; src = sorted(same if pin else near, key=lambda n: best[n][0] + 4 * abs(n - n0) + rnd.random() * 60)[:12]
        fix = n0 > 4600 and rnd.random() < (.8 if n0 > 4900 else .4)                    # near the full length the sixes that stay out must obey the two laws: keep just these, and walk the others in another way
        if fix: src = [n0]
        if not src: continue
        open(tag + '.start', 'w').write('\n'.join(T.line(best[n][1]) for n in src) + '\n'); env = {'PATH': os.environ['PATH'], 'OUT': str(T.out(best[n0][1])), 'PRICE': str(rnd.choice((1, 2, 3)) if n0 < 4900 else rnd.choice((2, 4, 7)))}
        if pin or fix: env['HOME6'] = str(w0)
        if fix: env['STAY'] = T.stay(best[n0][1])
        A, B, L = rnd.choice(((6, .2, 5), (6, .4, 5), (6, .4, 7), (8, .5, 5), (8, .4, 7), (6, .8, 5), (5, .3, 5), (10, .6, 6))); top = rnd.choice((2.0, 2.3, 2.6)) + .4 * fix; low = rnd.choice((.8, 1.0))
        if fix or rnd.random() < .3: (A, B, L), low, top = rnd.choice(((3, .2, 6), (3, .3, 6), (4, .3, 8), (2, .15, 6))), rnd.choice((.5, .7)), rnd.choice((2.0, 2.3, 2.6))      # cheap singles, dear rounds and loose ends: best by far for the long ones
        ts = [f'{low + (top - low) * j / 8:.2f}' for j in range(9)]
        if os.path.exists(tag + '.out'): open(tag + '.out', 'w').close()
        r = subprocess.run([f'{D}/weave', sysf, tag + '.out', str(rnd.randrange(10**9)), '45' if n0 < 4900 else '150', '400', '10', str(A), str(B), str(L), '1000', '5039', tag + '.start'] + ts, env=env, capture_output=True, text=True); g = [add(l) for l in open(tag + '.out')] if os.path.exists(tag + '.out') else []
        if 'books right' not in r.stderr: print(i, 'weave said:', r.stderr[-200:], flush=True)
        z = stat.setdefault((A, B, L), [0, 0, 0]); z[0] += 1; z[1] += sum(x > 0 for x in g); z[2] += sum(min(x, 3000) for x in g)
        if any(g): save()
for a in sorted(x for x in os.listdir(D) if x.endswith('.lines')):
    for l in open(f'{D}/{a}'): add(l)
def tell():
    v = [(best[n][1].split()[3].count('s'), best[n][0]) for n in best if lo <= n <= hi]; s = sorted(x for x, _ in v); print(f'{time.time() - t0:.0f} s: lengths {len(v)}, singles: half have at most {s[len(s) // 2]}, 90 % at most {s[len(s) * 9 // 10]}, worst {s[-1]}; mean score {sum(y for _, y in v) / len(v):.0f}', flush=True)
save(); tell(); th = [threading.Thread(target=work, args=(i,)) for i in range(P)]
for t in th: t.start()
while any(t.is_alive() for t in th):
    time.sleep(20)
    if int((time.time() - t0) / 20) % 9 == 0: tell()
tell(); save(); print('settings: (singles, bobs, rounds): runs, better touches, gain', {str(k): v for k, v in sorted(stat.items())})
