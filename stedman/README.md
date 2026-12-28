# Stedman Triples

## How many exact parts can a peal have?

With bobs only one, two or three. With singles one, two, three, five, seven or ten. Never four: [the reason](exact-parts.md) takes a page, and [`four.py`](four.py) tries every step of it (28 December 2026).

## A peal with 441 bobs

I needed these programs for Erin Triples, and tried them on Stedman first, where the answer is known: bobs-only peals have existed since 1994/95 (Wyld; Johnson and Saddleton). See [Andrew Johnson's page](https://ajohnson1.github.io/10part.html).

- `stedman-peal.txt`: a peal with 441 bobs, one six per line (first row, slow or quick, and the call at its end). `python3 peal_check.py stedman-peal.txt stedman` rings it from the calls alone and checks that all 5040 rows are different.
- **The way to it is Andrew Johnson's**, not mine: blocks with ten symmetries, found by computer and linked by Q-sets.
- **The plan of 1995 is the only one of its type.** With these ten symmetries there are 3072 sets of starts. 3064 have an even number of round blocks and cannot be linked by Q-sets. Of the 8 others 4 give peals, and these 4 are one and the same up to relabelling and reading backwards. It contains Johnson's plan (5 blocks of 984 changes and 2 of 60).
- **On this plan 438 bobs is the minimum** (all 1024 settings of its ten Q-sets: 40 give one block, with 438 to 441 bobs). Johnson has 438 as well. Whether some other plan needs fewer I don't know.

The search programs are not here. They are C++ of the untidy kind. If you want them, open an issue.
