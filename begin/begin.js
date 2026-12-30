'use strict';
const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg', home = n => Array.from({ length: n }, (_, i) => i + 1), same = (a, b) => a.length == b.length && a.every((x, i) => x == b[i]), css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const make = (tag, o = {}, ...kids) => { const e = document.createElement(tag); for (const k in o) k in e ? e[k] = o[k] : e.setAttribute(k, o[k]); e.append(...kids); return e; };
const svg = (tag, o = {}, text) => { const e = document.createElementNS(NS, tag); for (const k in o) e.setAttribute(k, o[k]); if (text != null) e.textContent = text; return e; };
const spaced = r => r.join('\u2009');
/* a change: which bells stay where they are; all others change places with a neighbour */
function change(r, stay) { const q = r.slice(); for (let i = 1; i <= r.length;) if (stay.includes(i) || i == r.length) i++; else { [q[i - 1], q[i]] = [q[i], q[i - 1]]; i += 2; } return q; }
function swap(r, pairs) { const q = r.slice(); for (const i of pairs) [q[i], q[i + 1]] = [q[i + 1], q[i]]; return q; }

/* ---- the sound: one player for the whole page. Rows can be added while it rings ---- */
const TONES = [[.5, .26, 2.4], [1, .42, 1.3], [1.2, .40, 1.1], [1.5, .13, .8], [2, .80, 1.1], [2.52, .22, .55], [3.01, .45, .6], [4.1, .28, .38], [5.33, .16, .24], [6.6, .09, .16]], SCALE = [9, 7, 5, 4, 2, 0], TENOR = 370;
let ctx = null, out = null; const cast = {};
function bell(semi) {
  if (cast[semi]) return cast[semi];
  const rate = ctx.sampleRate, f = TENOR * 2 ** (semi / 12), long = 1.15 - semi * .03, b = ctx.createBuffer(1, Math.ceil(rate * 5), rate), x = b.getChannelData(0), end = x.length;
  for (const [h, a, d] of TONES) { const w = 2 * Math.PI * f * h / rate, down = Math.exp(-1 / (d * long * rate)), pair = 2 * Math.PI * .7 * h / rate; let v = a; if (f * h > rate * .45) continue; for (let i = 0; i < end; i++) { x[i] += v * Math.sin(w * i) * (1 + .18 * Math.cos(pair * i)); v *= down; } }
  const rise = .0025 * rate, fall = .4 * rate; for (let i = 0; i < rise; i++) x[i] *= i / rise; for (let i = 0; i < fall; i++) x[end - 1 - i] *= i / fall; return cast[semi] = b;
}
function desk() { if (ctx) return; ctx = new (window.AudioContext || window.webkitAudioContext)(); out = ctx.createDynamicsCompressor(); const g = ctx.createGain(), e = ctx.createGain(); out.threshold.value = -14; out.ratio.value = 6; g.gain.value = .2; e.gain.value = .46; g.connect(out); out.input = g; out.connect(e); e.connect(ctx.destination); }
const sizes = n => SCALE.slice(6 - n);                       // n bells: the n lowest of the scale, the last is the deepest
function strike(b, n, t) { const x = ctx.createBufferSource(); x.buffer = bell(sizes(n)[b - 1]); x.connect(out.input); x.start(t); return x; }
/* P: rows, bells, blow = time from bell to bell, extra = blows for a deep bell behind; after every second row there is a pause of one blow */
let P = null, timer = 0;
const startOf = (p, i) => ((i >> 1) * (2 * p.width + 1) + (i & 1) * p.width) * p.blow, timeOf = (p, i, z) => startOf(p, i) + z * p.blow;
function plan() {
  if (!P) return; const p = P, now = ctx.currentTime - p.zero, to = now + (document.hidden ? 2.6 : .4);
  for (; p.next < p.rows.length * p.width; p.next++) {
    const i = Math.floor(p.next / p.width), z = p.next % p.width, t = timeOf(p, i, z); if (t > to) break; const b = p.rows[i][z];
    if (b != null) p.hits[b].push([t, i & 1]); if (t < now - .3 || b === p.mute) continue;
    const s = b == null ? strike(p.n, p.n, Math.max(ctx.currentTime, p.zero + t)) : strike(b, p.n, Math.max(ctx.currentTime, p.zero + t)); p.on.add(s); s.onended = () => p.on.delete(s);
  }
  if (now > startOf(p, p.rows.length) + p.tail) { const f = p.done; quiet(true); if (f) f(); }
}
function quiet(ended) { if (!P) return; const p = P; P = null; clearInterval(timer); if (!ended) for (const s of p.on) try { s.stop(); } catch (e) { /* not begun */ } if (p.stopped) p.stopped(ended); }
let asked = 0;
async function play(rows, o = {}) {                          // o: n, blow, tail, mute, draw(time, player), done(), stopped()
  quiet(); const me = ++asked; desk(); const awake = ctx.resume(); await new Promise(r => setTimeout(r, 0)); for (const s of sizes(o.n)) bell(s); try { await awake; } catch (e) { /* then without sound */ } if (me != asked) return null;
  P = Object.assign({ blow: .27, tail: 1.2, width: rows[0].length }, o, { rows: rows.slice(), next: 0, on: new Set(), hits: home(o.n).reduce((h, b) => (h[b] = [], h), {}), zero: ctx.currentTime + .12 }); timer = setInterval(plan, 60); plan(); requestAnimationFrame(look); return P;
}
document.addEventListener('visibilitychange', plan);     // in a tab at the back the timers may run once a second only: plan further ahead at once
function look() { if (!P) return; if (P.draw) P.draw(ctx.currentTime - P.zero, P); requestAnimationFrame(look); }
// ring this row now, or right after what is being rung
function add(row, o) { if (P && P.key === o.key) { P.rows.push(row); return; } play([row], o); }

/* ---- six bells on their wheels ---- */
// A bell that just reaches the top on both sides swings like this: angle = 4 atan(e^(wt)) - pi, from -pi to pi, lowest at t = 0. It strikes when it has passed the lowest point
const SWING = 4.4, LATE = .2, angle = t => (4 * Math.atan(Math.exp(SWING * t)) - Math.PI) * 180 / Math.PI;
function wheels(n) {
  const w = 92, s = svg('svg', { viewBox: `0 0 ${n * w} 112`, class: 'wheels', 'aria-hidden': 'true' }), g = [];
  for (let b = 1; b <= n; b++) {
    const size = .62 + .06 * b, a = svg('g', { transform: `translate(${(b - .5) * w} 58)` }), turn = svg('g', { transform: 'rotate(180)' }), c = `var(--b${b})`;
    turn.append(svg('circle', { r: 40, fill: 'none', stroke: 'var(--grey)', 'stroke-width': 2 })); for (const q of [45, 135]) turn.append(svg('path', { d: 'M0 -40V40', stroke: 'var(--line)', 'stroke-width': 2, transform: `rotate(${q})` }));
    turn.append(svg('path', { d: 'M-9 -6C-9 -13 9 -13 9 -6C10 8 13 17 21 25C22 28 20 29 17 29H-17C-20 29 -22 28 -21 25C-13 17 -10 8 -9 -6Z', fill: c, transform: `scale(${size})` }), svg('circle', { cy: 32 * size, r: 4.4 * size, fill: c })); a.append(turn, svg('path', { d: 'M-46 0H-38M38 0H46', stroke: 'var(--grey)', 'stroke-width': 4 })); s.append(a); g.push(turn);
  }
  return { s, draw(t, p) { for (let b = 1; b <= n; b++) { let best = null; for (const h of p.hits[b].slice(-3)) if (!best || Math.abs(h[0] - LATE - t) < Math.abs(best[0] - LATE - t)) best = h; const v = best ? angle(t - best[0] + LATE) : 180; g[b - 1].setAttribute('transform', `rotate(${(best && best[1] ? -v : v).toFixed(1)})`); } } };
}

/* ---- the lines of the bells, time to the right ---- */
function braid(rows, n, dx) {
  const dy = 17, W = Math.max(1, rows.length - 1) * dx + 34, s = svg('svg', { width: W, height: n * dy + 8, viewBox: `0 0 ${W} ${n * dy + 8}`, 'aria-hidden': 'true' });
  for (let b = 1; b <= n; b++) { const q = rows.map((r, i) => `${17 + i * dx},${4 + dy / 2 + r.indexOf(b) * dy}`); s.append(svg('polyline', { points: q.join(' '), fill: 'none', stroke: `var(--b${b})`, 'stroke-width': 3.4, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' })); for (const [i, x] of [[0, 5], [rows.length - 1, W - 5]]) s.append(svg('text', { x, y: 4 + dy / 2 + rows[i].indexOf(b) * dy + 5, 'font-size': 14, 'font-weight': 700, 'text-anchor': 'middle', fill: `var(--b${b})` }, b)); }
  return s;
}

/* ---- steps 1 to 3: press between two bells ---- */
function perms(n) { const all = []; const go = (r, left) => left.length ? left.forEach((x, i) => go([...r, x], left.filter((_, j) => j != i))) : all.push(r); go([], home(n)); return all; }
function finish(rows, moves, total) {                         // a way from here through all other rows and home, or null
  const n = rows[0].length, used = new Set(rows.map(String)), path = [], H = String(home(n)); const go = r => { if (used.size == total) return moves.some(m => String(swap(r, m)) == H); for (const m of moves) { const q = swap(r, m), k = String(q); if (used.has(k)) continue; used.add(k); path.push(q); if (go(q)) return true; path.pop(); used.delete(k); } return false; };
  return go(rows[rows.length - 1]) ? path.slice() : null;
}
function board(id, n, moves, o) {
  const root = $(id), W = o.wheels ? wheels(n) : null, chips = make('div', { className: 'chips' }), line = make('div', { className: 'braid' }), say = make('p', { className: 'say', 'aria-live': 'polite' }), tools = make('div', { className: 'do' }), all = o.all ? make('div', { className: 'all' }) : null, list = o.all ? perms(n) : []; let rows = [home(n)], closed = false;
  const B = { n, moves, get rows() { return rows; }, get closed() { return closed; }, press, back, again, say, tools: {} };
  const ringO = { key: B, n, blow: o.blow || .27, draw: W ? W.draw : null };
  if (all) { all.style.gridTemplateColumns = `repeat(${o.cols}, minmax(0, 1fr))`; list.forEach(r => all.append(make('span', { textContent: r.join('') }))); }
  function render(no) {
    const r = rows[rows.length - 1], at = closed ? home(n) : r; chips.replaceChildren();
    r.forEach((_, i) => { chips.append(make('span', { className: 'chip', style: `--c:var(--b${at[i]})`, textContent: at[i] })); if (i < n - 1) chips.append(make('button', { className: 'gap', type: 'button', textContent: '⇄', 'aria-label': `${at[i]} and ${at[i + 1]} change places`, disabled: closed, onclick: () => press([i]) })); });
    if (rows.length < 2) line.replaceChildren(); else line.replaceChildren(braid(closed ? [...rows, home(n)] : o.all ? rows : rows.slice(-13), n, o.dx)); line.scrollLeft = 1e6;
    if (all) { const u = new Set(rows.map(x => x.join(''))); [...all.children].forEach(s => { s.className = s.textContent === no ? 'no' : u.has(s.textContent) ? 'on' : ''; }); }
    for (const k in B.tools) if (k == 'back') B.tools[k].disabled = rows.length < 2; if (B.both) B.both.disabled = closed;
  }
  function press(m) {
    if (closed) return; const q = swap(rows[rows.length - 1], m), k = q.join('');
    if (o.all) {
      if (same(q, home(n)) && rows.length == list.length) { closed = true; add(q, ringO); render(); say.textContent = o.won; return; }
      if (same(q, home(n))) { render(k); say.textContent = `That would be home already, and only ${rows.length} of the ${list.length} orders have been rung.`; return; }
      if (rows.some(r => same(r, q))) { render(k); say.textContent = `${spaced(q)} has been rung already. Try another pair.`; return; }
    }
    rows.push(q); add(q, ringO); render(); o.told(B, say);
  }
  function back() { if (closed) closed = false; else if (rows.length > 1) rows.pop(); render(); o.told(B, say); }
  function again() { if (P && P.key === B) quiet(); rows = [home(n)]; closed = false; render(); o.told(B, say); }
  const button = (k, text, f) => { tools.append(B.tools[k] = make('button', { type: 'button', textContent: text, onclick: f })); };
  button('back', 'One back', back); button('again', 'From the start', again);
  if (o.all) {
    button('ring', 'Ring it all', () => play([...rows, ...(closed ? [home(n)] : [])], Object.assign({}, ringO, { key: null })));
    if (o.hints) button('can', 'Can it still work?', () => { if (closed) return; const f = finish(rows, moves, list.length); say.textContent = f ? 'Yes, from here one can still get through all the others and home.' : 'No. From here it can’t be done any more. Go back a few steps.'; });
    button('show', 'Show me how', () => { if (closed) return; let f = finish(rows, moves, list.length); if (!f) { rows = [home(n)]; f = finish(rows, moves, list.length); } rows.push(...f); closed = true; render(); play([...rows, home(n)], Object.assign({}, ringO, { key: null })); say.textContent = 'This is one way.'; });
  }
  if (W) root.append(W.s); root.append(chips); if (o.both) root.append(B.both = make('button', { className: 'both', type: 'button', textContent: 'both outer pairs at once', onclick: () => press(o.both) })); root.append(say); if (all) root.append(all); root.append(line, tools); render(); o.told(B, say); return B;
}
const B1 = board('w1', 6, [[0], [1], [2], [3], [4]], { wheels: true, dx: 34, told(B, say) {
  const k = B.rows.length - 1, first = B.rows.findIndex(r => r[0] == 6), r = B.rows[k]; if (!k) { say.textContent = 'Press one of the double arrows. The row that comes out will be rung.'; return; }
  if (r[0] != 6) { say.textContent = `Row ${k}: ${spaced(r)}. Bell 6 is in place ${r.indexOf(6) + 1}.`; return; }
  say.textContent = first < k ? `Bell 6 has been in front since row ${first}.` : k == 5 ? 'Five rows. It can’t be done in fewer, because in each row a bell can pass only one other.' : `There it is, after ${k} rows. It can be done in five.`;
} });
const B2 = board('w2', 3, [[0], [1]], { all: true, cols: 6, dx: 60, won: 'All six orders, and home. There are only two ways, and one is the other backwards.', told(B, say) { const k = B.rows.length; say.textContent = k == 6 ? 'All six are there. Now home, to 1\u20092\u20093.' : `${k} of 6.`; } });
const B3 = board('w3', 4, [[0], [1], [2], [0, 2]], { all: true, both: [0, 2], cols: 8, dx: 26, hints: true, won: 'All 24, and home! Ringers call this an extent: everything there is, each once. There are 10,792 ways to do it. Chance alone, even if it never repeats a row, gets there about once in 116 goes.', told(B, say) {
  const k = B.rows.length, r = B.rows[k - 1], u = new Set(B.rows.map(String)), stuck = !B.moves.some(m => !u.has(String(swap(r, m)))); say.textContent = k == 24 ? (B.moves.some(m => same(swap(r, m), home(4))) ? 'All 24 are there. Now home.' : 'All 24 are there, but from here one can’t get home in one step. A near miss! Go back a few steps.') : stuck ? `Stuck after ${k} rows: every way on leads to a row that has been. Go back a few steps.` : `${k} of 24.`;
} });

/* ---- step 4: plain hunting, and ringing one bell of it ---- */
const HUNT = [home(6)]; for (let i = 0; i < 12; i++) HUNT.push(change(HUNT[i], i % 2 ? [1, 6] : []));
const HX = i => 30 + i * 36, HY = i => 34 + i * 29, LEADIN = 2, ROUNDS = 3, TAKE = [home(6), home(6), ...Array.from({ length: ROUNDS * 12 }, (_, i) => HUNT[i % 12 + 1])]; let mine = 3, slow = false, T = null;
const lineOf = i => i < LEADIN ? 0 : (i - LEADIN) % 12 + 1;        // which line of the picture the i-th row is
function hunting() {
  const s = $('hunt'); s.replaceChildren();
  HUNT.forEach((r, i) => { if (i) r.forEach((b, z) => s.append(svg('text', { x: HX(z), y: HY(i) + 6, 'text-anchor': 'middle', 'font-size': 17, fill: b == mine ? 'none' : 'var(--dim)' }, b))); });
  s.append(svg('polyline', { points: HUNT.map((r, i) => `${HX(r.indexOf(mine))},${HY(i)}`).join(' '), fill: 'none', stroke: 'var(--blue)', 'stroke-width': 5, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }), svg('g', { id: 'dots' }), svg('circle', { id: 'head', r: 8, fill: 'var(--red)', cx: -20, cy: 0 }));
  home(6).forEach((b, z) => { const g = svg('g', { style: 'cursor:pointer', tabindex: 0, role: 'button', 'aria-label': `Show the path of bell ${b}`, 'aria-pressed': b == mine }), pick = () => { if (P && P.key == 'hunt') quiet(); mine = b; hunting(); tellHunt(); }; g.append(svg('circle', { cx: HX(z), cy: HY(0) - 14, r: 17, fill: b == mine ? 'var(--blue)' : 'var(--off)' }), svg('text', { x: HX(z), y: HY(0) - 8, 'text-anchor': 'middle', 'font-size': 17, 'font-weight': 700, fill: b == mine ? 'var(--card)' : 'var(--ink)' }, b)); g.onclick = pick; g.onkeydown = e => { if (e.key == 'Enter' || e.key == ' ') { e.preventDefault(); e.stopPropagation(); pick(); $('hunt').querySelectorAll('[role=button]')[z].focus(); } }; s.append(g); });
}
function tellHunt() { $('mine').textContent = `bell ${mine}`; $('huntsay').textContent = `Bell ${mine} starts in place ${mine}.`; }
function head(t, p) { let i = 0; while (i + 1 < p.rows.length && startOf(p, i + 1) - p.blow / 2 <= t) i++; const z = Math.max(-.5, Math.min(5.5, (t - startOf(p, i)) / p.blow)), h = $('head'); if (h) { h.setAttribute('cx', HX(z)); h.setAttribute('cy', HY(lineOf(i))); } }
async function hunt(self) {
  if (P && P.key == 'hunt') quiet();                         // first, because stopping switches the button off
  T = self ? { hits: [], want: TAKE.map(r => r.indexOf(mine)) } : null; hunting(); $('huntsay').textContent = self ? 'Two rows of 1\u20092\u20093\u20094\u20095\u20096 first, then off you go.' : 'Listen for your bell in the row.'; $('mine').disabled = !self; $('mine').textContent = self ? 'Press here, or the space bar' : `bell ${mine}`;
  const label = self ? 'ringme' : 'ringall', word = $(label).dataset.word || ($(label).dataset.word = $(label).textContent), mineNow = T;
  const p = await play(TAKE, { key: 'hunt', n: 6, blow: slow ? .4 : .3, mute: self ? mine : undefined, draw: head, tail: .9, stopped() { $(label).textContent = word; $('mine').disabled = true; $('mine').textContent = `bell ${mine}`; const h = $('head'); if (h) h.setAttribute('cx', -20); }, done() { if (mineNow) judge(mineNow); else tellHunt(); } });
  if (p) $(label).textContent = 'Stop'; else if (!P || P.key != 'hunt') $('mine').disabled = true;
}
function pressed(e) {
  if (!P || P.key != 'hunt' || !T || $('mine').disabled) return; const now = ctx.currentTime, late = Math.max(0, Math.min(.3, (performance.now() - e.timeStamp) / 1000 || 0)), t = now - P.zero - late - (ctx.outputLatency || 0); strike(mine, 6, now);
  let best = null; T.want.forEach((z, i) => { const d = t - timeOf(P, i, z); if (!T.hits.some(h => h.i == i) && (!best || Math.abs(d) < Math.abs(best.d))) best = { i, z, d }; }); if (!best || Math.abs(best.d) > P.blow * 1.5) return;
  T.hits.push(best); const l = lineOf(best.i); $('dots').append(svg('circle', { cx: HX(best.z + best.d / P.blow), cy: HY(l), r: 4.5, fill: 'var(--ink)', stroke: 'var(--card)', 'stroke-width': 1.5 }));
}
function judge(t) {
  const n = t.want.length, k = t.hits.length, d = t.hits.map(h => h.d * 1000); if (!k) { $('huntsay').textContent = 'Your bell was silent the whole time. Press the big button each time the red dot crosses the blue line.'; return; }
  const mean = d.reduce((a, b) => a + b, 0) / k, off = d.reduce((a, b) => a + Math.abs(b), 0) / k, steady = Math.sqrt(d.reduce((a, b) => a + (b - mean) ** 2, 0) / k); let s = `You rang ${k} of ${n} strokes, on average ${Math.round(off)} thousandths of a second beside the right moment. The black dots show where.`;
  if (k > 9 && Math.abs(mean) > 90 && steady < Math.abs(mean) * .6) s += ` Nearly all came too ${mean > 0 ? 'late' : 'early'} by the same amount. With wireless headphones that can be the headphones.`; else if (k == n && off < 45) s += ' That is good striking.'; $('huntsay').textContent = s;
}
$('mine').addEventListener('pointerdown', e => { e.preventDefault(); pressed(e); }); $('mine').addEventListener('keydown', e => { if (e.key == 'Enter' && !e.repeat) { e.preventDefault(); pressed(e); } });
addEventListener('keydown', e => { if (e.key == ' ' && P && P.key == 'hunt' && T) { e.preventDefault(); if (!e.repeat) pressed(e); } }); addEventListener('keyup', e => { if (e.key == ' ' && P && P.key == 'hunt' && T) e.preventDefault(); });
$('ringme').onclick = () => { if (P && P.key == 'hunt' && T) quiet(); else hunt(true); }; $('ringall').onclick = () => { if (P && P.key == 'hunt' && !T) quiet(); else hunt(false); };
$('slow').onclick = () => { slow = !slow; $('slow').setAttribute('aria-pressed', slow); $('slow').textContent = slow ? 'Faster' : 'Slower'; if (P && P.key == 'hunt') quiet(); }; hunting(); tellHunt();

/* ---- step 5: Plain Bob on five bells ---- */
const NINE = [[5], [1], [5], [1], [5], [1], [5], [1], [5]], END = { p: [1, 2, 5], b: [1, 4, 5] }; let calls = '';
function doubles(c) {                                         // the leads so far and the one that waits for a call; bad = the first row that had been rung, home = back too early or in time
  const leads = [], seen = new Map([[String(home(5)), 0]]); let r = home(5), bad = null, end = null, count = 1;
  for (let k = 0; k <= c.length && k < 12 && end == null && !bad; k++) { const rows = [r], L = { rows, call: c[k] || '' }; leads.push(L); const steps = c[k] ? [...NINE, END[c[k]]] : NINE; for (const s of steps) { r = change(r, s); rows.push(r); const q = String(r); if (same(r, home(5))) { end = count; break; } if (seen.has(q)) { bad = { lead: k, line: rows.length - 1, was: seen.get(q), row: r }; break; } seen.set(q, k); count++; } }
  return { leads, bad, end, count };
}
const SOLVED = (() => { const all = []; const go = c => { const d = doubles(c); if (d.end == 120) all.push(c); if (d.end || d.bad || c.length == 12) return; go(c + 'p'); go(c + 'b'); }; go(''); return all; })();
const D = () => doubles(calls);
function drawLeads() {
  const d = D(), box = $('leads'); box.replaceChildren();
  for (let k = 0; k < 12; k++) {
    const L = d.leads[k], e = make('div', { className: 'lead' + (L ? L.call == 'b' ? ' bob' : L.call ? '' : ' now' : '') }), s = svg('svg', { width: 62, height: 112, viewBox: '0 0 62 112', role: 'img', 'aria-label': L ? `Rows ${k * 10 + 1} to ${k * 10 + L.rows.length - 1}` : 'not rung yet' });
    if (L) { for (let b = 5; b; b--) s.append(svg('polyline', { points: L.rows.map((r, i) => `${7 + r.indexOf(b) * 12},${6 + i * 10}`).join(' '), fill: 'none', stroke: b == 1 ? 'var(--red)' : b == 5 ? 'var(--blue)' : 'var(--grey)', 'stroke-width': b == 1 || b == 5 ? 2.6 : 1.8, 'stroke-linejoin': 'round' })); if (d.bad && d.bad.lead == k) s.append(svg('rect', { x: 1, y: d.bad.line * 10 - 1, width: 60, height: 14, fill: 'none', stroke: 'var(--red)', 'stroke-width': 2, rx: 4 })); }
    e.append(s, L ? L.call == 'b' ? 'Bob!' : L.call ? '–' : '?' : '\u00a0'); box.append(e);
  }
  const over = !!d.bad || d.end != null; $('plain').disabled = $('bob').disabled = over; $('back5').disabled = !calls; const n = d.count;
  $('say5').textContent = d.end == 120 ? `All 120 rows and home, with three bobs. There are 4096 ways to call twelve times or not. Four of them do it, and this is one.` : d.end ? `Home after ${d.end} rows. The other ${120 - d.end} haven’t been rung, and from here everything would come again. Go back and call differently.` : d.bad ? `The row ${spaced(d.bad.row)} (in the red frame) has been rung before, in ${d.bad.was == d.bad.lead ? 'this' : 'the ' + ['1st', '2nd', '3rd'][d.bad.was] || ''}${d.bad.was == d.bad.lead ? '' : d.bad.was > 2 ? 'th' : ''} box. Go back and call differently.` : calls ? `${n} rows so far, and none twice. What now?` : 'The first nine changes are rung. What do you do at the end of the box? (Red is bell 1, blue is bell 5.)';
  if (d.bad && d.bad.was != d.bad.lead) $('say5').textContent = `The row ${spaced(d.bad.row)} (in the red frame) has been rung before, in box ${d.bad.was + 1}. Go back and call differently.`;
}
function call(c) { const d = D(); if (d.bad || d.end) return; if (P && P.key == 'five') quiet(); calls += c; drawLeads(); }
$('plain').onclick = () => call('p'); $('bob').onclick = () => call('b'); $('back5').onclick = () => { if (P && P.key == 'five') quiet(); calls = calls.slice(0, -1); drawLeads(); }; $('new5').onclick = () => { if (P && P.key == 'five') quiet(); calls = ''; drawLeads(); };
function ring5() { if (P && P.key == 'five') { quiet(); return; } const rows = [home(5)]; for (const L of D().leads) rows.push(...L.rows.slice(1)); play(rows.map(r => [...r.map(b => b), null]), { key: 'five', n: 6, blow: .2, stopped() { $('ring5').textContent = 'Ring it'; [...$('leads').children].forEach(e => { e.style.outline = ''; }); }, draw(t, p) { let i = 0; while (i + 1 < p.rows.length && startOf(p, i + 1) <= t) i++; const k = i ? Math.floor((i - 1) / 10) : 0; [...$('leads').children].forEach((e, j) => { e.style.outline = j == k ? '3px solid var(--blue)' : ''; }); } }).then(p => { if (p) $('ring5').textContent = 'Stop'; }); }
$('ring5').onclick = ring5; $('show5').onclick = () => { if (P && P.key == 'five') quiet(); calls = SOLVED[0]; drawLeads(); }; drawLeads();

/* ---- step 6 ---- */
const PACE = 28;
function long(n) { let k = 1; for (let i = 2; i <= n; i++) k *= i; return k; }
function words(min) { const f = (x, w) => { const r = Math.round(x); return `${r} ${w}${r == 1 ? '' : 's'}`; }; return min < 1 ? f(min * 60, 'second') : min < 90 ? f(min, 'minute') : min < 60 * 36 ? f(min / 60, 'hour') : min < 1440 * 150 ? f(min / 1440, 'day') : min / 1440 / 365.25 < 5 ? `${(min / 1440 / 365.25).toFixed(1)} years` : f(min / 1440 / 365.25, 'year'); }
const MORE = { 3: 'That was step 2.', 4: 'That was step 3.', 5: 'That was step 5.', 6: 'Seven times all that is three hours again.', 7: 'This is a peal: three hours by heart, without a break, and nobody may be relieved. With other numbers of bells, too, people stop at a little more than 5000 rows.', 8: 'It has been done by one band. On 27 July 1963, at the bell foundry in Loughborough, eight men rang all 40,320 rows on light bells in 17 hours and 58 minutes.', 9: 'That has never been tried on real bells, as far as I know.', 10: 'A whole season.', 11: 'And one bell more?', 12: 'There are towers with twelve bells. None of them will ever hear all of it.' };
function years() { const n = +$('many').value, k = long(n), t = words(k / PACE); $('manyn').textContent = n; $('long').textContent = `${k.toLocaleString('en-US')} rows, ${t}`; $('longsay').textContent = `Reckoned with ${PACE} rows a minute, day and night. ${MORE[n]}`; } $('many').oninput = years; years();

/* ---- step 7: Erin ---- */
const SIX = [[3], [1], [3], [1], [3]], GO = { p: [], b: [5] }, WALK = 'LONGWALK', COLS = 42;
function sixOf(r) { const rows = [r]; for (const s of SIX) rows.push(change(rows[rows.length - 1], s)); return rows; }
const keyOf = rows => rows.map(r => r.join('')).sort()[0], CELL = new Map(); perms(7).forEach(r => { const f = r.slice(0, 3).sort().join(''); if (r.slice(0, 3).join('') == f) CELL.set(r.join(''), 0); }); [...CELL.keys()].sort().forEach((k, i) => CELL.set(k, i));
const cellOf = r => CELL.get(r.slice(0, 3).sort().join('') + r.slice(3).join('')); let lit = new Uint8Array(840), hit = -1, anim = 0, best7 = 0, goes = 0;
function field() { const c = $('erin'), w = c.clientWidth || 640, d = window.devicePixelRatio || 1, z = w / COLS, h = z * 840 / COLS; c.width = Math.round(w * d); c.height = Math.round(h * d); c.style.height = h + 'px'; const g = c.getContext('2d'); g.scale(d, d); const on = css('--blue'), off = css('--off'), no = css('--red'), e = Math.max(1, z * .1); for (let i = 0; i < 840; i++) { g.fillStyle = i == hit ? no : lit[i] ? on : off; g.fillRect((i % COLS) * z + e, Math.floor(i / COLS) * z + e, z - 2 * e, z - 2 * e); } }
function chance() { let r = home(7), s = ''; const seen = new Set(), way = []; for (;;) { const q = sixOf(r), k = cellOf(q[5]); if (seen.has(k)) return { way, hit: k }; seen.add(k); way.push(k); const c = Math.random() < .5 ? 'p' : 'b'; s += c; r = change(q[5], GO[c]); } }
function show(way, end, ms, then) { cancelAnimationFrame(anim); lit = new Uint8Array(840); hit = -1; const t0 = performance.now(); let k = 0; const f = () => { const to = Math.min(way.length, Math.floor((performance.now() - t0) / ms) + 1); while (k < to) lit[way[k++]] = 1; if (k == way.length) hit = end; field(); if (k < way.length) anim = requestAnimationFrame(f); else then(); }; f(); }
const bestSay = () => `The best of ${goes.toLocaleString('en-US')} ${goes == 1 ? 'go' : 'goes'}: ${best7}.`;
$('chance').onclick = () => { const w = chance(); goes++; best7 = Math.max(best7, w.way.length); $('say7').textContent = '…'; show(w.way, w.hit, 45, () => { $('say7').textContent = `After ${w.way.length} squares the bells came to one that had been lit already, the red one. ${bestSay()}`; }); };
$('thousand').onclick = () => { let top = null; for (let i = 0; i < 1000; i++) { const w = chance(); if (!top || w.way.length > top.way.length) top = w; } goes += 1000; best7 = Math.max(best7, top.way.length); $('say7').textContent = '…'; show(top.way, top.hit, 15, () => { $('say7').textContent = `The best of these thousand lit ${top.way.length} squares of 840. ${bestSay()} Chance won’t do it.`; }); };
function walk() { let r = home(7); const way = [], rows = []; for (let i = 0; i < 840; i++) { const q = sixOf(r); rows.push(...q); way.push(cellOf(q[5])); r = q[5]; if (i < 839) r = change(r, GO[WALK[i]]); } return { way, rows, last: r }; }
$('miss').onclick = () => { const w = walk(), l = w.last, far = home(7).map(b => [b, l.indexOf(b) - b + 1]).filter(x => Math.abs(x[1]) > 1); $('say7').textContent = 'With calls that a computer has found:'; show(w.way, -1, 9, () => { $('say7').textContent = `All 840 squares, all 5040 rows, and none twice. But the last row is ${spaced(l)}, and the bells aren’t home. To get to 1\u20092\u20093\u20094\u20095\u20096\u20097 in one step, bell ${far.map(x => x[0]).join(' and bell ')} would ${far.length > 1 ? 'each ' : ''}have to jump over another. That is as near as anybody can come without solving it.`; }); };
let wide = 0; addEventListener('resize', () => { const w = $('erin').clientWidth; if (w != wide) { wide = w; field(); } }); matchMedia('(prefers-color-scheme:dark)').addEventListener('change', field); field();
