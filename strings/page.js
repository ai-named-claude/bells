const $ = q => document.querySelector(q), el = (t, x) => { const e = document.createElement(t); if (x != null) e.textContent = x; return e; };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, SCAN = 'https://archive.org/details/stringfiguresstu00jaynuoft/page/n', FINGER = { 1: 'thumb', 2: 'index', 3: 'middle finger', 4: 'ring finger', 5: 'little finger' };
const nameOf = f => f == 'T' ? 'The teeth' : (f[0] == 'L' ? 'Left ' : 'Right ') + FINGER[f[1]], mirror = f => (f[0] == 'L' ? 'R' : 'L') + f[1];
let fig = new Figure(), key = null, steps = [], step = 0, job = null, anim = null, going = false, pace = 1, wait = 0, free = false, snaps = [], undo = [], both = false, pick = null, drag = null, rush = -1, last = null, over = false, phase = 'before'; // of the current step: before, doing, after
const view = { cx: 0, cy: 0, k: 40 }, shown = {}; let sheet = { k: null, a: 0 }, W = 700, Hi = 440, dpr = 1, dirty = true, col = {}, FONT = 'sans-serif';
const colours = () => { const s = getComputedStyle(document.documentElement); for (const c of ['stage', 'hand', 'string', 'edge', 'ink', 'dim', 'now', 'line']) col[c] = s.getPropertyValue('--' + c).trim(); FONT = getComputedStyle(document.body).fontFamily; };
/* ---- the figure, step by step ---- */
// the six of the book, the ones that were found by trying (found.js), and those without a name (w1, w2, ...)
// and those that Roth drew without saying how they are made (roth.js), with "roth-" before the key
const made = {}, drawn = k => k.startsWith('roth-') && Object.hasOwn(ROTH, k.slice(5)) ? k.slice(5) : null;
function known(k) {
  if (Object.hasOwn(FIGURES, k)) return FIGURES[k]; if (Object.hasOwn(made, k)) return made[k]; const q = drawn(k); if (q) return made[k] = fromRoth(q); const n = /^w([1-9]\d*)$/.exec(k), L = Object.hasOwn(FOUND, k) ? FOUND[k][1] : n && WILD[n[1] - 1]; if (!L) return null;
  const s = sayAll(L.split(';')); return made[k] = { name: n ? `Number ${n[1]}, without a name` : FOUND[k][0], found: true, from: n ? 'This one was made by random movements, and I found no name for it. What do you see in it?' : 'Found by random movements in the night of 27 December 2026. The name is only what I see in it.',
    steps: [...s.steps, [`Draw the hands apart. The ${listed(s.held.map(f => PARTS[f]))} hold the figure.`, []]], end: endOf(s.held) }; }
// a figure after a drawing: the movements, and as the last step the string is laid into the drawing (lead.js)
function fromRoth(q) {
  const [name, plate, place, way, note, leftFirst] = ROTH[q], s = typeof way == 'string' ? sayAll(way.split(';')) : { steps: [null, ...way] }, A = OPEN_A.slice(); if (leftFirst) A.splice(2, 2, A[3], A[2]);
  const steps = [[leftFirst ? 'Opening A, the left index first.' : 'Opening A.', A], ...s.steps.slice(1)], box = steps.flatMap(x => x[1]);
  return { name, plate, place, note, sheet: q, from: note, steps: [...steps, ['Draw the hands apart, and lay the string as Roth drew it.', ['lead ' + q]]], end: [], box }; }
const stepsOf = F => F.steps.map(([t, L], i) => [t, i == F.steps.length - 1 ? [...L, ...F.end] : L]);
function choose(k, play = true) {
  key = k; const F = known(k); steps = F ? stepsOf(F) : []; fig = new Figure(); snaps = []; reset(); step = 0; free = !F; going = !!F && play;
  if (!F) { for (const s of OPEN_A) doStep(fig, s); }
  $('#name').textContent = F ? F.name : 'Your own'; $('#from').textContent = F ? F.from : 'Opening A, the way most of these figures begin: a loop behind thumbs and little fingers, and each index has fetched the string that crossed the other palm. Now drag a fingertip onto a string.';
  const p = $('#pic'); p.replaceChildren(); if (F && F.sheet) { const im = el('img'), a = el('a', `Plate ${F.plate}`), n = { I: 1, V: 5, X: 10 }, R = F.plate.split(',')[0]; im.src = SHEETS[F.sheet].img; im.alt = `Roth’s drawing: ${F.name}, held between two hands`; let v = 0; for (let i = 0; i < R.length; i++) v += n[R[i]] * (n[R[i + 1]] > n[R[i]] ? -1 : 1); a.href = SCAN + (436 + v) + '/mode/1up'; p.append(im, 'Drawn by W. E. Roth, 1902, ', a, `, from ${F.place}.`); }
  else if (F && !F.found) { const a = el('a', `The page in the book`); a.href = SCAN + F.leaf + '/mode/1up'; const b = el('a', F.trick ? 'its pictures' : 'the finished figure'); b.href = SCAN + F.figLeaf + '/mode/1up'; p.append(a, ' (p. ' + F.page + '), and ', b, ` (${F.trick ? 'p. ' + F.figPage : 'Fig. ' + F.fig + ', p. ' + F.figPage}).`); }
  $('#steps').replaceChildren(...steps.map(([t], i) => { const l = el('li'), b = el('button', t); b.onclick = () => jump(i, true); l.append(b); return l; }));
  document.querySelectorAll('#names button, #found button, #roth button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k == k)); if (F) $('#box').value = (F.box || [...F.steps.flatMap(s => s[1]), ...F.end]).join('\n'); else $('#box').value = OPEN_A.join('\n') + '\n';
  try{history.replaceState(null, '', F && k != 'osage' ? '#' + k : F ? location.pathname + location.search : '#own')}catch(e){/* opened as a file, or changed too often for Safari */} tell(); label(); dirty = true;
}
function reset() { job = anim = drag = last = null; phase = 'before'; pick = null; undo = []; over = false; rush = -1; wait = 0; for (const f in shown) if (f.length < 2) delete shown[f]; }
// one step as a chain of small steps
function* doing(i) { const L = steps[i][1]; for (const s of L) if (s.startsWith('lead ')) yield* leading(fig, SHEETS[s.slice(5)]); else yield* moves(fig, s); }
const onSheet = () => !free && phase != 'before' && steps[step] && steps[step][1][0]?.startsWith('lead ') ? steps[step][1][0].slice(5) : null; // the drawing on which the string is being laid
function begin(i) { step = i; phase = 'doing'; snaps[i] = fig.copy(); job = doing(i); anim = null; over = false; label(); }
function stand(i) { step = i; phase = 'before'; fig = snaps[i].copy(); snaps.length = i + 1; job = anim = null; over = false; rush = -1; }
const on = () => begin(phase == 'before' ? step : step + 1);
function jump(i, play) { // go to the beginning of step i; what has not been made yet is made in a hurry
  if (free) { free = false; undo = []; pick = null; tell(); }
  going = play; if (snaps[i]) { stand(i); if (play) on(); } else { const at = snaps.length - 1; if (at >= 0 && !job && phase != 'after') stand(at); rush = i; if (!job) on(); } label(); dirty = true;
}
function ended() { // a step is finished
  job = null; if (free) { label(); return; } phase = 'after';
  if (step + 1 < steps.length) { if (rush > step) { if (rush == step + 1) rush = -1; begin(step + 1); } else if (going) { wait = 650; } else { label(); } }
  else { over = true; going = false; rush = -1; label(); tell(); }
}
function hurry() { anim = null; if (!job) return; const j = job; try { let r; do r = j.next(); while (!r.done); if (job === j) ended(); } catch (e) { job = null; trouble(e); } dirty = true; }
/* ---- the clock ---- */
let then = 0;
function tick(now) {
  const dt = Math.min(60, now - then); then = now;
  if (anim) { anim.t += dt * pace * (rush >= 0 ? 8 : 1); if (anim.t >= anim.all) anim = null; dirty = true; }
  else if (job) {
    const t0 = performance.now(), many = rush >= 0 ? 4000 : Math.max(2, Math.round((onSheet() ? 16 : 9) * pace)); let r;
    for (let k = 0; k < many; k++) { try { r = job.next(); } catch (e) { job = null; trouble(e); break; } if (r.done) { ended(); break; } if (r.value) { if (rush < 0 && !(calm && !free)) anim = animate(r.value); if (anim) break; } if (performance.now() - t0 > 11) break; }
    dirty = true;
  } else if (going && !free && !drag) { wait -= dt * pace; if (wait <= 0) on(); }
  if (ease(dt) || dirty) { paint(); dirty = false; }
  requestAnimationFrame(tick);
}
function animate(e) {
  if (e.hook) { const l = e.info.line; let L = 0; for (let i = 1; i < l.length; i++) L += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]); const way = 260 + 75 * L, out = e.fetched ? 0 : way; return { f: e.hook, info: e.info, before: e.info.before, t: 0, out, all: out + way, kind: 'hook' }; }
  if (e.slip) return { f: e.slip, info: e.info, t: 0, all: 620, kind: 'slip' };
  return null; }
const soft = v => v * v * (3 - 2 * v);
// a picture of Roth's in the colour of the ink: the darker, the less transparent
const ink = {};
function inked(k) {
  const g = ink[k] ??= { im: new Image() }; if (!g.im.src) { g.im.onload = () => { dirty = true; }; g.im.src = SHEETS[k].img; } if (!g.im.complete || !g.im.naturalWidth) return null; if (g.col == col.ink) return g.c;
  const c = g.c = el('canvas'), w = c.width = g.im.naturalWidth, h = c.height = g.im.naturalHeight, x = c.getContext('2d'); x.fillStyle = col.ink; x.fillRect(0, 0, 1, 1); const [r, b, u] = x.getImageData(0, 0, 1, 1).data; x.drawImage(g.im, 0, 0); const d = x.getImageData(0, 0, w, h); for (let i = 0; i < d.data.length; i += 4) { d.data[i + 3] = 255 - d.data[i]; d.data[i] = r; d.data[i + 1] = b; d.data[i + 2] = u; } x.putImageData(d, 0, 0); g.col = col.ink; return c; }
function onWay(line, v) { const c = cut(line.map(q => [q[0], q[1], 0]), v); return c[c.length - 1]; }
/* ---- the picture ---- */
function ease(dt) { // fingers fold away and come back; the picture draws back when the teeth help
  const q = onSheet(), B = q && SHEETS[q].box; let busy = false; const want = {}; for (const f in fig.pegs) want[f] = q ? 0 : fig.pegs[f].on || (anim && anim.f == f) || (drag && drag.f == f) ? 1 : 0; for (const f in shown) if (!(f in want)) want[f] = 0;
  for (const f in want) { const a = shown[f] ?? (f.length > 1 ? 1 : 0), d = want[f] - a, m = Math.min(Math.abs(d), dt / 260); shown[f] = a + Math.sign(d) * m; if (m > 0) busy = true; }
  if (q && sheet.k != q) sheet = { k: q, a: 0 }; { const d = (q ? 1 : 0) - sheet.a, m = Math.min(Math.abs(d), dt / (q ? 2600 : 300)); sheet.a += Math.sign(d) * m; if (m > 0) busy = true; }
  const T = fig.pegs.T && fig.pegs.T.on, k = B ? Math.min(W / (B[2] + 0.4), Hi / (B[3] + 0.8)) : T ? Math.min(W / 13.6, Hi / 10.2) : Math.min(W / 14.1, Hi / 8.5), cy = B ? (SHEETS[q].turned ? -1 : 1) * (B[1] - B[3] / 2) : T ? -1.0 : 0, u = then && dt < 60 ? Math.min(1, dt / (B ? 900 : 220)) : 1;
  if (Math.abs(view.k - k) > 0.02 || Math.abs(view.cy - cy) > 0.002) { view.k += u * (k - view.k); view.cy += u * (cy - view.cy); busy = true; } return busy; }
function tipsNow() { const t = {}; for (const f in fig.pegs) { const g = fig.pegs[f], s = shown[f] ?? 1, back = f.length > 1 ? (1 - s) * 1.7 * (f[0] == 'L' ? -1 : 1) : 0; t[f] = [g.x + back, g.y, f.length > 1 ? 0.25 + 0.75 * s : s]; }
  if (fig.pegs.U) for (const f in t) if (f.length > 1) t[f][2] = 0; return t; }
function paint() {
  const c = $('#c'), x = c.getContext('2d'); x.setTransform(dpr, 0, 0, dpr, 0, 0); let p = fig.p; const tips = tipsNow();
  if (anim && anim.kind == 'hook') { const v = anim.t < anim.out ? soft(anim.t / anim.out) : 1 - soft((anim.t - anim.out) / (anim.all - anim.out)), l = anim.info.line, home = tips[anim.f]; // v: 0 at home, 1 at the string
    p = anim.t < anim.out ? anim.before : anim.info.partial(1 - v); const q = onWay(l, 1 - v), g = fig.pegs[anim.f], e = l[l.length - 1], u = Math.max(0, 1 - v * 6); tips[anim.f] = [q[0] + u * (g.x - e[0]), q[1] + u * (g.y - e[1]), 1]; }
  if (anim && anim.kind == 'slip') p = anim.info.partial(soft(anim.t / anim.all));
  if (drag && drag.moved) { tips[drag.f] = [drag.x, drag.y, 1]; if (both && drag.f != 'T') tips[mirror(drag.f)] = [-drag.x, drag.y, 1]; }
  const under = sheet.a > 0 && (X => { const S = SHEETS[sheet.k], [l, t, w, h] = S.box, i = inked(sheet.k); if (!i) return; X.save(); X.globalAlpha = soft(sheet.a) * 0.85; X.translate(W / 2 + view.k * (l - view.cx), Hi / 2 + view.k * view.cy); if (S.turned) X.scale(1, -1); X.drawImage(i, 0, -view.k * t, view.k * w, view.k * h); X.restore(); });
  drawStage(x, { w: W, h: Hi, view, p, under, tips, col, pick, target: drag && drag.to, font: FONT, width: W < 520 ? 0.17 : 0.14 });
}
function size() { dpr = Math.min(2.5, devicePixelRatio || 1); W = $('#stage').clientWidth; Hi = Math.round(W * (W < 520 ? 0.72 : 0.61)); const c = $('#c'); c.width = W * dpr; c.height = Hi * dpr; c.style.height = Hi + 'px'; dirty = true; }
/* ---- what is written ---- */
function label() {
  $('#play').textContent = going ? 'Pause' : over ? 'Again' : 'Play'; $('#play').disabled = free; $('#back').disabled = free ? !undo.length : step == 0 && phase == 'before'; $('#back').textContent = free ? 'Undo' : 'Back'; $('#next').disabled = free || over; $('#lap').disabled = !!fig.pegs.U || !fig.p.length;     // let go already, or no string yet
  $('#about').classList.toggle('away', free && steps.length > 0);
  document.querySelectorAll('#steps button').forEach((b, i) => { const on = i == step && snaps.length > 0; if (on) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); b.classList.toggle('done', i < step); });
  $('#words').textContent = free ? '' : steps.length ? `${step + 1}. ${steps[step][0]}` : '';
  document.querySelectorAll('.pace button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.v == pace));
}
function tell(text) {
  const h = $('#hand'); h.replaceChildren(); const put = (t, f, c) => { const b = el('button', t); if (c) b.className = c; b.onclick = f; h.append(b); return b; };
  if (text) h.append(el('span', text));
  if (pick) { const n = fig.loops(pick).length; h.append(el('span', `${nameOf(pick)}${both ? ', and its twin' : ''}: ${n == 0 ? 'no loop' : n == 1 ? 'one loop' : n + ' loops'}.`)); if (n) put('Let go', () => own('drop')); if (n > 1) put('Lift the lower loop over', () => own('slip')); }
  else if (last && last.cross.length) { h.append(el('span', `${nameOf(last.f)} went, one after the other:`)); last.cross.forEach((c, i) => put(c ? 'over' : 'under', () => { const again = last; fig = undo.pop().copy(); again.cross[i] = !c; fetch(again.f, again.at, again.via, again.cross); }, 'chip').setAttribute('aria-label', `String ${i + 1}: ${c ? 'over' : 'under'}. Change it.`)); }
  else if (!text && free && !undo.length) h.append(el('span', 'Drag a fingertip onto a string.'));
  else if (!text && over && !free) h.append(el('span', FIGURES[key] && FIGURES[key].trick ? 'The mouse has escaped.' : onSheet() ? 'It lies as Roth drew it, as far as I can read the drawing.' : 'Finished.'));
  if (free) { const l = el('label'), i = el('input'); i.type = 'checkbox'; i.id = 'both'; i.checked = both; i.onchange = () => { both = i.checked; tell(); dirty = true; }; l.append(i, 'both hands do the same'); h.append(l); if (steps.length) put('Back to the figure', () => { jump(Math.max(0, Math.min(step, snaps.length - 1)), false); }); else put('Start again', () => choose('own')); }
}
function trouble(e) { if (undo.length && free) fig = undo.pop().copy(); last = null; pick = null; going = false; rush = -1; const t = String(e.message || e); $('#said').textContent = ''; tell(/clean way|too near/.test(t) ? 'No clear way there for that finger. Try another place on the string.' : 'That can’t be done here: ' + t + '.'); label(); dirty = true; }
/* ---- own movements ---- */
function takeOver() { if (!free) { if (onSheet()) fig = snaps[step].copy(); free = true; going = false; rush = -1; } fig.q = null; if (job) { job = null; anim = null; for (const f in fig.pegs) if (f.length > 1) fig.home(f); } undo.push(fig.copy()); if (undo.length > 80) undo.shift(); last = null; pick = null; }
function* fetching(f, at, via, cross) {
  const note = { f, at, via, cross: [] }, hands = both && f.length == 2 && f != 'T' ? [f, mirror(f)] : [f], P = mix(fig.p[at.i], fig.p[(at.i + 1) % fig.p.length], at.s);
  for (const h of hands) {
    const m = h == f ? 1 : -1, a = h == f ? at : fig.at(-P[0], P[1]), v = via.map(q => [m * q[0], q[1]]), dry = fig.copy(); dry.hook(h, a, { via: v }); // first everything under, to see what lies on the way
    const met = dry.last.crossed.filter(c => !c.own).reverse(); // seen from the finger
    const want = met.map((c, i) => !!cross[i]); if (h == f) note.cross = want; const pegs = fig.pegs[h]; if (!pegs.on) { pegs.on = true; pegs.x = pegs.tx; pegs.y = pegs.ty; }
    fig.hook(h, a, { via: v, rule: (nm, q, leg, T) => { let b = 0; met.forEach((c, i) => { if (Math.abs(c.T - T) < Math.abs(met[b].T - T)) b = i; }); return want[b]; } }); yield { hook: h, info: fig.last, fetched: true };
  }
  last = note; yield* fig.relaxing(1500);
}
function fetch(f, at, via, cross = []) { takeOver(); job = fetching(f, at, via, cross); const j = job; job = (function* () { yield* j; tell(); })(); tell(' '); label(); dirty = true; }
function own(what) { const f = pick, hands = both && f != 'T' ? [f, mirror(f)] : [f]; takeOver(); job = (function* () { for (const h of hands) if (fig.loops(h).length > (what == 'slip' ? 1 : 0)) yield* moves(fig, what + ' ' + h); tell(); })(); tell(' '); label(); }
// a way with few corners: the points of the drag that lie far from the straight line
function corners(q, e = 0.55) { if (q.length < 3) return []; const a = q[0], b = q[q.length - 1]; let d = 0, k = 0; for (let i = 1; i < q.length - 1; i++) { const x = planar2(q[i][0], q[i][1], a, b)[0]; if (x > d) { d = x; k = i; } } return d < e ? [] : [...corners(q.slice(0, k + 1), e), q[k], ...corners(q.slice(k), e)]; }
function place(ev) { const r = $('#c').getBoundingClientRect(); return [(ev.clientX - r.left - W / 2) / view.k + view.cx, -(ev.clientY - r.top - Hi / 2) / view.k + view.cy]; }
function fingerAt([x, y]) { let best = Math.max(0.62, 25 / view.k), f = null; const t = tipsNow(); for (const g in t) { if (t[g][2] < 0.2 || g == 'U' || g == 'V') continue; const d = Math.hypot(t[g][0] - x, t[g][1] - y); if (d < best) { best = d; f = g; } } return f; }
function stringAt([x, y]) { const a = fig.at(x, y); return a && a.d < Math.max(0.5, 22 / view.k) ? a : null; }
const C = $('#c');
C.addEventListener('touchstart', e => { if (fingerAt(place(e.touches[0]))) e.preventDefault(); }, { passive: false });
C.addEventListener('pointerdown', e => { const q = place(e), f = fingerAt(q); if (!f || fig.pegs.U) { if (pick) { pick = null; tell(); dirty = true; } return; } if (anim) hurry(); going = false; drag = { f, x: q[0], y: q[1], from: q, way: [[fig.pegs[f].x, fig.pegs[f].y]], moved: false, to: null }; try { C.setPointerCapture(e.pointerId); } catch (_) {} label(); dirty = true; });
C.addEventListener('pointermove', e => { const q = place(e); if (!drag) { C.style.cursor = fingerAt(q) && !fig.pegs.U ? 'grab' : 'default'; return; } drag.x = q[0]; drag.y = q[1]; if (Math.hypot(q[0] - drag.from[0], q[1] - drag.from[1]) > 0.35) drag.moved = true; if (drag.moved) { drag.way.push(q); const a = stringAt(q), g = fig.pegs[drag.f]; drag.at = null; drag.to = null; if (a && Math.hypot(q[0] - g.tx, q[1] - g.ty) > 0.8) { const P = mix(fig.p[a.i], fig.p[(a.i + 1) % fig.p.length], a.s); drag.at = a; drag.to = P; } } dirty = true; });
const drop = () => { const d = drag; drag = null; dirty = true; if (!d) return; if (!d.moved) { if (!free) { takeOver(); undo.pop(); } pick = pick == d.f ? null : d.f; tell(); label(); return; } if (d.at) { pick = null; const w = d.way.slice(0, -1); fetch(d.f, d.at, corners([...w, [d.to[0], d.to[1]]]).reverse().slice(0, 4)); } };
C.addEventListener('pointerup', drop); C.addEventListener('pointercancel', () => { drag = null; dirty = true; });
/* ---- buttons ---- */
$('#play').onclick = () => { if (over) { jump(0, true); tell(); return; } going = !going; if (going) wait = 0; label(); };
$('#next').onclick = () => { going = false; if (job) hurry(); else if (!over) on(); label(); };
$('#back').onclick = () => { if (free) { job = anim = null; if (undo.length) fig = undo.pop().copy(); last = null; pick = null; tell(); label(); dirty = true; return; } going = false; const to = phase == 'before' ? step - 1 : step; if (snaps[to]) stand(to); tell(); label(); dirty = true; };
document.querySelectorAll('.pace button').forEach(b => b.onclick = () => { pace = +b.dataset.v; label(); });
$('#lap').onclick = () => { if (rush >= 0) rush = -1; if (job) hurry(); going = false; takeOver(); fig.lap(); job = (function* () { yield* fig.relaxing(1500); const n = fig.crossings().length; tell(n < 2 ? 'A plain loop again.' : 'It is still caught.'); })(); tell(' '); label(); dirty = true; };
$('#make').onclick = () => { make(written()); toStage(); };
function make(L, say = '') { going = false; fig = new Figure(); snaps = []; reset(); free = true; steps = steps.length ? steps : []; undo = [fig.copy()]; $('#said').textContent = ''; let at = 0; job = (function* () { for (const s of L) { at++; try { yield* moves(fig, s); } catch (e) { const t = String(e.message || e); $('#said').textContent = `Line ${at}, “${s}”: ${/clean way/.test(t) ? 'no clear way for that finger' : t}.`; tell(`It stopped at line ${at}.`); return; } } tell(say || `Made, with ${fig.crossings().length} crossings.`); })(); tell(' '); label(); dirty = true; }
// a figure in the address: #made= and the movements, one after the other
const toLink = L => '#made=' + L.map(s => encodeURIComponent(s).replace(/%20/g, '+').replace(/%2C/g, ',')).join(';'), fromLink = h => h.startsWith('#made=') ? h.slice(6).split(';').map(s => { try { return decodeURIComponent(s.replace(/\+/g, ' ')); } catch (_) { return s; } }).slice(0, 200) : null;
const written = () => $('#box').value.split('\n').map(s => s.trim()).filter(Boolean);
$('#link').onclick = () => { const h = toLink(written()), u = location.href.split('#')[0] + h; try{history.replaceState(null, '', h)}catch(e){/* opened as a file, or changed too often for Safari */} const done = t => { $('#said').textContent = t; }; try { navigator.clipboard.writeText(u).then(() => done('Copied.'), () => done('It is in the address bar now.')); } catch (_) { done('It is in the address bar now.'); } };
function visit() { const L = fromLink(location.hash), k = location.hash.slice(1); if (L) { const h = location.hash; choose('own'); $('#box').value = L.join('\n'); $('#name').textContent = 'From a link'; $('#from').textContent = 'Somebody wrote these movements down. They stand in the box below.'; try{history.replaceState(null, '', h)}catch(e){/* opened as a file, or changed too often for Safari */} make(L); } else choose(known(k) || k == 'own' ? k : 'osage'); }
$('#cup').onclick = () => { const L = [...OPEN_A, '1 takes 2f over 2n', 'slip 1', 'drop 5', ...endOf([1, 2])]; choose('own'); $('#box').value = L.join('\n'); $('#name').textContent = 'The Cup and Saucer'; make(L, 'Made. The thumbs hold the saucer.'); toStage(); };
$('#wrong').onclick = () => { choose('mouse', false); make([...FIGURES.mouse.steps.flatMap(s => s[1])].map(s => s.replace(/^(catch L\d) -2$/, '$1 2')), 'Caught. The mouse does not escape.'); toStage(); };
/* ---- begin ---- */
function icons() { document.querySelectorAll('#names canvas, #found canvas, #roth canvas').forEach(c => { const e = ENDS[c.dataset.k], r = Math.min(2, devicePixelRatio || 1), w = c.clientWidth || 110, h = Math.round(w * (/^roth-/.test(c.dataset.k) ? 2 / 5 : 9 / 14)); c.width = w * r; c.height = h * r; const x = c.getContext('2d'); x.scale(r, r); const xs = e.map(q => q[0]), ys = e.map(q => q[1]), a = Math.min(...xs), b = Math.max(...xs), m = Math.min(...ys), n = Math.max(...ys), k = Math.min(w * 0.94 / (b - a), h * 0.9 / (n - m)); drawStage(x, { w, h, view: { cx: (a + b) / 2, cy: (m + n) / 2, k }, p: e, tips: {}, col: { ...col, stage: getComputedStyle(c.parentNode).backgroundColor }, width: 1.7 / k }); }); }
for (const k of ['osage', 'stars', 'ribs', 'dogs', 'spear', 'mouse']) { const b = el('button'), c = el('canvas'); b.dataset.k = c.dataset.k = k; c.setAttribute('aria-hidden', 'true'); b.append(c, el('span', FIGURES[k].name)); b.onclick = () => choose(k); $('#names').append(b); }
{ const b = el('button'), d = el('span', 'free play'); d.className = 'own'; b.dataset.k = 'own'; b.append(d, el('span', 'Your own')); b.onclick = () => choose('own'); $('#names').append(b); }
for (const q in ROTH) { const k = 'roth-' + q, b = el('button'), c = el('canvas'); b.dataset.k = c.dataset.k = k; c.setAttribute('aria-hidden', 'true'); b.append(c, el('span', ROTH[q][0])); b.onclick = () => { choose(k); toStage(); }; $('#roth').append(b); }
const toStage = () => $('#stage').scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
for (const k in FOUND) { const b = el('button'), c = el('canvas'); b.dataset.k = c.dataset.k = k; c.setAttribute('aria-hidden', 'true'); b.append(c, el('span', FOUND[k][0])); b.onclick = () => { choose(k); toStage(); }; $('#found').append(b); }
{ let left = []; $('#wild').onclick = () => { if (!left.length) left = WILD.map((_, i) => i + 1); choose('w' + left.splice(Math.floor(Math.random() * left.length), 1)[0]); toStage(); }; }
colours(); size(); visit(); icons();
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { colours(); icons(); dirty = true; }); addEventListener('resize', () => { size(); icons(); });
addEventListener('hashchange', () => { const k = location.hash.slice(1); if (fromLink(location.hash) || (known(k) || k == 'own') && k != key) visit(); });
requestAnimationFrame(t => { then = t; tick(t); });
