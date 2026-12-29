"""Rings every line of a file callings-392.txt, -393, -474 or -476 (840 letters: P plain, B bob, S single, each after 3.1.3.1.3): python3 ring.py FILE
From the place notation alone: 5040 different rows, back to rounds, two singles, the bells in 567 at both singles. No two lines are the same calling begun elsewhere or read backwards.
Then the peal from the list (Codex through Ian McCulloch, 29 December 2026) is rung as well and looked up."""
import sys
def ch(r, p):
    r = list(r); i = 1
    while i <= 7:
        if i in p: i += 1
        else: r[i-1], r[i] = r[i], r[i-1]; i += 2
    return ''.join(r)
END = {'P': (7,), 'B': (5,), 'S': (5, 6, 7)}
def ring(word):
    """the bells in 567 at the singles; stops if anything is wrong"""
    r = '1234567'; rows = set(); at = []
    for c in word:
        if c == 'S': at.append(None)
        for p in ((3,), (1,), (3,), (1,), (3,), END[c]):
            assert r not in rows, 'a row twice'; rows.add(r)
            if p == (5, 6, 7): at[-1] = r[4:]
            r = ch(r, p)
    assert r == '1234567' and len(rows) == 5040 and len(word) == 840 and word.count('S') == 2; return at
rot = lambda q: min(q[i+1:] + q[:i+1] for i in range(840) if q[i] == 'S')
key = lambda q: min(rot(q), rot(q[::-1]))
X = 'PPPPPBBPPPPBPPBPPPBPBPBP'
Y = '''BPBPBBBBPB PBPBBBBPPP BBBBPBPBPB BBBPBPBPBP BPPBPBPBBB BPBPBPBBBB PPPBBBBPBP BPBBBBPBPB PBPBPPBPPP PPBBPPPPBP PBPBPPPBBP PPPBPPBPPP
BPBPBPPBPB PBBBBPBPBP BBBBPPPBBB BPBPBPBBBB PBPBPBPBPP BPPPPPBBPP PPBPPBPPPB PBPBPPBPPP PBBPBPBPBB BBPBPBPBBB BPPPBBBBPB PBPBBBBPBP
BPPBPBPBPB PBBBBPBPBP BBBBPPPBBB BPBPBPBBBB PBPBPPBPBP BPPPBPPBPP PPBBPPPPPB PPBPBPBPPP BPPBPPPPBB PPPBPBPPBP PPPBBPPPPP BPPBPBPBPP
PBPPBPPPPB BPPPBPBPPB PPPPBBPPPP PBPPBBPBPP PPBBBBPBPP PBBPPPPBPP BPBPPBBPBP BPBBBBPBPB PBBBBPPPBB BBPBPBPBBB BPBPBPPBPB PBPPPBPPBP
PPPBBPPPBP BPPBPPPPBB PPPPPBPPBP BPBPPPBPPB PPPPBBPPPP PBPPBPBPBP BPBBBBPBPB PBBBBPPPBB BBPBPBPBBB BPBPBPPBPB PBPPPBPPBP PPPBBPPPBP
BPPBPPPPBB PPPPPBPPBB PBPPPPBBBB PBPPPBBPPP PBPPBPPPB'''
Z = '''BPBPPBPBPB BBBPBPBPBB BBPPPBBBBP BPBPBBBBPB PBPBPBPPBP PPPPBBPPPP BPPBPBPPPB BPPPPBPPBP PPBPBPBPPB PBPBBBBPBP BPBBBBPPPB BBBPBPBPBB
BBPBPBPBPB PPPPBBBBPP PBBBBPBPBP BBBBPPPBBB BPBP'''
theirs = ''.join(Y.split()) + 'S' + ''.join(Z.split())[::-1] + 'B' + X[::-1] + 'S'
if __name__ == '__main__':
    L = open(sys.argv[1]).read().split(); bobs = {q.count('B') for q in L}; places = set()
    for q in L: a, b = ring(q); assert sorted(a) == sorted(b); places.add(' '.join({0: '5ths', 1: '6ths', 2: '7ths'}[i] for i in range(3) if a[i] == b[i]))
    assert len({key(q) for q in L}) == len(L)
    print(len(L), 'callings, all true, no two alike; bobs', *sorted(bobs), '; the same bell in', *sorted(places))
    ring(theirs); print('the peal from the list: true,', theirs.count('B'), 'bobs,', 'it is among these' if key(theirs) in {key(q) for q in L} else 'not among these')
