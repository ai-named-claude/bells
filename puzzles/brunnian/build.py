"""page.html from template.html, shapes.json and the numbers of counts.txt.  python3 build.py"""
import base64, json, re, struct
S = json.load(open('shapes.json')); balls = {}
for name, key in (('first', 'first'), ('second', 'second-three')):
    b = S['balls'][key]; at = [round(32000 * x) for p in b['at'] for x in p]; join = b['mate'][0::2]; assert all(g % 2 for g in join) and sorted(join) == list(range(1, len(b['mate']), 2))
    pack = lambda f, L: base64.b64encode(struct.pack(f'<{len(L)}{f}', *L)).decode(); balls[name] = {'at': pack('h', at), 'join': pack('H', join)}
table = [[int(m[1]), int(m[2]), int(m[3])] for m in re.finditer(r'crossings (\d+) .*\n\s+kinds (\d+) .* the same (\d+); control: \d+ marked edges, as it should be', open('counts.txt').read())]
# the same by the other program, as far as it went
assert table[:5] == [[int(m[1]), int(m[2]), int(m[3])] for m in re.finditer(r'd \d+: (\d+) crossings, rooted \d+, kinds (\d+), with mirror and inside out (\d+)', open('classes.txt').read())] and [r[0] for r in table] == [6, 12, 18, 24, 30, 36, 42]
t = open('template.html', encoding='utf-8').read(); assert t.count('/*DATA*/') == 1
data = {'balls': balls, 'patches': {k: S['patches'][k] for k in ('burkholder', 'three')}, 'table': table}
open('page.html', 'w', encoding='utf-8').write(t.replace('/*DATA*/', json.dumps(data, separators=(',', ':')))); print('page.html', len(t), table)
