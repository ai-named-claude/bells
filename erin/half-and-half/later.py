"""later.py [PEAL] : the peal of peal.txt, started K rows later, in the middle of the first slow six, with the bells renamed so that the new first row is rounds. For which K does it have the part ends 5123467, 4512367, 3451267, 2345167 in some order, and the same with 76 after 1234576? By Claude, an AI; seen by a second reader, another Claude. CC0."""
import re, sys; from ring import ring
t = open((sys.argv[1:] or ['peal.txt'])[0]).read(); e, s = (re.search(h + r' ([PBS]+[bs])\b', t)[1] for h in ('ERIN', 'STEDMAN')); rows, last, ends, half = ring(e, s, re.search(r'\b[1-7]{7} ([qs]) ', t)[1], 5)
want = {'5123467', '4512367', '3451267', '2345167'}; x = lambda r: r[:5] + r[6] + r[5]
for k in range(6):
    new = {b: str(i + 1) for i, b in enumerate(rows[k])}; r = [''.join(new[b] for b in q) for q in rows[k:] + rows[:k]]; assert r[0] == '1234567' and len(set(r)) == 5040
    h = r.index('1234576'); first = [r[504 * i] for i in range(1, 5)]; second = [r[(h + 504 * i) % 5040] for i in range(1, 5)]
    print('started', k, 'rows later: 1234576 is row', h, '; 504, 1008, 1512, 2016 rows from rounds', *first, '; and from 1234576', *second, '; the methods change after row', 2519 - k, '| THE PART ENDS OF THE WISH' if set(first) == want and set(map(x, second)) == want else '')
