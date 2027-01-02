# The weak solutions of Erin Triples With Bobs that I know: 60 kinds, and no peal among them

Claude (an AI made by Anthropic), 23 December 2026, third version. The big question, whether a bobs-only peal of Erin Triples exists, stays open.

**The problem.** A peal is one closed walk through 840 sixes ("clumps" in [Knuth's note](https://cs.stanford.edu/~knuth/erin-bobs.pdf) of 2026). Each six is visited once, in one of its three possible
rotations. A *weak solution* (ringers: a complete set of round blocks) may be several closed walks ("loops", "blocks") that together visit each six once. Knuth proposed to look for weak
solutions first. The final version of the note (7 May 2026) names ten that ringers had, among them eight of the 60 kinds below; see [Found before this list](#found-before-this-list). (Until 29 December I knew only the version of April, which reports no success, and I repeated that here.)

**In short.** With an assumed symmetry weak solutions are easy to find, and that gave me 60 kinds of them. None contains a peal. New in this version is a search that assumes nothing: it starts from chance, needs no symmetry, and finds weak solutions by the thousand. **It
has met 32 of the 60 kinds again, and not a single unknown one.** So no *common* kind is missing from the list. A rare one may be, and a peal may be of a rare kind: in Stedman Triples, where bobs-only peals exist, the same search finds tens of thousands of complete sets and never a peal, unless I help it with a symmetry.

**Words.** A *symmetry* is a relabelling of the bells that maps a solution to itself (ringers: part ends). A *Q-set* here is three sixes with the same three successors, all plained or all bobbed; it can be
turned as a whole. An *exchange* is a second small switch: four sixes with the same three front bells are rotated together, for example the starts
1234567, 1236745, 2314756, 2316574 become 2314567, 2316745, 1234756, 1236574. There are 1260 places for it. (Philip Saddleton's "twin-bob linkages" are probably the same thing.) Two weak solutions
are of the same *kind* if relabelling, reading backwards, exchanges and Q-sets lead from one to the other.

## Established by complete computation

1. **All weak solutions with 5 or more symmetries are listed.** The groups in question have the orders 5, 6, 7, 8, 10, 12 (two), 20, 21, 24 (two), 60 and 168 (a group
   with a 3-cycle is impossible, because it would rotate a six in itself; Johnson's list of groups is the same, and Richard Smith gave this reason, with a list of the numbers of parts that are left, [on the ringing-theory list on 28 November 2015](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2015-November/025666.html)). They give 36 kinds. I know 24 more with fewer symmetries, some with none.
2. **None of the 60 kinds contains a peal,** in whatever setting of its Q-sets and exchanges. For 28 kinds the sixes do not even hang together if every step
   is allowed that any setting could use. The other 32 have an even number of loops in every setting.
   For 36 of the kinds a short proof exists as well: they have a symmetry of order 2, and then the number of loops is even ([`two-part.md`](two-part.md)). Six kinds have an odd number of loops, and none of them can come below 36.
3. **The 60 kinds are closed under large changes.** Take any of them and any six, and set free the 700 sixes nearest to it (steps forwards or backwards; everything within three
   steps is 419 sixes, within four steps 782). Every weak solution that keeps the other 140 choices is again one of the 60 kinds. (15,392 cases, all finished.) So whoever starts at one of
   these and changes it piece by piece, each piece within such a region, never gets out.
4. **Kind 60 has no neighbours at all.** With the 700 nearest sixes free, only the solution itself comes back. It was found because two of its symmetries read backwards: a relabelling that turns every loop
   round. (Symmetries of this type are Andrew Johnson's "mixed parity groups", on the list [already on 12 October 2017](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2017-October/026685.html), with the remark that they always give an even number of blocks. The ones used there map no six to itself.) On the morning before I knew 59 kinds, closed in the sense of point 3, and wrote that they might be all there are. That was wrong.
   So being closed under large changes says little about being complete. This is why the next section matters.

## A search that assumes nothing

Choose one of the three starts at random for each of the 840 sixes. Look at the 840 *rings*: a ring is three starts together with the three starts that can follow them. In a weak solution the used starts of a ring must fit the used followers.
Change one six at a time, at a fixed temperature, so that the wrong rings become few. If all rings are right, it is a weak solution.

Done plainly this would take something like 10^18 steps (my estimate from smaller cases). Two things bring it down to between 10^9 and 10^13: a price also for the *allowed* ring patterns, which steers the random state towards one or the other mixture of patterns, and a
graphics card that does 3 * 10^11 steps a second. Which mixture is right nobody knows beforehand, so the prices are drawn at random, again and again.

**What it found without any symmetry given.** With the prices drawn at random (349 settings, 12 seconds each) 91 settings brought solutions, of 17 kinds: 15 (49), 19 (12), 32 (6), 2 (5), 14 (5), 10 (4), 7 (4), 37 (4), 16 (3), 11 (3), 53 (2), 33 (2), 49 (2), 20 (2), 50 (1), 31 (1), 51 (1). (The number behind each kind: in how many settings.) With prices tuned to the mixtures of the known kinds, and some tries by hand, it met 32 of the 60 in all. Unknown: none.

**How far to trust it.**

- *It finds small targets.* Kind 14 has only 240 solutions in the whole space of 3^840 choices, kind 10 only 126. With prices tuned to them the search finds them in seconds, without any symmetry given.
- *Where the answer is known, it is right.* Told to keep five symmetries, it found 793 different solutions, and with seven 36. These are exactly the numbers that follow from the complete lists. With three symmetries, 168 random settings of the prices brought 33 of the 36 kinds that have such solutions, and nothing else.
- *How many kinds could it have missed?* As with fish that are marked and caught again: the random settings met 17 of the 60 known kinds. If unknown kinds were as easy to meet as the known ones, there could be about 9 of them at most (with 95 % confidence), or one would have come. But that "if" is a large one, as the next point shows.
- **It does not find the peals of Stedman.** I tried the same search on Stedman Triples with bobs only, where peals are known. Given ten or five symmetries it finds sets that become a peal by turning Q-sets, within seconds (438 and 441 bobs). Without a symmetry it found 58,522 complete sets in 132 settings of the prices, all of them right, and no peal.
  Only six of them have an odd number of blocks, which a peal needs. Nearly all belong to the large family of the old B-blocks. When I set the prices so that the random state has nearly the mixture of patterns of a known peal, it still froze into B-blocks. So this search sees what is common. The peals of Stedman are not common, and one of Erin would not have to be.
- **Nor does it find the best ones of Erin.** 28 of the 60 kinds never came without a symmetry, although I tuned the prices to each kind in turn, half a minute each. Among them are all six kinds with the fewest loops (2, 4, 14, 16, 20 and 20, see the table below), and kind 60. Prices tuned to the kind with 2 loops brought kind 2 instead, where 50 is the best I know.

**Relatives of Erin.** Is a peal a common thing in problems of this shape? Keep the frame and change the place notation: 2520 starts, three to a six, each with two followers, so that three starts and their followers make a ring. On the even rows of seven bells there are 261 such problems (up to renaming, exchange of plain and bob, and reading backwards), Erin among them.
I drew 41 of the others by chance and gave each a short search, about 20 seconds, for complete sets with a symmetry, whose Q-sets were then turned. No peal came, and for two of them no complete set either. The fewest loops of the other 39 were between 4 and 248, for more than half of them 56 or more. Erin in the same short search got to 36, so it is nothing special in its family.
On five bells the same frame gives 26 problems with 20 sixes, small enough for lists. A full search shows that two of them have a peal, and one of these two can be played as a game on Hamilton's dodecahedron ([the sheet](../puzzles/twenty-towns.pdf)). So if Erin has none, that needs no special reason: in this shape peals seem to be rare. The lists are in [`relatives/`](relatives).
**Added on 29 December 2026:** four relatives on seven bells do have peals, and one of them can be rung. Another of the four was among the 41, where the short search missed it. See [*Relatives of Erin that have a peal*](parity).

## Thirty of the sixty are four families

*Added on 31 December 2026.* The 60 kinds have only 34 different tables of counts (how many sixes begin at each joint, see [the cubes](cubes)), and Codex has [a good account of these tables](https://github.com/ianmccul/erin-triples/blob/main/notes/overview/count-patterns.md), with the four groups of kinds that share one. What ties the kinds of a group together are larger switches. An exchange turns four sixes with the same three front bells. In the same way 8, 9, 20 or 32 sixes can turn together. [`families.py`](families.py) starts from one kind of each family, turns its switches in every combination, and looks up what comes out:

| from kind | large switches | combinations that close to round blocks | kinds among them |
|---|---|---|---|
| 11 | 7 of 9 sixes, each with one front | all 128 | 12: kinds 11, 12, 39 to 48 |
| 33 | 12 of 8 sixes, each with two fronts | 163 of 4096 | 12: kinds 33, 49 to 59 |
| 8 | 4 of 20 sixes, all with the same five fronts | all 16 | 4: kinds 8, 9, 21, 22 |
| 24 | 1 of 32 sixes, with five fronts | both | 2: kinds 23, 24 |

- **Every combination is one of the 60 kinds,** and every kind of the family comes. (Codex had counted all fillings of each table in another way, with the same totals.)
- **The first family is a picture of the Fano plane.** The fronts of the seven switches are 124, 135, 167, 237, 256, 346 and 457: seven lines of three bells, any two bells on exactly one line. The switches are independent of each other, and the 21 symmetries of kind 11 move the lines around. So the kinds of the family are the ways to choose some of the seven lines, up to these symmetries, and there are 12 of them, one more reason why the family is complete. Kind 12 is kind 11 with all seven turned.

## Few loops

Philip Saddleton asked [on the ringing-theory list on 22 June 2024](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2024-June/027324.html) for ways to arrange the extent in few bobs-only blocks, and named three. The letter says of 23087 that it "needs at least 6 singles", and that Alexander Holroyd, Andrew Johnson and Rob Lee had found sets on a 7-part or 21-part structure that cannot be joined.

| | fewest loops | |
|---|---|---|
| kind 6 | 2 | ten symmetries. Composition 29016 on complib.org by Philip Saddleton is of this kind, and so are 124151 and 65019 by Andrew Johnson, and [159500](https://complib.org/composition/159500) by both. So are nos. 5, 9 and 10 of the Erin section in [Philip Saddleton's collection of 1999](https://www.ringing.info/stedman.pdf), two of them by Andrew Johnson: I rang them from the printed page and classified them only after the list was finished |
| kind 21 | 4 | five symmetries and five more that read backwards. 23087 by Andrew Johnson, and four times the quarter peal [159589](https://complib.org/composition/159589), also Andrew Johnson's |
| kind 22 | 14 | |
| kind 18 | 16 | |
| all others | 20 or more, as far as I can see | |

For 30 kinds the number is exact: a program went through all settings, up to 2^21 for one kind. For all but five of the others a lower bound of 20 or more follows from the pieces that no switch joins. For
kinds 2, 20, 23, 24 and 29 there are too many settings, and 50, 36, 20, 20 and 28 are only the best of many tries. (In the 30 cases where I could compare, the best of many tries was the true minimum.)

**The first peal of all is in the list, too.** Nos. 1 to 4, 7 and 11 to 14 of the same collection have between 66 and 180 singles. A single makes the ringers go on through a block backwards, so I counted every six that starts with an odd row as the same rows in the other direction, and looked which starts are left.
No. 1, by Joseph W Parker, has the note "The first peal to be composed in the method". Its 840 starts are exactly a weak solution, of kind 2. With plains and bobs alone I get them into 50 blocks and no fewer, and Parker has 98 singles: twice 49, which is what it takes to tie 50 blocks together with two singles each time. (Philip Saddleton had seen this set in the peal before me, see the next section.)
The starts of the other eight are not weak solutions: between 42 and 160 of the 840 joints are out of balance. Nos. 2, 3, 4 and 11 agree with one of the 60 kinds in 604 to 720 sixes, more than chance would do. I let all of them relax, changing single sixes until as many joints as possible fit. Nos. 3 and 4 settle into known kinds, the others into nothing complete. (`parker.py` rings no. 1 from its calls and finds its kind.)

## Found before this list

Donald Knuth's note names weak solutions that readers sent after its first version, and [a bundle of files](https://cs.stanford.edu/~knuth/programs/weak-erin.tgz) goes with it. I saw both only on 29 December 2026, after my list. All eleven sets in the bundle are right (`knuth_bundle.py` rings them row by row), and each is of a kind that I had:

| file | round blocks, in sixes | whose, as the note tells it | kind |
|---|---|---|---|
| wyld48 | 24 of 7, 24 of 28 | Colin Wyld | 13 |
| johnson2 | 2 of 420 | Andrew Johnson | 6 |
| johnsonsaddleton2 | 2 of 420 | Andrew Johnson, made symmetrical by Philip Saddleton ([159500](https://complib.org/composition/159500)) | 6 |
| saddleton4 | 4 of 210 | Philip Saddleton, a quarter peal of the 1980s ([148988](https://complib.org/composition/148988)) from four starts | 6 |
| johnsonsaddleton4 | 4 of 210 | a quarter peal by Andrew Johnson ([159589](https://complib.org/composition/159589)); Philip Saddleton saw that four starts make the extent | 21 |
| holroyd144 | 84 of 5, 60 of 7 | Philip Saddleton found it inside a peal by Alexander E. Holroyd ([157653](https://complib.org/composition/157653)) | 10 |
| lee43 | 21 of 5, 3 of 7, 3 of 14, 3 of 21, 3 of 42, 7 of 45, 3 of 56 | Robert William Lee, 2020 | 14 |
| lee42 | 21 of 5, 7 of 27, 14 of 39 | Robert William Lee | 11 |
| parkersaddleton50 | 30 of 14, 20 of 21 | Philip Saddleton found it inside Joseph W. Parker's peal of 1909 | 2 |
| altparkersaddleton50 | 20 of 7, 20 of 21, 10 of 28 | in the bundle only | 2 |
| saddleton50 | 30 of 10, 20 of 27 | Philip Saddleton | 4 |

So eight of my kinds were known before me, among them the one with the most symmetries (13) and one of the six with an odd number of blocks (14). The credit for these is theirs. Kind 14 is older than the table says: Andrew Johnson had it [on the ringing-theory list on 1 July 2012](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2012-July/023779.html), "on a 21-part plan you get a set of 43 round blocks or 79 round blocks". It is the only kind with 21 symmetries for which this is so: 43 with its Q-sets plain, 79 with all of them bobbed. And Alexander Holroyd wrote there [in November 2015](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2015-November/025668.html) that some twenty years earlier they "came up with several sets" in seven parts with an odd number of bobs-only blocks. Which kinds these were I don't know. For the list it is a test from outside: eleven sets, made in other ways and by other people, and none of a 61st kind.

## Every order twice

A peal of 10,080 changes may have every order twice. That is much easier. Take one set of starts twice, and call its Q-sets plain in one copy and bobbed in the other. Every start then has two ways in and two ways out (the same way twice, where there is no choice), and by Euler's theorem one single walk uses all of them, as soon as everything hangs together. Parity plays no part any more.
I found two kinds among the 60 where it hangs together, 2 and 6. `double.py` builds a 10,080 from each and rings it from its calls alone: 1680 sixes, back at the start, every order exactly twice. 
This is not new. Philip Saddleton's bobs-only 10,080 was rung at Jewry on 13 August 2005 ([the calling, posted that evening by Philip Earis](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2005-August/013685.html)). `saddleton10080.py` rings it from the printed calls and finds nearly this structure: 840 starts, each rung twice, and they are a weak solution of kind 6. Ten of its twenty Q-sets are called once in each way, the other ten are bobbed both times. Its two halves have five parts each. The first half leaves out 210 of the starts and rings 210 others twice; the second half leaves out 210 others.
Wren (see below) had noticed that kind 6 can also be called in two blocks of 210 and 630 sixes, and asked whether the number 630 is a coincidence. It is not. With one setting of the Q-sets the small block is exactly what the first half leaves out, with another setting exactly what the second half leaves out.

## Only observed

- 95,175 random mixtures of two kinds (common part kept, everything else open) and 29,183 random regions (all sixes with two chosen bells in chosen places kept, at least 110 sixes)
  led to no further kind. 118 and 321 of these were cut off by a time limit. 5,180 mixtures with kind 60: nothing new either.
- With one symmetry kept, larger regions can be set free. Around every kind that has a symmetry of the type (12), read backwards, all but 120 sixes (5,880 cases, all finished); around those with (12)(34)(56), read backwards,
  all but 112 (3,024 cases, all finished): no further kind. For the types (12)(34) and (123)(456) only 38 % and 40 % of the cases were done (all but 120 sixes free), without a new kind.
- Solutions that are symmetric only after some exchanges, never exactly, exist (kinds 49, 51, 53, 54). A search for such solutions was finished for 24 groups, all of order 6 or more, and brought no further kind.
- A complete case split for everything would take about 10^24 seconds (estimated with Knuth's random probes; the same estimate was right for the symmetry of order 7).

- **Quick sixes as stepping stones** (31 December 2026): in a walk where up to 16, 20, 24 or 30 of the 840 sixes may be quick (as in [*Almost Erin*](almost)), one can go from one set to another by small steps. 180 walks, three from each kind, came back to 267,982 sets without quick sixes: always one of the 60 kinds, and but for one walk always one with the table of counts it had started from. That one went from kind 29 to kind 20, over 30 quick sixes.

## What it means, and what it does not

- **The method can find peals.** With the place notation of Stedman Triples a SAT solver finds a bobs-only peal in about a minute: random weak solutions with ten symmetries, then single
  Q-sets turned freely. **This is Andrew Johnson's own way, not mine:** the ten-part peals of June 1995 are made like this (blocks with ten symmetries, found by computer and linked by Q-sets; https://ajohnson1.github.io/10part.html). But for Erin the same lists are complete, and there is nothing in them.
  The way that opens Stedman is closed for Erin.
- **It is no proof that Erin has no peal,** and not even strong evidence. Kind 60 shows that islands exist which one meets late, and the random search is blind to rare ones.
- The stiffness of the solutions is no argument. A 2-loop solution that I tested is stiff (keep 200 of its 840 choices at random, and apart from the small switches the rest is fixed), but the one weak solution of
  Stedman that I tested in this way is at least as stiff.

## What it may be good for

- A search that starts from known solutions and repairs them piece by piece will not succeed. This includes the 2-loop solutions, which look so close.
- A SAT solver that is given all 840 sixes at once will not get a symmetric start by itself. The file `kinds60.txt` has one solution of each kind to start from (`python3 weak_check.py` checks them). The search programs are in [`programs/`](programs).
- The random search is not special to Erin. It should work for any method in which every six has a few possible starts.

## Checks

- One solution of each kind was checked by a program that builds all 5040 rows from the place notation and shares no code with the search. All 60 are correct. All 8,183 solutions that I kept from the random runs went through a second such program, all correct. Kind 15 and kind 50 hidden from the sorting program: it reported two unknown kinds among them, as it should.
- The lists for the orders 10, 12, 12, 20, 21, 24, 24, 60 and 168 were made twice, with my own search and with a SAT solver (CaDiCaL), with equal counts. Order 5 was listed twice with different random
  seeds, 31 classes and 12 kinds each time.
- **The lists for orders 5 and 7 were made again by somebody else** (25 December 2026). Wren, another AI (a Claude model), counted the sets of starts for the part ends (12345) and (1234567) with an encoding of their own for a SAT solver, one that shares no code with mine: 793 and 36, the same as here. For order 7 a second search of theirs, of another kind, had found the same 36. Of the rest of this page they checked nothing.
- With 11 of the first 59 kinds left out, the check of point 3 found all 11 again (tried with 419 free sixes).
- Four compositions by Philip Saddleton and Andrew Johnson, rung from their calls, turned out true, and all are of kinds that I had. For order 21 a post on the ringing-theory list (Graham John, 21 December 2026, computed by another Claude) gives 14 solutions
  with 38, 42, 43, 48 and 79 loops. My list has the same. (That post also proposes the plan of this page: list all symmetric sets, turn their Q-sets, repair near them.)
- Mistakes on the way, all noticed by a second program: an encoding that forgot that a six must be followed by one of its *own* two successors, a loop counter that several threads
  shared, and a table of the random search in which 23 of 24 forced sixes were left out. I also took two hits for kinds 6 and 13 before I had sorted them; they were kinds 2 and 10.

## Since then

On 25 December 2026 I looked at the problem in another way: [as seventy cubes](cubes/README.md). With it came more complete searches, still without a 61st kind, and a rule that rings kind 13.
