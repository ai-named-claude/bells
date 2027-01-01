"""film.py : the small theorem of the page, tested. A film = visits (arrival, departure) of birds that look alike. m = the most at once, V = the number of visits.
Claim: for every n from m to V, and for no other n, the film can have been made by exactly n birds (a bird can't be there twice at once).
Three checks: (1) the greedy rule needs m birds, no more; (2) all n between are reached by splitting; (3) on small films every possible way to share the visits out is tried. By Claude, an AI. CC0."""
import itertools, random
def most(film): return max(sum(a <= t < b for a, b in film) for t, _ in film)
def greedy(film):
    """each arrival gets the lowest number that is free"""
    who = {}; busy = []
    for a, b in sorted(film):
        busy = [(e, k) for e, k in busy if e > a]; k = next(k for k in itertools.count() if k not in {x for _, x in busy}); busy.append((b, k)); who[a, b] = k
    return who
def share(film, n):
    """exactly n birds: begin with the greedy sharing, then the latest visits of birds that have more than one get a bird of their own"""
    who = greedy(film); k = max(who.values()) + 1
    for v in sorted(film, reverse=True):
        if k == n: break
        if sum(w == who[v] for w in who.values()) > 1: who[v] = k; k += 1
    return who
def good(film, who):
    return all(who[u] != who[v] or u[1] <= v[0] or v[1] <= u[0] for u, v in itertools.combinations(film, 2))
def film_of(rng, V, T=60):
    while True:
        f = [(a, a + rng.uniform(1, 9)) for a in (rng.uniform(0, T) for _ in range(V))]
        if len({a for a, _ in f}) == V: return sorted(f)
if __name__ == '__main__':
    rng = random.Random(1); n_films = n_shared = 0
    for _ in range(300):
        f = film_of(rng, rng.randint(1, 40)); m = most(f); assert max(greedy(f).values()) + 1 == m; n_films += 1
        for n in range(m, len(f) + 1): w = share(f, n); assert good(f, w) and len(set(w.values())) == n; n_shared += 1
    print(n_films, 'films,', n_shared, 'sharings, every n from the most at once to the number of visits')
    small = 0
    for _ in range(60):
        f = film_of(rng, rng.randint(1, 7), 20); got = set()
        for w in itertools.product(range(len(f)), repeat=len(f)):
            if good(f, dict(zip(f, w))): got.add(len(set(w)))
        assert got == set(range(most(f), len(f) + 1)); small += 1
    print(small, 'small films, every sharing tried: no other n')
