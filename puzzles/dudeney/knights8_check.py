"""Checks a way of exchanging the knights (Strand 322) with its own rules.
python3 knights8_check.py WIDTH < output of knights8      reads the line CHAIN and turns it into moves, squares numbered row by row from 1
python3 knights8_check.py WIDTH moves "37-31 3-9 ..."      checks a written list of moves"""
import sys
W, H = int(sys.argv[1]), 5
def legal(a, b): return {abs(a//W-b//W), abs(a%W-b%W)} == {1, 2}
def play(moves):
    white, black = set(range(W*(H-1), W*H)), set(range(W)); goal = (set(black), set(white))
    for i, (a, b) in enumerate(moves):
        own, foe = (white, black) if i % 2 == 0 else (black, white)
        if a not in own: return f'move {i+1}: no knight of the right colour on {a+1}'
        if b in own or b in foe: return f'move {i+1}: {b+1} is occupied'
        if not legal(a, b): return f'move {i+1}: {a+1}-{b+1} is no knight\'s move'
        own.remove(a); own.add(b)
        if any(legal(x, y) for x in white for y in black): return f'move {i+1}: {a+1}-{b+1} leads to an attack'
    return 'exchanged' if (white, black) == goal else 'not exchanged'
if len(sys.argv) > 3:
    m = [tuple(int(x)-1 for x in p.split('-')) for p in sys.argv[3].split()]; print(len(m), 'moves:', play(m)); sys.exit()
def bits(x): return frozenset(i for i in range(W*H) if x >> i & 1)
mirror = lambda s: frozenset(i//W*W + W-1-i%W for i in s)
for l in sys.stdin:
    if not l.startswith('CHAIN'): continue
    ch = [tuple(bits(int(x)) for x in p.split(',')) for p in l.split()[2:]]
    cur = ch[0]; assert cur == (frozenset(range(W*(H-1), W*H)), frozenset(range(W))); m = []
    for nxt in ch[1:]:
        for c in (nxt, (mirror(nxt[0]), mirror(nxt[1]))):
            k = len(m) % 2; o, n = cur[k] - c[k], c[k] - cur[k]
            if c[1-k] == cur[1-k] and len(o) == len(n) == 1 and legal(min(o), min(n)): m.append((min(o), min(n))); cur = c; break
        else: print('chain broken'); break
    print(len(m), 'moves:', play(m)); print(' '.join(f'{a+1}-{b+1}' for a, b in m))
