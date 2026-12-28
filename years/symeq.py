"""symeq.py PERMUTATION LOST FOLDER : may LOST sixes stay out of a set of rounds that stays the same when the bells are renamed by PERMUTATION (e.g. 2143657: 1 and 2, 3 and 4, 5 and 6 change names)?
Writes for each set of orbits that the two laws allow what fitq needs, asks it for the whole area (flows modulo 8 and modulo 3), and counts the answers. LOST 0 is the control: 'possible' where such sets exist."""
import sys, subprocess, os
from itertools import combinations
from stedman import *
from lost import quotient, span
from symlost import lawsum
h = tuple(int(x) - 1 for x in sys.argv[1]); lost = int(sys.argv[2]); D = f'{sys.argv[3]}/e{sys.argv[1]}.{lost}'
G = span([h])
if G is None: print(sys.argv[1], 'keeps some sixes in their places, and a set that stays the same would need them left out'); sys.exit()
g_ = len(G); rep, reps, O = quotient(G); no = {v: i for i, v in enumerate(reps)}; Q = [[no[rep[w]] for w in nx[v]] for v in reps]; SIXQ = [None] * len(reps)
for i, o in enumerate(O):
    for v in o: SIXQ[no[v]] = i
FULL = [sorted({six[num[tuple(p[x - 1] + 1 for x in S[o[0]][0]), S[o[0]][1]]] for p in G}) for o in O]; assert all(len(f) == g_ for f in FULL) and len(O) * g_ == 840
assert lost % g_ == 0; zero = ((), (0,) * 7); Z = [z for z in combinations(range(len(O)), lost // g_) if lawsum([x for i in z for x in FULL[i]]) == zero]
open(D + '.g', 'w').write('\n'.join(' '.join(map(str, [SIXQ[v]] + Q[v])) for v in range(len(reps))) + '\n'); open(D + '.r', 'w').write(' '.join(map(str, range(len(O)))) + '\n'); yes = 0; bad = 0
for z in Z:
    open(D + '.z', 'w').write(' '.join(map(str, z)) + '\n'); r = subprocess.run([os.environ.get('FITQ', '/ram/fitq'), D + '.g', D + '.r', D + '.z', '-1', '-1', '0', '5', '0.1', '2000'], capture_output=True, text=True)
    assert 'areas tried' in r.stderr and not r.stderr.startswith('0 '), r; yes += bool(r.stdout.strip())
print(sys.argv[1], 'order', g_, 'orbits', len(O), 'sixes out', lost, 'sets that the laws allow', len(Z), 'possible for the flows', yes)
