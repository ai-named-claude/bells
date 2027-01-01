"""make.py : builds page.html, the story "The other colour", from story.md, story-es.md and template.html, and draws the plan of its building. By Claude, an AI. CC0.
The building: gallery (x, y) has the colour x - y modulo 3 (0 green, 1 blue, 2 red). If x - y is even, its doors are in directions 0 and 4, else in 3 and 1. The stairs are in direction 0 or 3. All floors are the same.
Before anything is written: the building obeys the rules, everybody meets two colours only, and the people in the story know the colours that they say they know."""
import re, sys, math, html, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '..'); from library import Library, D, step
colour = lambda c: (c[0] - c[1]) % 3; NAME = ('green', 'blue', 'red'); L = Library(lambda z, c: (0, 4) if (c[0] - c[1]) % 2 == 0 else (3, 1), lambda c: (0,) if (c[0] - c[1]) % 2 == 0 else (3,))
R = [(x, y) for x in range(-8, 9) for y in range(-8, 9)]; L.check(R, range(3))
def world(c): far = L.walk(0, c, 14); return {NAME[colour(g)] for _, g in far}
me = (0, 0); ines = step(me, 4); sermons = step(me, 5); hymns = step(me, 1)
assert NAME[colour(me)] == 'green' and NAME[colour(ines)] == 'blue' and ines == step(me, L.doors(0, me)[1]) and world(me) == {'green', 'blue'}
assert NAME[colour(sermons)] == 'red' and world(sermons) == {'red', 'green'} and NAME[colour(hymns)] == 'red' and world(hymns) == {'red', 'blue'}
assert all(sum(k is None for k in L.knocks(0, c, 20)) == 4 for c in R if max(map(abs, c)) < 3)
# ---- the knocks: every number in the story is the number of a letter or a word
n = lambda w: sum(ord(a) - 96 for a in w.lower() if a.isalpha()); assert (n('hello'), n('blue')) == (52, 40) and [ord(a) - 96 for a in 'hello'] == [8, 5, 12, 12, 15] and [ord(a) - 96 for a in 'oh'] == [15, 8]
es = lambda w: ['abcdefghijklmnñopqrstuvwxyz'.index(a) + 1 for a in w]; assert es('hola') == [8, 16, 12, 1] and (sum(es('hola')), sum(es('azul'))) == (37, 62) and es('ah') == [1, 8]
# ---- the plan, turned by 30 degrees so that the corridors run from left to right
S = 34; r3 = math.sqrt(3)
def at(c):
    a, b = S * r3 * (c[0] + c[1] / 2), -S * 1.5 * c[1]; t = math.radians(30); return a * math.cos(t) - b * math.sin(t), a * math.sin(t) + b * math.cos(t)
def plan():
    out = []; mx, my = at((.5, -.5)); X, Y = 330, 176; put = lambda p: (p[0] - mx + X / 1, p[1] - my + Y); cells = [c for c in R if -60 < put(at(c))[0] < 720 and -60 < put(at(c))[1] < 412]
    for c in cells:
        x, y = put(at(c)); pts = ' '.join(f'{x + S * math.cos(math.radians(60 * k)):.1f},{y + S * math.sin(math.radians(60 * k)):.1f}' for k in range(6)); out.append(f'<polygon class="c{colour(c)}" points="{pts}"/>')
    for c in cells:
        x, y = put(at(c))
        for d in L.doors(0, c):
            e = step(c, d)
            if d < 3: u, v = put(at(e)); out.append(f'<line class="way" x1="{x:.1f}" y1="{y:.1f}" x2="{u:.1f}" y2="{v:.1f}"/>')
    for c in cells:
        x, y = put(at(c))
        if L.stairs(c) == (0,): u, v = put(at(step(c, 0))); out.append(f'<circle class="stair" cx="{(x + u) / 2:.1f}" cy="{(y + v) / 2:.1f}" r="5"/>')
    for c in [c for c in cells if c not in (me, ines, sermons, hymns)]:                         # letters, for those who can't tell the colours apart: on the side away from the corridor's turn
        x, y = put(at(c)); up = put(at(step(c, L.doors(0, c)[0])))[1] < y; out.append(f'<text class="l" x="{x:.1f}" y="{y + (22 if up else -11):.1f}">{"GBR"[colour(c)]}</text>')
    for i, c in enumerate((me, ines, sermons, hymns)): x, y = put(at(c)); out.append(f'<circle class="who" cx="{x:.1f}" cy="{y:.1f}" r="13"/><text x="{x:.1f}" y="{y + 5.5:.1f}">{i + 1}</text>')
    return f'<svg viewBox="0 0 660 352" role="img" aria-labelledby="cap">' + ''.join(out) + '</svg>'
def prose(t, title):
    assert t.startswith(f'# {title}\n'); out = [f'<h1>{title}</h1>']
    for p in t.split('\n\n')[1:]:
        p = html.escape(p.strip(), quote=False).replace("'", '’'); p = re.sub(r'"([^"]*)"', r'“\1”', p); p = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', p)
        m = re.search(r' \[listen ([\d ]+)\]$', p)
        if m: p = p[:m.start()] + f' <button type="button" class="hear" data-n="{m.group(1)}"></button>'
        out.append(f'<p>{p}</p>')
    return '\n'.join(out)
if __name__ == '__main__':
    t, u = (open(f, encoding='utf-8').read().strip() for f in ('story.md', 'story-es.md')); page = open('template.html', encoding='utf-8').read(); what = lambda s: re.findall(r'\*([^*]+)\*', s)
    assert len(t.split('\n\n')) == len(u.split('\n\n')) and [len(what(p)) for p in t.split('\n\n')] == [len(what(p)) for p in u.split('\n\n')], 'the two languages differ in their paragraphs or in who says what'
    assert [re.findall(r'\[listen ([\d ]+)\]', s) for s in (t, u)] == [['8 5 12 12 15', '15 8'], ['8 16 12 1', '1 8']]
    assert all(page.count(k) == 1 for k in ('STORY', 'CUENTO', 'PLAN')); page = page.replace('STORY', prose(t, 'The other colour')).replace('CUENTO', prose(u, 'El otro color')).replace('PLAN', plan()); open('page.html', 'w', encoding='utf-8').write(page); print('the building and the knocks are right;', len(t.split()), 'words, in Spanish', len(u.split()))
