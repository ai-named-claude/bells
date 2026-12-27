'use strict';
/* words.js: a movement written down becomes a sentence in the manner of the old book. have: the fingers that hold loops, with their number, kept up to date from step to step. */
const PART = { 1: 'thumb', 2: 'index', 3: 'middle finger', 4: 'ring finger', 5: 'little finger' }, PARTS = { 1: 'thumbs', 2: 'index fingers', 3: 'middle fingers', 4: 'ring fingers', 5: 'little fingers' };
const listed = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
function sayMove(line, have) {
  const w = line.split(' '), f = +w[0];
  if (w[0] == 'drop') { const k = +w[1]; delete have[k]; return `Release the ${PARTS[k]}.`; }
  if (w[0] == 'slip') { const k = +w[1]; have[k]--; return `On each ${PART[k]}, lift the lower loop over the upper one and off.`; }
  const [, g, side, lay] = w[2].match(/^(\d)([nf])([\^_]?)$/), over = w[3] == 'over' ? w.slice(4) : [], G = +g, strings = [];
  for (const k of [1, 2, 3, 4, 5]) if (have[k] && k != f && k != G && (k - f) * (k - G) < 0) strings.push(k + 'n', k + 'f');
  if (have[f]) strings.push(f + (f < G ? 'f' : 'n')); if ((side == 'f') == (f < G)) strings.push(g + (side == 'f' ? 'n' : 'f'));
  strings.sort((a, b) => (f < G ? 1 : -1) * (2 * a[0] + (a[1] == 'f') - 2 * b[0] - (b[1] == 'f')));
  const name = a => { const out = []; for (let i = 0; i < a.length; i++) { const k = a[i][0]; if (a[i + 1] && a[i + 1][0] == k) { out.push(`the ${PART[k]} ${have[k] > 1 ? 'loops' : 'loop'}`); i++; } else out.push(+k == f ? `its own ${a[i][1] == 'n' ? 'near' : 'far'} string` : `the ${a[i][1] == 'n' ? 'near' : 'far'} ${PART[k]} string`); } return listed(out); };
  const up = strings.filter(s => over.includes(s)), down = strings.filter(s => !over.includes(s)), what = `the ${lay == '^' ? 'upper ' : lay == '_' ? 'lower ' : ''}${side == 'n' ? 'near' : 'far'} ${PART[g]} string`;
  have[f] = (have[f] || 0) + 1;
  return !strings.length ? `With each ${PART[f]} take up ${what}.` : `Pass each ${PART[f]} ${[up.length ? 'over ' + name(up) : '', down.length ? 'under ' + name(down) : ''].filter(Boolean).join(', but ')}, and take up ${what}.`;
}
function sayAll(steps) { const have = { 1: 1, 2: 1, 5: 1 }, out = [['Opening A.', OPEN_A]]; for (const s of steps) out.push([sayMove(s, have), [s]]); const k = Object.keys(have).map(Number); return { steps: out, held: k }; }
// how a figure with loops on two or three fingers of each hand is held out at the end
function endOf(held) { const y = held.length == 2 ? [-1.9, 1.9] : [-2.2, 0, 2.2]; return ['spread ' + held.map((f, i) => `${f},-5,${y[i]}`).join(' '), 'open 1.05 0.03 2 1200 0.3', 'stretch 1 6 12 0.5']; }
