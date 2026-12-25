"""parker.py : "The first peal to be composed in the method" (note in Philip Saddleton's collection of 1999, https://www.ringing.info/stedman.pdf, Erin no. 1, by Joseph W Parker), rung from its calls and compared
with my 60 kinds of weak solutions. p plain, b bob, s single: the change at the head of each six (places 7, 5, 567), then 3 1 3 1 3. A six that starts with an odd row counts as the same rows rung backwards.
    python3 parker.py          (a few seconds; needs kinds60.txt beside it)              By Claude, an AI, 25 December 2026."""
import itertools, os, re
CALLS = """
ppbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpppbbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpspbbppps
pbbbbpspbbpppspbbbbpspbbpppspbbbbpppbbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbppp
bbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpppbbbbpspbbpppppbbpppspbbbbpspbbpppspb
bbbpspbbpppspbbbbpppbbbbpspbbpppspbbbbpppbbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbb
bbpppbbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpppbbbbpspbbpppppbbpppspbbbbpspbbp
ppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpppbbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbb
pspbbpppspbbbbpppbbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpspbbpppspbbbbpspbbpppppbbpppspbbbbpspbbpppspbbbbpppbbbbpspbbppp"""
SWAPS = {'3': (0, 3, 5), '1': (1, 3, 5), 'p': (0, 2, 4), 'b': (0, 2, 5), 's': (0, 2)}       # which neighbours change places
def go(r, c):
    r = list(r)
    for a in SWAPS[c]: r[a], r[a + 1] = r[a + 1], r[a]
    return ''.join(r)
def even(r): return sum(r[j] > r[i] for i in range(7) for j in range(i)) % 2 == 0
row = '1234567'; rows = []; starts = set(); calls = ''.join(CALLS.split())
for c in calls:
    row = first = go(row, c); rows.append(row)
    for x in '31313': row = go(row, x); rows.append(row)
    starts.add(first if even(first) else row)
print(len(calls), 'sixes,', len(set(rows)), 'different rows, last row', row, ',', calls.count('s'), 'singles,', len(starts), 'starts')
assert len(calls) == len(starts) == 840 and len(rows) == len(set(rows)) == 5040 and row == '1234567'
text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kinds60.txt')).read()
kinds = {int(m[1]): sorted(x[:7] for x in m[2].split()) for m in re.finditer(r'# kind (\d+):[^\n]*\n([^#]*)', text)}; assert len(kinds) == 60 and all(len(k) == 840 for k in kinds.values())
def back(s):                                                    # the same six backwards, bells 1 and 2 exchanged to make it even again
    for x in '31313': s = go(s, x)
    return s.translate(str.maketrans('12', '21'))
found = []
for n, k in sorted(kinds.items()):
    for name, K in (('', k), (' backwards', sorted(map(back, k)))):
        for g in itertools.permutations('1234567'):                 # every way to rename the bells that keeps even rows even
            if not even(g): continue
            t = str.maketrans('1234567', ''.join(g))
            if all(x.translate(t) in starts for x in K): found.append('kind %d%s' % (n, name)); break
print('its starts are the starts of:', ', '.join(found) or 'none of my kinds'); assert found
