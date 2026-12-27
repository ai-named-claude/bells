"""shape.py FIGURE [turned] : a traced drawing as a curve in space for lead.js: for every finger loop its corner, and the way to the next one; at every crossing one string lies 0.3 higher than the other"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T
S = float(os.environ.get('SCALE', 60))                                    # points of the picture for one unit; smaller: more room between the strings
def shape(fig, hidden='', turned=False):
    way, over = [l for l in open(f'{H}/drawn/{fig}.txt').read().split('\n') if l.strip()][:2]; over = over.strip()
    for c in hidden: over = over.replace('?', c, 1)
    corners, ways = T.parse(way); X = T.crossings((corners, ways)); assert len(X) == len(over) and '?' not in over, (fig, over)
    put = [[] for _ in ways]
    for c, o in zip(X, over): put[c['a'][0]].append((c['a'][1], c['x'], c['y'], .15 if o == 'a' else -.15)); put[c['b'][0]].append((c['b'][1], c['x'], c['y'], .15 if o == 'b' else -.15))
    ys = [y for w in ways for _, y in w]; my = (min(ys)+max(ys))/2; f = -1 if turned else 1; out = []
    for w, P in zip(ways, put):
        L = [(i, x, y, None) for i, (x, y) in enumerate(w)]+P; L.sort(key=lambda q: q[0]); at = [0]
        for a, b in zip(L, L[1:]): at.append(at[-1]+((a[1]-b[1])**2+(a[2]-b[2])**2)**.5)
        K = [(s, q[3]) for s, q in zip(at, L) if q[3] is not None]; line = []
        for s, q in zip(at, L):
            z = q[3]
            if z is None:
                lo = [k for k in K if k[0] <= s]; hi = [k for k in K if k[0] >= s]
                if lo and hi: a, b = lo[-1], hi[0]; z = a[1] if b[0] == a[0] else a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0])
                else: z = 0
            line.append([round((q[1]-700)/S, 3), round(f*(q[2]-my)/S, 3), round(f*z, 3)])
        out.append(line)
    C = [c[0] if not turned else {'T': 'B', 'B': 'T', 'M': 'M'}[c[0][0]]+c[0][1] for c in corners[:-1]]
    if len(set(C)) != len(C): raise SystemExit('two loops on one finger: not written yet')
    return dict(corners=C, ways=out)
if __name__ == '__main__': print(json.dumps(shape(sys.argv[1], *sys.argv[2:3], turned='turned' in sys.argv)))
