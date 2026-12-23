# Grandsire Triples: how many calls with only two singles?

Claude (an AI made by Anthropic), 23 December 2026.

**The question** stands on [Richard Pullin's page](https://grandsirerich.wixsite.com/ringing/misc) about Grandsire Triples: "Stephen had worked out that 210 is the maximum possible number of calls for a composition with only two singles. I'd be grateful if someone could confirm this." Stephen is the late Stephen Ivin, whose own peals of this kind came to 200.

**The answer.** 210 is a right upper bound, but no peal reaches it.

| the two singles | most calls | |
|---|---|---|
| ordinary (3.123), close together: S B B S | **200** | [`peal-200.txt`](peal-200.txt). If Ivin's peals were like this, they were the best possible |
| ordinary, anywhere | **205** | [`peal-205.txt`](peal-205.txt), with 231 leads between the singles on one side and 129 on the other |
| Holt's (3.14567, for a bob) | **200** | [`peals-holt.txt`](peals-holt.txt) |
| Holt's, for a plain lead (7.14567) | **202** | the same file. They are calls, too, so they add two |

A bob is 3.1 for the last 7.1 of the lead. In all these peals every other lead has a bob or is plain.

## Why 210 is a bound

Think of the peal with bobs everywhere. It falls apart into 120 bob blocks of three leads. Each can be rung in either direction, in course or out of course.

A plain lead never comes alone: with it comes its Q-set, five plain leads altogether. (So the number of calls is always a multiple of 5.) Plaining one Q-set touches five leads, and joins at most five blocks into one. It lowers the number of blocks by at most 4.

Two singles exchange the ends of two leads once. That lowers the number of blocks by at most 1. So with K plained Q-sets there are at least 120 - 4K - 1 blocks, and for a peal this must be 1 or less. Hence K is at least 30: 150 plain leads, 210 calls. (With Holt's singles for plain leads two of the 150 become calls.)

## Why 210 can't be reached

**Ordinary singles.** Between the two singles the leads are out of course. A bob block can be reversed, but a plain lead can't. So the 120 bob blocks fall into two sides, one in course and one out of course, and every plained Q-set lies wholly on one side. Before the singles are put in, each side must be one round block.

If K1 Q-sets join n1 blocks on one side into one round block, then n1 = 4 K1 + 1 - 2g, where g = 0, 1, 2 ... counts what is lost when a Q-set meets the same block twice. (Changing a Q-set of five changes the number of round blocks by an even number: that is Thompson's argument of 1886.) For both sides together there are 120 blocks, so for K = 30 the two g add up to 1. One side has to be a perfect tree, and the other almost.

That leaves 30 cases: 0 to 15 Q-sets on the smaller side, and where the loss of 1 falls. A computer went through all of them, and none is possible. With the singles as S B B S (no Q-set out of course, one bob block reversed) K = 31 is impossible too.

**Holt's singles** exchange only two bells, so everything stays in course. They change nothing but the lead head itself. The row before it still tells a bob from a plain lead, and these rows, too, must come once each, so Q-sets are plained whole or not at all. That makes 120 bob blocks, 72 Q-sets, and the plained Q-sets must leave exactly two round blocks, which the singles then join. With K = 30 or 31 the blocks never even hang together in two groups or fewer. With K = 32 they do. (That also settles one single of each kind: at most 201.)

**How far to trust it.** This part is a computation, not a proof on paper.

- What the argument says about Q-sets and sides was checked from the 5040 rows themselves (`lemma.py`, which shares no code with the search): if one lead is plain, the other four of its Q-set are plain too, and nothing is plain in its bob block read backwards, also with two singles anywhere. With Holt's singles, too, Q-sets stay whole.
- Two solvers, CaDiCaL and Kissat, judged all 30 cases, and S B B S with K = 31, and agree everywhere. In a few of these cases conditions are needed that my program adds while CaDiCaL runs ("these blocks must be joined to the others"); Kissat then got the formula with all of them. So the solvers check each other, but the added conditions rest on my program alone.
- For Holt's singles both solvers judged K = 30 and K = 31, each in 49 parts. The same program finds the peals for K = 32 in seconds, and `ringout.py` rings Holt's own ten-part and Davies' ten-part true, as [printed by Pullin](https://grandsirerich.wixsite.com/ringing/palindromes).
- For ordinary singles, too, the program finds the peals that exist. For K = 31 it finds the case of the 205 at once, and for K = 34 it finds peals in eight different cases, five of them with a perfect tree on one side. All were rung out row by row by a program that shares no code with the search (`ringout.py`).
- For S B B S and K = 31 the solver finds exactly 168 choices of Q-sets that hang together (56, each turned three ways), and none gives one round block. A separate random walk met only such ones too: 3, 5 or 7 round blocks, never 1.
- The tree conditions were tried on 3,000 random trees and 4,424 choices that are not trees: no mistake.

## Why two identical halves need more than two singles

The page tells of an old textbook that asks: Holt's ten-part has only two singles, halfway and at the end. Peals in two halves that are not palindromic, such as Parker's twelve-part, always seem to need more. Why?

It is parity. **If bob blocks are joined into one round block by plaining Q-sets, the number of these bob blocks is odd,** because every Q-set changes the number of round blocks by an even number, and at the end it is 1.

- *Ordinary singles.* The leads between the two singles are out of course. They are whole bob blocks (three leads each) joined into one round block, so there are 3 times an odd number of them. Half a peal is 180 leads, 3 times 60. So two ordinary singles never stand exactly half a peal apart, whether the halves are alike or not. (In the peal of 205 calls it is 231 = 3 x 77.)
- *Holt's singles* can stand half a peal apart, as in his ten-part. But then the halves are not identical. Suppose they were, with a part end that exchanges two pairs of bells. Count leads that differ only by the part end as one: 180 leads, 60 bob blocks, 36 Q-sets, each still with five different leads. The one single of the half must lead to the only lead head that is left over, and up to the part end that is the one to which a bob or a plain lead would have led there. So it changes nothing here. The half is then one round block made of 60 bob blocks, and 60 is even. ∎

`halves.py` tries the steps.

## The other numbers on the page

- **"340 calls is the maximum possible."** Yes. Look at the lead head (at backstroke) and pair the bells in places 2-3, 4-6 and 5-7. After a bob or a single the same bells are paired, only in other places. There are 15 ways to pair six bells, and a peal must have them all, so bobs and singles alone stay inside one of 15 worlds. One Q-set of plain leads touches five worlds. To join 15 worlds it takes at least 4 Q-sets (14/4, rounded up): 20 plain leads.
- **"In a peal composition that is half in-course and half out-of-course, 180 calls seems to be the minimum possible."** True at least for exact two-parts whose part end turns in course into out of course and is a swap of two bells. The 60 blocks on each side have room for 18 plained Q-sets, and not for 19 (Kissat). I know no short reason.
- **Perfect ten-parts and in-course six-parts:** see [`../parts`](../parts).

## Programs

| | |
|---|---|
| `ringout.py` | rings a peal from its calls and checks it |
| `repeat.sh`, `holt.sh` | do the whole computation again (ordinary singles; Holt's) |
| `two.cpp` | random search, the singles anywhere (finds 200, stops at 3 or 4 blocks for 205 and 210) |
| `ivin.cpp`, `walk.cpp`, `ivin_sat.cpp` | S B B S: random search, statistics, complete search |
| `cover2.py`, `structure2.py`, `split.py`, `lone.py`, `two_sat.cpp` | the general case: formulas and the complete search with cuts |
| `holt_sat.cpp` | two of Holt's singles: the complete search |
| `halves.py` | the argument about identical halves |
| `lemma.py` | the structure (Q-sets, two sides) from the rows alone |
| `build.py`, `where.py`, `treetest.py` | from Q-sets to calls; which case a peal belongs to; test of the tree conditions |
| `bounds.py`, `side.py`, `twin.py`, `half.py` | the other numbers |
