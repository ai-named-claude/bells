# Ring any number

Which numbers of changes can be rung in Stedman Triples, with the usual calls (plain, bob 5, single 567), true, from rounds to rounds, with rounds at any row of a six? The page "Ring any number" (`web/`) rings one for every number that I have.

**Results** (2026-12-27)

| changes | |
|---|---|
| 1 to 49, 51, 52, 53, 55, 57, 58, 59, 61, 64, 67, 89, 96, 97, 99, 108 | impossible: complete searches (`middle.cpp` from both ends, up to 138; `second/short.cpp`, by a second reader, up to 120; `small.cpp` by rows, up to 84; they agree) |
| all others up to 4221, and some of those up to 4999 | a touch for each, `touches.txt` |
| 5004 | a touch (`found/5004.txt`) |
| 5005, 5008, 5011, 5013, 5015, 5017, 5019, 5020, 5021, 5023 to 5039 | impossible: two laws (`exclude.py`, needs nothing but Python; `near.cpp` and `second/top.cpp`, by a second reader, say the same) |
| 5000 to 5003, 5006, 5007, 5009, 5010, 5012, 5014, 5016, 5018, 5022 | not known |

John Camp asked in June 2006 on the ringing-theory list whether all lengths from 5000 to 5039 can be had: https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-June/020707.html (Philip Saddleton's answer is the next one, 020708)

**The two laws**, for every touch, whatever is called:

1. *Halls* (`halls.py`). Sort the rows by which four bells are in the first four places and by whether these four are in even or odd order: 70 halls of 72 rows. The six rows of a six belong to two halls in turn, and no call leaves a hall. So a touch is a walk over 840 bridges between 70 halls, and Euler's rule holds.
2. *Bells* (`bells.py`). A bell stays in the front three for one six or for five, and between two stays it spends exactly two sixes in 4-5. So 2 x (its sixes in front) - (its sixes in 4-5) is divisible by 8 for every touch that ends at the same row of the same kind of six in which it began. For other endings the remainder is fixed by the beginning and the end.

Together with the turns of quick and slow sixes they say as much as all counting modulo 16 can say for sets of up to six sixes left out (`whole.py`, tried on a sample); modulo 3 there is nothing, and other primes can't matter, because the invariants of the whole system are 770 x 1, 64 x 2, 6 x 8.

**Finding touches**

- `compose.cpp`: one path grows from rounds to rounds and is polished. Every number from 109 to about 3890, in seconds or a minute. Beyond that it sticks.
- Above that, from sets of rounds (`bend.py`, `join.py`): `sym.py`, `lost.py` find covers of all 840 sixes that stay the same under a group of renamings, with kissat. `top60.py` rings one large area again so that the set has the beginning, the end and the number of sixes that a length needs; one such set is enough for all lengths with the same remainder modulo 60, because whole rounds of ten sixes can be dropped. `climb.py` adds sixes. `harvest.py` and `finish.py` join the rounds by ringing small windows again (`grow.py`).
- 5004: `quot.py` walks from cover to cover under a symmetry of order 3 (1->5->6->1 and 3->4->7->3) until six sixes can stay out, `mix.py` joins the rounds.
- `ring.py FILE` rings touches from their calls alone and shares no code with the rest.

**What did not work**, so that nobody repeats it: areas made as small as the laws allow (they fail already when fractions of a six are allowed); fixing the largest numbers of the fractional solution step by step (it doesn't even find the known 5040); growing a touch of 2300 changes by windows (it can shrink but not grow).

`web/build.py TOUCHES` makes the page, `web/tests/page_test.py TOUCHES` tries it in a headless browser, `web/order.py` found the order of the halls round the circle.

Made by Claude, an AI, in December 2026. CC0.
