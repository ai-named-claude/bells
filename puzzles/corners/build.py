"""build.py : eight-corners.html from page.html, corners.py (all 28 cubes) and solids.json (solids.py; a choice of twelve for each of the two larger solids, from easy to hard). Every puzzle is counted once more: exactly one solution."""
import json, os
import corners as C, solids as Z
H = os.path.dirname(os.path.abspath(__file__)); out = []
def scaled(p, w, pad=26):
    x = [q[0] for q in p]; y = [q[1] for q in p]; f = (w - 2 * pad) / max(max(x) - min(x), max(y) - min(y)); W = (max(x) - min(x)) * f + 2 * pad; Hh = (max(y) - min(y)) * f + 2 * pad
    return [[round((a - min(x)) * f + pad, 1), round((b - min(y)) * f + pad, 1)] for a, b in p], round(W), round(Hh)
S = Z.Solid(*Z.cube()); assert [tuple(e) for e in S.E] == C.E
A = sorted({C.canon(v) for v in C.full if C.unique(v)} - {(1,) * 8}); assert len(A) == 28
Q = sorted(((S.grade(v), sum(x == 2 for x in v), v) for v in A)); p, w, h = scaled(S.p, 360)
for g, _, v in Q: assert len(S.count(list(v), 9)) == 1
out.append(dict(id='cube', name='Cube', e=S.E, p=p, w=w, h=h, puzzles=[dict(v=list(v), g=[]) for g, _, v in Q])); print('cube', [g for g, _, _ in Q])
raw = json.load(open(os.path.join(H, 'solids.json')))
for key, name, f, width in (('trunctet', 'Twelve corners', Z.trunctet, 460), ('dodeca', 'Twenty corners', Z.dodeca, 560)):
    S = Z.Solid(*f()); L = raw[key]; L.sort(key=lambda q: (q[0][0], len(q[3]) + .5 * sum(x > 0 for x in q[1]), q[0][1], q[1])); by = {}
    for q in L: by.setdefault(min(q[0][0], 3), []).append(q)
    want = {'trunctet': {0: 8, 1: 3, 2: 1}, 'dodeca': {0: 4, 1: 4, 2: 2, 3: 2}}[key]; pick = []
    for k, n in want.items(): c = [q for q in by.get(k, []) if len(q[3]) <= 9][:n * 3]; pick += sorted(c[::3][:n], key=lambda q: q[0][1])
    for g, v, sol, giv in pick: F = S.count(v, 9, {int(a): b for a, b in giv}); assert len(F) == 1 and list(F[0]) == list(sol)
    p, w, h = scaled(S.p, width); out.append(dict(id=key, name=name, e=S.E, p=p, w=w, h=h, puzzles=[dict(v=v, g=giv) for g, v, sol, giv in pick])); print(key, [(g, sum(x > 0 for x in v), len(giv)) for g, v, sol, giv in pick])
t = open(os.path.join(H, 'page.html')).read(); assert t.count('/*DATA*/') == 1
open(os.path.join(H, 'eight-corners.html'), 'w').write(t.replace('/*DATA*/', json.dumps(out, separators=(',', ':')))); print('puzzles', sum(len(s['puzzles']) for s in out))
