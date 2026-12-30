"""cuts.py SOLVER GENERATOR : can all sixes of a part of Erin Triples be ONE round block with plains and singles only? SOLVER: kissat or cadical, GENERATOR: the part end, e.g. 2345671 for seven parts, 2345167 1234576 for ten. First rows and calls as a problem for a SAT solver;
as long as the answer has several rounds, each round gets the demand that some call leads out of its sixes, and the solver is asked again. "no" is then a proof up to the solver. CALLS=PSB allows bobs as well. KNOWN=calls checks the demands against a known extent. By Claude, an AI, 30 December 2026. CC0."""
import sys, os, subprocess, time, itertools
from starts import ch, CALL, part, power
gens = sys.argv[2:]; G = {'1234567'}
while True:
    H = G | {''.join(g[int(c) - 1] for c in h) for g in gens for h in G}
    if H == G: break
    G = H
low = {}
def norm(r):
    if r not in low: low[r] = min(''.join(g[int(c) - 1] for c in r) for g in G)
    return low[r]
calls = os.environ.get('CALLS', 'PS'); R = sorted({norm(''.join(p)) for p in itertools.permutations('1234567')}); num = {r: i + 1 for i, r in enumerate(R)}; top = len(R); C = []; six = {}; k = 0
for r in R:
    if r in six: continue
    z = [r]
    for x in '31313': z.append(norm(ch(z[-1], x)))
    assert len(set(z)) == 6
    for a in z: six[a] = k
    k += 1; C.append([num[a] for a in z]); C += [[-num[a], -num[b]] for a, b in itertools.combinations(z, 2)]
out = {r: [] for r in R}; inn = {r: [] for r in R}; arc = {}
for r in R:
    for c in calls:
        x = r
        for q in ('3', '1', '3', '1', '3', CALL[c]): x = ch(x, q)
        t = norm(x); top += 1; arc[top] = (r, t, c); out[r].append(top); inn[t].append(top)
for r in R:
    for L in (out[r], inn[r]): C.append([-num[r]] + L); C += [[-a, num[r]] for a in L]; C += [[-a, -b] for a, b in itertools.combinations(L, 2)]
print(len(G), 'parts,', k, 'sixes in one,', len(R), 'starts,', len(C), 'clauses', flush=True); f = f'/tmp/cuts{os.getpid()}.cnf'; T = time.time(); cuts = 0; seen = set()
for go in range(1, 100000):
    if go == 2 and os.environ.get('KNOWN'):                                                   # test: a known extent has to keep every demand, a spoilt one must not
        w = os.environ['KNOWN']; n = 0
        for i in range(len(w)):                                                                # its rounds of calls may start anywhere
            r = '1234567'; on = set()
            for q in (w[i:] + w[:i]):
                x = norm(r); t = part(q, r); on |= {num[x], next(b for b in out[x] if arc[b][2] == q)}; r = t
            n += all(any((l > 0) == (abs(l) in on) for l in c) for c in C)
        print('starts of the known one that keep all', len(C), 'demands, cuts among them', cuts, ':', n); break
    with open(f, 'w') as h: h.write(f'p cnf {top} {len(C)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in C))
    o = subprocess.run([sys.argv[1], '-q', f], capture_output=True, text=True)
    if o.returncode == 20: print(f'no: after {go} questions and {cuts} cuts, {time.time() - T:.0f} s'); break
    assert o.returncode == 10, o.stderr
    on = {int(x) for l in o.stdout.split('\n') if l.startswith('v') for x in l.split()[1:]}; nx = {arc[a][0]: (arc[a][1], arc[a][2]) for a in arc if a in on}; assert len(nx) == k
    left = set(nx); rounds = []
    while left:
        a = min(left); w = []; s = ''
        while a in left: left.discard(a); w.append(a); s += nx[a][1]; a = nx[a][0]
        assert a == w[0]; rounds.append((w, s))
    if len(rounds) == 1: print(f'yes: after {go} questions, {time.time() - T:.0f} s; part end', part(rounds[0][1]), 'EXTENT', rounds[0][1]); break
    for w, s in rounds:
        U = frozenset(six[a] for a in w); assert U not in seen; seen.add(U)
        C.append([a for a in arc if six[arc[a][0]] in U and six[arc[a][1]] not in U]); cuts += 1
    if go % 20 == 1: print(go, 'questions,', len(rounds), f'rounds, {cuts} cuts, {time.time() - T:.0f} s', flush=True)
