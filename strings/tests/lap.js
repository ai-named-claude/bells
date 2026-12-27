// The finished figure is let go and drawn apart by its top and bottom strings; then one of the two lets go as well: nothing but a plain loop may be left.
const F = FIGURES[KEY], f = new Figure(); for (const [t, L] of F.steps) for (const s of L) doStep(f, s); for (const s of F.end) doStep(f, s);
const c0 = f.crossings().length; f.lap(); const c = []; let k = 0; const q = performance.now(), pic = () => { if (typeof PIC != 'undefined') document.body.append(canvas(f, { w: 400, h: 260, width: 0.06 })); }; pic();
for (let i = 0; i < 16; i++) { const j = f.relax(250); k += j; c.push(f.crossings().length); if (i % 3 == 0) pic(); if (!c[i] || j < 250) break; }
f.drop('U'); k += f.relax(1500); pic(); const last = f.crossings().length;
say(KEY, 'crossings', c0, '->', c.join(' '), '->', last, 'steps', k, 'ms', (performance.now() - q).toFixed(0), last ? 'BAD still tangled' : 'a plain loop');
