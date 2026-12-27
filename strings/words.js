'use strict';
/* words.js: a movement written down becomes a sentence in the manner of the old book. have: the fingers that hold loops, with their number, kept up to date from step to step. */
const PART = { 1: 'thumb', 2: 'index', 3: 'middle finger', 4: 'ring finger', 5: 'little finger' }, PARTS = { 1: 'thumbs', 2: 'index fingers', 3: 'middle fingers', 4: 'ring fingers', 5: 'little fingers' };
const listed = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
// The strings that a finger meets on its way, in order, right at the fingers that hold them. Its own loop is not among them: the finger always passes over that one, as a finger does, and the old book doesn't mention it either.
// With two loops on a finger the upper one lies outside. The same rule is in back/tangle.hpp (way), which checks these sentences.
function strands(line, have) {
  const w = line.split(' '), f = +w[0], [, g, side, lay] = w[2].match(/^(\d)([nf])([\^_]?)$/), over = w[3] == 'over' ? w.slice(4) : [], G = +g, up = G > f, a = [];
  for (let k = up ? f + 1 : f - 1; ; k += up ? 1 : -1) { const two = have[k] > 1, first = up ? 'n' : 'f', last = up ? 'f' : 'n';
    for (const s of !have[k] ? [] : two ? [first + '^', first + '_', last + '_', last + '^'] : [first, last]) { if (k == G && (s == side + lay || two && !lay && s == side + '_')) return a.map(s => ({ s, over: over.includes(s) || over.includes(s.slice(0, 2)) })); a.push(k + s); }
    if (k == G) throw Error(`there is no string ${w[2]}`); }
}
// "the index loop", "both near index strings", "the upper far index string and the near thumb string"
function strings(a, have) {
  const out = []; for (const k of new Set(a.map(s => +s[0]))) { const b = a.filter(s => +s[0] == k).map(s => s.slice(1)), n = { n: 'near', f: 'far', '^': 'upper', _: 'lower' };
    if (b.length == 2 * have[k]) { out.push(have[k] > 1 ? `both ${PART[k]} loops` : `the ${PART[k]} loop`); continue; }
    if (have[k] < 2) { out.push(`the ${n[b[0]]} ${PART[k]} string`); continue; }
    for (const q of ['n', 'f']) if (b.includes(q + '^') && b.includes(q + '_')) { out.push(`both ${n[q]} ${PART[k]} strings`); for (const l of '^_') b.splice(b.indexOf(q + l), 1); }
    for (const s of b) out.push(`the ${n[s[1]]} ${n[s[0]]} ${PART[k]} string`); }
  return listed(out);
}
function sayMove(line, have) {
  const w = line.split(' '), f = +w[0];
  if (w[0] == 'drop') { const k = +w[1]; delete have[k]; return `Release the ${PARTS[k]}.`; }
  if (w[0] == 'slip') { const k = +w[1]; have[k]--; return `On each ${PART[k]}, lift the lower loop over the upper one and off.`; }
  const [, g, side, lay] = w[2].match(/^(\d)([nf])([\^_]?)$/), a = strands(line, have), over = a.filter(x => x.over).map(x => x.s), under = a.filter(x => !x.over).map(x => x.s);
  const what = `the ${lay == '^' ? 'upper ' : lay == '_' || have[g] > 1 ? 'lower ' : ''}${side == 'n' ? 'near' : 'far'} ${PART[g]} string`, way = [over.length ? 'over ' + strings(over, have) : '', under.length ? 'under ' + strings(under, have) : ''].filter(Boolean).join(', but ');
  have[f] = (have[f] || 0) + 1; return way ? `Pass each ${PART[f]} ${way}, and take up ${what}.` : `With each ${PART[f]} take up ${what}.`;
}
// The finger grips the string close to the finger that holds it (“close”), before any other string crosses it.
function sayAll(steps) { const have = { 1: 1, 2: 1, 5: 1 }, out = [['Opening A.', OPEN_A]]; for (const s of steps) out.push([sayMove(s, have), [s.includes('takes') ? s + ' close' : s]]); const k = Object.keys(have).map(Number); return { steps: out, held: k }; }
// how a figure with loops on two or three fingers of each hand is held out at the end
function endOf(held) { const y = held.length == 2 ? [-1.9, 1.9] : [-2.2, 0, 2.2]; return ['spread ' + held.map((f, i) => `${f},-5,${y[i]}`).join(' '), 'open 1.05 0.03 2 1200 0.3', 'stretch 1 6 12 0.5']; }
