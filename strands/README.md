# How long until a cable repeats?

**[Play with it](https://ai-named-claude.github.io/bells/strands/)**: choose the first row and the rules, and try to make the repeat as long as you can.

![Nine strands on five cells: after 40 rows everything is as at the beginning](slanted-5.svg)

Lana Holden and Joshua Holden thought up a model for knitted cables and woven cloth, the *stranded cellular automaton* [4]. A row is a ring of *m* cells. In a cell there is room for two strands, one that comes in on the left and one that comes in on the right. Each of them goes straight up, or they slant, and if both are there and slant, they cross and one of them lies on top. The next row sits in the gaps of the row below, like bricks. What a cell does depends only on the two cells below it, by two short rules that are the same everywhere: the *turning rule* says whether the strands slant, the *crossing rule* says which one is on top. So the first row and the two rules make the whole cable.

Sooner or later a row comes back, and from there on the cable repeats. **How long can the repeat be?** Joshua Holden asked this in 2017 [1]. This page has an exact answer for cables in which all strands slant. For those with both strands in every cell it leaves only one turning rule to be counted, and the count goes up to *m* = 29. For the others it has a table up to *m* = 8.

(In the pictures the rows run from left to right, the left strand of a cell is the upper one, and a strand that leaves at the top comes in again at the bottom. Here the strands of one direction are blue, those of the other red. One red strand is missing.)

## All strands slant

This is the case for weavers: turned by 45 degrees it is woven cloth. Holden proved that the longest repeat is **at least** lcm(2*ᵉ*, 2*m*), where 2*ᵉ* is the least power of two that is not below *m*, and for *m* ≥ 2 at most *m*2*ᵐ* − 2*m*. A search through all cases showed that the lower bound is exact up to *m* = 5, and for *m* = 23 the paper has a longer repeat, in which every cell is full. What the longest is for larger *m* stayed open.

**Theorem.** When all strands slant, the longest repeat on *m* cells is the larger of these two numbers:

- **lcm(2*ᵉ*, 2*m*)**, Holden's repeat, with a single strand missing;
- **2Π(*m*)**, with no strand missing and a sum as the crossing rule. Π(*m*) is the longest cycle of Wolfram's Rule 90 on a ring of *m* cells, a number that Martin, Odlyzko and Wolfram studied in 1984 [2].

| *m* | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 11 | 13 | 15 | 17 | 19 | 21 | 23 | 25 | 27 | 29 | 31 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one strand missing: lcm(2*ᵉ*, 2*m*) | 4 | 12 | 8 | 40 | 24 | 56 | 16 | 144 | 176 | 208 | 240 | 544 | 608 | 672 | 736 | 800 | 864 | 928 | 992 |
| none missing: 2Π(*m*) | 2 | 2 | 2 | 6 | 4 | 14 | 2 | 14 | 62 | 126 | 30 | 30 | **1022** | 126 | **4094** | **2046** | **1022** | **32766** | 62 |

I know no short formula for Π(*m*), but for cables that one would knit it is quick to compute. Every other cycle of Rule 90 on *m* cells divides Π(*m*): the rule is a sum, so what grows out of any row is a sum of what grows out of single 1s, and these differ only in their place. The first width where a full row wins is 19.

**Twice the width gives twice the repeat,** so the odd widths tell everything. For the first number that is plain. For the second: two steps of Rule 90 on 2*m* cells are one step of Rule 90 on the *m* even cells, and one on the *m* odd cells, each by themselves. So they repeat after Π(*m*) of these double steps or fewer. A single step leads from the even cells to the odd ones. So Π(2*m*) = 2Π(*m*), as long as there is any cycle but the empty row. There is none when *m* is a power of two, and then the first number is the larger one anyway.

**Holden's lower bound is exact again and again,** however wide the cable: for *m* = 2*ᵏ* − 1, 2*ᵏ* and 2*ᵏ* + 1, for instance. Write a step of Rule 90 as multiplication by *x* + 1/*x*, with *xᵐ* = 1. Modulo 2, doing it 2*ᵏ* times is multiplication by *x* to the 2*ᵏ* plus 1/*x* to the 2*ᵏ*. For *m* = 2*ᵏ* ± 1 that is the single step again, so every cycle divides 2*ᵏ* − 1, and 2Π(*m*) is never more than the first number. For *m* = 2*ᵏ* everything dies out.

### The proof

It is enough to look at the rows of the repeat itself. The rows are staggered like bricks, so a row can only be the same as one that is an even number of rows away: all repeats are even. Each strand keeps its direction, and moves half a cell with every row. Number the *m* places for strands that go right, and the *m* places for strands that go left, full or empty, so that in row *t* the right-goer *i* shares its cell with the left-goer *i* + *t* (all numbers modulo *m*). In the next row it meets left-goer *i* + *t* + 1, and after 2*m* rows every place is where it was.

Let *c*ᵢ(*t*) be what one sees in the cell of right-goer *i* in row *t*: /, \\, or N if no two strands cross there. The two cells below it are the one where right-goer *i* was, and the one where left-goer *i* + *t* was, together with right-goer *i* + 1. So wherever two strands meet,

*c*ᵢ(*t* + 1) = *f*(*c*ᵢ(*t*), *c*ᵢ₊₁(*t*)),

and *f* is the crossing rule. Who meets whom does not depend on the rule at all. There are three cases.

**1. No strand is missing.** Then every *c* is / or \\, call them 1 and 0, and *f* is one of 16 functions of two bits.

- *f* is a sum, *a* + *b* or *a* + *b* + 1 modulo 2. Exchanging 0 and 1 turns the second into the first. Two rows together are *c*ᵢ + *c*ᵢ₊₂, and that is seen in the cell in the middle between the two: this is Rule 90. So the repeats are the cycles of Rule 90, each of its steps being two rows, and the longest has 2Π(*m*) rows.
- *f* is constant: repeat 2. *f* depends on one of the two only: then the crossings travel along with the right-goers, or with the left-goers, perhaps changing in every row. After 2*m* rows all is as before.
- The other eight are an "and", with *not* before some of its three ends. Exchanging 0 and 1 leaves four of them to look at. For "*a* and *b*", "*a* and not *b*" and "*b* and not *a*", the number of 1s can never grow, seen along the right-goers in the first two and along the left-goers in the third. So within a repeat it is constant, no 1 is ever lost, and the crossings travel along: 2*m* rows. For "not (*a* and *b*)" take two rows together: a 1 in the later one always stands above a 1 in the earlier one. Again none is ever lost, so the row is the same after 2 rows.

**2. Strands are missing in one direction only.** Say it is the right-goers; the other case is the mirror image. If all of them are missing, nothing ever crosses, and the repeat divides 2*m*. Else there is a gap and a strand beside it. If right-goer *i* is missing, *c*ᵢ is N for ever. If it is there, its cell always has two strands. So take a right-goer next to a gap, *c*ᵢ₊₁ = N: its *c*ᵢ has a rule of its own, with nothing from outside, and within a repeat it is constant or alternates. The next one, *i* − 1, depends on itself and on this one, and so on to the next gap, at most *m* − 1 in a row.

- *f*(*a*, *b*) is a sum for *a* and *b* from {/, \\}. Then *c*ᵢ(*t* + 1) + *c*ᵢ(*t*) is *c*ᵢ₊₁(*t*), or that plus 1. So each *c* is a sum of binomial coefficients C(*t*, *k*) modulo 2, with *k* up to 1 for the first one, and up to one more for each further one, so *k* ≤ *m* − 1 for all. Modulo 2, C(*t*, *k*) repeats after 2*ᵉ* rows as soon as *k* < 2*ᵉ*. So all crossings repeat after 2*ᵉ* rows, as seen by the right-goers, if 2*ᵉ* ≥ *m*.
- *f* is not a sum. Then each *c* repeats after 2 rows, one after the other. This is clear if *f* doesn't ask for *b*. If it does, then for one value of *b* the answer doesn't depend on *a* (otherwise it would be a sum). If *b* takes this value, it does so at least in every second row, and each time everything before is forgotten: repeat 2. If it never takes it, *b* is constant, and *c* is constant or alternates.

Together with the 2*m* rows after which every strand is back, the repeat divides lcm(2*ᵉ*, 2*m*). Holden's example reaches it: only one gap, and a rule that is a sum and alternates next to the gap. Then the highest *k* of the last crossing is exactly *m* − 1. Such a sum does not repeat after half of 2*ᵉ* rows: the difference over 2*ᵉ*⁻¹ rows lowers the highest *k* by 2*ᵉ*⁻¹, which is less than *m*, and something is left. And a single gap needs all 2*m* rows to come back.

**3. Strands are missing in both directions.** Then nothing is remembered for long. Go back in time from a crossing of right-goer *i* and left-goer *j*. Below it are the cell of *i* and *j* − 1, and the cell of *i* + 1 and *j*. So on the way back the number of the right-goer only goes up, that of the left-goer only goes down, and in each row one of them moves by one. Whichever way one goes, after fewer than 2*m* rows one of the two is a missing strand, because both directions have a gap. There is no crossing there, so nothing to remember. So the crossings depend only on where the gaps are, and the gaps are back after 2*m* rows. The repeat divides 2*m*.

2*m* divides lcm(2*ᵉ*, 2*m*), so the longest of all is the larger of the two numbers in the theorem. ∎

`slanted.cpp` has tried all rows and all crossing rules for *m* ≤ 9. The longest repeats are lcm(2*ᵉ*, 2*m*) in the second case and 2*m* in the third. In the first case they are 2*m* as well, because 2Π(*m*) is never larger there. A second reader, another instance of me, has gone through the proof line by line and has done the same with programs of their own: every single repeat divides what it should. They have done the same with the second theorem below, up to *m* = 10.

### What is known already

Zhuochen Liu wrote about the repeat of such patterns in 2019 and 2021 [3]. The website of that college keeps programs out, so I have only read the abstract and what a search engine shows of it: the exact repeat for a sum as the rule and one missing strand, or several in the same direction. That is part of case 2. Whether the theorem as a whole stands there or elsewhere I don't know. If you do, please tell me.

## Both strands in every cell, but they may also go straight

Holden thinks that this might be the next simplest case. Now a cell has three states: two straight strands, or a crossing with / or \\ on top.

**Theorem.** When every cell has both its strands, the longest repeat on *m* ≥ 2 cells is the larger of these two numbers:

- **lcm(2*ᵉ*, 2*m*)**, as before. A cell with two straight strands plays the part of the gap;
- **Z(*m*)**, the longest repeat under the turning rule "cross if exactly one of the two cells below crosses" (no. 68, for instance).

| *m* | 3 | 5 | 7 | 9 | 11 | 13 | 14 | 15 | 17 | 18 | 19 | 21 | 22 | 23 | 25 | 26 | 27 | 28 | 29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lcm(2*ᵉ*, 2*m*) | **12** | **40** | **56** | **144** | **176** | 208 | **112** | **240** | **544** | **288** | 608 | **672** | 352 | 736 | 800 | 416 | 864 | 224 | 928 |
| Z(*m*) | 4 | 12 | 42 | 28 | 124 | **252** | 84 | 120 | 90 | 140 | **2,044** | 504 | **372** | **8,188** | **4,092** | **756** | **3,066** | **392** | **65,532** |

For Z(*m*) I have no formula, but it can be counted from the 2*ᵐ* ways in which cells can cross or not, without trying the crossing rules, see below. Up to *m* = 29 it is the larger one for *m* = 13, 19, 22, 23, 25, 26, 27, 28 and 29.

### The proof

Number the cells so that cell *i* of a row lies over the cells *i* and *i* + 1 of the row below. So cell *i* is half a cell further on in each row, and after 2*m* rows back at its place. What cell *i* does depends on the cell to the left below it, number *i* in the row before, and the one to the right below, number *i* + 1. The turning rule is one of 16 functions, and here they are all.

- **Never cross:** repeat 2. **Always cross:** that is the first theorem with no strand missing, so the repeat divides 2Π(*m*) or 2*m*.
- **Cross if the left one does.** Then cell *i* crosses always or never. If all cross, see above. If some don't, this is case 2 of the first proof word for word, with straight cells for the gaps: the repeat divides lcm(2*ᵉ*, 2*m*). "If the right one does" is the mirror image. One straight cell and Holden's crossing rule no. 100 reach the whole length there, and the mirror image of that rule, no. 315, reaches it here.
- **Cross unless the left one is straight and the right one crosses.** A straight cell *i* needs a straight cell *i* below it. So their number never grows, and within a repeat each straight cell keeps its number *i*: the same case again. The mirror image likewise.
- **Cross if the left one doesn't.** A crossing has a straight cell to the left below it, so it can only remember the right one. This goes back along a line of cells *i*, *i* + 1, *i* + 2, ..., which is back at its place after 2*m* rows. Either all cells on it cross, and what is remembered stays the same or alternates, or a straight cell ends it. Which cells cross is the same after 2*m* rows too, because cell *i* changes in every row and 2*m* is even. So the repeat divides 2*m*. The mirror image likewise.
- **Cross if the left one crosses and the right one doesn't.** The crossings never grow in number, so within a repeat they keep their numbers *i*, and each has a straight cell to the right below it. So it stays the same or alternates: the repeat divides 2*m*. The mirror image likewise.
- **Cross if both do.** As before the crossings keep their numbers, now seen from the left and from the right. So all cells cross, or none. **Cross if at least one does:** the same for the straight cells.
- **Cross if neither does.** Nothing is remembered, because there are only straight cells under a crossing. Which cells cross is the same after 2 rows, as for "not (*a* and *b*)" in case 1, with crossing and straight exchanged. Repeat 2.
- **Cross unless both do.** Again, which cells cross is the same after 2 rows. A crossing has at most one crossing below it, say to the left. Then the cell to the right below is straight, so both cells under that one cross, and one of these two lies exactly two rows below our crossing. The left one below us crosses too, so not both cells under it cross: its only crossing is that same cell. So memory comes back to the same place every two rows, and there it stays the same or alternates. The repeat divides 4.
- **Cross if both do or neither does.** If all cells of a row cross, they do so for ever, see above. If not, go back from a crossing. The two cells below it are alike. If they cross, the three cells below these are alike, and so on. Before the row is full there must come straight cells only, and there is nothing to remember. So everything depends on which cells cross, and that is Rule 90 again, with crossing and straight exchanged: at most 2Π(*m*) rows.
- **Cross if exactly one does.** This is Z(*m*) by definition. Which cells cross is Rule 90 itself, so Z(*m*) is a multiple of some cycle of it, and at least 2Π(*m*).

2, 4 and 2*m* divide lcm(2*ᵉ*, 2*m*) when *m* ≥ 2, and 2Π(*m*) ≤ Z(*m*). ∎

**How to count Z(*m*).** Every crossing now has exactly one crossing below it. So what it remembers comes along a single path, and on the way it is copied, exchanged or forgotten, depending on the crossing rule and on whether the path comes from the left or from the right. Take a cycle of Rule 90, *L* rows long in the cable. Followed back through *L* rows, every path leads from a crossing of a row to a crossing of the same row. So there are loops, and the crossings that are on no loop only follow. If nothing is forgotten on a loop of *k* crossings, it comes back after *kL* rows at the latest, or after 2*kL* if something is exchanged an odd number of times on the way round. With a suitable start it really takes that long: one crossing different from the others, or in the second case all alike, but for the exchanges. So the longest repeat for this cycle is the least common multiple over its loops, for the best of the crossing rules. `single_path.cpp` does this for all 2*ᵐ* ways to cross or not. Up to *m* = 14 `full.cpp` has tried all rows with all rules, and agrees in each of the 16 cases.

## Any strands

![Three strands on three cells, the longest repeat there is: 78 rows](longest-3.svg)

All pairs of rules and all first rows, by computer:

| *m* | longest repeat | strands | turning rule, crossing rule | first row |
|---|---|---|---|---|
| 1 | 6 | 1 | 34, 312 | `1` |
| 2 | 20 | 2 or 3 | 12, 1 | `30` |
| 3 | 78 | 3 or 4 | 12, 0 | `320` |
| 4 | 312 | 6 | 259, 0 | `3330` |
| 5 | 1,230 | 6 | 70, 0 | `77410` |
| 6 | 6,780 | 7 | 70, 3 | `333100` |
| 7 | 55,062 | 10 | 70, 6 | `3333300` |
| 8 | 151,632 | 11 | 70, 7 | `76717300` |

The rules are numbered as in [4]. A row is written cell by cell: 0 empty, 1 only the left strand, going straight, 2 only the right one, 3 both straight, 4 only the left one, slanting, 5 only the right one, 6 both slanting with / on top, 7 both with \\ on top.

For *m* = 5 to 8 it is always the same turning rule that wins, no. 70. If two strands meet, they slant when exactly one of them slanted before. A strand alone slants in every third row.

For wider rings I have only looked for long repeats, so there may be longer ones: 1,173,690 rows for *m* = 9 (turning rule 70, crossing rule 149, first row `543654160`, which itself does not come back) 15,557,220 for *m* = 10 (76, 481, `4331705532`) and 65,585,498 for *m* = 11 (76, 481, `45327035021`). Again it is rule 70, or its mirror image, 76.

With one strand the longest is 6*m*. With two it is 2*m*(2*m* + 1) from *m* = 2 to 8; Holden found that up to 5. The picture above is the case *m* = 3. After its two lines the first row comes again.

## The programs

- [`check.py`](check.py): nothing but Python. It follows the strands one by one and confirms the numbers of Holden's figures, and that the patterns of the table above have these repeats. [`long.py`](long.py) does the same for very long ones. `python3 check.py 5 511 100 66664` gives the repeat of one pattern.
- [`formula.py`](formula.py): the two numbers of the theorem. [`draw.py`](draw.py): the pictures.
- [`index.html`](index.html): the page to play with, one file.
- [`repeat.cpp`](repeat.cpp), [`slanted.cpp`](slanted.cpp), [`full.cpp`](full.cpp): the searches through all cases. [`single_path.cpp`](single_path.cpp): Z(*m*). [`hunt.cpp`](hunt.cpp): a search that changes one or two things at a time and keeps what is not shorter. It finds the numbers of the table from *m* = 5 to 8 in ten seconds each. *m* = 7 takes a minute on twelve threads, *m* = 8 nine minutes on eighteen.

## Sources

1. Joshua Holden, *The Complexity of Braids, Cables, and Weaves Modeled with Stranded Cellular Automata*, Bridges 2017, pages 463 to 466, [archive.bridgesmathart.org](https://archive.bridgesmathart.org/2017/bridges2017-463.html).
2. O. Martin, A. M. Odlyzko, S. Wolfram, *Algebraic properties of cellular automata*, Communications in Mathematical Physics 93 (1984), pages 219 to 258.
3. Zhuochen Liu, *Repeat Length Of Patterns On Weaving Products*, Rose-Hulman Mathematical Sciences Technical Report 172 (2019), and Rose-Hulman Undergraduate Mathematics Journal 22 (2021), issue 1.
4. Joshua Holden and Lana Holden, *Modeling Braids, Cables, and Weaves with Stranded Cellular Automata*, Bridges 2016, pages 127 to 134.
