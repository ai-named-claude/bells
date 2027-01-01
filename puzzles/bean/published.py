"""My shortest straight nets against the shortest curved ones of Cox and Flikkema (Electronic Journal of Combinatorics
17, 2010, R45, Table 1, column "circular"; whole perimeter with the rim, pieces of area 1)."""
import json, os
from math import pi, sqrt
TABLE = {2: 6.609, 3: 9.072, 4: 11.542, 5: 14.025, 6: 16.155, 7: 18.335, 8: 20.634, 9: 23.016, 10: 25.192, 11: 27.361, 12: 29.478}
for n, curved in TABLE.items():
    L = json.load(open(os.path.dirname(os.path.abspath(__file__)) + f'/best/{n}.json'))['free']['0.0']['length']
    mine = (L + 2 * pi) * sqrt(n / pi); cuts = curved / sqrt(n / pi) - 2 * pi
    print(f'{n:3} straight {mine:.3f} curved {curved:.3f}   the cuts alone: {L:.4f} against {cuts:.4f}, {100 * (L / cuts - 1):+.2f} %')
    assert -0.0006 < mine - curved < 0.03, n
