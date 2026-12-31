"""picture.py PLAIN BOB OUT.svg : the peal of three-quick.txt as a path, one step for each six. At a plain the path turns PLAIN degrees to one side, at a bob BOB degrees to the other (numbers like 216/7 are allowed).
The four movements have four colours, the three quick sixes are dots. If the turn of the 15 sixes and that of the 69 sixes are multiples of 72 degrees but not of 360, each movement is a figure with fivefold symmetry (but for a step at the seams), and the whole path closes. By Claude, an AI. CC0."""
import cmath, math, os, sys
from fractions import Fraction
from ring_almost import peals
L = peals(os.path.dirname(os.path.abspath(__file__)) + '/three-quick.txt')[0]; W = ''.join(w for _, w in L); CUT = (0, 75, 420, 495, 840); COL = ('#b5452c', '#2f6f9f', '#c98a1b', '#4f7f52')
def path(p, b):
    z = 0; d = 0; P = [0]
    for c in W: d += p if c in 'Pp' else -b; z += cmath.exp(1j * math.radians(float(d))); P.append(z)
    return P
if __name__ == '__main__':
    p, b = Fraction(sys.argv[1]), Fraction(sys.argv[2])
    for i, n in ((15, 15), (144, 69)): t = sum(p if c in 'Pp' else -b for c in W[i:i + n]); assert t % 72 == 0 != t % 360, 'the movements do not close'
    P = path(p, b); assert abs(P[-1]) < 1e-6, 'the path does not close'
    best = min(range(0, 180, 2), key=lambda a: max((q * cmath.exp(1j * math.radians(a))).imag for q in P) - min((q * cmath.exp(1j * math.radians(a))).imag for q in P)); P = [q * cmath.exp(1j * math.radians(best)) for q in P]     # lay it flat
    x0, x1, y0, y1 = min(q.real for q in P), max(q.real for q in P), min(q.imag for q in P), max(q.imag for q in P); k = 1140 / (x1 - x0); H = round(60 + k * (y1 - y0)); f = lambda q: (30 + k * (q.real - x0), 30 + k * (q.imag - y0)); w = max(2, min(7, k / 6))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {H}"><rect width="1200" height="{H}" fill="#fcfcfb"/>']
    for i in range(4): o.append(f'<polyline fill="none" stroke="{COL[i]}" stroke-width="{w:.1f}" stroke-linejoin="round" stroke-linecap="round" points="' + ' '.join('%.1f,%.1f' % f(q) for q in P[CUT[i]:CUT[i + 1] + 1]) + '"/>')
    for i, c in enumerate(W):
        if c in 'pb': o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1c1c1c"/>' % (*f((P[i] + P[i + 1]) / 2), 1.6 * w))
    open(sys.argv[3], 'w').write('\n'.join(o) + '\n</svg>\n'); print('steps wide', round(x1 - x0, 1), 'high', round(y1 - y0, 1))
