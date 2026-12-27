"""pictures.py: are two figures the same picture (also upside down)? The string is drawn into cells of 0.1, and one picture must lie within two cells of the other, both ways round."""
import functools, math
X0, Y0, S, W, H = -5.6, -3.0, 0.1, 112, 60
def grid(p, flip=False):
    rows = [0]*H; n = len(p)
    for i in range(n):
        a, b = p[i], p[(i+1) % n]; m = max(1, math.ceil(math.hypot(b[0]-a[0], b[1]-a[1])/0.05))
        for k in range(m+1):
            x = int((a[0]+(b[0]-a[0])*k/m-X0)/S); y = int(((-1 if flip else 1)*(a[1]+(b[1]-a[1])*k/m)-Y0)/S)
            if 0 <= x < W and 0 <= y < H: rows[y] |= 1 << x
    return rows
def wide(g, r=2):
    h = [0]*H
    for y in range(H):
        v = g[y]
        for k in range(1, r+1): v |= g[y] << k | g[y] >> k
        h[y] = v
    return [functools.reduce(lambda a, b: a | b, h[max(0, y-r):y+r+1]) for y in range(H)]
cnt = lambda g: sum(v.bit_count() for v in g); part = lambda a, b: sum((x & y).bit_count() for x, y in zip(a, b))/max(1, cnt(a))
def like(a, b): return min(part(a[0], b[1]), part(b[0], a[1]))
def looks(p): g, u = grid(p), grid(p, True); return (g, wide(g)), (u, wide(u))
def equal(a, b): return max(like(a[0], b[0]), like(a[1], b[0]))
