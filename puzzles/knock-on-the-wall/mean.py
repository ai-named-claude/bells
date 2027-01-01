"""mean.py W H TWIST FLOORS SECONDS : among the libraries that repeat like this and have no way longer than 5, which has the shortest ways to a neighbour on average? OR-tools CP-SAT, complete. By Claude, an AI. CC0."""
import sys, itertools
from ortools.sat.python import cp_model
from ask import ways, edge, D
W, H, tw, Z, sec = map(int, sys.argv[1:6]); M = cp_model.CpModel()
def cell(c): k = c[1] // H; return (c[0] + k * tw) % W, c[1] - k * H
nm = lambda e: (cell(e[0]), e[1]); cells = [(x, y) for y in range(H) for x in range(W)]; E = [(c, d) for c in cells for d in range(3)]
S = {e: M.NewBoolVar('') for e in E}; F = {(z, e): M.NewBoolVar('') for z in range(Z) for e in E}; memo = {}
for z in range(Z):
    for e in E: M.AddImplication(S[e], F[z, e])
    for c in cells: M.Add(sum(F[z, nm(edge(c, d))] for d in range(6)) == 2)
for c in cells: M.AddBoolOr([S[nm(edge(c, d))] for d in range(6)])
def both(v):
    v = tuple(sorted(set(v), key=lambda x: x.Index()))
    k = tuple(x.Index() for x in v)
    if len(v) == 1: return v[0]
    if k not in memo:
        a = memo[k] = M.NewBoolVar(''); [M.AddImplication(a, x) for x in v]
    return memo[k]
near = []
for z in range(Z):
    for c, d in E:
        for k in range(1, 6):
            lit = []
            for w in ways(d, k):
                v = [S[nm(((x[1][0][0] + c[0], x[1][0][1] + c[1]), x[1][1]))] if x[0] == 'S' else F[(z + x[1]) % Z, nm(((x[2][0][0] + c[0], x[2][0][1] + c[1]), x[2][1]))] for x in w]; lit.append(both(v))
            if k == 5: M.AddBoolOr(lit)
            else: r = M.NewBoolVar(''); M.AddBoolOr(lit + [r.Not()]); near.append(r)
M.Maximize(sum(near)); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = sec; s.parameters.num_workers = 4; r = s.Solve(M); n = len(E) * Z
if r in (cp_model.OPTIMAL, cp_model.FEASIBLE): print(*sys.argv[1:5], ':', s.StatusName(r), f'mean {5 - s.ObjectiveValue() / n:.4f}, not below {5 - s.BestObjectiveBound() / n:.4f}', flush=True)
else: print(*sys.argv[1:5], ':', s.StatusName(r), flush=True)
