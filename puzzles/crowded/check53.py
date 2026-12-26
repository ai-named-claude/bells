"""check53.py : checks the boards in boards-53.txt, one for every mixture of 53 men (queens, rooks, bishops, knights), with the rules of chess only.  Every man is moved by hand, step by step."""
import os
L = [l.split() for l in open(os.path.dirname(os.path.abspath(__file__))+'/boards-53.txt')]; seen = set()
LINE = {'Q': [(1, 0), (0, 1), (1, 1), (1, -1), (-1, 0), (0, -1), (-1, -1), (-1, 1)]}; LINE['R'] = [d for d in LINE['Q'] if 0 in d]; LINE['B'] = [d for d in LINE['Q'] if 0 not in d]
for *m, b in L:
    b = b.split('/'); assert len(b) == 8 and all(len(r) == 8 for r in b); at = {(y, x): b[y][x] for y in range(8) for x in range(8) if b[y][x] != '.'}
    assert len(at) == 53 and [sum(v == k for v in at.values()) for k in 'QRBN'] == list(map(int, m)); seen.add(tuple(m))
    for (y, x), k in at.items():
        if k == 'N': reach = [(y+a, x+c) for a in (-2, -1, 1, 2) for c in (-2, -1, 1, 2) if abs(a) != abs(c)]
        else: reach = [(y+a*s, x+c*s) for a, c in LINE[k] for s in range(1, 8)]
        assert not any(at.get(s) == k for s in reach), (m, y, x)
print(len(L), 'boards of 53 men,', len(seen), 'mixtures, all right')
