#!/usr/bin/env python3
"""ear.py : can the game be won by sound alone? Records some rings from the page itself and gives a listener only the recording, the number of bells and the player's own order. It knows how high each bell is, nothing else.
Says for every place one bell or two, and which the other one is; then compares with what was hidden. Also: is one bell as loud as two?"""
import math, os, random, struct, subprocess, sys, time, wave; T0 = time.time()
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; T = sys.argv[1] if len(sys.argv) > 1 else H + 'recordings'; os.makedirs(T, exist_ok=True); rnd = random.Random(1230)
def record(k):
    n = 4 + k % 4; mine, hid = rnd_orders[k]; f = f'{T}/r{k}.wav'
    s = f"document.querySelector('[name=many][value=\"{n}\"]').click(); hidden=[{','.join(hid)}]; mine=[{','.join(mine)}]; draw(); document.getElementById('ring').click();"
    out = subprocess.run([sys.executable, H + 'tests/listen.py', H + 'index.html', s, str(n * .72 + 1), f], capture_output=True, text=True).stdout.strip(); return n, mine, hid, f, out
def listen(f, n, mine):                                       # the listener: strengths of the n known pitches in each half second
    w = wave.open(f); r = w.getframerate(); x = struct.unpack(f'<{w.getnframes() * 2}h', w.readframes(w.getnframes()))[::2]; step = int(.72 * r); said = []; loud = []
    for i in range(n):
        a = i * step + int(.02 * r); y = x[a:a + int(.5 * r)]; m = len(y); power = {}
        for b in range(1, n + 1):
            c = 2 * math.cos(2 * math.pi * 370 * 2 ** ([11, 9, 7, 5, 4, 2, 0][7 - n + b - 1] / 12) / r); p = q = 0.
            for k, v in enumerate(y): p, q = v * (.5 - .5 * math.cos(2 * math.pi * k / m)) + c * p - q, p
            power[b] = p * p + q * q - c * p * q
        top = max(power.values()); heard = {b for b in power if power[b] > .1 * top}; other = heard - {int(mine[i])}; loud.append((len(heard), 10 * math.log10(sum(v * v for v in y) / m)))
        said.append(str(min(other)) if len(other) == 1 and int(mine[i]) in heard else mine[i] if not other else '?')
    return ''.join(said), loud
rnd_orders = []
for k in range(12):
    n = 4 + k % 4; a = rnd.sample('1234567'[:n], n); b = rnd.sample('1234567'[:n], n)
    if k % 3 == 0: b = a[:]; b[0], b[1] = b[1], b[0]          # mostly right
    rnd_orders.append((''.join(a), ''.join(b)))
with ThreadPoolExecutor(12) as ex: recs = list(ex.map(record, range(12)))
from concurrent.futures import ProcessPoolExecutor; from multiprocessing import get_context; print(f'recorded after {time.time() - T0:.0f} s')
with ProcessPoolExecutor(12, get_context('fork')) as ex: heard = list(ex.map(listen, [r[3] for r in recs], [r[0] for r in recs], [r[1] for r in recs]))
good = 0; L = {1: [], 2: []}
for (n, mine, hid, f, out), (said, loud) in zip(recs, heard):
    good += said == hid; print('right' if said == hid else 'WRONG', 'mine', mine, 'hidden', hid, 'heard', said, '|', out)
    for k, d in loud: L.setdefault(k, []).append(d)
print(good, 'of', len(recs)); print({k: f'{len(v)} places, {min(v):.1f} to {max(v):.1f} dB, mean {sum(v) / len(v):.1f}' for k, v in L.items() if v}); sys.exit(good != len(recs))
