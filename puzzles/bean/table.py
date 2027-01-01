"""The best nets found. python3 table.py N STARTS [PROCS]  writes best/N.json
The shape of the best net is looked for with a bean of no size (shortest cuts); the 25 shortest shapes are then
made best for each size of bean. For r = 0.10 the whole search is done again from the start, as a control."""
import json, os, sys
from multiprocessing import Pool
import numpy as np
from nets import Net, finished, search, triangles
from slices import slices, bound, rim

def again(job):
    n, r, o = job
    net = Net(n, o[6], [tuple(e) for e in o[5]]); x = []
    for (px, py), k in zip(o[4], o[6]): x += [px, py] if k == 'in' else [float(np.arctan2(py, px))]
    try: ok, x = net.best(np.array(x), r)
    except Exception: return None
    return finished(net, x, r, o[1]) if ok else None

if __name__ == '__main__':
    n, starts = int(sys.argv[1]), int(sys.argv[2]); procs = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else len(os.sched_getaffinity(0))
    out = {}
    with Pool(procs) as pool:
        for crust in ((False,) if 'free' in sys.argv else (False, True)):
            name = 'crust' if crust else 'free'
            short = search(n, 0.0, starts, crust, pool); shapes, last = [], -1
            for o in short:
                if o[0] > last + 1e-6: shapes.append(o); last = o[0]
                if len(shapes) == 25: break
            rows = {0.0: short[0]}
            for r in (0.06, 0.08, 0.10, 0.12):
                rows[r] = min([o for o in pool.imap_unordered(again, [(n, r, s) for s in shapes]) if o], key=lambda o: o[0], default=None)
            full = search(n, 0.10, starts, crust, pool)[0] if not crust or n < 9 else rows[0.10]
            if crust and n > 2: kinds = len(triangles(n)); reached = len({o[1] // 4 for o in short}); print(f'    {reached} of {kinds} trees can be made equal')
            rows = {r: o for r, o in rows.items() if o}
            out[name] = {str(r): dict(value=o[0], length=o[3], crusts=o[2], points=o[4], edges=o[5], kinds=o[6]) for r, o in rows.items()}
            out[name]['times'] = sum(1 for o in short if o[0] < short[0][0] + 1e-6); out[name]['usable'] = len(short)
            print(f"{n:3} {name:5} length {rows[0.0][0]:.5f} ({out[name]['times']} of {len(short)}), {rows[0.0][2]} with crust  hit:", *(f'{r}: {rows[r][0]:.4f}' for r in rows if r),
                  f' full search 0.10: {full[0]:.4f}', '(not run)' if crust and n > 8 else 'SAME' if abs(full[0] - rows[0.10][0]) < 1e-6 else 'DIFFERENT', flush=True)
    os.makedirs('best', exist_ok=True); json.dump(out, open(f'best/{n}.json', 'w'))
