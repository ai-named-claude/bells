"""check.py : checks the arrangements coins-KxN.txt in whole numbers: middles of coins one inch across in a frame N by K inches; every coin inside the frame, no two overlapping (they may touch)."""
import glob, os, re
H = os.path.dirname(os.path.abspath(__file__)); Q = 10**9
for f in sorted(glob.glob(H+'/coins-*.txt'), key=lambda f: tuple(map(int, re.findall(r'(\d+)x(\d+)', f)[0]))):
    K, N = map(int, re.findall(r'(\d+)x(\d+)', f)[0]); P = []
    for l in open(f): P.append(tuple(int(a)*Q+int(b.ljust(9, '0')) for a, b in (v.split('.') for v in l.split())))
    assert all(0 <= x <= (N-1)*Q and 0 <= y <= (K-1)*Q for x, y in P); assert all((a-c)**2+(b-d)**2 >= Q*Q for i, (a, b) in enumerate(P) for c, d in P[:i])
    print(f'{K} by {N}: {len(P)} coins, the square grid has {K*N}; room left in length {((N-1)*Q-max(x for x, y in P))/Q:.6f}')
