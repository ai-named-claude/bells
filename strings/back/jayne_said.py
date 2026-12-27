"""jayne_said.py : Jayne (pages 116, 162 and 375) already compared two of Roth's drawings with figures she could make. Is it so?
  plate XII, 1, the four-prong spear: "appears to be the same as" the Leashing of Lochiel's Dogs. (Roth's coconut, plate IX, 5, is tried as well.) The figure is made with string.js, the finger loops get half turns in all ways, and the result is compared with the tracing in all its positions.
  plate X, 1, the clouded sun: "the second movement of Carrying Money" (Fig. 359, traced in drawn/f359.txt). Every one or two crossings are turned, to see how many must be."""
import itertools, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H+'/..']
from run import run; from bracket import code; import trace as T
def places(*figs):
    K = {}
    for l in subprocess.run([sys.executable, H+'/targets.py', *figs], capture_output=True, text=True, check=True).stdout.splitlines(): n, t = l.split('\t'); K.setdefault(code(t), []).append(n)
    return K
def twisted(line, tw):
    "half turns (-1, 0, 1) in the finger loops, in the order of the string"
    out = []; i = 0; n = max(int(t[1:-1]) for t in line.split() if t[0] != 'e')+1
    for t in line.split():
        w = 0
        if t[0] == 'e': w = tw[i]; i += 1
        if not w: out.append(t); continue
        a, b = t[1:].split('>'); s = '+' if w > 0 else '-'; out += [f'o{n}{s}', f'e{b}>{a}', f'u{n}{s}']; n += 1
    return ' '.join(out)
if __name__ == '__main__':
    g = run("const f=new Figure();for(const [t,M] of FIGURES.dogs.steps)for(const m of M)doStep(f,m);say(gauss(f));", ('string.js', 'figures.js', 'words.js', 'back/gauss.js')).strip().split('\n')[-1]
    loops = [t[1:].split('>')[0] for t in g.split() if t[0] == 'e']; name = ['LR'[(int(s)-256)//20]+str((int(s)-256) % 20//4+1) for s in loops]; K = {k: [n for n in v if 'mirror' not in n] for k, v in places('r121m', 'r95').items()}; best = {}
    for tw in itertools.product((0, 1, -1), repeat=len(loops)):
        for n in K.get(code(twisted(g, tw)), []): best.setdefault(n.split()[0], []).append((sum(map(abs, tw)), [f'{f} {w:+d}' for f, w in zip(name, tw) if w], n))
    for k in ('r121m', 'r95'): print("Lochiel's Dogs and", {'r121m': 'the spear', 'r95': 'the coconut'}[k], '-> half turns needed:', *min(best[k])[:2] if k in best else ['none do'], '|', min(best[k])[2] if k in best else '')
    way, over = open(H+'/drawn/f359.txt').read().split('\n')[:2]; K = places('r101'); P = T.parse(way)
    for n in range(3):
        hits = [(c, K[k]) for c in itertools.combinations(range(len(over)), n) for k in [code(dict(T.lines(P, ''.join('ab'[x == 'a'] if i in c else x for i, x in enumerate(over))))['as drawn'])] if k in K]; print(f'Fig. 359 with {n} crossings turned:', hits or 'not the clouded sun')
        if hits: break
