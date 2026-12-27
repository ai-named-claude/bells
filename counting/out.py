"""Counting out: n children in a ring, places 1..n, the counter is place 1 and begins with himself or herself. A rhyme of k words: one word for each child in turn, the child with the last word is out, the next child gets the first word of the next round. The last one left is it."""
def order(n, k, start=0):
    ks = k if callable(k) else lambda left: k
    ring = list(range(1, n + 1)); at = start; out = []
    while len(ring) > 1: at = (at + ks(len(ring)) - 1) % len(ring); out.append(ring.pop(at)); at %= len(ring)
    return out, ring[0]
if __name__ == '__main__':
    from collections import Counter
    print('words | who is it for n = 2..12')
    for k in range(3, 27): print(k, [order(n, k)[1] for n in range(2, 13)])
    print('never it, any n 2..12, by place', {k: [p for p in range(1, 13) if all(order(n, k)[1] != p for n in range(max(p, 2), 13))] for k in range(6, 27)})
    # a table for each number of children: which place is it for how many of the lengths 6..25
    for n in range(2, 11): print(n, sorted(Counter(order(n, k)[1] for k in range(1, 2521)).items()))
