"""The longest repeat when all strands are slanted, by the formula: max(2 * P(m), lcm(2^ceil(log2 m), 2m)), P(m) = longest cycle of Rule 90 on a ring of m cells.
P(m) = the period of 1, x+1/x, (x+1/x)^2, ... in F2[x]/(x^m - 1) (Martin, Odlyzko, Wolfram 1984: a single 1 gives the longest cycle).   python3 formula.py MOST"""
import sys
from math import lcm
def rule90(m):
    """period of the orbit of a single 1, by Brent's method (numbers as bit rows)"""
    full = (1 << m) - 1; f = lambda r: ((r << 1 | r >> (m - 1)) ^ (r >> 1 | (r & 1) << (m - 1))) & full
    power = lam = 1; slow = 1; fast = f(slow)
    while slow != fast:
        if power == lam: slow = fast; power *= 2; lam = 0
        fast = f(fast); lam += 1
    return lam
def up(m):
    p = 1
    while p < m: p *= 2
    return p
if __name__ == "__main__":
    for m in range(1, int(sys.argv[1]) + 1):
        a = 2 * rule90(m); b = lcm(up(m), 2 * m); print(f"m {m:2d}  no strand missing {a:8d}  one direction {b:6d}  longest {max(a, b):8d}" + ("   <- the crossings of a full row win" if a > b else ""))
