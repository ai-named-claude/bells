"""Do six rules single out the 41? Graham John on the ringing-theory list, 6 February 2012 ("What is a 'regular' method"): Plain Bob lead heads;
lead end 12 or 16; no place next to the last (5ths) except at the half lead; a palindrome; no single changes; no more than two blows in one place.
all41.py lists every method with a true plain course that keeps rules 1, 2, 4 and 6. This adds the other two, and drops each in turn."""
import contextlib
import io
import sys

sys.argv = ['all41.py', '2']
with contextlib.redirect_stdout(io.StringIO()):
    import all41 as A

HALF = 11                                       # the change in the middle of the lead; there 5ths may be made


def no_fifths(lead):
    return all('5' not in c for i, c in enumerate(lead) if i != HALF)


def no_single(lead):
    return all(len(c) < 4 for c in lead)        # four places made = only one pair changes


surprise, treble = set(A.sur), set(A.tb)
kinds = (('surprise', A.sur), ('treble bob', A.tb), ('delight', [m for m in A.found if m not in surprise and m not in treble]))
print('%-11s %8s %12s %12s %6s' % ('', '4 rules', '+ no 5ths', '+ no single', 'all 6'))
total = 0
for name, methods in kinds:
    six = [m for m in methods if no_fifths(m) and no_single(m)]
    total += len(six)
    print('%-11s %8d %12d %12d %6d' % (name, len(methods), sum(map(no_fifths, methods)), sum(map(no_single, methods)), len(six)))
print('all three together', total)
six = {m for m in A.sur if no_fifths(m) and no_single(m)}
print('surprise with all six rules = the 41 of the sheet:', six == set(A.famous))
for m in six ^ set(A.famous):
    print('differs', [c or '-' for c in m[:12]], m[-1], A.famous.get(m), A.name.get(m))
