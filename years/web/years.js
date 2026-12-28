'use strict';
// DATA: one entry per number of changes: '' none known; else kind of the first six (0 slow, 1 quick), the place of rounds in it (0 to 5), and the calls, three to a letter
const DATA = 'TOUCHES'.split(' '), NO = new Set('IMPOSSIBLE'.split(' ').flatMap(s => { const [a, b] = s.split('-').map(Number); return Array.from({ length: (b || a) - a + 1 }, (_, i) => a + i); }));
const $ = id => document.getElementById(id), IN = [[3, 1, 3, 1, 3], [1, 3, 1, 3, 1]], MADE = { p: [7], b: [5], s: [5, 6, 7] }, LETTERS = 'abcdefghijklmnopqrstuvwxyzA';
const callsOf = d => { const cut = +d[2]; let s = ''; for (const c of d.slice(3)) { const k = LETTERS.indexOf(c); s += 'pbs'[Math.floor(k / 9)] + 'pbs'[Math.floor(k / 3) % 3] + 'pbs'[k % 3]; } return cut ? s.slice(0, -cut) : s; };
/* ---- the touch ---- */
function change(r, made) { const q = r.slice(); for (let i = 1; i <= 7;) if (made.includes(i)) i++; else { [q[i - 1], q[i]] = [q[i], q[i - 1]]; i += 2; } return q; }
// a hall: which four bells are in front, and whether they stand in an even or an odd order
function hall(r) { let odd = 0; for (let a = 0; a < 4; a++) for (let b = a + 1; b < 4; b++) if (r[a] > r[b]) odd ^= 1; return r.slice(0, 4).sort().join('') + odd; }
// the 70 halls round a circle: renaming every bell to the next one turns the map by a seventh; the order inside a seventh is from order.py
const PLACE = {}, SEAT = [6, 1, 5, 0, 4, 9, 3, 8, 2, 7], TURN = [5, 2, 5, 2, 5, 1, 3, 6, 3, 6]; { const next = h => { const f = [...h.slice(0, 4)].map(Number); if (h[4] == '1') [f[0], f[1]] = [f[1], f[0]]; return hall(f.map(x => x % 7 + 1).concat([0])); }; let k = 0; for (let a = 1; a < 5; a++) for (let b = a + 1; b < 6; b++) for (let c = b + 1; c < 7; c++) for (let d = c + 1; d < 8; d++) for (const o of '01') { let h = '' + a + b + c + d + o; if (h in PLACE) continue; for (let i = 0; i < 7; i++) { PLACE[h] = (i + TURN[k]) % 7 * 10 + SEAT[k]; h = next(h); } k++; } }
function touch(n) {
  const d = DATA[n]; if (!d) return null; let kind = +d[0], at = +d[1], r = [1, 2, 3, 4, 5, 6, 7], k = 0; const calls = callsOf(d), rows = [r], said = {}, sixes = [];
  let first = 0; const close = to => { const a = Math.max(0, first), h = hall(rows[a]), rest = rows.slice(a + 1, to + 1).map(hall).find(x => x != h); sixes.push({ from: first, to, a: h, b: rest || h, swap: 0 }); };
  first = -at; while (rows.length <= n) { if (at < 5) r = change(r, IN[kind][at++] == 3 ? [3] : [1]); else { close(rows.length - 1); const c = calls[k++]; r = change(r, MADE[c]); if (c != 'p') said[rows.length] = c == 'b' ? 'Bob!' : 'Single!'; kind = 1 - kind; at = 0; first = rows.length; } rows.push(r); }
  close(n); const own = sixes.filter(x => x.to > Math.max(0, x.from)); return { n, rows, said, sixes, calls, start: +d[1], kind: +d[0], used: k, own };
}
/* ---- the sound ---- */
const ROW = 60 / 28, BLOW = 2 * ROW / 17, TONES = [[.5, .26, 2.4], [1, .42, 1.3], [1.2, .40, 1.1], [1.5, .13, .8], [2, .80, 1.1], [2.52, .22, .55], [3.01, .45, .6], [4.1, .28, .38], [5.33, .16, .24], [6.6, .09, .16]], SCALE = [12, 11, 9, 7, 5, 4, 2, 0], TENOR = 370;
let ctx = null, out = null, bells = null;
function bell(n) {
  const rate = ctx.sampleRate, f = TENOR * 2 ** (SCALE[n] / 12), long = 1.15 - SCALE[n] * .03, b = ctx.createBuffer(1, Math.ceil(rate * 6), rate), x = b.getChannelData(0), end = x.length;
  for (const [h, a, d] of TONES) { const w = 2 * Math.PI * f * h / rate, down = Math.exp(-1 / (d * long * rate)), pair = 2 * Math.PI * .7 * h / rate; let v = a; if (f * h > rate * .45) continue; for (let i = 0; i < end; i++) { x[i] += v * Math.sin(w * i) * (1 + .18 * Math.cos(pair * i)); v *= down; } }
  const rise = .0025 * rate, fall = .4 * rate; for (let i = 0; i < rise; i++) x[i] *= i / rise; for (let i = 0; i < fall; i++) x[end - 1 - i] *= i / fall; return b;
}
function desk() { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); out = ctx.createDynamicsCompressor(); const g = ctx.createGain(), e = ctx.createGain(); out.threshold.value = -14; out.ratio.value = 6; g.gain.value = .2; e.gain.value = .75; g.connect(out); out.input = g; out.connect(e); e.connect(ctx.destination); } }
function ready() { desk(); if (!bells) bells = SCALE.map((_, n) => bell(n)); }
/* ---- running: P is the place in the touch, in rows; two rows of rounds before it when it is rung ---- */
let N = 0, Q = null, P = 0, run = null, grow = null, timer = 0; const LEAD = 4;
const when = (i, place) => (i >> 1) * 2 * ROW + ((i & 1) * 8 + place) * BLOW;    // i counts from the first round rung
const rowOf = i => i < LEAD ? [1, 2, 3, 4, 5, 6, 7] : Q.rows[Math.min(Q.n, i - LEAD + 1)] || Q.rows[Q.n], last = () => Q.n + LEAD - 1 + 2;
function plan() {
  if (!run) return; const now = ctx.currentTime - run.zero, to = now + (document.hidden ? 2.6 : .5);
  for (; run.next < run.end; run.next++) { const i = Math.floor(run.next / 8), z = run.next % 8, t = when(i, z); if (t > to) break; if (t < now - .3) continue; const x = ctx.createBufferSource(); x.buffer = bells[z == 7 ? 7 : rowOf(i)[z] - 1]; x.connect(out.input); x.start(Math.max(ctx.currentTime, run.zero + t)); run.on.add(x); x.onended = e => run && run.on.delete(e.target); }
  if (now > when(last(), 7) + 1.5) { P = Q.n; stop(); }
}
async function start() {
  halt(); if (!Q) return; const mine = Q; $('play').textContent = 'Stop'; desk(); const awake = ctx.resume(); if (!bells) await new Promise(r => setTimeout(r, 30)); ready(); try { await awake; } catch (e) { /* then without sound */ } if (run || Q !== mine || $('play').textContent != 'Stop') { if (!run) $('play').textContent = 'Ring'; return; } let i = P >= Q.n ? 0 : P < 1 ? 0 : Math.floor(P) + LEAD - 1; i -= i % 2;
  run = { zero: ctx.currentTime + .15 - when(i, 0), next: i * 8, end: (last() + 1) * 8, on: new Set() }; timer = setInterval(plan, 100); plan(); $('play').textContent = 'Stop';
}
function stop() { if (!run) return; for (const x of run.on) { try { x.stop(); } catch (e) { /* not begun */ } } run = null; clearInterval(timer); $('play').textContent = 'Ring'; tell(); }
function halt() { if (!run) $('play').textContent = 'Ring'; if (grow) { grow = null; $('watch').textContent = 'Watch it grow'; } stop(); }
function place() { // which row is being rung
  if (run) { const t = ctx.currentTime - run.zero; let i = Math.max(0, Math.floor(t / ROW) + 1); while (i > 0 && when(i, 0) > t) i--; P = Math.max(0, Math.min(Q.n, i - LEAD + 1)); }
  else if (grow) { const u = (performance.now() - grow.t0) / grow.long; P = Math.min(Q.n, Math.floor(u * Q.n)); if (u >= 1) { halt(); tell(); } } return P;
}
/* ---- choosing a number ---- */
let MESSAGE = '', slow = 0; const say = () => { $('says').textContent = MESSAGE; };
function pick(n, keep) {
  n = Math.max(1, Math.min(5040, Math.round(n) || 1)); halt(); N = n; if (!keep) $('n').value = n; Q = touch(n); P = Q ? Q.n : 0; $('t').max = Q ? Q.n : 1; $('t').disabled = $('play').disabled = $('watch').disabled = !Q; for (const k of ['', '2']) { $('less' + k).disabled = n == 1; $('more' + k).disabled = n == 5040; } let s;
  if (Q) { const c = k => Q.calls.split(k).length - 1, b = c('b'), g = c('s'), min = Math.round(n * ROW / 60), kinds = [b && `${b} ${b == 1 ? 'bob' : 'bobs'}`, g && `${g} ${g == 1 ? 'single' : 'singles'}`].filter(x => x).join(' and ') || 'nothing at all'; s = `${n} changes, and no row twice. The conductor calls ${kinds}. At the usual pace it takes ${min < 1 ? 'less than a minute' : min < 60 ? min + (min == 1 ? ' minute' : ' minutes') : Math.floor(min / 60) + ' h' + (min % 60 ? ' ' + min % 60 + ' min' : '')}.` + (n == 5040 ? ' That is a peal, all there are.' : ''); $('calls').textContent = `${n} changes; rounds is row ${Q.start + 1} of a ${Q.kind ? 'quick' : 'slow'} six\n` + Q.calls.match(/.{1,10}/g).join(' '); }
  else { s = NO.has(n) ? (n > 5000 ? `${n} changes can’t be rung: whichever sixes one leaves out, the walk or the bells don’t come home. See below.` : `${n} changes can’t be rung. A search through every beginning found no way back in so few.`) : `I don’t know whether ${n} changes can be rung. I found no touch, and no reason against one.`; $('calls').textContent = '–'; }
  MESSAGE = s; clearTimeout(slow); slow = keep ? setTimeout(say, 350) : (say(), 0); $('square').textContent = n + (Q ? ' can be rung.' : NO.has(n) ? ' can’t be rung.' : ': I don’t know.'); $('up').hidden = !Q; try { history.replaceState(null, '', '#' + n); } catch (e) { /* opened as a file */ } tell(); field(); dirty = true;
}
const whole = x => x.from >= 0 && x.to - x.from == 5;
function tell() {
  const p = place(); let w = ''; if (Q) { $('t').value = p; const c = Q.own, part = [whole(c[0]) ? '' : 'the first', whole(c[c.length - 1]) ? '' : 'the last'].filter(x => x); w = p >= Q.n && !run ? `All of it: ${Q.n} changes, ${c.length} times over a bridge` + (part.length ? `, ${part.join(' and ')} one in part` : '') + '.' : p < 1 ? 'Rounds: the bells in order' : `Change ${p} of ${Q.n}, bridge ${c.filter(x => x.from <= p).length}`; }
  $('where').textContent = w; $('t').setAttribute('aria-valuetext', w);
}
$('n').oninput = () => { const v = +$('n').value; if (v == N) return say(); if (v >= 1 && v <= 5040 && Number.isInteger(v)) pick(v, true); else { clearTimeout(slow); $('says').textContent = $('n').value ? 'Numbers from 1 to 5040, please. Seven bells have no more orders than that.' : ''; } }; $('n').onchange = () => { const v = +$('n').value; if (v >= 1 && v <= 5040 && v != N) pick(v); else { $('n').value = N; say(); } };
for (const k of ['', '2']) { $('less' + k).onclick = () => pick(N - 1); $('more' + k).onclick = () => pick(N + 1); }
$('any').onclick = () => { let n; do n = 1 + Math.floor(Math.random() * 5040); while (!DATA[n]); pick(n); };
$('play').onclick = () => run || $('play').textContent == 'Stop' ? halt() : start(); $('t').oninput = e => { const was = run || $('play').textContent == 'Stop', to = +e.target.value; halt(); P = to; if (was) start(); tell(); };
$('watch').onclick = () => { if (grow) { halt(); return tell(); } halt(); if (!Q) return; const from = P >= Q.n ? 0 : P / Q.n, long = 4000 + Q.n * 6; grow = { long, t0: performance.now() - from * long }; $('watch').textContent = 'Stop'; };
addEventListener('hashchange', () => { const n = +location.hash.slice(1); if (n && n != N) { pick(n); $('pick').scrollIntoView({ block: 'start' }); } });
/* ---- pictures ---- */
const C = { town: $('town'), rows: $('rows'), field: $('field') }, G = {}; for (const k in C) G[k] = C[k].getContext('2d'); let dirty = true, seen = '', D = 1; const INK = '#14263a', SERIF = '"Iowan Old Style","Palatino Linotype",Palatino,"URW Palladio L",P052,Georgia,serif';
const spot = (h, r, cx, cy) => { const a = 2 * Math.PI * (PLACE[h] + .5) / 70 - Math.PI / 2; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
const ALL = (() => { const s = []; const rec = r => { if (r.length == 7) { s.push(r); return; } for (let x = 1; x < 8; x++) if (!r.includes(x)) rec([...r, x]); }; rec([]); const m = {}; for (const r of s) { const h = hall(r), g = hall(change(r, [1])), a = h < g ? h + g : g + h; m[a] = [h, g]; } return Object.values(m); })();
function bridge(g, a, b, r, cx, cy, side) { const [x, y] = spot(a, r, cx, cy), [u, v] = spot(b, r, cx, cy); const d = Math.hypot(x - u, y - v) / (2 * r), pull = 1 - .62 * d; g.moveTo(x, y); g.quadraticCurveTo(cx + ((x + u) / 2 - cx) * pull + side * (v - y) * .035, cy + ((y + v) / 2 - cy) * pull - side * (u - x) * .035, u, v); }
function fit(c, g) { const w = c.clientWidth, h = c.clientHeight; if (c.width != Math.round(w * D) || c.height != Math.round(h * D)) { c.width = Math.round(w * D); c.height = Math.round(h * D); dirty = true; } g.setTransform(D, 0, 0, D, 0, 0); return [w, h]; }
// the colour of a bridge: early ones blue-green, late ones red
const tint = u => { const a = [15, 111, 120], b = [217, 154, 28], c = [179, 48, 63], m = (p, q, t) => p.map((x, i) => Math.round(x + (q[i] - x) * t)); return 'rgb(' + (u < .5 ? m(a, b, u * 2) : m(b, c, u * 2 - 1)).join() + ')'; };
function town(p) {
  const g = G.town, [w, h] = fit(C.town, g), cx = w / 2, cy = h / 2, r = Math.min(w, h) / 2 - 22; g.clearRect(0, 0, w, h); g.lineWidth = .7; g.strokeStyle = 'rgba(20,38,58,.15)'; g.beginPath(); for (const [a, b] of ALL) { bridge(g, a, b, r, cx, cy, 1); bridge(g, a, b, r, cx, cy, -1); } g.stroke();
  if (Q) {
    const thin = Math.max(1.05, 2.6 - Q.n / 1500), whole = !run && !grow && p >= Q.n, used = {}; g.lineWidth = thin; let here = null;
    for (const s of Q.sixes) { if (s.from > p) break; const key = s.a < s.b ? s.a + s.b : s.b + s.a; const side = used[key] ? -1 : 1; used[key] = 1; g.globalAlpha = whole ? .85 : .55; g.strokeStyle = tint(Math.max(0, s.from) / Q.n); g.beginPath(); bridge(g, s.a, s.b, r, cx, cy, side * (s.a < s.b ? 1 : -1)); g.stroke(); here = [s, side * (s.a < s.b ? 1 : -1)]; }
    g.globalAlpha = 1; if (here && !whole) { const [s, side] = here; g.lineWidth = 4.5; g.strokeStyle = '#b3303f'; g.beginPath(); bridge(g, s.a, s.b, r, cx, cy, side); g.stroke(); const [x, y] = spot(hall(Q.rows[Math.min(p, Q.n)]), r, cx, cy); g.fillStyle = '#b3303f'; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); }
  }
  for (const k in PLACE) { const [x, y] = spot(k, r, cx, cy); g.fillStyle = INK; g.beginPath(); g.arc(x, y, w < 500 ? 2.4 : 3.2, 0, 7); g.fill(); }
  if (!Q) { g.font = `600 ${Math.min(w, h) * .13}px ${SERIF}`; g.textAlign = 'center'; g.textBaseline = 'middle'; const t = NO.has(N) ? 'impossible' : 'unknown', m = g.measureText(t).width; g.fillStyle = 'rgba(248,250,251,.88)'; g.fillRect(cx - m / 2 - 16, cy - h * .09, m + 32, h * .18); g.fillStyle = NO.has(N) ? '#27394c' : '#9a6a08'; g.fillText(t, cx, cy); }
}
const LINE = 7;
function ladder(p) {
  const g = G.rows, [w, h] = fit(C.rows, g); g.clearRect(0, 0, w, h); if (!Q) return; const step = h < 200 ? 21 : 24, dx = Math.min(24, (w - 60) / 7), x0 = w / 2 - dx * 3.5 - 8, base = h - step * .9, lo = Math.max(0, p - Math.ceil(h / step)), y = k => base - (p - k) * step;
  g.font = `17px "Source Code Pro","DejaVu Sans Mono",Consolas,Menlo,monospace`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeStyle = 'rgba(179,48,63,.5)'; g.lineWidth = 2.2; g.beginPath(); for (let k = lo; k <= p; k++) { const x = x0 + Q.rows[k].indexOf(LINE) * dx; k == lo ? g.moveTo(x, y(k)) : g.lineTo(x, y(k)); } g.stroke();
  for (const s of Q.sixes) if (s.to >= lo && s.to < p) { g.strokeStyle = 'rgba(20,38,58,.22)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x0 - 10, y(s.to) + step / 2); g.lineTo(x0 + 7 * dx + 10, y(s.to) + step / 2); g.stroke(); }
  for (let k = lo; k <= p; k++) { Q.rows[k].forEach((n, z) => { g.fillStyle = n == LINE ? '#b3303f' : INK; g.fillText(n, x0 + z * dx, y(k)); }); g.fillStyle = '#8496a5'; g.fillText('8', x0 + 7 * dx, y(k)); if (Q.said[k]) { g.fillStyle = '#0f6f78'; g.font = '14px "Gill Sans","Gill Sans Nova",Calibri,"Noto Sans",sans-serif'; g.textAlign = 'left'; g.fillText(Q.said[k][0].toLowerCase(), x0 + 7 * dx + 16, y(k)); g.textAlign = 'center'; g.font = `17px "Source Code Pro","DejaVu Sans Mono",Consolas,Menlo,monospace`; } }
}
const COLS = () => C.field.clientWidth < 500 ? 60 : 90;
function field() {
  const cols = COLS(), rows = Math.ceil(5040 / cols), z = C.field.clientWidth / cols; C.field.style.height = Math.round(z * rows) + 'px'; const g = G.field; fit(C.field, g); const gap = z > 6 ? .9 : .5; g.clearRect(0, 0, C.field.clientWidth, C.field.clientHeight);
  for (let n = 1; n <= 5040; n++) { g.fillStyle = NO.has(n) ? '#27394c' : DATA[n] ? '#9cc3c6' : '#d99a1c'; g.fillRect((n - 1) % cols * z, Math.floor((n - 1) / cols) * z, z - gap, z - gap); }
  g.strokeStyle = '#b3303f'; g.lineWidth = 2.5; g.strokeRect((N - 1) % cols * z - 1.5, Math.floor((N - 1) / cols) * z - 1.5, z + 2, z + 2);
}
const under = e => { const b = C.field.getBoundingClientRect(), cols = COLS(), z = b.width / cols, x = Math.floor((e.clientX - b.left) / z), y = Math.floor((e.clientY - b.top) / z), n = y * cols + x + 1; return x >= 0 && x < cols && n >= 1 && n <= 5040 ? n : 0; };
C.field.onclick = e => { const n = under(e); if (n) pick(n); }; for (const a of document.querySelectorAll('.best')) a.onclick = () => { if (N == +a.textContent) $('pick').scrollIntoView({ block: 'start' }); }; $('up').onclick = () => { $('pick').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); $('play').focus({ preventScroll: true }); }; C.field.onpointermove = e => { const n = under(e); C.field.title = n ? n + (NO.has(n) ? ': impossible' : DATA[n] ? '' : ': I don’t know') : ''; };
function frame() { if (!document.hidden) { D = Math.min(2, devicePixelRatio || 1); const p = place(), key = p + ' ' + !!run + !!grow + N; if (C.town.clientWidth * D != C.town.width && Math.abs(C.town.clientWidth * D - C.town.width) > 1) { dirty = true; field(); } if (dirty || key != seen) { seen = key; dirty = false; town(p); ladder(p); if (run || grow) tell(); } } requestAnimationFrame(frame); }
document.addEventListener('visibilitychange', () => { dirty = true; plan(); });
pick(+location.hash.slice(1) || 2027); requestAnimationFrame(frame);
