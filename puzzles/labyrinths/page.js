
const $ = id => document.getElementById(id), TURNS = 'TURNLIST'.split(' '), BOTH = 'BOTHLIST'.split(' ');
const listed = (l, n) => ({ n, total: l.length, path: k => moves(l[k], n) }), KINDS = { mirror: () => family(12, 32), turn: async () => listed(TURNS, 12), both: async () => listed(BOTH, 12), small: () => family(8, 24),
  large: () => family(16, 40, async s => { const w = `Counting all of them: ${Math.floor(s * 10) * 10} %`; if (kind == 'large' && w != said) $('say').textContent = said = w; await new Promise(r => setTimeout(r)); }) }, made = {};
let said = '', kind = 'mirror', F = null, no = 0, P = [], at = 0, where = new Map(), walking = 0, busy = 0;                   // P: the squares in order; at: how far we have come; where: square -> its number on the path
const num = x => x.toLocaleString('en-GB'), key = (r, c) => r * 64 + c;
async function choose(k, n) { const mine = ++busy; kind = k; rest(); made[k] = made[k] || KINDS[k](); const f = await made[k]; if (mine != busy) return; F = f; show(n === undefined ? Math.floor(Math.random() * F.total) : n); }
function show(k) { rest(); no = (k % F.total + F.total) % F.total; P = F.path(no); where = new Map(P.map(([r, c], i) => [key(r, c), i])); at = 0; $('num').value = num(no + 1); $('words').textContent = inWords(); tell(); draw(); }
function inWords() { const o = []; let last = '', n = 0; for (let i = 1; i <= P.length; i++) { const w = i < P.length ? step(i) : ''; if (w == last) n++; else { if (last) o.push(last + (n > 1 ? ' ' + n : '')); last = w; n = 1; } } return o.join(', ') + '. There is the pool.'; }
const step = i => P[i][0] < P[i - 1][0] ? 'up' : P[i][0] > P[i - 1][0] ? 'down' : P[i][1] < P[i - 1][1] ? 'left' : 'right';
function tell() { const end = P.length - 1, w = $('rub').checked && at < end ? 'Orange: only in the labyrinth. White: only in its image. What both have is rubbed out.' : at == end ? `You are there, after ${end} steps.` : at ? `Step ${at - at % 10 || 1} of ${end}` : `Labyrinth ${num(no + 1)} of ${num(F.total)}. The entrance is at the bottom. Put your finger on it and follow the path, or click on the picture and use the arrow keys.`; if (w != said) $('say').textContent = said = w; $('go').textContent = walking ? 'Stop' : 'Walk it for me'; }
/* ---- drawing ---- */
const cv = $('c'), g = cv.getContext('2d'); let S = 0, D = 1;
const colour = n => getComputedStyle(document.documentElement).getPropertyValue('--' + n).trim();
function draw() {
  if (!F) return; D = Math.min(3, devicePixelRatio || 1); S = cv.clientWidth; if (cv.width != Math.round(S * D)) cv.width = cv.height = Math.round(S * D); const n = F.n, u = S / (n + .5), x = c => (c + .75) * u, y = r => (r + .75) * u; g.setTransform(D, 0, 0, D, 0, 0); g.lineCap = g.lineJoin = 'round';
  const line = (i, j, w, col) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(x(P[i][1]), y(P[i][0])); for (let k = i + 1; k <= j; k++) g.lineTo(x(P[k][1]), y(P[k][0])); if (i == j) g.lineTo(x(P[i][1]) + .01, y(P[i][0])); g.stroke(); };
  g.fillStyle = colour('hedge'); g.fillRect(0, 0, S, S); const [r0, c0] = P[0], [r1, c1] = P[P.length - 1]; g.globalAlpha = $('rub').checked ? .3 : 1; g.strokeStyle = colour('path'); g.lineWidth = u * .66; g.beginPath(); g.moveTo(x(c0), y(r0)); g.lineTo(x(c0), S + u); g.stroke(); line(0, P.length - 1, u * .66, colour('path')); g.globalAlpha = 1;
  if ($('rub').checked) { for (const [a, b, own] of leftover()) { g.strokeStyle = colour(own ? 'walk' : 'else'); g.lineWidth = u * .2; g.beginPath(); g.moveTo(x(a[1]), y(a[0])); g.lineTo(x(b[1]), y(b[0])); g.stroke(); } g.strokeStyle = colour('ink'); g.lineWidth = 1.5; g.setLineDash([5, 6]); g.beginPath(); g.moveTo(S / 2, 0); g.lineTo(S / 2, S); g.stroke(); g.setLineDash([]); }
  g.fillStyle = colour('goal'); g.beginPath(); g.arc(x(c1), y(r1), u * .27, 0, 7); g.fill();
  if (at) line(0, at, u * .24, colour('walk')); const [r, c] = P[at]; g.fillStyle = colour('walk'); g.beginPath(); g.arc(x(c), y(r), u * .3, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = Math.max(1.5, u * .07); g.stroke();
}
// the bits of path that the labyrinth and its image left-right do not share: [from, to, does it belong to the labyrinth itself]
function leftover() { const name = (a, b) => { const p = key(...a), q = key(...b); return p < q ? p * 4096 + q : q * 4096 + p; }, flip = ([r, c]) => [r, F.n - 1 - c], own = new Set(), out = []; for (let i = 1; i < P.length; i++) own.add(name(P[i - 1], P[i])); for (let i = 1; i < P.length; i++) { const a = flip(P[i - 1]), b = flip(P[i]); if (!own.has(name(a, b))) { out.push([a, b, false], [P[i - 1], P[i], true]); } } return out; }
/* ---- walking ---- */
function to(i) { i = Math.max(0, Math.min(P.length - 1, i)); if (i == at) return; at = i; tell(); draw(); }
function rest() { if (walking) { clearInterval(walking); walking = 0; tell(); } }
$('go').onclick = () => { if (walking) return rest(); if (at == P.length - 1) to(0); walking = setInterval(() => { to(at + 1); if (at == P.length - 1) rest(); }, 280); tell(); };
$('back').onclick = () => { rest(); to(0); };
const square = e => { const b = cv.getBoundingClientRect(), u = b.width / (F.n + .5); return [(e.clientX - b.left) / u - .25, (e.clientY - b.top) / u - .25]; };   // column and row, with fractions
const near = e => { if (!F) return false; const [x, y] = square(e), [r, c] = P[at]; return Math.hypot(x - c - .5, y - r - .5) < 1.6; };
let held = null;
// the finger leads the light: only along the path, a square at a time, forwards or back (up to three squares, for fingers that cut a corner or a narrow bend); whoever cuts through a hedge has to come back to the light
function lead(e) { const [x, y] = square(e), [x0, y0] = held, k = Math.max(1, Math.ceil(Math.hypot(x - x0, y - y0) * 4)); let i = at; for (let s = 1; s <= k; s++) { const w = where.get(key(Math.floor(y0 + (y - y0) * s / k), Math.floor(x0 + (x - x0) * s / k))); if (w !== undefined && Math.abs(w - i) < 4) i = w; } held = [x, y]; to(i); }
cv.addEventListener('touchstart', e => { if (e.touches.length == 1 && near(e.touches[0])) e.preventDefault(); }, { passive: false });       // elsewhere the page can still be moved with the finger
cv.onpointerdown = e => { if (!near(e)) return; rest(); held = square(e); try { cv.setPointerCapture(e.pointerId); } catch (x) { /* the finger is already gone */ } cv.style.cursor = 'grabbing'; cv.focus({ preventScroll: true }); };
cv.onpointermove = e => { if (held) lead(e); }; cv.onpointerup = cv.onpointercancel = () => { held = null; cv.style.cursor = ''; };
const ARROWS = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' }, OTHER = { up: 'down', down: 'up', left: 'right', right: 'left' };
cv.onkeydown = e => { const w = ARROWS[e.key]; if (!w || !F) return; e.preventDefault(); rest(); if (at < P.length - 1 && step(at + 1) == w) to(at + 1); else if (at && OTHER[step(at)] == w) to(at - 1); };
/* ---- which one ---- */
document.querySelectorAll('[name=kind]').forEach(b => b.onchange = () => choose(b.value));
$('less').onclick = () => F && show(no - 1); $('more').onclick = () => F && show(no + 1); $('any').onclick = () => F && show(Math.floor(Math.random() * F.total)); $('num').onchange = () => { const k = parseInt($('num').value.replace(/\D/g, ''), 10); if (k >= 1 && k <= F.total) show(k - 1); else $('num').value = num(no + 1); };
$('rub').onchange = () => { tell(); draw(); }; addEventListener('resize', draw); matchMedia('(prefers-color-scheme: dark)').addEventListener('change', draw);
const first = choose(document.querySelector('[name=kind]:checked').value);       // a browser may remember the choice when the page is loaded again
