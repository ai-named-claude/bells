"""page.html from template.html and best/*.json.  python3 build.py"""
import json, math, os
from slices import slices, rim, bound
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def wheel(n, r):
    """m = n - 1 spokes and a regular m-gon in the middle, all n pieces equal: length of the cuts, chance of a hit"""
    m = n - 1; h = math.pi / m; c = math.sqrt(math.pi / n / (m / 2 * math.sin(2 * h))); inr = c * math.cos(h); R = 1 - r
    amax = h - math.asin(r / R); tip, edge = r / math.sin(h), inr + r
    slice_ = R * R * amax - r * r * (1 / math.tan(h - amax) - 1 / math.tan(h))
    safe = m * math.tan(h) * max(0, inr - r) ** 2 + m * (slice_ - max(0, edge - tip) ** 2 * math.tan(h))
    return m * (1 - c + 2 * c * math.sin(h)), 1 - safe / (math.pi * R * R)
if __name__ == '__main__':
    r, best, table = 0.1, {}, {}
    for n in range(2, 13):
        b = json.load(open(f'best/{n}.json'))['free']['0.1']
        P = b['points']; best[n] = [[round(v, 4) for v in (*P[e[0]], *P[e[1]])] for e in b['edges']]
        table[n] = [round(100 * v, 3) if v is not None else None for v in
                    (slices(n, r), wheel(n, r)[1] if n > 3 else None, b['value'], bound(n, r), rim(n, r))]
        print(n, table[n])
    s = open('template.html', encoding='utf-8').read(); assert s.count('/*DATA*/') == 1
    open('page.html', 'w', encoding='utf-8').write(s.replace('/*DATA*/', json.dumps({'best': best, 'table': table}, separators=(',', ':'))))
