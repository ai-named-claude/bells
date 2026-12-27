"""targets.py FIGURE ... : the drawn patterns (drawn/FIGURE.txt: way, then a or b for every crossing, ? where the drawing hides it) in all their positions, as lines for tree.cpp"""
import itertools, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T
# a quarter turn: the loops of both thumbs go to one hand, those of both little fingers to the other (Jayne, "Two Chiefs", p. 191). The order round the figure stays.
TURN = {273: 257, 272: 256, 257: 276, 256: 277, 276: 292, 277: 293, 292: 273, 293: 272}
def quarter(line): return re.sub(r'e(\d+)>(\d+)', lambda m: f'e{TURN[int(m[1])]}>{TURN[int(m[2])]}', line)
if __name__ == '__main__':
    for f in sys.argv[1:]:
        way, over = [l for l in open(f'{H}/drawn/{f}.txt').read().split('\n') if l.strip()][:2]
        P = T.parse(way); q = over.count('?')
        for c in itertools.product('ab', repeat=q):
            o = over.strip(); 
            for x in c: o = o.replace('?', x, 1)
            for name, line in T.lines(P, o):
                n = f"{f}{' '+''.join(c) if q else ''} {name}"; print(f"{n}\t{line}")
                if line.count('e') == 4 and all(int(x) in TURN for x in re.findall(r'e(\d+)', line)): print(f"{n}, quarter\t{quarter(line)}")
