#!/usr/bin/env python3
"""line_test.py : plays three-on-a-line.html in a headless browser and compares with nim.py, which knows nothing of the page.
PLANT=1: puts mistakes into the page, one after another, and says whether each was noticed."""
import html, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/..', H + '/../../../rounds']; import nim; from browser import dom, tmp
from itertools import permutations
PAGE = open(H + '/../three-on-a-line.html', encoding='utf-8').read()
# the page's clock runs faster here: the browser's own test clock ends after 20 seconds
FAST = r'''<script>{ const T = window.setTimeout.bind(window), live = new Set(); let n = 1e6; window.setTimeout = (f, ms, ...a) => T(f, (ms || 0) / 40, ...a); window.setInterval = f => { const id = ++n, c = new MessageChannel(); live.add(id); c.port1.onmessage = () => { if (live.has(id)) { f(); c.port2.postMessage(0); } }; c.port2.postMessage(0); return id; }; window.clearInterval = id => live.delete(id); }</script>'''
DRIVE = r'''<script>addEventListener('load', async () => { const L = {}, wait = ms => new Promise(r => setTimeout(r, ms)), until = async f => { for (let i = 0; i < 4000 && !f(); i++) await wait(10); }, say = () => $('say').textContent, count = () => $('count').textContent;
try { L.words = $('words').textContent; L.turns = []; L.rows = new Set();
 const watch = new MutationObserver(() => L.rows.add($('row').getAttribute('aria-label'))); watch.observe($('row'), { attributes: true });
 for (let i = 0; i < 29; i++) { const before = say(); $('yes').click(); let wrong = say().startsWith('Look again') ? say() : ''; if (wrong) $('no').click(); const during = say(); await until(() => !busy); L.turns.push([before, wrong, during, head, count()]); }
 $('again').click(); $('no').click(); await until(() => !busy); $('no').click(); await until(() => !busy); $('no').click(); L.other = say(); L.rows = [...L.rows];
 const press = s => [...$('swap').children].find(b => b.textContent == s).click(), run = async () => { $('try').click(); await until(() => !timer); return [count(), $('words').textContent, [...times].map(([r, n]) => r + n).sort().join(' ')]; };
 L.first = await run(); press('1'); press('2'); L.told = $('told').textContent; L.one = await run(); press('3'); press('7'); L.two = await run(); $('back').click(); L.back = await run();
 $('back').click(); $('go').click(); await new Promise(r => { const c = new MessageChannel(); let n = 0; c.port1.onmessage = () => ++n < 50 ? c.port2.postMessage(0) : r(); c.port2.postMessage(0); }); $('go').click(); const c = count(); await wait(200); L.stop = [c == count(), c];
 L.thirty = {}; const perms = a => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map(p => [x, ...p])); for (const p of perms([1, 2, 3, 4, 5, 6, 7])) { label = [0, ...p]; const k = WIRE.map(w => w.map(s => label[s]).sort().join('')).sort().join(' '); if (k in L.thirty) continue; begin(); while (open) advance(); const often = [...times.values()]; L.thirty[k] = [times.size, often.filter(n => n == 3).length, often.filter(n => n == 2).length, closed]; }
 $('back').click(); L.bells = [0, 1, 2, 3, 4, 5, 6, 7].map(k => SCALE[k]).join(); const sizes = new Set([...where.values()].map(String)); L.where = [where.size, sizes.size, Math.max(...[...where.values()].map(a => a[0] + 8)), Math.max(...[...where.values()].map(a => a[1] + 15)), 0]; const full = new Set(); for (const [x, y] of where.values()) for (let i = 0; i < 8; i++) for (let j = 0; j < 15; j++) { const k = x + i + 2000 * (y + j); if (full.has(k)) L.where[4]++; full.add(k); }
} catch (e) { L.error = String(e.stack || e); } const p = document.createElement('pre'); p.id = 'LOG'; p.textContent = JSON.stringify(L); document.body.replaceChildren(p); });</script>'''
def play(t):
    d = tmp(); open(d + '/p.html', 'w', encoding='utf-8').write(t.replace('<style>', FAST + '<style>', 1) + DRIVE)
    r = dom(d + '/p.html', 1000, 900); m = re.search(r'<pre id="LOG">(.*?)</pre>', r, re.S); return json.loads(html.unescape(m[1])) if m else {'error': 'no answer'}
SQUARE = {frozenset(l) for l in ((1, 2, 3), (1, 4, 5), (1, 6, 7), (2, 4, 6), (2, 5, 7), (3, 4, 7), (3, 5, 6))}
def ring(lines):
    """(rows -> how often, rounds) for a picture, by nim.py's six and change"""
    even = [r for r in permutations(range(1, 8)) if sum(a > b for i, a in enumerate(r) for b in r[i:]) % 2 == 0]; to = {r: nim.change(nim.six(r)[-1], 5 if frozenset((r[0], r[3], r[6])) in lines else 7) for r in even}; g = set(even)
    while (h := {to[r] for r in g}) != g: g = h
    n = {}
    for r in g:
        for x in nim.six(r): n[x] = n.get(x, 0) + 1
    k = 0; left = set(g)
    while left:
        k += 1; s = min(left)
        while s in left: left.discard(s); s = to[s]
    return n, k
swap = lambda L, a, b: {frozenset({a: b, b: a}.get(x, x) for x in l) for l in L}; words = lambda L: ', '.join(sorted('\u00a0'.join(map(str, sorted(l))) for l in L)); comma = str
def sentence(L):
    n, k = ring(L); more = [x for x in n.values() if x > 1]
    return f'{comma(len(n))} of 5040 orders rung, ' + (f'but {comma(len(more))} of them more than once' if more else 'none of them twice') + f'. Rounds closed: {k}.' + (f' This is all that the rule reaches: {comma(5040 - len(n))} orders never come, and {comma(len(more))} come three times. They are the ones with a dot.' if more else ' Every order once. That was the whole lot!')
ROWS = lambda L: ' '.join(sorted(''.join(map(str, r)) + str(c) for r, c in ring(L)[0].items()))
def faults(L):
    """what is wrong with the log of the page"""
    f = []; ok = lambda c, w: c or f.append(w)
    if 'error' in L: return [L['error']]
    ok(L['words'] == words(SQUARE), 'words'); r = (1, 2, 3, 4, 5, 6, 7); seen = ['The bells stand in the order 1 2 3 4 5 6 7']
    for i, (before, wrong, during, head, count) in enumerate(L['turns'][:28]):
        a, b, c = r[0], r[3], r[6]; hit = a ^ b ^ c == 0; third = f'{a}, {b} and {c}'; ok(before.endswith(f'Places 1, 4 and 7: the bells {third}. Are they on one line of the picture?'), f'question {i}'); ok(during.startswith(third) and ('Bob' in during) == hit, f'call {i}')
        ok(wrong == ('' if hit else f'Look again: the line through {a} and {b} goes to {a ^ b}, not to {c}.'), f'hint {i}'); seen += [' '.join(map(str, x)) for x in nim.six(r)]; r = nim.after(r); ok(i == 27 or head == ''.join(map(str, r)), f'next {i}'); ok(count.startswith(f'{6 * i + 6} of 5040 orders rung, none of them twice. Rounds closed: {i // 27}.'), f'count {i}')
    ok(r == (1, 2, 3, 4, 5, 6, 7) and 'the round is closed' in L['turns'][28][0], 'closing'); ok(L['other'] == 'Look again: 5, 1 and 4 are on one line.', 'the other hint'); got = {x.replace('The bells stand in the order ', '') for x in L['rows']}; ok(got >= {x.replace('The bells stand in the order ', '') for x in seen}, 'rows that were shown')
    one = swap(SQUARE, 1, 2); two = swap(one, 3, 7)
    for name, P in (('first', SQUARE), ('one', one), ('two', two), ('back', SQUARE)): ok(L[name] == [sentence(P), words(P), ROWS(P)], name)
    ok(L['told'] == '1 and 2 have changed places. Swaps so far: 1.', 'told'); ok(L['stop'][0] and not L['stop'][1].startswith('0 of'), 'stop'); T = L['thirty']; ok(len(T) == 30 and sorted(map(tuple, T.values())) == [(4032, 1008, 0, 72)] * 15 + [(5040, 0, 0, 48)] * 15, 'thirty pictures'); ok(L['where'][:2] == [5040, 5040] and L['where'][4] == 0 and L['where'][2] <= 1440 and L['where'][3] <= 904, 'field'); return f
PLANTS = (('+r[3], +r[6]', '+r[4], +r[6]'), ('online(r) >= 0 ? 5 : 7', 'online(r) >= 0 ? 7 : 5'), ('SIX = [3, 1, 3, 1, 3]', 'SIX = [1, 3, 1, 3, 1]'), ('[4, 7, 3], [3, 5, 6]]', '[4, 7, 3], [3, 5, 7]]'), ('label[i] = b; label[j] = a;', 'label[i] = b;'), ('(times.get(r) || 0) + 1', '1'), ('closed++;', ''), ('const hit = online(head), [a, b, c]', 'const hit = -1, [a, b, c]'), ('(n / 3 | 0) * 8]', '0]'), ("goes to ${third}", "goes to ${a}"), ('show(what.rows[i], false)', 'show(what.rows[0], false)'), ('if (timer) { halt(); tell(); return; }', ''))
if __name__ == '__main__':
    if os.environ.get('PLANT'):
        for a, _ in PLANTS: assert PAGE.count(a) == 1, (a, PAGE.count(a))
        with ThreadPoolExecutor(6) as ex: res = list(ex.map(lambda p: faults(play(PAGE.replace(*p))), PLANTS))
        for (a, b), f in zip(PLANTS, res): print('noticed' if f else 'NOT NOTICED', '|', a, '->', b, '|', str(f)[:110])
        print('planted:', len(res), 'noticed:', sum(map(bool, res)))
    else:
        f = faults(play(PAGE)); print(f or 'three-on-a-line.html: 28 turns by hand, 4 runs, 30 pictures, all as in nim.py'); sys.exit(bool(f))
