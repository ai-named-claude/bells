#!/usr/bin/env python3
"""page_test.py : "One bell or two?" in a headless browser, five parts side by side, against a second program in Python that shares nothing with the page.
The plan and Euler's numbers; a whole game by mouse and by keyboard; that nothing on the page gives the hidden order away while "by sound only" is chosen; interruptions; what is sent to the loudspeaker.
PLANT=1 puts mistakes into the page, one after another, and each must be noticed"""
import collections, html, itertools, json, os, random, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, H + '../rounds')
from browser import real, tmp
# ---- the second program: a guess is a string; the wrong ones are taken out, turned by one and put back
def turn(g, s):
    wrong = [a for a, b in zip(g, s) if a != b]; wrong = wrong[-1:] + wrong[:-1]; it = iter(wrong)
    return ''.join(a if a == b else next(it) for a, b in zip(g, s))
def way(g, s):
    out = [g]
    while g != s: g = turn(g, s); out.append(g)
    return out
def eulerian(n): return [sum((-1) ** j * __import__('math').comb(n + 1, j) * (k + 1 - j) ** n for j in range(k + 1)) for k in range(n)]
rnd = random.Random(38); WANT = {}
for n in range(4, 8):
    home = '1234567'[:n]; c = collections.Counter(len(way(home, ''.join(s))) for s in itertools.permutations(home)); assert [c[k + 1] for k in range(n)] == eulerian(n); assert sum(k * v for k, v in c.items()) * 2 == (n + 1) * sum(c.values())
    WANT[n] = dict(euler=eulerian(n), ways=[(w, len(w)) for w in (way(*[''.join(rnd.sample(home, n)) for _ in 'ab']) for _ in range(60))])
JS = r'''
const OK = [], BAD = []; const is = (what, a, b) => (JSON.stringify(a) === JSON.stringify(b) ? OK : BAD).push(what + (JSON.stringify(a) === JSON.stringify(b) ? '' : `: ${JSON.stringify(a)} instead of ${JSON.stringify(b)}`)), nap = ms => new Promise(r => setTimeout(r, ms));
addEventListener('error', e => BAD.push('ERROR ' + e.message)); addEventListener('unhandledrejection', e => BAD.push('ERROR ' + e.reason));
const WANT = WANT_, q = s => [...document.querySelectorAll(s)], bells = () => q('#tower .bell').map(b => b.textContent).join(''), text = () => $('say').textContent, choose = (name, v) => document.querySelector(`[name=${name}][value="${v}"]`).click(), hide = s => { hidden = [...s].map(Number); }, over_ = () => $('ring').disabled && !wait;
const HITS = []; { const S = AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start = function (t) { HITS.push([t, this]); return S.call(this, t); }; }
const arrange = s => { for (let i = 0; i < s.length; i++) { const j = bells().indexOf(s[i]); if (i != j) { q('#tower .bell')[i].click(); q('#tower .bell')[j].click(); } } is('arranged', bells(), s); };
const key = (e, k) => e.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true }));
const rung = async () => { $('ring').click(); for (let i = 0; i < 300 && wait; i++) await nap(20); is('the ring ends', wait, false); };
async function part(P) {
  if (P == 0) {                                                // the plan, Euler's numbers, the words about them
    for (const m of [4, 5, 6, 7]) { is('euler', euler(m), WANT[m].euler); for (const [w, k] of WANT[m].ways) { const a = [...w[0]].map(Number), s = [...w[w.length - 1]].map(Number); is('plan', plan(a, s), k); let r = a; for (const x of w) { is('step', r.join(''), x); r = moved(r, r.map((b, i) => b == s[i])); } }
      choose('many', m); is('bells', bells(), '1234567'.slice(0, m)); is('hidden', hidden.slice().sort().join(''), '1234567'.slice(0, m)); for (const x of WANT[m].euler) is('odds', new RegExp(`\\b${x} with`).test($('odds').textContent), true); is('average', $('odds').textContent.includes(`needs ${((m + 1) / 2).toFixed(1)}.`), true); }
    const seen_ = new Set(); for (let i = 0; i < 400; i++) { fresh(4); seen_.add(hidden.join('')); } is('all 24 orders get hidden', seen_.size, 24);
  }
  if (P == 1) {                                                // whole games by the plan, in words, with the button that does the step
    choose('how', 'words'); for (const m of [4, 5, 6, 7]) { choose('many', m); for (const [w] of WANT[m].ways.slice(0, 4)) { $('new').click(); hide(w[w.length - 1]); arrange(w[0]); let k = 0; for (const x of w) { is('order before the ring', bells(), x); await rung(); k++; const right = [...x].map((b, i) => b == w[w.length - 1][i]), p = right.map((y, i) => y ? i + 1 : 0).filter(Boolean);
        is('pictures', q('#tower svg').map(s => s.querySelectorAll('circle').length == 1), right); is('kept', q('#tower .keep').map(b => b.getAttribute('aria-pressed') == 'true'), right); is('names', q('#tower .bell').map(b => /, right$/.test(b.getAttribute('aria-label'))), right); is('list', q('#rings li').length, k); is('list marks', [...q('#rings li')[k - 1].querySelectorAll('.r > *')].map(e => e.tagName == 'B'), right);
        if (p.length < m) { is('told', text().match(/\d/g) || [], p.map(String)); is('told no', /^No place/.test(text()), !p.length); $('step').click(); }
        else { is('won', text().startsWith(`One bell in every place: ${[...x].join(' ')}. You needed ${NAMES[k]} ring${k == 1 ? '' : 's'}.`), true); is('plan', text().includes('needs as many.'), true); is('closed', over_(), true); } } } }
  }
  if (P == 2) {                                                // by sound only: the page looks the same whatever is hidden
    const look = () => [$('tower').innerHTML, $('rings').innerHTML, text(), q('button').map(b => b.disabled)]; for (const m of [5, 7]) { choose('many', m); const all = []; for (const s of m == 5 ? ['21345', '23451', '13254'] : ['2134567', '7123456']) { $('new').click(); hide(s); const A = []; for (const g of ['12345', '54321', '12354'].map(x => x + '67'.slice(0, m - 5))) { arrange(g); $('ring').click(); await nap(30); A.push(look()); for (let i = 0; i < 300 && wait; i++) await nap(20); A.push(look()); q('#tower .ear')[2].click(); $('again').click(); await nap(20); A.push(look()); } all.push(A); } for (const A of all) is('gives nothing away', A, all[0]); is('asks', text(), 'That was not all of them yet. Where did you hear one bell?'); }
    choose('how', 'words'); is('words later', text().startsWith('No place') || text().startsWith('Place'), true); is('words later, right', q('#tower .bell').map(b => /, right$/.test(b.getAttribute('aria-label'))), mine.map((b, i) => b == hidden[i])); choose('how', 'ear'); is('and away again', q('#tower .bell').some(b => /right/.test(b.getAttribute('aria-label'))), false);
  }
  if (P == 3) {                                                // keyboard, interruptions, giving up, the list of games
    choose('many', 5); const at = () => { const c = [...$('tower').children].findIndex(d => d.contains(document.activeElement)); return [c, [...$('tower').children[c].children].indexOf(document.activeElement)]; }; hide('31524'); q('#tower .bell')[0].focus(); for (const [k, w] of [['ArrowRight', [1, 1]], ['ArrowDown', [1, 2]], ['ArrowDown', [1, 2]], ['End', [4, 2]], ['ArrowRight', [4, 2]], ['ArrowUp', [4, 1]], ['ArrowUp', [4, 1]], ['Home', [0, 1]], ['ArrowLeft', [0, 1]]]) { key(document.activeElement, k); is('at ' + k, at(), w); }
    for (const [i, c] of [...'31524'].entries()) { key(document.activeElement, c); is('put ' + c, bells()[i], c); is('says', text().includes(`lace ${i + 1} is bell ${c}`), true); key(document.activeElement, 'ArrowRight'); } is('order by numbers', bells(), '31524'); key(document.activeElement, '7'); key(document.activeElement, '6'); is('no bell 6', bells(), '31524'); q('#tower .bell')[4].focus(); key(document.activeElement, '3'); is('from the left', bells(), '41523'); key(document.activeElement, '4'); is('and back', bells(), '31524');
    $('ring').click(); await nap(20); is('not told yet', /One bell in/.test(text()), false); q('#tower .ear')[0].click(); is('an interrupted ring that was right is still won', text().startsWith('One bell in every place: 3 1 5 2 4. You needed one ring.'), true); is('closed', over_(), true); const s = text(); q('#tower .bell')[0].click(); q('#tower .bell')[1].click(); key(q('#tower .bell')[2], '1'); $('step').click(); $('ring').click(); $('show').click(); await nap(300); is('nothing moves after the end', [bells(), text() == s, tried.length], ['31524', true, 1]);
    $('new').click(); hide('21345'); is('fresh', [bells(), q('#rings li').length, over_()], ['12345', 0, false]); is('focus', document.activeElement.id, 'ring'); $('ring').click(); await nap(20); $('ring').click(); is('one ring at a time', tried.length, 1); key(q('#tower .bell')[0], '2'); is('interrupted by a move', [wait, bells(), q('#rings li').length], [false, '21345', 1]); await rung(); is('second', /You needed two rings\. The best plan, begun with the same first ring, needs (as many|two|three|four|five)\. Your 2 games with five bells: 1\.5 on average\. The plan: 3\.0\./.test(text()), true);
    $('new').click(); hide('54123'); $('show').click(); is('given up', [text(), bells(), over_()], ['The hidden order was 5 4 1 2 3.', '54123', true]); is('no game counted', games[5].length, 2); $('new').click(); q('#tower .keep').forEach(b => b.click()); $('step').click(); is('all kept', [bells(), text()], ['12345', 'You keep every bell. Ring, or let one go.']); q('#tower .keep')[2].click(); $('step').click(); is('one free', bells(), '12345'); q('#tower .keep')[4].click(); $('step').click(); is('two free', bells(), '12543'); q('#tower .bell')[0].click(); is('picked', q('#tower .bell')[0].getAttribute('aria-pressed'), 'true'); q('#tower .bell')[0].click(); is('let go', [q('#tower .bell')[0].getAttribute('aria-pressed'), text()], ['false', '']);
    $('again').disabled || BAD.push('again before the first ring');
  }
  if (P == 4) {                                                // what goes to the loudspeaker: which bells, when, how loud
    const f0 = b => { const x = b.getChannelData(0), r = b.sampleRate, N = Math.round(r * .5); let best = [0, 0]; for (let m = 1; m <= 7; m++) { const f = 370 * 2 ** ([11, 9, 7, 5, 4, 2, 0][m - 1] / 12), w = 2 * Math.PI * f / r; let a = 0, c = 0; for (let i = 0; i < N; i++) { a += x[i] * Math.sin(w * i); c += x[i] * Math.cos(w * i); } const p = a * a + c * c; if (p > best[1]) best = [m, p]; } return best[0]; };
    const G = []; { const C = AudioNode.prototype.connect; AudioNode.prototype.connect = function (d, ...a) { if (this instanceof AudioBufferSourceNode) G.push([this, d]); return C.call(this, d, ...a); }; }
    for (const [m, s, g] of [[4, '2413', '2431'], [5, '31524', '13524'], [6, '165432', '123456'], [7, '7162534', '7162345']]) { choose('many', m); hide(s); arrange(g); await nap(150); HITS.length = 0; G.length = 0; $('ring').click(); await nap(150); const by = {}; for (const [t, x] of HITS) { const k = Math.round(t * 1e4); (by[k] = by[k] || []).push([f0(x.buffer) - (7 - m), G.find(y => y[0] == x)[1].gain.value]); } const T = Object.keys(by).map(Number).sort((a, b) => a - b); is('strokes', T.length, m); T.forEach((t, i) => { is('in time', Math.abs((t - T[0]) / 1e4 - i * BLOW) < 1e-3, true); is('bells together', by[t].map(x => x[0]).sort(), [...new Set([+g[i], +s[i]])].sort()); const e = by[t].reduce((a, x) => a + x[1] ** 2, 0); is('as loud', Math.abs(e - 2) < 1e-6, true); }); for (let i = 0; i < 300 && wait; i++) await nap(20); HITS.length = 0; q('#tower .ear')[1].click(); await nap(80); is('one place again', HITS.map(x => f0(x[1].buffer) - (7 - m)).sort(), [...new Set([+g[1], +s[1]])].sort()); }
    HITS.length = 0; $('one').click(); await nap(80); is('one', HITS.length, 1); HITS.length = 0; $('two').click(); await nap(80); is('two', [HITS.length, f0(HITS[0][1].buffer) != f0(HITS[1][1].buffer)], [2, true]);
  }
}
{ const F = document.createElement('iframe'); document.body.append(F); F.contentDocument.open(); F.contentDocument.write('<p>wait'); setTimeout(async () => { try { await part(PART_); } catch (e) { BAD.push('ERROR ' + e.stack); } const p = document.createElement('pre'); p.id = 'RESULT'; p.textContent = JSON.stringify([OK.length, BAD.slice(0, 6), BAD.length]); document.body.replaceChildren(p); F.contentDocument.close(); }, 50); }
'''
SRC = open(H + 'index.html', encoding='utf-8').read(); assert SRC.count('BLOW = .72') == SRC.count('n * BLOW + .3, settle') == 1; COUNT = {0: 1066, 1: 518, 2: 25, 3: 40, 4: 80}   # so many checks at least, or something was left out
def run(part, page=SRC, w=1200):
    d = tmp(); s = (page if part == 4 else page.replace('BLOW = .72', 'BLOW = .02').replace('n * BLOW + .3, settle', 'n * BLOW + .02, settle')).replace('</body>', '<script>' + JS.replace('WANT_', json.dumps(WANT)).replace('PART_', str(part)) + '</script></body>'); open(d + '/t.html', 'w', encoding='utf-8').write(s); r = real(d + '/t.html', w); shutil.rmtree(d); m = re.search(r'<pre id="RESULT">(.*?)</pre>', r, re.S)
    return json.loads(html.unescape(m[1])) if m else [0, ['no result ' + r[-300:]], 1]
if not os.environ.get('PLANT'):
    with ThreadPoolExecutor(10) as ex: jobs = [(p, w, ex.submit(run, p, SRC, w)) for w in (1200, 360) for p in COUNT]
    fine = True
    for p, w, j in jobs: ok, bad, k = j.result(); good = not k and ok >= COUNT[p]; fine &= good; print(f'part {p} at {w}: {ok} checks', 'good' if good else f'BAD {k} {bad}')
    print('ALL GOOD' if fine else 'NOT GOOD'); sys.exit(not fine)
PLANTS = [(0, "(k + 1) % free.length", "(k + free.length - 1) % free.length"), (0, "(k - i) * (a[i - 1] || 0)", "(k - i + 1) * (a[i - 1] || 0)"), (1, "one = known && b == hidden[i]", "one = known"), (1, "agree(r).every(Boolean)", "agree(r).filter(Boolean).length > 3"), (2, "known = over || words() && last && last[i] == b", "known = last && last[i] == b"), (2, "const tell_", ""), (2, "words() ? told(agree(r)) : ", "agree(r)[0] ? 'Place 1' : "), (3, "pending = null; if (p) p(); }\n", "pending = null; if (p && !timers) p(); }\n"), (3, "j != i", "j > i"), (3, "games[n] = [...games[n] || [], k]", "games[n] = [k]"), (4, "[b, hidden[i]]]), n, true)", "[b, hidden[n - 1 - i]]]), n, true)"), (4, "Math.SQRT2 : 1", "1 : 1"), (4, "[r[i], hidden[i]]", "[r[i], r[i]]")]
PLANTS = [x for x in PLANTS if x[1] != 'const tell_'] + [(2, "tell = words() || over; return", "tell = true; return")]
def planted(x): assert SRC.count(x[1]) == 1, (SRC.count(x[1]), x[1]); return run(x[0], SRC.replace(x[1], x[2]))
with ThreadPoolExecutor(12) as ex: res = list(ex.map(planted, PLANTS))
for x, r in zip(PLANTS, res): print('noticed' if r[2] else 'NOT NOTICED', x[1][:50], '|', (r[1] or [''])[0][:110])
print(sum(bool(r[2]) for r in res), 'of', len(PLANTS)); sys.exit(any(not r[2] for r in res))
