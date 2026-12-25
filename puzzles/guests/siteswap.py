"""siteswap.py : a block of Erin Triples read as a juggling pattern.
Ball = bell. Beat t = the t-th six. The bell in place 5 at the start of a six comes to the front after it: that ball is thrown on this beat.
The height of a throw = after how many beats the same ball is thrown again. Checks from the place notation that each beat throws exactly one ball."""
import re, collections, os, sys
def change(r, p):
    l = list(r); i = 0
    while i < 7:
        if i + 1 == p: i += 1
        else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
    return ''.join(l)
def after(s, c):
    for p in (3, 1, 3, 1, 3, 7 if c == 'p' else 5): s = change(s, p)
    return s
def ring(start, calls):
    """thrown balls of the block: the calls again and again until the start comes back"""
    s, out, n = start, [], 0
    while True:
        for c in calls: out.append(s[4]); s = after(s, c); n += 1
        if s == start: return out
def throws(seq):
    """height of every throw in a round block; None for a sequence in which a ball never moves is not needed: it has no throw"""
    n = len(seq); h = []
    for i, b in enumerate(seq):
        k = 1
        while seq[(i + k) % n] != b: k += 1
        h.append(k)
    assert sorted((i + k) % n for i, k in enumerate(h)) == list(range(n))          # every beat catches one ball: a siteswap
    assert sum(h) == n * len(set(seq))                                                 # mean height = number of balls
    return h
def short(h):
    for p in range(1, len(h) + 1):
        if len(h) % p == 0 and h == h[:p] * (len(h) // p): return h[:p]
if __name__ == '__main__':
    for name, calls in (('all plain', 'p'), ('all bobs', 'b'), ('two bobs, two plains', 'bbpp'), ('bob, plain', 'bp'), ('bob, two plains', 'bpp'), ('two bobs, plain', 'bbp'), ('three bobs, plain', 'bbbp'), ('bob, three plains', 'bppp'), ('bbbpp','bbbpp'), ('bbppp','bbppp')):
        q = ring('1234567', calls); h = throws(q); print(f'{name:22} sixes {len(q):3}  balls {len(set(q))}  siteswap {short(h)}  order {"".join(q)[:42]}')
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'erin', 'kinds60.txt')).read(); every = collections.Counter()
    for m in re.finditer(r'# kind (\d+):[^\n]*\n([^#]*)', t):
        k = int(m[1]); call = {x[:7]: x[7] for x in m[2].split()}; left = set(call); cc = collections.Counter(); blocks = []
        while left:
            s0 = s = min(left); q = []
            while True:
                q.append(s[4]); left.discard(s); s = after(s, call[s])
                if s == s0: break
            h = throws(q); cc.update(h); blocks.append((len(q), len(set(q))))
        every.update(cc)
        print(k, 'blocks', len(blocks), 'balls', sorted({b for _, b in blocks}), 'throws', dict(sorted(cc.items())))
    print('all throws in the 60 complete sets:', dict(sorted(every.items()))); assert 6 not in every and min(every) == 5
