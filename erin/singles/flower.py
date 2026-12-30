"""flower.py ANGLE OUT.svg : the singles-only extent of Erin Triples as a path. Every six is one step; at a single the path turns ANGLE degrees to the right, at a plain ANGLE degrees to the left.
A part has 96 singles and 72 plains, so it turns by 24 x ANGLE altogether. If that is a multiple of 72 degrees, but not of 360, the path closes after the five parts with a fivefold symmetry. By Claude, an AI. CC0."""
import cmath, math, re, sys
PART = ''.join(l.split()[0] for l in open('extent.txt') if re.match('^[PS]{24} ', l)); assert len(PART) == 168 and PART.count('S') == 96
def path(angle):
    z = 0; d = 0; P = [0]
    for c in PART * 5:
        d += angle if c == 'S' else -angle; z += cmath.exp(1j * math.radians(d)); P.append(z)
    assert abs(P[0] - P[-1]) < 1e-6, 'the path does not close'
    m = sum(P[:-1]) / 840; return [p - m for p in P]
if __name__ == '__main__':
    a = float(sys.argv[1]); P = path(a); r = max(map(abs, P)); k = 470 / r; Q = [(500 + k * p.real, 500 + k * p.imag) for p in P]; col = ['#b5452c', '#c98a1b', '#4f7f52', '#2f6f9f', '#7a4c8f']
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><rect width="1000" height="1000" fill="#fcfcfb"/>']
    for i in range(5): o.append(f'<polyline fill="none" stroke="{col[i]}" stroke-width="{max(1.6, min(5, k / 7)):.2f}" stroke-linejoin="round" stroke-linecap="round" points="' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in Q[168 * i:168 * i + 169]) + '"/>')
    o.append('</svg>'); open(sys.argv[2], 'w').write('\n'.join(o) + '\n'); print(a, 'radius in steps', round(r, 1))
