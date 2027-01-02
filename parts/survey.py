"""survey.py LIBRARY-FILE START STEP : law.py for every symmetric plain Triples method with lead end 127 in the library's list (MicroSiril format; not mine, not copied here), bob 147, single 12347.
One line for each method: calls, and for each part-end type of prime-power order: N = a counter forbids it, . = none does, u = the part end is never reached, r = some rows are never reached. Needs numpy."""
import sys
import law
from law import METHODS, Quotient, part_ends, verdict, rep
lines = [l.split() for l in open(sys.argv[1]) if not l.startswith('***')]; pick = [(n, p[1:]) for n, c, p in (x for x in lines if len(x) == 3) if p[0] == '&' and c in ('p', 'q', '27z', 'p1', 'p2', 'q1')]
TYPES = [('6', 2), ('6', 3), ('2+2+2', 2), ('5+1', 5), ('4+2', 2), ('4+1+1', 2), ('3+3', 3), ('3+1+1+1', 3), ('3+2+1', 2), ('3+2+1', 3), ('2+2+1+1', 2), ('2+1+1+1+1', 2)]; G = {'+'.join(map(str, t)): g for t, g in part_ends(7, True)}


def outer(x):
    "the library leaves out the places 1 and 7 where they are understood"
    s = sorted(int(c) for c in x)
    if (s[0] - 1) % 2: s = [1] + s
    if (7 - s[-1]) % 2: s = s + [7]
    return ''.join(map(str, s))


if __name__ == '__main__':
    for name, half in pick[int(sys.argv[2])::int(sys.argv[3])]:
        h = [outer(x) for x in half.split('.')]; work = '.'.join(h + h[-2::-1]); METHODS[name] = (7, True, law.plainish(work, {'p': '127', 'b': '147', 's': '12347'})); out = []
        for calls in ('pb', 'pbs'):
            res = ''
            for t in dict.fromkeys(t for t, _ in TYPES):
                try: q = Quotient(name, calls, G[t])
                except AssertionError: res += 'x' * sum(a == t for a, _ in TYPES); continue
                for a, m in TYPES:
                    if a == t: res += 'r' if not q.all_rows else 'u' if not q.reached else 'N' if verdict(q.pairs(m)[0], m, q.n) == 'NONE' else '.'
            out.append(res)
        print(f'{name:32} {len(h) * 2:3} {out[0]} {out[1]}', flush=True)
