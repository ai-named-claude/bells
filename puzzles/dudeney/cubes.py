"""Splits the question "is there a closed queen's tour in 14 lines on 8 by 8 that turns on this square?" into small cases (Dudeney 328).
python3 cubes.py d1     prints for each case two variables of queentour.py that are set to true: where the first line ends and where the last line comes from.
Of the two directions of travel only one is taken, and going straight on is no turn."""
import sys
a = sys.argv[1]; N = 8; c = (int(a[1])-1)*N+'abcdefgh'.index(a[0]); D = [(0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)]
def ray(d):
    y, x = divmod(c, N); r = []
    while 0 <= y+d[0] < N and 0 <= x+d[1] < N: y += d[0]; x += d[1]; r.append(y*N+x)
    return r
for i in range(8):
    for j in range(i+1, 8):
        if D[i][0] == -D[j][0] and D[i][1] == -D[j][1]: continue
        for e in ray(D[i]):
            for f in ray(D[j]): print(64*1+e+1, 64*13+f+1)       # P[1][e] and P[13][f]
