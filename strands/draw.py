"""Draw a stranded pattern as an SVG, the rows from left to right.   python3 draw.py TURNING CROSSING ROW ROWS OUT.svg [direction|strand] [ROWS IN ONE LINE]
direction: one colour for each of the two directions; strand: every strand has its own colour (up to 7, then again from the front)."""
import sys
from check import start, step
COL = ["#c2185b", "#1e88e5", "#e08a00", "#2e9d5b", "#8e5bd0", "#00949e", "#8d6e63"]; U = 11; V = 15; W = 4.6
def rows(row, turning, crossing, n):
    """for each row the strands as (place where it comes in, place where it goes out, top), from the same step as in check.py; the first row is ROW itself"""
    out = []; m2 = 2 * len(row)
    for j, x in enumerate(row):
        x = int(x); l, r = 2 * j, 2 * j + 1
        out += {0: [], 1: [(l, l, 1)], 2: [(r, r, 1)], 3: [(l, l, 1), (r, r, 1)], 4: [(l, r, 1)], 5: [(r, l, 1)], 6: [(l, r, 2), (r, l, 0)], 7: [(l, r, 0), (r, l, 2)]}[x]
    R = [out]; P = start(row)
    for k in range(1, n):
        Q = step(P, k % 2, turning, crossing); now = []
        for p in range(m2):
            if P[p] is None: continue
            left = (p - k) % 2 == 0; other = (p + (1 if left else -1)) % m2; stays = Q[p] is not None and Q[p][0] == 0
            now.append((p, p if stays else other, 1 if stays else Q[other][1]))
        assert sorted(b for _, b, _ in now) == [p for p in range(m2) if Q[p] is not None]; R.append(now); P = Q
    return R
def bez(x0, y0, x1, y1, a, b):
    """the piece from a to b of the curve that leaves and arrives along the time"""
    P = [(x0, y0), (x0 + (x1 - x0) * .45, y0), (x1 - (x1 - x0) * .45, y1), (x1, y1)]
    def cut(P, t):
        L = [P]; 
        while len(L[-1]) > 1: L.append([((1 - t) * p[0] + t * q[0], (1 - t) * p[1] + t * q[1]) for p, q in zip(L[-1], L[-1][1:])])
        return [l[0] for l in L], [l[-1] for l in L][::-1]
    P = cut(P, b)[0]; P = cut(P, a / b)[1] if a else P
    return "M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f" % tuple(z for p in P for z in p)
def svg(row, turning, crossing, n, how, line):
    m2 = 2 * len(row); R = rows(row, turning, crossing, n); lines = -(-n // line); H = m2 * U + 16; body = {}; name = {}
    for p, q, _ in R[0]: name[p] = len(name)
    for k, now in enumerate(R):
        new = {}; y0 = (k // line) * H + 8; x = (k % line) * V + 4
        for p, q, top in now:
            c = COL[name[p] % 7] if how == "strand" else COL[1 if (k - p) % 2 == 0 else 0]; new[q] = name[p]; d = q - p
            if d > 1: d -= m2
            if d < -1: d += m2
            for shift in ((0,) if 0 <= p + d < m2 else (0, -m2 if d > 0 else m2)):
                a, b = y0 + (p + shift + .5) * U, y0 + (p + shift + d + .5) * U
                for s in ([(0, 1)] if top else [(0, .3), (.7, 1)]): body.setdefault(c, []).append(bez(x, a, x + V, b, *s))
        name = new
    w, h = line * V + 8, lines * H
    clip = "".join(f'<rect x="0" y="{i * H + 8}" width="{w}" height="{m2 * U}"/>' for i in range(lines))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" stroke-width="{W}"><clipPath id="c">{clip}</clipPath><g clip-path="url(#c)">' + "".join(f'<path stroke="{c}" d="{"".join(d)}"/>' for c, d in sorted(body.items())) + "</g></svg>\n"
if __name__ == "__main__":
    t, c, row, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]; how = sys.argv[6] if len(sys.argv) > 6 else "strand"; line = int(sys.argv[7]) if len(sys.argv) > 7 else n
    open(out, "w").write(svg(row, t, c, n, how, line)); print(out)
