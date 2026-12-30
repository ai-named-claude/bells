'use strict';
const $ = id => document.getElementById(id), CALLS = { 2026: [KINDA, 'CALLSA'], 2027: [KINDB, 'CALLSB'] };
/* ---- the touches ---- */
const IN = [[3, 1, 3, 1, 3], [1, 3, 1, 3, 1]], MADE = { p: [7], b: [5], s: [5, 6, 7] };
function change(r, made) { const q = r.slice(); for (let i = 1; i <= 7;) if (made.includes(i)) i++; else { [q[i - 1], q[i]] = [q[i], q[i - 1]]; i += 2; } return q; }
function touch(year) { // the rows after rounds, the last one is rounds again; calls: which row is made by which call
  let [kind, calls] = CALLS[year], at = year == 2026 ? 3 : 5, r = [1, 2, 3, 4, 5, 6, 7], k = 0; const rows = [], said = {};
  while (rows.length < year) { if (at < 5) r = change(r, [IN[kind][at++]]); else { const c = calls[k++]; r = change(r, MADE[c]); if (c != 'p') said[rows.length] = c == 'b' ? 'Bob!' : 'Single!'; kind = 1 - kind; at = 0; } rows.push(r); }
  return { rows, said };
}
/* ---- the night, in seconds from midnight ---- */
const ROW = 60 / 28, BLOW = 2 * ROW / 17, BEFORE = 10, round = n => Array.from({ length: n }, () => [1, 2, 3, 4, 5, 6, 7]);
function part(year, start, after) { const q = touch(year), rows = [...round(BEFORE), ...q.rows, ...round(after)]; return { year, rows, said: q.said, start, end: start + rows.length * ROW, soft: year == 2026 }; }
const QUIET = 20, OLD = part(2026, 0, 6), NEW = part(2027, 48, 5); OLD.start = -QUIET - OLD.rows.length * ROW; OLD.end = -QUIET;
const PARTS = [OLD, NEW], FIRST = Math.floor(OLD.start) - 5, LAST = Math.ceil(NEW.end) + 8, STROKES = Array.from({ length: 12 }, (_, i) => i * 3);
const when = (p, i, place) => p.start + (i >> 1) * 2 * ROW + ((i & 1) * 8 + place) * BLOW;
const rowAt = (p, t) => { let i = Math.floor((t - p.start) / ROW) + 1; while (i > 0 && (i >= p.rows.length || when(p, i, 0) > t)) i--; return when(p, i, 0) > t ? -1 : i; };   // the row that is being rung
const placeOf = (p, i, bell) => bell == 8 ? 7 : p.rows[i].indexOf(bell);
/* ---- the sound ---- */
// parts of a bell's sound: how high (the strike note is 1), how strong, how long (seconds until it is down to a third)
const TONES = [[.5, .26, 2.4], [1, .42, 1.3], [1.2, .40, 1.1], [1.5, .13, .8], [2, .80, 1.1], [2.52, .22, .55], [3.01, .45, .6], [4.1, .28, .38], [5.33, .16, .24], [6.6, .09, .16]];
const SCALE = [12, 11, 9, 7, 5, 4, 2, 0], TENOR = 370; let ctx = null, out = null, bells = null, soft = null;
function bell(n, muffled) {
  const rate = ctx.sampleRate, f = TENOR * 2 ** (SCALE[n] / 12), long = 1.15 - SCALE[n] * .03, b = ctx.createBuffer(1, Math.ceil(rate * (muffled ? 3.5 : 6)), rate), x = b.getChannelData(0), end = x.length;
  for (const [h, a, d] of TONES) { const w = 2 * Math.PI * f * h / rate, amp = muffled ? a * .62 / (1 + (h * .75) ** 3) : a, down = Math.exp(-1 / (d * long * (muffled ? .7 : 1) * rate)), pair = 2 * Math.PI * .7 * h / rate; let v = amp; if (f * h > rate * .45) continue;
    for (let i = 0; i < end; i++) { x[i] += v * Math.sin(w * i) * (1 + .18 * Math.cos(pair * i)); v *= down; } }
  const rise = (muffled ? .012 : .0025) * rate, fall = .4 * rate; for (let i = 0; i < rise; i++) x[i] *= i / rise; for (let i = 0; i < fall; i++) x[end - 1 - i] *= i / fall;
  return b;
}
function desk(c) { const o = c.createDynamicsCompressor(), end = c.createGain(); o.threshold.value = -14; o.ratio.value = 6; o.input = c.createGain(); o.input.gain.value = .2; end.gain.value = .75; o.input.connect(o); o.connect(end); end.connect(c.destination); return o; }
function ready() {
  if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); out = desk(ctx); }
  if (!bells) { bells = SCALE.map((_, n) => bell(n, false)); soft = SCALE.map((_, n) => bell(n, true)); }
}
/* ---- running ---- */
// live: by the visitor's clock; armed: they have pressed a button, so the browser allows sound
let T = -62, run = null, live = false, armed = false, timer = 0, wake = null; const clamp = t => Math.max(FIRST, Math.min(LAST, t));
// every stroke from a on, before b: [time, bell, muffled]
function strokes(a, b) {
  const s = []; for (const p of PARTS) { if (b < p.start || a > p.end) continue; for (let i = Math.max(0, rowAt(p, a)); i < p.rows.length && when(p, i, 0) < b; i++) for (let k = 0; k < 8; k++) { const t = when(p, i, k); if (t >= a && t < b) s.push([t, k == 7 ? 8 : p.rows[i][k], p.soft && (i & 1) == 1]); } }
  for (const t of STROKES) if (t >= a && t < b) s.push([t, 8, false]); return s.sort((x, y) => x[0] - y[0]);
}
function plan() { if (!run) return; const now = run.now(), to = now + (document.hidden ? 2.6 : .5); for (const [t, n, m] of strokes(run.done, to)) { const x = ctx.createBufferSource(); x.buffer = (m ? soft : bells)[n - 1]; x.connect(out.input); x.start(Math.max(ctx.currentTime, run.zero + t)); run.on.add(x); x.onended = e => run && run.on.delete(e.target); } run.done = Math.max(run.done, to); if (now > LAST) stop(); }
async function start() {
  ready(); try { await ctx.resume(); } catch (e) { /* then without sound */ } if (run) stop();
  if (live && armed && inNight(toMidnight(new Date()))) T = toMidnight(new Date()) + .12;     // the sound may have needed a moment: take the clock again
  if (T >= LAST - 1) T = -62; const zero = ctx.currentTime + .12 - T; run = { zero, now: () => ctx.currentTime - zero, done: T, on: new Set() }; timer = setInterval(plan, 100); plan(); $('play').textContent = 'Stop';
  awake();
}
async function awake() { if (wake || !(run || live && armed)) return; try { const w = await navigator.wakeLock.request('screen'); if (wake || !(run || live && armed)) return w.release(); wake = w; w.addEventListener('release', () => { if (wake === w) wake = null; }); } catch (e) { /* the screen may sleep */ } }
function asleep() { if (wake && !run && !(live && armed)) { const w = wake; wake = null; w.release().catch(() => { }); } }
document.addEventListener('visibilitychange', () => { plan(); if (!document.hidden) { awake(); byClock(); } });     // in the back the timers run once a second only: plan further ahead at once
function stop() { if (!run) return; T = clamp(run.now()); for (const x of run.on) { try { x.stop(); } catch (e) { /* not begun */ } } run = null; clearInterval(timer); $('play').textContent = 'Ring'; asleep(); }
function go(t) { const was = run; if (was) stop(); T = clamp(t); if (was) start(); tell(); }
/* ---- by the visitor's clock ---- */
const toMidnight = d => (d - new Date(2027, 0, 1)) / 1000;     // seconds from the visitor's own midnight, there is only this one
const inNight = s => s > FIRST && s < LAST;
function byClock() { if (!live) return; const s = toMidnight(new Date()); if (inNight(s) && !armed) T = s; else if (inNight(s)) { if (!run) { T = s; start(); } else if (Math.abs(run.now() - s) > 3) go(s); } else if (run) stop(); tell(); }
setInterval(byClock, 1000);
function follow() { live = armed = true; $('live').setAttribute('aria-pressed', true); ready(); ctx.resume().catch(() => { }); if (run) stop(); awake(); byClock(); tell(); }
$('live').onclick = () => { if (live && armed) { free(); if (run) stop(); asleep(); tell(); } else follow(); };
const free = () => { live = false; $('live').setAttribute('aria-pressed', false); };
$('play').onclick = () => { if (live && !armed) return follow(); free(); run ? stop() : start(); tell(); };
$('t').min = FIRST; $('t').max = LAST; $('t').oninput = e => { free(); go(+e.target.value); };
document.querySelectorAll('[data-t]').forEach(b => b.onclick = () => { free(); const k = b.dataset.t; T = 0; go(k == 'begin' ? OLD.start - 3 : k == 'end' ? NEW.end - 60 : +k); if (!run) start(); });
/* ---- words ---- */
const two = n => String(n).padStart(2, '0'), hm = (t, s) => { const z = ((Math.floor(t) % 86400) + 86400) % 86400; return two(Math.floor(z / 3600)) + ':' + two(Math.floor(z / 60) % 60) + (s ? ':' + two(z % 60) : ''); };
$('from').textContent = hm(FIRST); $('to').textContent = hm(LAST);
function saying(t) {
  if (t < OLD.start) return 'The ringers take hold of their ropes';
  for (const p of PARTS) if (t < p.end && t >= p.start) { const i = rowAt(p, t) - BEFORE; return i < 0 ? 'Rounds: the bells in order' : i < p.year ? `Change ${i + 1} of ${p.year}, ${p.soft ? 'half-muffled' : 'open bells'}` : 'That’s all. Rounds again'; }
  if (t < 0) return 'Stand. The muffles come off'; if (t < 36) return `The clock strikes ${Math.min(12, Math.floor(t / 3) + 1)}`; if (t < NEW.start) return 'Happy new year'; return 'Stand';
}
function tell() {
  const t = run ? run.now() : T; $('clock').textContent = hm(t, true); $('what').textContent = saying(t); if (document.activeElement != $('t') || run) $('t').value = t;
  const s = toMidnight(new Date()), left = FIRST - s; let w = 'The night is laid out on the bar above. Take hold of it anywhere.';
  if (live) { if (inNight(s)) w = armed ? 'The tower goes by your clock.' : 'It is the night, and the tower goes by your clock. Press “Ring” to hear it.'; else if (left > 0) { const all = Math.ceil(left / 60), d = Math.floor(all / 1440), h = Math.floor(all / 60) % 24, m = all % 60; w = `Waiting for New Year’s Eve. The bells begin at ${hm(OLD.start)} by your clock, in ${d ? d + (d == 1 ? ' day, ' : ' days, ') : ''}${h ? h + (h == 1 ? ' hour, ' : ' hours, ') : ''}${m} min. If this page stays open in front, with the sound on and the device awake, they will ring by themselves.`; } else w = 'The ringing is over. Take hold of the bar above to hear it again.'; }
  if ($('note').textContent != w) $('note').textContent = w;
}
/* ---- pictures ---- */
const night = $('night'), rowsC = $('rows'), g = night.getContext('2d'), q = rowsC.getContext('2d'), still = matchMedia('(prefers-reduced-motion: reduce)'); let W = 0, H = 0, RW = 0, RH = 0, D = 1;
let seed = 5; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const STARS = Array.from({ length: 130 }, () => [rnd(), rnd() * .62, .4 + rnd() * 1.1, rnd() * 6]), FLAKES = Array.from({ length: 110 }, () => [rnd(), rnd(), .5 + rnd() * 1.5, rnd() * 6, .6 + rnd() * .8]);
const HOUSES = [[-.02, .105, .13], [.09, .075, .10], [.17, .085, .15], [.73, .085, .12], [.825, .10, .16], [.935, .09, .11]];   // left edge, width, height as shares of the picture
const WINDOWS = []; HOUSES.forEach(([x, w, h], k) => { for (const u of [.28, .68]) WINDOWS.push([x + w * u, h * .42, k]); });
const LIT = [9, 2, 6, 11, 0, 4, 7, 1, 10, 3, 8, 5];     // at each stroke of twelve one more window
function size() { D = Math.min(2, devicePixelRatio || 1); for (const [c, set] of [[night, (w, h) => { W = w; H = h; }], [rowsC, (w, h) => { RW = w; RH = h; }]]) { const w = c.clientWidth, h = c.clientHeight; if (c.width != Math.round(w * D) || c.height != Math.round(h * D)) { c.width = Math.round(w * D); c.height = Math.round(h * D); } set(w, h); } }
// where a bell stands: 0 mouth down, 180 mouth up. It strikes while it is rising, comes to rest upside down, and falls back the other way
const STRIKE = .78, SPEED = STRIKE * Math.PI / 1.15, RISE = (1 - STRIKE) * Math.PI / SPEED;
function swing(t0, hand0, t1, t) { // t0: the last stroke (hand0: was it a handstroke), t1: the next one; either may be missing
  const top = 174; let s = hand0 ? 1 : -1; if (t0 !== null && t - t0 < RISE) return s * top * -Math.cos(STRIKE * Math.PI + (t - t0) * SPEED); if (t1 !== null && t1 - t < 1.15) return s * top * Math.cos(STRIKE * Math.PI - (t1 - t) * SPEED); return s * top;
}
function bellState(n, t) { // angle, seconds since the last stroke, was it soft
  let a = null; for (const p of PARTS) { if (t < p.start - 1.3 || t > p.end + 9) continue; let i = Math.min(p.rows.length - 1, Math.max(-1, rowAt(p, t))), last = -1; for (let k = Math.min(p.rows.length - 1, i + 1); k >= Math.max(0, i - 1); k--) if (when(p, k, placeOf(p, k, n)) <= t) { last = k; break; }
    const t0 = last >= 0 ? when(p, last, placeOf(p, last, n)) : null, nx = last + 1 < p.rows.length ? when(p, last + 1, placeOf(p, last + 1, n)) : null; a = { angle: swing(t0, last >= 0 ? (last & 1) == 0 : false, nx, t), since: t0 === null ? 99 : t - t0, soft: p.soft && (last & 1) == 1 }; }
  a = a || { angle: -174, since: 99, soft: false }; if (n == 8 && t >= 0 && t < 40) { const k = Math.min(11, Math.floor(t / 3)); a.since = t - 3 * k; a.soft = false; } return a;
}
function drawBell(x, y, r, s, muffles, n) {
  g.save(); g.translate(x, y); if (s.since < 1.4) { const u = s.since / 1.4; g.strokeStyle = s.soft ? `rgba(143,180,232,${.35 * (1 - u)})` : `rgba(255,214,130,${.8 * (1 - u)})`; g.lineWidth = s.soft ? 1.5 : 2.5; g.beginPath(); g.arc(0, 0, r * (1.02 + u * .5), 0, 7); g.stroke(); }
  g.rotate((still.matches ? 180 : s.angle) * Math.PI / 180); g.strokeStyle = '#7d6a4a'; g.lineWidth = Math.max(1.5, r * .06); g.beginPath(); g.arc(0, 0, r * .96, 0, 7); for (let k = 0; k < 4; k++) { const a = k * Math.PI / 4; g.moveTo(-Math.cos(a) * r * .96, -Math.sin(a) * r * .96); g.lineTo(Math.cos(a) * r * .96, Math.sin(a) * r * .96); } g.stroke();
  const hit = Math.max(0, 1 - s.since / .5) * (s.soft ? .35 : 1), c = r * .82; g.fillStyle = `rgb(${190 + 60 * hit},${146 + 70 * hit},${74 + 90 * hit})`; g.fillRect(-r * .34, -r * .1, r * .68, r * .16);
  g.beginPath(); g.moveTo(-c * .34, r * .06); g.bezierCurveTo(-c * .42, c * .5, -c * .46, c * .7, -c * .74, c * .98); g.lineTo(c * .74, c * .98); g.bezierCurveTo(c * .46, c * .7, c * .42, c * .5, c * .34, r * .06); g.closePath(); g.fill(); g.strokeStyle = 'rgba(40,26,8,.55)'; g.lineWidth = 1; g.beginPath(); g.moveTo(-c * .6, c * .82); g.lineTo(c * .6, c * .82); g.stroke();
  g.fillStyle = '#2a2320'; g.beginPath(); g.arc(0, c * 1.06, r * .1, 0, 7); g.fill(); if (muffles) { g.fillStyle = '#5b3a1e'; g.beginPath(); g.arc(-r * .09, c * 1.06, r * .1, Math.PI / 2, Math.PI * 1.5); g.fill(); } g.restore();
  g.fillStyle = 'rgba(236,232,220,.75)'; g.font = `${Math.max(11, r * .3)}px Optima,Candara,"Noto Sans",sans-serif`; g.textAlign = 'center'; g.fillText(n, x, y + r * 1.36);
}
function scene(t) {
  const now = still.matches ? 0 : performance.now() / 1000, ground = H * .86; g.setTransform(D, 0, 0, D, 0, 0); let s = g.createLinearGradient(0, 0, 0, H); const joy = Math.max(0, Math.min(1, t / 36)); s.addColorStop(0, '#070c1c'); s.addColorStop(.6, '#142449'); s.addColorStop(1, joy ? `rgb(${40 + 40 * joy},${58 + 14 * joy},${96 + 6 * joy})` : '#283a60'); g.fillStyle = s; g.fillRect(0, 0, W, H);
  for (const [x, y, r, p] of STARS) { g.globalAlpha = .45 + .4 * Math.sin(now * .7 + p); g.fillStyle = '#fff'; g.beginPath(); g.arc(x * W, y * H, r * .8, 0, 7); g.fill(); } g.globalAlpha = 1;
  g.fillStyle = '#f4ecd2'; g.beginPath(); g.arc(W * .88, H * .15, Math.min(W, H) * .045, 0, 7); g.fill(); g.fillStyle = '#0b1428'; g.beginPath(); g.arc(W * .88 - Math.min(W, H) * .02, H * .15 - 3, Math.min(W, H) * .041, 0, 7); g.fill();
  g.fillStyle = '#1b2947'; g.beginPath(); g.moveTo(0, H * .8); g.bezierCurveTo(W * .25, H * .68, W * .4, H * .82, W * .6, H * .76); g.bezierCurveTo(W * .8, H * .7, W * .9, H * .78, W, H * .74); g.lineTo(W, H); g.lineTo(0, H); g.fill();
  const lit = t < 0 ? 0 : Math.min(12, Math.floor(t / 3) + 1);
  for (const [x, w, h] of HOUSES) { const a = x * W, b = w * W, c = h * H; g.fillStyle = '#0c1426'; g.fillRect(a, ground - c, b, c + 4); g.beginPath(); g.moveTo(a - b * .08, ground - c); g.lineTo(a + b / 2, ground - c - b * .45); g.lineTo(a + b * 1.08, ground - c); g.fill(); g.strokeStyle = '#dfe8f5'; g.lineWidth = 3; g.beginPath(); g.moveTo(a - b * .08, ground - c); g.lineTo(a + b / 2, ground - c - b * .45); g.lineTo(a + b * 1.08, ground - c); g.stroke(); }
  WINDOWS.forEach(([x, y], k) => { const on = LIT.indexOf(k) < lit, m = Math.min(W * .018, 11); g.fillStyle = on ? '#ffd57e' : '#1a2540'; if (on) { g.shadowColor = '#ffb84a'; g.shadowBlur = 14; } g.fillRect(x * W - m / 2, ground - y * H * 1.3, m, m * 1.25); g.shadowBlur = 0; });
  // the tower
  const cx = W * .47, tw = Math.min(W < 480 ? W * .66 : W * .42, H * .66), r = tw / 4 * .39, room = r * 6.2, top = H * (W < 480 ? .17 : .19), left = cx - tw / 2; g.fillStyle = '#2a2f3f'; g.fillRect(left - 8, top, tw + 16, ground - top + 6); g.fillStyle = '#343a4d'; for (let k = 0; k < 7; k++) g.fillRect(left - 12 + k * (tw + 24) / 6.55, top - 12, (tw + 24) / 6.55 * .58, 14); g.fillStyle = '#e8eef8'; for (let k = 0; k < 7; k++) g.fillRect(left - 12 + k * (tw + 24) / 6.55, top - 15, (tw + 24) / 6.55 * .58, 4);
  g.strokeStyle = '#444b61'; g.lineWidth = 1; for (let y = top + 14, k = 0; y < ground; y += 15, k++) { g.beginPath(); g.moveTo(left - 8, y); g.lineTo(left + tw + 8, y); g.stroke(); }
  const by = top + 16; g.fillStyle = '#17110c'; g.fillRect(left, by, tw, room); s = g.createRadialGradient(cx, by + room * .45, 10, cx, by + room * .45, tw * .75); s.addColorStop(0, t < 0 ? 'rgba(120,130,160,.28)' : 'rgba(255,190,90,.36)'); s.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = s; g.fillRect(left, by, tw, room);
  g.fillStyle = '#4a3522'; g.fillRect(left, by + r * 1.24 - 3, tw, 5); g.fillRect(left, by + r * 4.2 - 3, tw, 5); for (let n = 1; n <= 8; n++) { const k = (n - 1) % 4, z = n > 4 ? 1 : 0; drawBell(left + tw * (k + .5) / 4, by + r * (z ? 4.2 : 1.24), r * (.8 + n * .025), bellState(n, t), t < -14, n); }
  // its clock
  const cr = Math.min(tw * .13, (ground - by - room) * .3), cy = by + room + cr * 1.45; g.fillStyle = '#f2ead4'; g.beginPath(); g.arc(cx, cy, cr, 0, 7); g.fill(); g.strokeStyle = '#1c1a16'; g.lineWidth = 2; g.stroke(); for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; g.beginPath(); g.moveTo(cx + Math.sin(a) * cr * .8, cy - Math.cos(a) * cr * .8); g.lineTo(cx + Math.sin(a) * cr * .93, cy - Math.cos(a) * cr * .93); g.stroke(); } const m = t / 60; for (const [a, l, w] of [[m / 720, .5, 3.4], [m / 60, .76, 2.2]]) { const z = a * 2 * Math.PI; g.lineWidth = w; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.sin(z) * cr * l, cy - Math.cos(z) * cr * l); g.stroke(); }
  // a word from the conductor
  for (const p of PARTS) if (t >= p.start && t < p.end) { const i = rowAt(p, t) - BEFORE, w = shout(p, i); if (w) { g.font = '600 19px Optima,Candara,"Noto Sans",sans-serif'; g.textAlign = 'left'; const b = g.measureText(w).width, x = Math.min(W - b - 26, left + tw + 18), y = by + room * .62; g.fillStyle = '#f3c56b'; g.beginPath(); g.roundRect(x, y - 21, b + 22, 31, 9); g.fill(); g.fillStyle = '#231a05'; g.fillText(w, x + 11, y); } }
  g.fillStyle = '#e6edf7'; g.beginPath(); g.moveTo(0, ground + 3); g.bezierCurveTo(W * .3, ground - 7, W * .6, ground + 9, W, ground); g.lineTo(W, H); g.lineTo(0, H); g.fill(); g.fillStyle = 'rgba(120,150,200,.25)'; g.fillRect(0, H * .95, W, H * .05);
  g.fillStyle = 'rgba(255,255,255,.85)'; for (const [x, y, z, p, v] of FLAKES) { const yy = ((y + now * .035 * v) % 1) * H, xx = ((x + .012 * Math.sin(now * .6 + p) + 1) % 1) * W; g.beginPath(); g.arc(xx, yy, z, 0, 7); g.fill(); }
}
// a call is made at handstroke, two rows before the row that it changes; “That’s all” just before the bells are in order again
function shout(p, i) { return p.said[i + 2] || p.said[i + 1] || (i == -1 ? 'Go Stedman!' : i == p.year - 2 || i == p.year - 1 ? 'That’s all!' : ''); }
const LINE = 7;                       // the bell whose line is drawn
function ladder(t) {
  q.setTransform(D, 0, 0, D, 0, 0); q.clearRect(0, 0, RW, RH); const p = PARTS.find(p => t >= p.start - 3 && t < p.end + 6); const wide = RH < 200;
  if (t >= 0 && t < NEW.start - 3) { const n = Math.min(12, Math.floor(t / 3) + 1), u = t < 36 ? t % 3 : t - 36; q.fillStyle = `rgba(243,197,107,${t < 36 ? 1 - u * .28 : Math.min(1, u)})`; q.textAlign = 'center'; q.textBaseline = 'middle'; q.font = `${Math.min(RH * .6, t < 36 ? 110 : 78)}px "Bookman Old Style","URW Bookman",Bookman,"Noto Serif",Georgia,serif`; q.fillText(t < 36 ? n : '2027', RW / 2, RH / 2); }
  if (!p) return;
  const step = wide ? 25 : 27, dx = Math.min(26, (RW - 40) / 8), x0 = RW / 2 - dx * 3.5, base = RH - step * 1.1, i = rowAt(p, t), f = i < 0 ? 0 : Math.min(1, (t - when(p, i, 0)) / ROW), yy = k => base - (i + f - k) * step;
  q.font = `${wide ? 17 : 18}px "Source Code Pro","DejaVu Sans Mono",Consolas,Menlo,monospace`; q.textAlign = 'center'; q.textBaseline = 'middle'; const lo = Math.max(0, i - Math.ceil(RH / step));
  q.strokeStyle = 'rgba(243,197,107,.55)'; q.lineWidth = 2; q.beginPath(); let first = true; for (let k = lo; k <= i; k++) { const z = placeOf(p, k, LINE); if (when(p, k, z) > t) break; first ? q.moveTo(x0 + z * dx, yy(k)) : q.lineTo(x0 + z * dx, yy(k)); first = false; } q.stroke();
  for (let k = lo; k <= i; k++) for (let z = 0; z < 8; z++) { const w = when(p, k, z); if (w > t) break; const n = z == 7 ? 8 : p.rows[k][z], mute = p.soft && k & 1, fresh = t - w < .22; q.fillStyle = n == LINE ? '#f3c56b' : fresh ? '#fff' : mute ? 'rgba(143,180,232,.6)' : 'rgba(236,232,220,.9)'; q.fillText(n, x0 + z * dx, yy(k)); }
}
/* ---- the whole night as a clock: one turn is an hour, midnight at the top; each bell is a line ---- */
const spiral = $('spiral'), z = spiral.getContext('2d'), DIAL = { r: .347, turn: .0915, lane: .0097, x: .4806, y: .523 }, COLD = ['#8fa3c8', '#7f93ba', '#7186ae', '#6479a1', '#596d94', '#4f6288', '#c3cfe6'], WARM = ['#ffd75e', '#ff9f45', '#ff6f61', '#f0569b', '#a86bf0', '#4f9dff', '#3fd6b4']; let S = 0, face = null;
const spot = (t, place) => { const a = t / 1800 * Math.PI, r = DIAL.r + DIAL.turn * t / 3600 + (place - 3) * DIAL.lane; return [DIAL.x + r * Math.sin(a), DIAL.y - r * Math.cos(a)]; };     // in shares of the picture's width
function timeAt(x, y) { // the moment that lies under a point, or null
  const dx = x - DIAL.x, dy = DIAL.y - y, r = Math.hypot(dx, dy), a = (Math.atan2(dx, dy) / 2 / Math.PI + 1) % 1; let best = null, far = DIAL.turn * .55;
  for (let k = -2; k < 2; k++) { const t = 3600 * (a + k), d = Math.abs(r - DIAL.r - DIAL.turn * t / 3600); if (d < far && t > OLD.start - 60 && t < NEW.end + 60) { far = d; best = Math.max(OLD.start - 3, Math.min(NEW.end - 3, t)); } } return best;
}
function dial() { // drawn once for each size
  face = document.createElement('canvas'); face.width = face.height = Math.round(S * D); const c = face.getContext('2d'), k = S * D, ray = (a, r1, r2, x = DIAL.x, y = DIAL.y) => { c.moveTo((x + r1 * Math.sin(a)) * k, (y - r1 * Math.cos(a)) * k); c.lineTo((x + r2 * Math.sin(a)) * k, (y - r2 * Math.cos(a)) * k); }; c.lineJoin = c.lineCap = 'round';
  for (const p of PARTS) for (let n = 7; n; n--) { c.strokeStyle = (p.soft ? COLD : WARM)[n - 1]; c.lineWidth = Math.max(.7, k * .0012); c.beginPath(); p.rows.forEach((r, i) => { const [x, y] = spot(p.start + i * ROW, r.indexOf(n)); i ? c.lineTo(x * k, y * k) : c.moveTo(x * k, y * k); }); c.stroke(); }
  for (let m = 0; m < 60; m++) { c.strokeStyle = m % 5 ? 'rgba(223,230,245,.4)' : 'rgba(223,230,245,.75)'; c.lineWidth = Math.max(1, k * (m % 5 ? .0011 : .0022)); c.beginPath(); ray(m * Math.PI / 30, .196, m % 5 ? .19 : .18); c.stroke(); }
  const [x, y] = spot(14, 3); c.strokeStyle = '#ffe9a8'; c.lineWidth = Math.max(1, k * .0016); c.beginPath(); for (let m = 0; m < 12; m++) ray(m * Math.PI / 6, .004, m % 3 ? .014 : .021, x, y); c.stroke();
}
function hour(t) {
  const w = spiral.clientWidth; if (!w) return; if (w != S || spiral.width != Math.round(w * D)) { S = w; spiral.width = spiral.height = Math.round(w * D); dial(); }
  const k = S * D; z.setTransform(1, 0, 0, 1, 0, 0); z.clearRect(0, 0, k, k); z.drawImage(face, 0, 0); const u = Math.max(OLD.start, Math.min(NEW.end, t)), a = u / 1800 * Math.PI, [x0, y0] = [DIAL.x + .165 * Math.sin(a), DIAL.y - .165 * Math.cos(a)], [x1, y1] = spot(u, -1), [x2, y2] = spot(u, 7);
  z.lineCap = 'round'; z.strokeStyle = 'rgba(236,232,220,.55)'; z.lineWidth = Math.max(1, k * .0022); z.beginPath(); z.moveTo(x0 * k, y0 * k); z.lineTo((DIAL.x + .21 * Math.sin(a)) * k, (DIAL.y - .21 * Math.cos(a)) * k); z.stroke(); z.strokeStyle = '#fff'; z.lineWidth = Math.max(2, k * .004); z.beginPath(); z.moveTo(x1 * k, y1 * k); z.lineTo(x2 * k, y2 * k); z.stroke();
  z.textAlign = 'center'; z.textBaseline = 'alphabetic'; z.fillStyle = t < 0 ? '#c3cfe6' : '#fff4d6'; z.font = `${k * .088}px "Bookman Old Style","URW Bookman",Bookman,"Noto Serif",Georgia,serif`; z.fillText(t < 0 ? '2026' : '2027', DIAL.x * k, (DIAL.y + .018) * k); z.fillStyle = '#a9acba'; z.font = `${k * .034}px Optima,Candara,"Noto Sans",sans-serif`; z.fillText(hm(t), DIAL.x * k, (DIAL.y + .072) * k); if (spiral.getAttribute('aria-valuetext') != hm(t)) { spiral.setAttribute('aria-valuenow', Math.round(t)); spiral.setAttribute('aria-valuetext', hm(t)); }
}
const KEYS = { ArrowRight: 60, ArrowUp: 60, ArrowLeft: -60, ArrowDown: -60, PageUp: 600, PageDown: -600, Home: -1e5, End: 1e5 };     // the same with keys: a minute, ten minutes, the beginning, the end
spiral.onkeydown = e => { const d = KEYS[e.key]; if (d) { e.preventDefault(); const t = run ? run.now() : T; free(); go(Math.max(OLD.start - 3, Math.min(NEW.end - 3, t + d))); } else if (e.key == 'Enter' || e.key == ' ') { e.preventDefault(); $('play').click(); } };
spiral.setAttribute('aria-valuemin', FIRST); spiral.setAttribute('aria-valuemax', LAST);
spiral.onclick = e => { const b = spiral.getBoundingClientRect(), t = timeAt((e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height); if (t === null) return; free(); go(t); if (!run) start(); };
if (inNight(toMidnight(new Date()))) { live = true; $('live').setAttribute('aria-pressed', true); byClock(); }     // opened during the night itself
let told = 0; function frame() { if (live && !armed) T = clamp(toMidnight(new Date())); const t = run ? run.now() : T; if (!document.hidden) { size(); scene(t); ladder(t); if (Math.floor(t * 4) != told) { told = Math.floor(t * 4); tell(); hour(t); } else if (spiral.clientWidth != S) hour(t); } requestAnimationFrame(frame); }
tell(); requestAnimationFrame(frame);
