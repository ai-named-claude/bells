"""Every figure about Puteanus and Wallis in Knuth's draft of 7.2.1.7 (pre-fascicle 4B, 2005) that a program can look up, against my reading of the book."""
import os
from tables import A, B, ALL
H = os.path.dirname(os.path.abspath(__file__))
NAME = dict(tot='T', tibi='t', sunt='s', dotes='d', virgo='V', quot='q', sidera='S', caelo='c')
book = [''.join(NAME[w.lower()] for w in l.split()[2:]) for l in open(H + '/book-1617.txt')]; assert len(book) == 1022
said = {107: 'tot dotes tibi quot caelo sunt sidera virgo', 270: 'dotes tot caelo sunt sidera quot tibi virgo', 329: 'dotes caelo sunt quot sidera virgo tibi tot',
        384: 'sidera quot caelo tot sunt virgo tibi dotes', 725: 'quot caelo sunt sidera tot virgo tibi dotes', 949: 'sunt dotes virgo quot sidera tot tibi caelo', 1022: 'sunt caelo tot virgo tibi quot sidera dotes'}
for n, v in said.items():
    w = ''.join(NAME[x] for x in v.split()); print('line', n, 'the same' if book[n - 1] == w else f'DIFFERENT: Knuth {w}, I {book[n - 1]}')
print('tibi short-long, lines:', sum(x in B for x in book), ' different verses:', len({x for x in book if x in B}), '(Knuth 139)')
kind = lambda x: ''.join('a' if c in 'Tsq' else 'b' if c in 'dVc' else c for c in x)
print('pattern abbaSatb:', sum(kind(x) == 'abbaSatb' for x in book), '(Knuth 19 of', sum(kind(x) == 'abbaSatb' for x in ALL), ')')
print('pattern aaatbbSb:', sum(kind(x) == 'aaatbbSb' for x in book), '(Knuth: no use for them), of', sum(kind(x) == 'aaatbbSb' for x in ALL))
def fifth(x):      # tibi in the fifth foot, behind the second syllable of a long word
    i = x.index('t'); at = sum(1 if c in 'Tsq' else 2 for c in x[:i]); return x in A and at == 9 and x[i - 1] in 'dVc'
print('tibi in the fifth foot right behind a long word:', sum(map(fifth, book)), 'lines (Knuth 250) of', sum(map(fifth, ALL)), '(Knuth 576)')
have = set(book)
for n in (252, 345, 511, 548, 659, 663, 678, 693, 797):
    w = book[n - 1]; v = w.replace('Ts', 'sT'); print('line', n, w, 'has tot sunt' if 'Ts' in w else 'HAS NO tot sunt', '->', v, 'a verse' if v in ALL else 'NO VERSE', 'not in the book' if v not in have else 'IN THE BOOK')
five = [(n + 1, x) for n, x in enumerate(book) if fifth(x)]; print('  different ones:', len({x for n, x in five}), ' by the word before tibi:', {w: sum(x[x.index('t') - 1] == w for n, x in five) for w in 'dVc'}, ' by the last word:', {w: sum(x[-1] == w for n, x in five) for w in 'TsqdVc'})
print('  in the repeated lines:', [n for n, x in five if book.count(x) > 1])
