"""A very long repeat, counted with the steps of check.py and without keeping the rows (Brent's method).   python3 long.py TURNING CROSSING ROW"""
import sys
from check import start, step
def long(row, t, c):
    f = lambda P: step(step(P, 1, t, c), 0, t, c); p = l = 1; s = start(row); q = f(s)
    while s != q:
        if p == l: s = q; p *= 2; l = 0
        q = f(q); l += 1
    return 2 * l
if __name__ == "__main__": assert long("77410", 70, 0) == 1230; t, c, row = sys.argv[1:]; print(f"m {len(row)} turning {t} crossing {c} row {row}: repeat {long(row, int(t), int(c))}")
