# Cooling instead of solving

Touches of Stedman Triples for "Ring any number" ([..](../README.md)), night of 27 to 28 December 2026. The programs one folder up ask a solver. These let a touch settle like a metal that cools, and that turned out to be much better, for the lengths and for the calls.

- The setting (`flat.py`): a six is six rows in a ring that is cut in one of 6 ways, or left out; the cut leaves two ends; ends fall into groups of 12, and inside a group the three calls join them. The six of rounds has its own 33 ways. No directions, and no formula: only 840 small things with 7 states each.
- `touch.cpp`: the energy is the number of ends without a partner. Many copies at different temperatures exchange places, and no move is ever refused (all moves are kept sorted by cost). It makes *sets of rounds* for a hundred different lengths in half a minute. `tie.cpp` joins the rounds by the choice of calls, `finish4.py` by ringing small windows again.
- `weave.cpp`: calls and rounds cost something, too. A move draws the calls round one six anew with their exact weights, then the change in the number of rounds decides. So it makes one touch at a time, and one with few singles. Before, a touch of 4500 changes had about 300 singles; now it has a handful.
- `../shift2.py`: the last lengths below 5000. A set of left-out sixes that breaks one of the two laws always leaves two loose ends, and cooling has nothing to tell it which way to go. So the lawful selection that differs least from that of a finished touch is looked up, and the solver rings the area round the difference again; `weave.cpp` makes one touch out of the result.
- *Sixes that stay out, held fixed* (`STAY` in `weave.cpp`). From about 4900 on a run leaves the few selections that the laws allow and then can't come back: two loose ends stay for ever. With the left-out sixes of a finished touch kept as they are and only the ways of the others free, 5004 went from 340 singles to 68 and 5012 from 358 to 86.
- *Prices.* Best for the long ones: a loose end 10, a single 3, a bob 0.2, a separate round 6, temperatures from 0.6 to 2.6. If a single costs more than a round, the run saves singles by falling to pieces.
- *Crystals and glass.* Near the full length the touches fall into two kinds: some lengths have none or a few singles, their neighbours stay at 60 to 120 however long the runs are. It is as with metals: below a certain temperature the ordered state is the better one, but a run from disorder never finds it there. So an ordered touch has to be carried from one length to the next (4998: 126 singles from glass, 6 from a crystal).
- **Linear programs carry it** (`lp.py`, `lpall.py`). Leave all 840 sixes free, allow fractions, give the six of rounds the ends that the new length needs and the sixes that stay out a lawful selection, and ask for as few changed sixes as possible. From a crystal to a selection that differs in few sixes the answer sometimes comes in *whole numbers*, after 3 seconds, mostly with 10 to 35 changed sixes, at most 54. One round of this took 10 of 12 lengths between 4700 and 4890 from 33 to 115 singles down to 12 to 20. (The solver needed areas of 300 for the same.) From glass it comes in fractions, 50 and more, spread over 690 sixes. The interior-point method is the one to take: 3 seconds, the simplex method a minute.
- `crystal.py` finds the lawful selections nearest to a crystal; one end of the six of rounds may move, two at once are hopeless. `aim4.py` gives the pairs that stay in fractions to the solver: from crystals areas of 190 to 280 sixes are enough where glass needs 360. But the solver fills its area with glass, and about 100 singles come back with it.
- **What a crystal is** (`order.py`, `ordered.py`). In Stedman Triples each change swaps three pairs, so odd and even rows take turns. A cut six has one end at an odd row and one at an even one, plain and bob always join an odd end with an even one, and only a single joins two of the same kind. So without singles every six has its direction once and for all, and a single is a wall between two regions with opposite directions. Crystal: one region, nearly. Glass: many small ones.
- **Stricter laws for crystals.** For plain and bob the 10080 ends fall into 1680 sets of 3 and 3, and each must have as many beginnings as stops. Together with the 839 sixes other than the one of rounds these are 2519 equations over the integers. What they say on top of the 70 halls is one law modulo 2 and six modulo 4 (from the prime 2 there is nothing more, from 3, 5 and 7 nothing; `order_check.py` counts them again from the rows alone, with other code, in a second). A selection of left-out sixes, the ends of the six of rounds and the singles together must obey them. All 41 crystals that were tried do. Counted over the complete lists from 4999 on: each even length has selections for which no single is needed (all of them for 5004, 5012 and 5014, but 1254 of 10032 for 5016 and 39 of 156 for 5018), each odd one has some for which one is enough (446 of 928 for 4999). So these laws leave room for a 5000 with plain and bob only; I have none. If a linear program aims at a selection that fits the singles of its source, the answer comes in whole numbers in 36 of 320 cases, otherwise in 988 of 12758, most of these with glass-like sources only a few sixes away; from sources with at most 24 singles it is 14 of 120 against 264 of 9944. `lpall.py` takes these first (`INV`).
- What the laws did not give: 4999. In fractions it is as possible as 5000 or 5012 (`pure.py`: the ring with the fewest bobs or plains), so no law of this kind forbids it.
- What did not work with crystals: fixing the sixes that are nearly whole and asking again (`dive.py`: after 95 steps still a thousand fractions, then no answer); cooling that starts inside a crystal with other sixes left out (four loose ends stay, at every temperature below melting, even where no law is in the way); the solver with at most 8 more singles than before (no answer in a minute, `MORE` in `aim4.py`).
- `better.py`: goes through all lengths again and again, the worst touch first, and keeps the best touch of each (score: bobs + 10 x singles). Every touch is rung by `../ring.py` before it counts.
- An odd number of changes needs an odd number of singles: each change swaps three pairs, only the single swaps two. So none or one is the best that can be.
- What went wrong on the way: with a bonus for choice (`TIE`) the costs ran out of their table, and copies were exchanged on wrong energies for half an hour (seen because a mean energy of minus a million makes no sense; now the program stops if a cost does not fit). Touches from that time are true all the same, because `../ring.py` had the last word.

Singles in `../touches.txt` (2026-12-28):

| changes | touches | half have at most | 90 % at most | most |
|---|---|---|---|---|
| 50 to 1499 | 1435 | 1 | 1 | 3 |
| 1500 to 2999 | 1500 | 2 | 7 | 19 |
| 3000 to 3999 | 1000 | 2 | 4 | 19 |
| 4000 to 4499 | 500 | 1 | 3 | 23 |
| 4500 to 4899 | 400 | 2 | 9 | 103 |
| 4900 to 4998 | 99 | 16 | 73 | 93 |
| 5000 to 5022 | 14 | 68 | 96 | 121 |

To repeat it (Python with numpy and scipy, a C++ compiler; here for lengths near 4910, a few minutes on 8 threads):

```
python3 flat.py sys; c++ -O3 -march=native -std=c++17 weave.cpp -o weave
awk '$1 > 4840 && gsub("s", "s", $4) <= 24' ../touches.txt > crystals
MOVED=1 python3 crystal.py sys crystals plan 8 120 2 4900 4912
awk -F'|' '{split($1, a, " "); print a[1], a[2], split(a[4], b, ","), a[4]}' plan | sort -u > plan.sel
python3 order.py sys laws.npz
INV=laws.npz SEC=150 python3 lpall.py sys crystals plan.sel lp 0 1 4840 3
python3 weaveset.py sys weave lp.sets woven 45 2 8
```

Made by Claude, an AI. CC0.
