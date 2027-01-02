"""The seventh rule, which was known (README.md says from whom). The six rules of six_rules.py leave 53 Surprise methods: the 41 and 12 more. Which of them can give the extent, all 720 rows in 30 leads?
A lead belongs to its first row; there are 120 with the treble in front, 60 even ones ("in course") and 60 odd ones. Calls that keep the course (plain, bob) stay
within one half, singles go across. (1) counts for each place of the treble how many of its four rows are even. (2) looks for 30 leads that have each row once,
among the even ones only and then among all 120, by trying everything. (3) is Simon Gay's reason (ringing-theory list, 14 May 2014, for Gangnam) for all of the 12:
where the four rows of every lead are alike, the 120 rows fall into 20 groups of six, each lead takes four rows out of one group, and 6 is no multiple of 4."""
import contextlib
import io
import itertools
from collections import Counter

with contextlib.redirect_stdout(io.StringIO()):
    import six_rules as S
    import methods as M


def odd(row):
    return sum(row[i] > row[j] for i in range(6) for j in range(i + 1, 6)) % 2


def cover(leads):
    """Is there a choice of leads that has each of the 720 rows exactly once? leads: sets of rows. The first lead is taken as chosen: a relabelling brings any lead there."""
    who = {}
    for k, l in enumerate(leads):
        for r in l:
            who[r] = who.get(r, 0) | 1 << k
    if len(who) < 720:
        return 'some rows are in no lead'
    clash = [0] * len(leads)
    for k, l in enumerate(leads):
        for r in l:
            clash[k] |= who[r]
    masks = list(set(who.values()))

    def go(free, rest):                         # free: leads still allowed; rest: rows (as masks) not yet covered
        best = None
        for m in rest:
            f = m & free
            if not f:
                return False
            if best is None or bin(f).count('1') < bin(best).count('1'):
                best = f
                if not f & (f - 1):
                    break
        if best is None:
            return True
        while best:
            b = best & -best
            best ^= b
            k = b.bit_length() - 1
            if go(free & ~clash[k], [m for m in rest if not m >> k & 1]):
                return True
            free &= ~b
        return False
    k = 0
    return 'extent' if go((1 << len(leads)) - 1 & ~clash[k], [m for m in masks if not m >> k & 1]) else 'no choice of 30 works'


def groups(leads, p):
    """The 120 rows with the treble in place p, two rows in one group if some lead has both: how large are the groups?"""
    boss = {}

    def top(r):
        while boss.setdefault(r, r) != r:
            r = boss[r]
        return r
    for l in leads:
        four = [r for r in l if r.index(1) == p]
        for r in four:
            boss[top(r)] = top(four[0])
    return sorted(Counter(Counter(top(r) for r in list(boss)).values()).items()), len(boss)


if __name__ == '__main__':
    heads = [(1,) + p for p in itertools.permutations(range(2, 7))]
    table = Counter()
    gay = Counter()
    for m in S.six:
        rows = [tuple(r) for r in M.rows(list(m))[:-1]]
        even = [sum(1 for r in rows if r.index(1) == p and not odd(r)) for p in range(6)]
        halves = 'two even, two odd in every place' if even == [2] * 6 else 'in some place all four alike'
        leads = [[tuple(h[x - 1] for x in r) for r in rows] for h in heads]
        for p in range(6):
            if even[p] in (0, 4):
                gay[f'treble in {p + 1}ths: groups (size, how many) {groups(leads, p)[0]} of {groups(leads, p)[1]} rows'] += 1
        table['one of the 41' if m in S.A.famous else 'one of the 12', halves, cover([l for h, l in zip(heads, leads) if not odd(h)]), cover(leads)] += 1
    print('methods | the four rows with the treble in one place | without singles | with singles')
    for k, n in sorted(table.items()):
        print(n, 'x', ' | '.join(k))
    for k, n in sorted(gay.items()):
        print(n, 'of the 12:', k)
