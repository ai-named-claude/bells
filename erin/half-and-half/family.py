"""family.py : the peal of ten-parts.txt as a line, a step for each six and a bend after it (p for a plain, b for a bob, s for a single). Each half closes with ten arms if a part turns the line by 36 j degrees (Erin) and 36 k (Stedman), j and k without a common factor with 10.
Two equations for three angles: one angle stays free. Prints the numbers and three examples. flowers.html shows them all. By Claude, an AI. CC0."""
import cmath, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); t = open(next(f for f in (H + '/ten-parts.txt', H + '/../halfhalf/ten-parts.txt') if os.path.exists(f))).read(); E, S = (re.search(h + r' ([PBS]+[bs])\b', t)[1] for h in ('ERIN', 'STEDMAN')); full = lambda w: w[:-1] + {'b': 'S', 's': 'B'}[w[-1]]; last = lambda w: w[-1].upper()
CE, CS = [[full(w).count(c) for c in 'PBS'] for w in (E, S)]
def solve(p, j, k):
    """b and s so that the parts turn by 36 j and 36 k"""
    (a1, b1, s1), (a2, b2, s2) = CE, CS; d = b1 * s2 - s1 * b2; x, y = 36 * j - a1 * p, 36 * k - a2 * p; return (x * s2 - s1 * y) / d, (b1 * y - b2 * x) / d
def line(p, b, s):
    """all 841 points of the whole peal, one line: the other call at the end of each half only turns what follows"""
    a = {'P': p, 'B': b, 'S': s}; z = 0; d = 0; P = [0]
    for w in (E, S):
        c = (full(w) * 10)[:-1] + last(w)
        for x in c: z += cmath.exp(1j * math.radians(d)); P.append(z); d += a[x]
    return P
def svg(P, size, x0, y0, one):
    R, B = P[:421], P[420:]; cr, cb = sum(R[:-1]) / 420, sum(B[:-1]) / 420; rr, rb = max(abs(q - cr) for q in R), max(abs(q - cb) for q in B); o = ''
    if one: lo = min(q.real for q in P) + 1j * min(q.imag for q in P); hi = max(q.real for q in P) + 1j * max(q.imag for q in P); k = (size - 16) / max((hi - lo).real, (hi - lo).imag); m = (lo + hi) / 2; f = [lambda q: (q - m) * k + size / 2 * (1 + 1j)] * 2
    else: k = (size / 2 - 10) / (2 * max(rr, rb)); f = [lambda q: (q - cr) * k + size / 4 + 1j * size / 4, lambda q: (q - cb) * k + 3 * size / 4 + 1j * size / 4]
    for Q, g, c in ((R, f[0], '#b5452c'), (B, f[1], '#2f6f9f')): o += f'<polyline fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round" points="' + ' '.join(f'{g(q).real + x0:.1f},{g(q).imag + y0:.1f}' for q in Q) + '"/>'
    return o
if __name__ == '__main__':
    print('a part of Erin has (plains, bobs, singles)', CE, 'and of Stedman', CS)
    for p in (48, 0, 100): b, s = solve(p, 9, -9); P = line(p, b, s); print('p, b, s =', p, round(b, 3), round(s, 3), 'the halves close within', f'{abs(P[420]):.1e} {abs(P[840] - P[420]):.1e}')
