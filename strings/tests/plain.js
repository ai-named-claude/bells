// After every movement: the string (without fingers) is still a plain loop, and pulling tight has not changed how it winds round the fingers.
const F = FIGURES[KEY], f = new Figure(); let n = 0, most = 0; const bad = [];
const relax0 = Figure.prototype.relax, guard = name => { const old = Figure.prototype[name]; Figure.prototype[name] = function (...a) { const w = winding(this), before = this.crossings().length; const r = old.apply(this, a); if (winding(this) != w) bad.push(name + ' changed the winding: ' + w + ' | ' + winding(this)); return r; }; };
guard('relax'); guard('open'); guard('stretch');
for (const [t, L] of [...F.steps, ['end', F.end]]) for (const s of L) { doStep(f, s); const a = alexander(f); n++; most = Math.max(most, a.crossings); if (!a.plain) bad.push('no plain loop after ' + s); }
say(KEY, 'movements', n, 'most crossings', most, 'at the end', f.crossings().length, bad.length ? 'BAD ' + bad.slice(0, 5).join('; ') : 'all plain');
