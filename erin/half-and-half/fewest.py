"""fewest.py PEAL [SECONDS] : keeps only which sixes are rung in which method, and asks for each half: with the same part ends, what is the fewest singles in a part, whatever the first rows of the sixes and the calls? The half has to be one round through all its parts.
Counted are the singles of every part but the last (there the last call is the other one). OPTIMAL is a proof, by the solver CP-SAT (pip install ortools). By Claude, an AI. CC0."""
import re, sys; from math import gcd; from gen import *; from ortools.sat.python import cp_model
def half(P, H, mine, secs):
    first = ('E', X0) if H == 'E' else (P.start, Y); use = [n for n in P.nodes if (n[0] == 'E') == (H == 'E') and P.cls(n[1]) in mine]; ix = {n: i for i, n in enumerate(use)}; m = cp_model.CpModel()
    on = {n: m.new_bool_var('') for n in use}; circuit = [(ix[n], ix[n], ~on[n]) for n in use]; of = {}; singles = []; turn = []; arcs = []
    for n in use:
        of.setdefault(P.cls(n[1]), []).append(on[n])
        for c, y, k in P.arcs(n, 'PBS'):
            if c in 'bs': y = first              # a small letter: the exchanged call at the end of the half; back to its first six, so that the half is a circuit
            if y not in ix: continue
            v = m.new_bool_var(''); circuit.append((ix[n], ix[y], v)); arcs.append((n, c, y, v)); turn.append(k * v)
            if c in 'Sb': singles.append(v)      # b: a bob in the last part, so a single in all the others
    for l in of.values(): m.add_exactly_one(l)
    m.add(on[first] == 1); m.add_circuit(circuit); q = m.new_int_var(0, 999, ''); r = m.new_int_var_from_domain(cp_model.Domain.from_values([x for x in range(P.n) if gcd(x, P.n) == 1]), ''); m.add(sum(turn) == P.n * q + r); m.minimize(sum(singles))
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = secs; s.parameters.num_workers = 4; res = s.solve(m)
    if res not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return s.status_name(res), None, None
    nx = {n: (c, y) for n, c, y, v in arcs if s.boolean_value(v)}; w = ''; a = first
    while not w or a != first: c, a = nx[a]; w += c
    return s.status_name(res), round(s.objective_value), round(s.best_objective_bound), w
if __name__ == '__main__':
    t = open(sys.argv[1]).read(); pe, st = re.search(r'\b([1-7]{7}) ([qs]) ', t).groups(); P = Parts(pe, st); print(sys.argv[1], P.n, 'parts in each half')
    for H, name, a in (('E', 'ERIN', ('E', X0)), ('S', 'STEDMAN', (st, Y))):
        w = re.search(name + r' ([PBS]+[bs])\b', t)[1]; mine = set()
        for c in w: mine.add(P.cls(a[1])); a = next(y for d, y, k in P.arcs(a, 'PBS') if d == c)
        assert len(mine) == len(w) == 420 // P.n; r = half(P, H, mine, float((sys.argv[2:] or [60])[0])); print(f'{name}: {sum(c in "Sb" for c in w)} singles in a part here; with these sixes {r[1]} found, at least {r[2]} needed, {r[0]}', r[3], flush=True)
