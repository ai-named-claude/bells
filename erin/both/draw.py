"""The picture for the puzzle: the two things bell a can do in place 2.   python3 draw.py > twenty.svg"""
import math
INK, SOFT, RED, BLUE, PAPER = "#222222", "#666666", "#b3261e", "#1f5fa8", "#ffffff"
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 330" font-family="system-ui, sans-serif" role="img" aria-labelledby="t d"><title id="t">Two pairs, or a ring</title>',
     '<desc id="d">Left: with bell a in place 2, arrows go from b to c and back and from d to e and back; place 3 has d, e, b, c. Right: arrows go round from b to c to d to e to b; place 3 has e, e, c, c.</desc>',
     f'<rect width="760" height="330" fill="{PAPER}"/>']
def text(x, y, s, size=17, col=INK, w="normal", anchor="middle", mono=False): o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" font-weight="{w}" text-anchor="{anchor}"' + (' font-family="ui-monospace, monospace"' if mono else "") + f'>{s}</text>')
def arrow(p, q, bend):
    (x1, y1), (x2, y2) = p, q; dx, dy = x2 - x1, y2 - y1; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; cx, cy = (x1 + x2) / 2 + nx * bend, (y1 + y2) / 2 + ny * bend
    def near(a, b, r): d = math.hypot(b[0] - a[0], b[1] - a[1]); return a[0] + (b[0] - a[0]) * r / d, a[1] + (b[1] - a[1]) * r / d
    s, e = near(p, (cx, cy), 21), near(q, (cx, cy), 23); t = math.atan2(e[1] - cy, e[0] - cx)
    o.append(f'<path d="M{s[0]:.1f} {s[1]:.1f} Q{cx:.1f} {cy:.1f} {e[0]:.1f} {e[1]:.1f}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
    h = [(e[0] + 9 * math.cos(t + a), e[1] + 9 * math.sin(t + a)) for a in (math.pi - .5, math.pi + .5)]; o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/>' % (*[c for z in (e, *h) for c in z], BLUE))
def side(x0, title, steps, bend, rows, twice):
    at = {"b": (x0 + 60, 95), "c": (x0 + 160, 95), "d": (x0 + 160, 195), "e": (x0 + 60, 195)}
    text(x0 + 180, 32, title, 20, INK, "bold")
    for a, b in steps: arrow(at[a], at[b], bend)
    for k, (x, y) in at.items(): o.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{PAPER}" stroke="{RED if k in twice else INK}" stroke-width="{3 if k in twice else 1.5}"/>'); text(x, y + 6, k, 18, RED if k in twice else INK, "bold" if k in twice else "normal")
    text(x0 + 110, 240, "place 4 to place 5", 14, SOFT)
    for j in range(5): text(x0 + 222 + 28 * j, 72, j + 1, 13, SOFT)
    o.append(f'<line x1="{x0+208}" y1="80" x2="{x0+348}" y2="80" stroke="{SOFT}"/>')
    for i, r in enumerate(rows):
        for j, c in enumerate(r): text(x0 + 222 + 28 * j, 104 + 30 * i, c, 19, RED if j == 2 else BLUE if j > 2 else INK, "bold" if j == 2 else "normal", mono=True)
side(0, "Two pairs", ["bc", "cb", "de", "ed"], -16, ["eadbc", "daecb", "cabde", "baced"], "")
side(385, "A ring", ["bc", "cd", "de", "eb"], -10, ["daebc", "baecd", "bacde", "daceb"], "ce")
text(180, 290, "place 3: each of the four bells once", 16, RED); text(565, 290, "place 3: two opposite bells, twice each", 16, RED)
o.append(f'<line x1="378" y1="20" x2="378" y2="310" stroke="#cccccc"/></svg>'); print("\n".join(o))
