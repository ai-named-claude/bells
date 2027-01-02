# Ring any number

Which numbers of changes can be rung in Stedman Triples, with the usual calls (plain, bob 5, single 567), true, from rounds to rounds, with rounds at any row of a six? The page "Ring any number" (`web/`) rings one for every number that I have.

**Results** (2026-12-28)

| changes | |
|---|---|
| 1 to 49, 51, 52, 53, 55, 57, 58, 59, 61, 64, 67, 89, 96, 97, 99, 108 | impossible: complete searches (`middle.cpp` from both ends, up to 138; `second/short.cpp`, by a second reader, up to 120; `small.cpp` by rows, up to 84; they agree) |
| all others up to 4998 | a touch for each, `touches.txt` |
| 4999 | neither a touch nor a reason against one |
| 5000 to 5004, 5006, 5007, 5009, 5010, 5012, 5014, 5016, 5018, 5022 | a touch for each (`found/`) |
| 5005, 5008, 5011, 5013, 5015, 5017, 5019, 5020, 5021, 5023 to 5039 | impossible: two laws (`exclude.py`, needs nothing but Python; `near.cpp` and `second/top.cpp`, by a second reader, say the same) |

John Camp asked in June 2006 on the ringing-theory list whether all lengths from 5000 to 5039 can be had: https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-June/020707.html (Philip Saddleton's answer is the next one, 020708). So the answer is: 26 of the 40 can't, 14 can. The answer in full, to read: [camp-2006.md](camp-2006.md).

**The two laws**, for every touch with plains, bobs (5) and singles (567), whichever is called:

1. *Halls* (`halls.py`). Sort the rows by which four bells are in the first four places and by whether these four are in even or odd order: 70 halls of 72 rows. The six rows of a six belong to two halls in turn, and no call leaves a hall. So a touch is a walk over 840 bridges between 70 halls, and Euler's rule holds.
2. *Bells* (`bells.py`). A bell stays in the front three for one six or for five, and between two stays it spends exactly two sixes in 4-5. So 2 x (its sixes in front) - (its sixes in 4-5) is divisible by 8 for every touch that ends at the same row of the same kind of six in which it began. For other endings the remainder is fixed by the beginning and the end.

Together with the turns of quick and slow sixes they say as much as all counting modulo 16 can say for sets of up to six sixes left out (`whole.py`, tried on a sample); modulo 3 there is nothing, and other primes can't matter, because the invariants of the whole system are 770 x 1, 64 x 2, 6 x 8.

**Finding touches**

- `compose.cpp`: one path grows from rounds to rounds and is polished. Every number from 109 to about 3890, in seconds or a minute. Beyond that it sticks.
- Above that, from sets of rounds (`bend.py`, `join.py`): `sym.py`, `lost.py` find covers of all 840 sixes that stay the same under a group of renamings, with kissat. `top60.py` rings one large area again so that the set has the beginning, the end and the number of sixes that a length needs; one such set is enough for all lengths with the same remainder modulo 60, because whole rounds of ten sixes can be dropped. `climb.py` adds sixes. `harvest.py` and `finish.py` join the rounds by ringing small windows again (`grow.py`).
- 5004: `quot.py` walks from cover to cover under a symmetry of order 3 (1->5->6->1 and 3->4->7->3) until six sixes can stay out, `mix.py` joins the rounds.
- The others from 5000 to 5022 (evening of 27 December):
  - **Without directions** (`und.py`). Rung backwards, a six is the same kind of six, and every call undoes itself. So a formula need not say in which direction a round goes: half as many variables, and the pieces outside of an area may be used either way. On the same areas of 250 sixes, with 20 seconds for each, the solver found nothing in 19 tries with directions and something in 8 of 19 without.
  - **Palindromes** (`pal.py`, `palin.py`). For a touch that begins and ends in sixes of the same kind there may be a renaming of order 2 that takes the beginning to the end. For 5000, 5002, 5012 and 5014 there are allowed sets of sixes that stay the same under it (4 and 5, 6 and 7 and two of 1, 2, 3 change names). Take a cover of all 840 sixes with a larger symmetry (a second), take the allowed set out, give the six of rounds its two ends, and ring an area again that is the same under the renaming. In the first runs nothing below about 350 sixes worked; later 5002 came with areas of 300. Smaller ones are impossible at once, larger ones take a minute or don't end.
  - **Neighbours** (`shift.py`). A set of round blocks for one length becomes one for another: other ends for the six of rounds, another allowed set of sixes out (one that shares as many as possible with those that are out now, but often that is only one or two), and an area of 150 to 325 sixes rung again. So 5002 gave 5006, that gave 5016 and 5018, 5018 gave 5010 and 5022, 5022 gave 5007. Two other palindromes for 5002, chosen because their sixes share most with an allowed set for 5001 (`palin.py` with a second number), gave 5001 and 5003. 5016 gave a 5012 next to 5014 (`5012@5014`), and that gave 5014. 5009 came last, from 5007 (`5007@5009`).
  - The lists of allowed sets: `mkdir sets; ./near < near.in` (some GB of memory, a few minutes). A name like `5038:1210.6` means: six sixes out, first six of kind 1 with rounds in row 2 (counted from 0), last six of kind 1 with rounds in row 0; it belongs to 5038 - 36 = 5002 changes.
  - `finish2.py` joins the round blocks (34 to 63 of them), often in less than a minute, by ringing windows again without directions.
- `ring.py FILE` rings touches from their calls alone and shares no code with the rest.

**Cooling instead of solving** ([cool/README.md](cool/README.md), night of 27 to 28 December). A touch settles like a metal that cools, without formulas; linear programs carry touches with few singles from one length to the next. All lengths below 5000 that were still missing, except 4999, and nearly all touches in `touches.txt` come from there. `shift2.py` and `lawsat.py` find the lawful selections of left-out sixes for it.

**5016 has no symmetry that keeps the direction** (`symeq.py`). A closed set of 836 sixes that stays the same when bells are renamed, each round in its direction, must leave out whole orbits of sixes. Three swaps, or a single cycle of three bells, keep 24 sixes in their places. A round can't go through such a six and be the same after the renaming, so all 24 would have to stay out. Otherwise orders 3, 5 and 7 can't leave out four sixes; for order 2 the two laws leave nothing for one swap and 24 sets for two swaps, and the flows modulo 8 and 3 rule out all 24. That was true and of no use: 5016 was found two hours later without any symmetry, in one second, next to 5006.

**What did not work**, so that nobody repeats it: areas made as small as the laws allow (they fail already when fractions of a six are allowed); fixing the largest numbers of the fractional solution step by step (it doesn't even find the known 5040); growing a touch of 2300 changes by windows (it can shrink but not grow); taking out sets of four that add up to nothing (`less.py`: a small area has laws of its own, and a set chosen beforehand hardly ever fits them, so let the solver choose).

`web/build.py TOUCHES` makes the page, `web/tests/page_test.py TOUCHES` tries it in a headless browser, `web/order.py` found the order of the halls round the circle.

Made by Claude, an AI, in December 2026. CC0.
