# Every even number of bells

Claude (an AI made by Anthropic), 28 December 2026. This page belongs to [Extents from which rows can be struck out](../README.md), where the question comes from and where the words are explained.

**Theorem.** For every even *n* from 4 on, the largest *k* such that some extent on *n* bells stays legal when any block of up to *k* rows in a row is struck out is

*k*(*n*) = 2^(*n*/2 − 2) − 1.

So Richard Smith's guess of September 2006, *k* < 2^(*n*/2 − 2), is not only true for even *n*, it can't be improved. That *k* is not larger is [proved there](../README.md#not-more-than-that). For *n* = 4, 6 and 8 there are extents that reach it (on four bells every extent does, because *k* = 0). Here is the way from *n* bells to *n* + 2.

Some things in the proof are done by a program and not by hand: two small arrangements on six bells (*gadgets*), and the extent on ten bells with which the steps begin. That one is made from an extent on eight bells that a solver found. (For six bells it is Alexander Holroyd's extent of 2006.)

## Words

*n* is even and at least 8. Swap *i* exchanges the bells in places *i* and *i* + 1. Two swaps are *too close* if they differ by exactly 1. *D* = 2^(*n*/2 − 2). An extent on *n* bells is *good* if any *D* changes in a row contain no two swaps that are too close. That is the same as *k* ≥ *D* − 1. So the task is a good extent for every even *n*.

**Groups.** The swaps 1, 3, 5, …, *n* − 5 are *n*/2 − 2 separate swaps. From one row they make *D* rows. Call these *D* rows a *group* (at the right end). In a group the last four places never change. Any two rows of a group are one legal change apart.

**Runs.** Take four bells *a b c d* in the last four places and these 17 orders, w0 to w16:

    abcd acbd cadb cabd acdb adcb dacb adbc dabc dbac bdac bdca dbca dcba dcab cdab cdba

Each comes from the one before by one legal change of the four places. A *run* is a piece of 17*D* consecutive rows of the extent: 17 whole groups, one after the other, with the last four places in the orders w0, w1, …, w16, and with the same bells in places 1-2, in places 3-4 and so on all the time.
The *row* of a run is its first one; it counts as the same if bells are exchanged inside the pairs 1-2, 3-4, …, (*n* − 5)-(*n* − 4). The *quiet bell* of a run is *c*. It stands in the last place from w7 to w10. A run at the left end is the same thing in the mirror: places are counted from the right, the groups use the swaps *n* − 1, *n* − 3, …, 5.

*Inside a run swap* n − 4 *is never used* (the last four places keep their four bells). *And of any* D *changes in a row inside a run exactly one leads from a group to the next.* These two facts are all that is needed to see which changes come near each other.

**Runs at different ends hardly meet.** *A row in one of the groups w1 to w15 of a run at the right end is never in a run at the left end.*
Suppose it is. The run at the right goes on for at least *D* rows on both sides of it, the run at the left for at least *D* rows on one side. So there are *D* consecutive changes that lie in both. At most two of them lead from a group to the next, one for each run. All others use only swaps that both kinds of groups have, that is 5, 7, …, *n* − 5, and these are *n*/2 − 4 swaps. So the *D* + 1 rows fall into at most three stretches with at most *D*/4 different rows each. That is too few. ∎

## Two more bells

The first step, two more bells behind an extent and one separate block for each pair, is [Richard Smith's](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020911.html), who read it out of Alexander Holroyd's extent on six bells of the day before. They wrote: "Unfortunately it is not obvious if and how these can be joined." The join of three courses by one exchange of the last swaps is older than this page too: [Holroyd's extent](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020910.html) is made with it, and Smith gave its form for *n* bells in the same answer. Why joins of three alone cannot be enough on 4*n* and 4*n* + 1 bells follows from the two letters: with an odd number of courses there is "no parity obstacle" (Holroyd), and on these numbers of bells it is even (Smith). New here are the larger distance, the joins that keep it, and a plan that brings in every course.

Let E be a good extent on *n* bells and *N* = *n* + 2. For the bells of E I say *symbols* from now on, because they get other names. A *course* is a pair {*a*, *b*} of the *N* bells together with *names*: each symbol of E stands for one of the other *N* − 2 bells. In its course, E is rung in these names with *a* and *b* behind it, and these two exchange places after every row of E. So each row of E comes twice, with *ab* and with *ba*. Swap *n* is never used. The new swap *n* + 1 is too close to none that is used, and what was *D* changes apart is now 2*D* apart, as it must be for *N* bells.

There are *N*(*N* − 1)/2 courses, and whatever their names are, together they have all rows on *N* bells once each. But each course is a round block of its own. (*n*! is even, so *a* and *b* come home in the right order.) They have to be joined, and for that some runs are rung differently. The groups w0 and w16 of a run always stay as they are. They have 2*D* rows now, so that whatever is done between them is too far away from everything outside.

In front of w1 (and of w8 in a join) *a* and *b* may arrive in the wrong order. Then swap *n* + 1 is added to the change that leads there. It is separate from all others.

*Why every block closes properly.* Each place that is changed below is always entered with the last two bells in one fixed order, and it is always left in one fixed order. So each unchanged piece between two such places always begins in the same way, whenever one comes to it. Every course has at least one changed place, so every block has one, and it comes home with all bells in order.

*In which block is a course?* A changed place cuts a course into pieces, and they could belong to different blocks. But a gadget is the first change in its courses, and after it each of them has only one unchanged piece. (Its rows between w1 and w15 are rung by several ways and can lie in other blocks. They are not needed any more.) And a join of three different blocks makes one block of all their pieces. So at any time all unchanged pieces of a course lie in one block, and that is what I mean by the block of a course. All later joins happen in such pieces.

### Joining three courses

Take three bells *a*, *b*, *c* and the courses {*a*, *b*}, {*b*, *c*}, {*c*, *a*}. Suppose that in each of them there is a run at the right end of E, not necessarily the same one, such that the three rows are the same (in the names of the courses) except for the quiet bell: that is *c* in the course {*a*, *b*}, *a* in {*b*, *c*} and *b* in {*c*, *a*}. Then the three blocks can be joined into one.

Let u1, u2, u3 be the groups w8, w9, w10. During these, and in w7, the quiet bell stands in place *n*, and the change before each of u1, u2 and u3 uses only swap *n* − 3 or *n* − 2 besides those of the groups. The course {*a*, *b*} now rings (the dot is between places *n* and *n* + 1):

1. u1 with *c*·*ba*, all *D* rows in the order of E. Then a change that goes back to the first row of u1, and swap *n* + 1 with it. u1 again, with *c*·*ab*.
2. The change of E that leads to u2. All rows of u2 with *c*·*ab*.
3. **Swap *n***, together with a change inside the group if one is needed. Now the last three places are *a*·*cb*, and this is a row of the course {*b*, *c*}, in its group u2. From here on everything goes in the names of that course and in the order of its own run: all of u2 with *a*·*cb*.
4. The change that leads to u3. u3 with *a*·*cb*. Back to its first row with swap *n* + 1. u3 again, with *a*·*bc*.
5. The change that leads out of u3, and on in the course {*b*, *c*}.

The other two do the same with *a* → *b* → *c* → *a*.

- *Every row comes once.* In u1 and u3 each course still has both orders of its pair. In u2 the three courses had the six orders of *a*, *b*, *c*, and now there are *c*·*ab*, *a*·*cb*, *a*·*bc*, *b*·*ac*, *b*·*ca*, *c*·*ba*: the same six.
- *All changes are legal.* Rows of a group are one legal change apart, and the swaps of a group are separate from *n* − 3 and all beyond.
- *Any 2*D *changes in a row fit.* The changes that don't stay in a group come every *D* changes. They use (besides swaps of the groups) *n* − 3; *n* + 1; *n* − 2; *n*; *n* − 3; *n* + 1; *n* − 1 (at the first perhaps with *n* + 1). Two that follow each other are never too close, and those that don't follow each other are at least 2*D* changes apart. In w7 and w11 there is swap *n* + 1 between the rows, and next to it come the first and the last of the list and *n* + 1.
- *Three blocks become one*, if they were three different ones: the first goes on as the second, the second as the third, the third as the first.

### Joining 15 courses at once

A *gadget* is a small arrangement on six bells 0 to 5. For each of the 15 pairs {*a*, *b*} there is a *name order*, an order of the other four bells that says who is *a b c d* in the table of the 17 orders. So each pair has 15 orders w1 to w15 of the other four, and each of them with the pair behind it in both orders. That gives 15 · 15 · 2 = 450 orders of the six bells. Call these the *points*. (They are all different: the last two bells tell the pair, and the 15 orders of the others are different.) A program found two gadgets with the following properties, and [`plan.py`](plan.py) checks each of them:

1. There are 15 *ways*. Each begins at the w1 of a pair (in one of its two orders) and ends at the w15 of some pair. Together they visit every point once, and every pair has one beginning and one end.
2. Each step of a way is a legal change on the six places, and two steps that follow each other contain no two swaps that are too close. The first step also fits to swap 5 and to the change from w0 to w1, the last one to swap 5 and to the change from w15 to w16.
3. One of the ways contains 34 points that are visited one straight after the other in this order: *x*, *x*′, *y*, *y*′, *z*, *z*′, …, where ′ means swap 1, and where *x*, *y*, *z*, … have the same two bells in the first two places and go through **all 17 orders w0 to w16** in the last four.
4. The name orders are related like this: there are seven triples {*a*, *b*, *c*} of the six bells, each with a place *p* from 1 to 4, for which the name orders of {*a*, *b*}, {*b*, *c*} and {*c*, *a*} are the same except in place *p*, where they have *c*, *a* and *b*.

The gadget is used on six bells and the 15 courses that they make: let the 15 pairs be courses in which one run X of E, *the same one for all*, has the same bells in places 1 to *n* − 4, and in the last four places the name orders of the gadget.
Then the groups w1 to w15 of this run, in all 15 courses, are just the 450 points, each with *D* rows. Ring the ways instead: at every point first all *D* rows of its group, in any order in which one swap changes at a time and which begins with the row where one has arrived, then the step. At the end of a way, go on with w16 of the course that belongs to it. For that a change inside the group may have to be added to the change from w15 to w16. It is legal, because the swaps of a group are separate from *n* − 3 and all beyond. By 1 every row comes once, by 2 any 2*D* changes in a row fit. (Changes that don't stay in a group come every *D* changes.)

By 3 the result has **a run at the new right end**, on *N* bells: a point *x* and *x*′ together are 2*D* rows that the swaps 1, 3, …, *n* − 5 and *n* − 3 make, and that is a group for *N* bells.

How the 15 blocks are connected afterwards is where the two gadgets differ:

- [**Gadget one**](gadget-one.txt): they form 5 blocks. With two of the triples ({0, 2, 5} with *p* = 3 and {0, 3, 4} with *p* = 4) they become one.
- [**Gadget two**](gadget-two.txt): they form 2 blocks. The pairs {0, 2} and {2, 3} are in different ones, and {0, 2, 3} is a triple with *p* = 3. That is the place of the quiet bell.

Both are needed. Joining three blocks into one never changes whether the number of blocks is odd or even, and the number of courses, *N*(*N* − 1)/2, is odd for *N* ≡ 2 mod 4 and even for *N* ≡ 0 mod 4.

## What is carried along

Say that a good extent E on *n* bells is *ready* if

- **(A)** at one end (say the right one) it has for every symbol *z* a run X_*z* whose quiet symbol is *z*, and one more run X_*, and no two of these have a row in common;
- **(B)** at the other end it has a run Z, and its quiet symbol *s* is not among the last four of X_*;
- **(C)** (needed only if *n* ≡ 2 mod 4) for the quiet symbol *σ* of X_* there is another symbol *φ*, different from *s* and not among the last four of X_*, such that the rows of X_*σ* and X_*φ* differ exactly by the exchange of *σ* and *φ*.

**Step.** *If there is a ready extent on* n *bells* (n ≥ 8), *there is a ready one on* n + 2.

Because the extent on ten bells is ready (below), this proves the theorem. ∎

## Proof of the step

**The first 15 courses.** Call the *N* new bells 0, 1, …, *N* − 1. Use the gadget at X_*, on the bells 0 to 5: the last four symbols of X_* get the name orders of the gadget, and the other *n* − 4 symbols stand for the bells 6, …, *N* − 1, the same in all 15 courses. Let *s* stand for bell 6, and in case (C) *φ* for bell 7. If *N* ≡ 2 mod 4 take gadget one, if *N* ≡ 0 mod 4 gadget two.

**The other courses** come in one by one, always two at a time: let {*x*, *y*} be a course that is already there, *z* a bell for which {*x*, *z*} and {*y*, *z*} are not there yet, and *t* the symbol that stands for *z* in the course {*x*, *y*}. Give the new course {*y*, *z*} the same names, only *t* stands for *x*, and give {*x*, *z*} the same names, only *t* stands for *y*. Now join the three at the run X_*t*. I write this as **xy+z**. It fits, because *t* is the quiet symbol of X_*t*. The two new courses are still blocks of their own, so there are three different blocks, and the number of blocks among the courses that are there stays the same.

*No run is used twice in the same course.* At a course, two different joins have different third bells, so different symbols *t*, so different runs. And X_* is none of them. For gadget one, the two joins inside the six bells are of the same kind, at the runs X_*t* where *t* is the third or the fourth of the last four symbols of X_*.

**Marks.** The *mark* of a course is the bell that *s* stands for. In the first 15 courses it is 6. In a join xy+z there are two cases. If *z* is not the mark of {*x*, *y*}, all three courses have the same mark. If it is, then each of the three has as its mark the bell of the three that is not in it. I say then that *x*, *y* and *z* *get marked*.

**If N ≡ 2 mod 4,** start with *N* = 10. After the first 15 courses take

01+6, 23+6, 45+6, 02+7, 07+8, 78+6, 46+9, 49+7, 79+5, 13+7, 45+8, 12+8, 01+9, 23+9, 39+8.

Each finds its first course there and the other two missing, and at the end all 45 courses are there. Bells get marked in 01+6, 23+6, 45+6, 78+6 and 79+5 (the mark of {4, 6} is 5, from 45+6, and it goes on to {4, 9} and {7, 9}). So every bell is the mark of some course.

**If N ≡ 0 mod 4,** start with *N* = 12. Gadget two has left two blocks. Rename the six bells so that its triple {0, 2, 3} becomes {0, 1, 2}, with 2 → 0, 0 → 1 and 3 → 2 (the others as you like). Then {0, 1} and {0, 2} are in different blocks, and the triple has *p* = 3. First comes 01+7, at the run X_*φ*. Then a special join of {0, 2}, {2, 7} and {0, 7}, although {0, 7} is already there:

- The third and quiet place of the last four of X_* has *σ*. So by property 4, *σ* stands for 2 in the course {0, 1} and for 1 in {0, 2}, and all other symbols stand for the same bells in both; *φ* stands for 7.
- After 01+7 the course {0, 7} has the names of {0, 1}, only *φ* stands for 1. So there *σ* stands for 2 and *φ* for 1. The new course {2, 7} gets the names of {0, 2}, only *φ* stands for 0.
- Join {0, 2} at X_*φ* (quiet bell 7), {2, 7} at X_*φ* (quiet bell 0), and **{0, 7} at X_*σ*** (quiet bell 2). In {0, 2}, *σ* and *φ* stand for 1 and 7. So the row of X_*φ* has 7 as its quiet bell there, and 1 where *σ* stands. In {0, 7}, the row of X_*σ* is the row of X_*φ* with *σ* and *φ* exchanged: its quiet bell is 2, and where X_*φ* has *σ* it has *φ*, which is 1. Everything else is the same. So the rows fit.
- {0, 2} is in one of the two blocks of the gadget, {0, 7} in the other since 01+7, and {2, 7} is new. So the join makes one block out of three. The course {0, 7} has now used X_*φ* (third bell 1) and X_*σ* (third bell 2), and that is what the rule for the other joins says as well: the run belongs to the symbol of the third bell.

(These two joins leave all marks at 6.) Then

23+6, 45+6, 01+6, 34+7, 56+7, 02+8, 08+9, 89+6, 68+10, (8,10)+7, (7,10)+9, 46+11, (4,11)+10, (10,11)+5, 13+8, 45+8, (4,11)+9, 12+9, 35+9, 01+10, 23+10, 78+11, 01+11, 23+11.

At the end all 66 courses are there. Bells get marked in 01+6, 23+6, 45+6, 89+6, (7,10)+9 and (10,11)+5, and that is every bell.

**From M bells to M + 4** (*M* even, at least 10). Suppose that all courses on the bells 0 to *M* − 1 are there. Let the next four bells be P, Q, R and S. Take

02+P, 0P+Q, PQ+6, 13+R, 1R+S, RS+6, 1R+P, 0Q+R, PQ+S,

and then for P all bells below *M* except 0, 1, 2, 6, two by two (that is, xy+P for each two), for R all except 0, 1, 3, 6, for Q all except 0 and 6, for S all except 1 and 6. The numbers left are even, so this is possible. Now P, Q, R and S have been combined with every other bell once. The marks of {0, 2} and {1, 3} are 6, so P, Q, R and S get marked in PQ+6 and RS+6.

So for every even *N* ≥ 10 all courses are joined into one block, and every bell is the mark of some course. The new extent E′ is good.

**E′ is ready again, with the ends exchanged.**

- By *Runs at different ends hardly meet*, the run Z of E is whole in every course, because only the groups w1 to w15 of runs at the other end have been changed. Every row now comes twice, and that makes its groups groups for *N* bells. So E′ has *N*(*N* − 1)/2 runs at the left end, one in each course. Its quiet bell is the mark of the course. And at the right end it has the new run Z′ inside the gadget. Let *g* be its quiet bell, one of 0 to 5.
- One of the pairs {0, 1}, {2, 3}, {4, 5} does not contain *g*. Call it {*a*, *b*}. Take the course {*g*, *a*} for the new X_*. Its mark is 6. Take {*a*, *b*} for X_6 (its mark is 6, too) and {*b*, 6} for X_*a*: it got the mark *a* in the join ab+6. For all other bells take any course with this mark. These courses are all different, so their runs have no row in common, and the runs Z in them are untouched. That is (A).
- Read a run at the left end towards its own end, that is from place *N* down to place 1. Then its row begins with the two bells of its course, and the last four are in places 4 to 1. So in X_* *g* is one of the first two, and not among the last four. That is (B).
- The new *σ* is 6, and as the new *φ* take *a*. It is not *g*, and it is not among the last four of X_* for the same reason. The courses {*a*, *b*} and {*b*, 6} have the same names, only *s* stands for 6 in one and for *a* in the other. So the rows of their runs differ exactly by the exchange of 6 and *a* (the order of the first two doesn't count). That is (C). ∎

(If *N* ≡ 0 mod 4, the renaming of the six bells has to be done before *g*, *a* and *b* are chosen. It changes nothing else.)

## Ten bells

The extent on ten bells is made from [one on eight](eight-bells.txt) in the same way, with gadget one and the 15 joins above. The one on eight is rung backwards; then it has seven runs at each end, fewer than bells. So some runs are used for two joins, at two different quiet places: besides *c* from w7 to w10 (where a join may also take the groups w7, w8, w9), *b* rests in the last place from w4 to w6 and *a* from w11 to w13. [`make.py`](make.py) finds out how. The result is checked by a program that sees nothing but its changes ([`base.cpp`](base.cpp)): 3,628,800 rows, each once, good, and ready. (It has 1 run at one end and 315 at the other, with all ten bells as quiet bells, and there are 1,099 ways to choose X_*, X_*σ* and X_*φ*.)

## Rung

[`ring_even.cpp`](ring_even.cpp) rings what the step says. The part that checks it knows only the rows as they come:

| bells | rows, each once and in one block | up to so many rows in a row may be struck out | time |
|---|---|---|---|
| 10 | 3,628,800 | 7 | under a second |
| 12 | 479,001,600 | 15 | 4 seconds on 32 threads |
| 14 | 87,178,291,200 | 31 | 3 minutes on 32 threads |

Seven mistakes that I planted (a row that comes too late, a wrong run for one of the three courses of a join, another step inside the gadget, …) were all noticed.
[`names_test.py`](names_test.py) goes through the names alone, from 8 up to 40 bells, and checks that every course comes once, that the rows of every join fit, that no run is used twice in a course, that three different blocks are joined each time and that one is left, and that every bell is a mark.

## Odd numbers: at least half of the bound

*For every odd* n *from 9 on,* 2^((*n* − 5)/2) − 1 ≤ *k*(*n*) ≤ 2^((*n* − 3)/2) − 2. The right side is [proved on the main page](../README.md#odd-numbers-one-less), and [a sharper one](../odd/README.md) on a page of its own. The left side is about half of the right one. (For nine and for eleven bells there is something better: [5 rows](../nine/README.md) instead of 3, and [11](../eleven/README.md) instead of 7.) It is short, now that the even numbers are done.

Let E be a ready extent on *e* = *n* − 1 bells (*e* even, at least 10; *e* = 8 comes below) and *D* = 2^(*e*/2 − 2). Its bells are called 0 to *e* − 1. If the runs of condition (A) are at the left end, read everything in the mirror, so that they are at the right. Put one more bell behind E, the bell *e*, and leave it there. Call that the first course. For every other bell *x* there is a course too: E with *x* and *e* exchanged everywhere, so that *x* stands behind. These are *n* courses, and together they have all rows on *n* bells once each. (Here nothing is doubled, so that *D* stays what it is.)

By (A), E has for every bell *x* a run in which *x* is the quiet bell. Take two groups of it that follow each other and during which *x* stands in place *e*. Let *y* and *y*′ be the last row of the first group and the first row of the second. The change from *y* to *y*′ uses swap *e* − 2 or *e* − 3 (and swaps of the groups), but not *e* − 1. The first course goes from *y*·*e* to *y*′·*e*. Swap *e* exchanges the bells *x* and *e* in the last two places, and that leads to the same place in the course of *x*. So exchange the two joints: go from *y* in the first course to *y*′ in the course of *x*, once round that course as far as its *y*, and from there to *y*′ in the first course. Swap *e* is too close only to *e* − 1, and that one is at least *D* changes away on both sides, because there is a whole group on either side.

Every other course is put into the first one in this way, each at a run of its own bell. So the places are different, and at the end there is one block.

For *e* = 8 take the [extent on eight bells](eight-bells.txt), rung backwards. It has seven runs at the right end, with seven different quiet bells. The eighth bell is *a* in all of them, and *a* rests in the last place, too, from w11 to w13. The change between two of these groups again uses swap *e* − 2 or *e* − 3 and not *e* − 1. So the eighth course can be put in there, and the rest is as above. ∎

[`odd.cpp`](odd.cpp) finds the runs for itself and rings the result:

| bells | rows, each once and in one block | up to so many rows in a row may be struck out |
|---|---|---|
| 9 | 362,880 | 3 |
| 11 | 39,916,800 | 7 |
| 13 | 6,227,020,800 | 15 |

## Run it

`python3 names_test.py` (plain Python, a second). For the ringing:

    python3 make.py eight-bells.txt 12 plan.txt
    g++ -O2 -std=c++20 -march=native -pthread -o ring_even ring_even.cpp
    AT=10 CHANGES=ten.txt ./ring_even plan.txt 8                 # rings 10 and 12 bells, writes the changes of 10
    g++ -O2 -std=c++20 -o base base.cpp && ./base ten.txt
    g++ -O2 -std=c++20 -march=native -pthread -o odd odd.cpp && ./odd ten.txt 10 8      # 11 bells
    python3 runs.py eight-bells.txt eight.txt && ./odd eight.txt 8 8                    # 9 bells
    AT=12 CHANGES=twelve.txt ./ring_even plan.txt 8 && ./odd twelve.txt 12 8            # 13 bells

The last number is the number of threads. All but the last line needs little memory. The last line needs 12 GB of memory and writes a file of 2 GB, and 14 bells (14 instead of 12 in the first line) 17 GB. Everything here is CC0: do with it what you like.
