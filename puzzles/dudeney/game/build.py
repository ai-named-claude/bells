"""build.py : halfpennies.html from page.html. The two arrangements come from fourteen.py (exact fractions) and from Dudeney's thirteen, whose places are exact in square roots; both are checked here."""
import os, sys, json, contextlib, io
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
with contextlib.redirect_stdout(io.StringIO()): import fourteen
r = 3**.5
S13 = [(2+r, 1), (2, 2), (2-r, 1), (4-r, 1), (4, 2), (3, 2-r), (1, 2-r), (0, 2), (0, 0), (1, r), (3, r), (4, 0), (2, 0)]
S14 = [(float(x), float(y)) for x, y in fourteen.P]
d = lambda a, b: ((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
for S, n in ((S13, 13), (S14, 14)):
    assert len(S) == n and all(-1e-12 <= x <= 4+1e-12 and -1e-12 <= y <= 2+1e-12 for x, y in S) and all(abs(d(a, b)-2) < 1e-12 for a, b in zip(S, S[1:]))
    print(n, 'coins, least distance of two centres %.5f' % min(d(S[i], S[j]) for i in range(n) for j in range(i)))
t = open(os.path.join(H, 'page.html')).read()
for k, S in (('/*S13*/[]', S13), ('/*S14*/[]', S14)): assert t.count(k) == 1; t = t.replace(k, json.dumps(S, separators=(',', ':')))
open(os.path.join(H, 'halfpennies.html'), 'w').write(t)
