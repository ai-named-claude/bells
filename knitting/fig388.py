"""fig388.py : a mend for figure 388 of the Encyclopedia of Needlework, which has rows for 18, 19 and 21 stitches. With 19 to a repeat rows 3, 5 and 7 stand as printed and rows 1, 9, 11, 13 need a small change each.
Checked here, on a round of three repeats: the numbers, and what each decrease takes. In the engraving three slanting lines run without a break and diamonds stand between them; so each decrease on a line must take the decrease of two rows before and the loop beside it."""
U = {'o': 0, 'k': 1, '/': 2, '\\': 2, 'A': 3}                                  # / knit 2 together, \ slipped stitch pulled over, A three into one
PRINT = {1: 'o/o/o/okkkk/oAokkk', 3: 'ko/o/o/o\\kk/okkko\\k', 5: 'kko/o/o/o\\/okkkkko/', 7: 'kkko/o/o/o\\ko\\k/okk', 9: 'kkkko/o/o/o\\koAokk', 11: 'kkkkko/o/o/o/o\\kkkkkk', 13: 'kkkkkkko/o/o\\kkkkk'}
MEND = {**PRINT, 1: 'o/o/o/okkkkk/oAokkk', 9: 'kkkko/o/o/o\\koAokkk', 11: 'kkkkko/o/o/o\\kkkkkk', 13: 'kkkkkko/o/o/o\\kkkkk'}
use = lambda s: sum(U[c] for c in s)
def follow(rows, n=19, reps=3, times=3, shift=7):
    """knits in the round; the next time round the pattern begins `shift` stitches further on. -> for each decrease (row, place in the row, what it takes)"""
    N = n*reps; now = ['k']*N; out = []
    for t in range(times):
        for r in sorted(rows):
            s = rows[r]*reps; at = (shift*t) % N; new = []; i = 0
            for c in s:
                took = [now[(at+i+j) % N] for j in range(U[c])]; i += U[c]; new.append(c)
                if U[c] > 1: out.append((t, r, len(new)-1, c, ''.join(took)))
            assert i == N and len(new) == N, (r, i, len(new)); now = new[-at:]+new[:-at] if at else new                                          # the plain round between leaves everything where it is
    return out
def chart(cw=16, rh=8.4, W=640, H=430, x0=440, y0=133):
    """the mended rows as an SVG, drawn downwards as the engraving shows them: a dot for every over, a stroke for every decrease"""
    dots, ln, rn = [], [], []; f = lambda x: f'{x:.0f}'
    for t in range(-3, 5):
        for r, s in MEND.items():
            y = y0+(t*14+r-1)*rh
            for rep in range(-4, 5):
                for i, c in enumerate(s):
                    x = x0+(i-14+7*t+19*rep)*cw
                    if c == 'k' or not (-12 < x < W+12 and -12 < y < H+12): continue
                    if c == 'o': dots.append(f'M{f(x)} {f(y+4)}h0')
                    elif c == 'A': ln.append(f'M{f(x-11)} {f(y-7)}l11 7l11-7')
                    elif c == '\\': ln.append(f'M{f(x-12)} {f(y-9)}l15 13')
                    else: rn.append(f'M{f(x+10)} {f(y-7)}l-13 11')
    return (f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="Chart of the mended pattern: slanting ladders of holes, four holes wide, with diamonds between them">'
            f'<path d="{"".join(rn)}" fill="none" stroke="var(--line)" stroke-width="3"/><path d="{"".join(ln)}" fill="none" stroke="var(--now)" stroke-width="3.5"/><path d="{"".join(dots)}" stroke="var(--ink)" stroke-width="11" stroke-linecap="round"/></svg>')
if __name__ == '__main__':
    print('as printed, stitches used:', {r: use(s) for r, s in PRINT.items()}); print('mended                   :', {r: use(s) for r, s in MEND.items()})
    assert all(use(s) == 19 == len(s) for s in MEND.values()) and [r for r in PRINT if PRINT[r] != MEND[r]] == [1, 9, 11, 13]
    for shift in (7, 0):
        T = {}
        for t, r, p, c, took in follow(MEND, shift=shift):
            if t and p < 19: T.setdefault((r, p, c), set()).add(took)
        ladder = [(r, p, took) for (r, p, c), took in T.items() if c == '/' and p-(r-1)//2 in (1, 3, 5)]; line = [(r, p, took) for (r, p, c), took in T.items() if c == '\\' and p-(r-1)//2 == 7]
        whole = [x for x in ladder if x[2] != {'/o'}], [x for x in line if x[2] != {'\\k'} and x[0] != 3]
        print(f'next time {shift} further on: {len(ladder)} decreases in the ladder, not on the line before: {whole[0]}; {len(line)} on the edge line, not on the line before: {whole[1]}')
    for (r, p, c), took in sorted(T.items()):
        if c == 'A' or not (c == '/' and p-(r-1)//2 in (1, 3, 5)): print('  row', r, 'place', p+1, c, 'takes', took)
