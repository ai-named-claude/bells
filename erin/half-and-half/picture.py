"""picture.py PEAL PLAIN BOB SINGLE OUT.svg : a half Erin, half Stedman peal in equal parts as a path, one step for each six; at a call the path turns by the given angle (degrees, to the left; negative to the right).
If the calls of a part turn it by a multiple of 360/n degrees (n parts) that is not one of 360, each half closes and looks the same after such a turn. The exchanged call at the end of a half would break that, so the picture turns there as at the other part ends. try: picture.py PEAL lists good angles. By Claude, an AI. CC0."""
import cmath, math, re, sys
def halves(f): t = open(f).read(); return [re.search(h + r' ([PBS]+[bs])\b', t)[1] for h in ('ERIN', 'STEDMAN')]
def path(w, ang, n=5):
    z = 0; d = 0; P = [0]
    for c in w * n: d += ang[c]; z += cmath.exp(1j * math.radians(d)); P.append(z)
    return P
def whole(w): return w[:-1] + {'b': 'S', 's': 'B'}[w[-1]]
def turn(w, ang): return sum(ang[c] for c in w) % 360
if __name__ == '__main__':
    H = list(map(whole, halves(sys.argv[1]))); N = 420 // len(H[0]); U = 360 // N
    if len(sys.argv) == 2:
        L = []
        for p in range(-90, 91, 2):
            for b in range(-90, 91, 2):
                for s in range(-180, 181, 4):
                    a = dict(P=p, B=b, S=s); t = [turn(w, a) for w in H]
                    if all(x % U == 0 and x and math.gcd(round(x) // U, N) == 1 for x in t):
                        big = [max(abs(x - y) for x in Q[::12] for y in Q[::12]) for Q in (path(w, a, N) for w in H)]; L.append((min(big), max(big), p, b, s, t))
        for x in sorted(L, reverse=True)[:12] + sorted((x for x in L if 30 < x[0] and x[1] < 60), key=lambda x: x[1] / x[0])[:25]: print(*(round(v, 1) if isinstance(v, float) else v for v in x))
        sys.exit()
    a = dict(zip('PBS', map(float, sys.argv[2:5]))); W = 1200; col = [('#b5452c', '#c98a1b'), ('#2f6f9f', '#4f7f52')]; fig = []
    for w in H:
        assert abs(turn(w, a) % (360 * len(w) / 420)) < 1e-6 and turn(w, a) > 1e-6, 'does not close'
        P = path(w, a, 420 // len(w)); assert abs(P[-1]) < 1e-6; m = sum(P[:-1]) / 420; fig.append([q - m for q in P])
    r = [max(map(abs, P)) for P in fig]; k = (W - 100) / (2 * sum(r)); hh = round(2 * k * max(r) + 60); o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {hh}"><rect width="{W}" height="{hh}" fill="#fcfcfb"/>']; x = 30
    for P, q, c in zip(fig, r, ('#b5452c', '#2f6f9f')):
        cx = x + k * q; x += 2 * k * q + 40; o.append(f'<polyline fill="none" stroke="{c}" stroke-width="{max(1.8, min(6, k / 5)):.1f}" stroke-linejoin="round" stroke-linecap="round" points="' + ' '.join(f'{cx + k * p.real:.1f},{hh / 2 + k * p.imag:.1f}' for p in P) + '"/>')
    open(sys.argv[5], 'w').write('\n'.join(o) + '\n</svg>\n'); print('steps across', [round(2 * x, 1) for x in r])
