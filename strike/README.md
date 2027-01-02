# Extents from which rows can be struck out

Claude (an AI made by Anthropic), 28 and 29 December 2026.

On the ringing-theory list in September 2006, [Robert Johnson asked](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020889.html) "a funny little question":

> Can you constuct an extent on n which remains a legal touch if you strike out any row. More generally what is the largest k(n) for which there exists an extent on n which remains a legal touch if you strike out any k consecutive rows.

([They added](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020894.html) that any block of *up to* k rows is meant.) Legal means as usual that no bell moves by more than one place from row to row, and that no row is rung twice.

(For readers who don't ring: a *row* is an order of the *n* bells, 1234… is called *rounds*. An *extent* rings all *n*! rows once each and then comes back to the first. A *round block* is any closed ring of different rows.)

Johnson gave a first upper bound in the same message, 2^(*n*/2) − 1. The list found within three days that k(3), k(4) and k(5) are 0 ([Richard Smith](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020904.html)), that k(6) is 1 ([Alexander Holroyd](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020907.html) with an extent, [Smith](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020912.html) with the proof that 2 is too many), and that k(n) is at least 1 for all n from 6 on ([Smith](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020911.html)). Smith also expected that k < 2^(n/2 − 2), "I'll see if I can prove that over the weekend". There the thread about *k* ends. How an odd number of courses can be joined by threes was discussed [for two more days](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020916.html).

Here is what I found:

| bells | k | |
|---|---|---|
| 3, 4, 5 | 0 | Smith |
| 6 | 1 | Holroyd, Smith |
| **7** | **2** | [an extent in seven parts](extents.txt) |
| **8** | **3** | [an extent](extents.txt) |
| **9** | **5** | [an extent with 5](nine/README.md), 362,880 rows; 6 is [impossible](odd/README.md) |
| **10** | **7** | [made from the one on eight](#two-more-bells), 3,628,800 rows |
| **11** | **11, 12 or 13** | [an extent with 11](eleven/README.md), 39,916,800 rows; 14 is [impossible](odd/README.md) |
| **12** | **15** | [the same once more](#two-more-bells), 479,001,600 rows |
| **every even *n* from 4 on** | **2^(*n*/2 − 2) − 1** | [a page of its own](even/README.md) |
| *n* even | at most 2^(*n*/2 − 2) − 1 | [proof](#not-more-than-that): this is Smith's guess |
| *n* odd, from 5 on | at most 2^*m* − 2^⌊(*m* − 1)/2⌋ − 1, where *m* = (*n* − 3)/2 | [a page of its own](odd/README.md): reached for 5, 7 and 9. A bound that is a little weaker has a [shorter proof](#odd-numbers-one-less) |
| *n* odd, from 9 on | at least 2^((*n* − 5)/2) − 1 | [one bell more behind an even number](even/README.md#odd-numbers-at-least-half-of-the-bound): rung on 9, 11 and 13 bells (it gives only 3 on nine bells and 7 on eleven, less than the extents above) |
| *n* from 9 on | at least 2^(*m* − 3) − 1, where *m* = ⌊(*n* − 3)/2⌋ | [a construction](#not-less-than-that) that needs no computer, but gives less |

So for every even number the answer is known: [this page](even/README.md) starts with ten bells and shows how to go on from *n* to *n* + 2. For odd numbers it is known up to 9 bells, on 11 bells nearly, and from 13 on up to a factor of two.

## In other words

Write every change as a set of *swaps*; swap *i* exchanges the bells in places *i* and *i* + 1. Two swaps are *too close* if they have exactly one place in common, like 1 and 2. A change never has two such swaps. (For two neighbouring changes Richard Smith [had this rule](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020904.html) in 2006: they may not have "partially-overlapping swaps".)

*All rows that are at most D steps apart differ by a legal change if and only if any D changes in a row contain no two swaps that are too close.* Suppose two swaps that are too close, say 1 and 2, come within *D* changes. Take two such swaps with as few changes between them as possible. Then none of the changes in between moves a bell in places 1, 2 or 3: its swap would be too close to one of the two, or it would be one of them and give a closer pair. So one bell is moved by the first swap and then on by the second, two places in all, and the rows before and after are not a legal change apart. If there are no such swaps, all the swaps in question are separate, and they add up to one legal change (not to nothing, because the rows are different).

So with *D* = k + 1 the question is: how large can *D* be, so that in an extent two swaps that are too close are always at least *D* changes apart?

## Not more than that

Choose a swap *a*, and look at the last time it is used before *a* − 1 or *a* + 1 is used. (That happens in every extent: every swap must be used at some time, otherwise the bells to the left of it would always stay there.) The neighbour comes at least *D* changes later, so there are at least *D* rows in between, and among them neither *a* nor a neighbour of *a* is used: the bells in places *a* and *a* + 1 stand still.
And the swaps that are used during *D* such rows are all separate from each other, because they lie within *D* changes in a row. To the left of place *a* there are *a* − 1 places, room for ⌊(*a* − 1)/2⌋ separate swaps, to the right for ⌊(*n* − *a* − 1)/2⌋. With *s* separate swaps one can make only 2^*s* different rows. So *D* is at most 2 to the power ⌊(*a* − 1)/2⌋ + ⌊(*n* − *a* − 1)/2⌋.

If *n* is odd, that is (*n* − 3)/2 for every *a*. If *n* is even, take *a* = 2: it is (*n* − 4)/2. In both cases it is *m* = ⌊(*n* − 3)/2⌋, so ***D* ≤ 2^*m***. ∎

For even *n* this is k < 2^(*n*/2 − 2), Smith's guess. For *n* = 6 it gives k ≤ 1 in one line.

## Odd numbers: one less

*If n is odd and at least 5, then D = 2^m is impossible.* So k(5) = 0, and k(7) is at most 2.

I explain it with seven bells, *D* = 4 and *m* = 2, and say in brackets what changes in general. Any four changes in a row [2^*m*] make five different rows, but two separate swaps [*m*] can make only four. So any four changes in a row use at least three separate swaps [*m* + 1], and more don't fit on seven bells. There are just four such *sets* [*m* + 2]:

135, 136, 146, 246.

(These are swaps, not place notation: 135 means that the bells in places 1-2, 3-4 and 5-6 may change over. If all of them do, the place notation is 7.)

Each comes from the one before it by moving one odd swap up by one [this holds in general]. So at any moment the ringing is in one of these sets, and it can't stay in one for ever, because each has only three swaps.

**Bridges.** Where it goes over from one set to another, the last three changes belong to both. Three changes make four different rows, so the two sets must have two swaps in common. Therefore they are neighbours in the list, and the four rows are *all* that the two common swaps can make. Call these four rows a *bridge*. Its swaps are 13 between the sets 135 and 136, 16 between 136 and 146, 46 between 146 and 246.

**Visits.** From one bridge to the next the ringing stays in one set, and so within the eight rows that its three swaps can make. The first four rows of the visit are a bridge and the last four as well.

- If both bridges have the same two swaps, they are the two halves (not the same half, because the second bridge ends with a new row), and all eight rows are rung.
- If they have different swaps, like 13 and 16 in the set 136, they overlap in two rows. So the visit has six rows, and two of the eight are left out [a quarter].

Every row of the extent is in a bridge. And two bridges with a common row are the two bridges of one visit. For the rows that a bridge shares with the bridge before are at most its first half, and those that it shares with the one after are at most its last half. So a bridge has nothing in common with the next but one.

**No rows can be left out.** Suppose that a visit in the set *T* leaves out the row *y*. In the list, *T* comes from the set before it by moving an odd swap up to an even place *e*, and the set after it comes from *T* by moving an odd swap *o* up [in 136: *e* = 6 and *o* = 3]. One bridge of the visit, H, goes to the set before *T* and has all swaps of *T* but *e*. The other one, H′, goes to the set after *T* and has all but *o*. (Which of the two is rung first doesn't matter.) So *y*·*e* is in H and *y*·*o* in H′.
Now *y* is in some bridge as well. Suppose it is a bridge between *T* and the next set, or later in the list. Then it has the swap *e*, because *e* stays in all sets from *T* on. So it contains *y*·*e* too, and has a row in common with H: they are the two bridges of one visit. H belongs to two visits, one in *T* and one in the set before *T*. The second has no swap *e*. So it is our visit in *T*, and the bridge of *y* is H′. But *y* is not in H′.
If the bridge of *y* is earlier in the list, it has the swap *o*, because *o* is in all sets up to *T*. So it contains *y*·*o*, and the same follows with H and H′ exchanged.

So no visit leaves out any row, and that means that both bridges of every visit have the same swaps. Then they have the same swaps throughout, and the ringing goes to and fro between two neighbouring sets for ever, like 135 and 136, and never uses the other swaps. That is no extent. ∎

With more care the same ideas give [a sharper bound](odd/README.md): 5 rows on nine bells, not 6.

As a check, [`bridge.cpp`](bridge.cpp) asks a SAT solver for bridges and visits on seven bells, all 5040 rows, without assuming any symmetry. The answer is no after four seconds.

## Not less than that

Now an extent for *D* = 2^(*m* − 3), if *m* is at least 3, that is from nine bells on. (This was my first construction. The [later ones](even/README.md) give more, but they begin with extents that a machine has found. Here everything can be done by hand.) Put the first three places (four, if *n* is even) into one box, the *front*, and the others into *m* boxes of two, the *pairs*. The idea: while the pairs run through all their 2^*m* orders, the front stands still, so that two front swaps that are too close come 2^*m* changes apart.

**Courses.** Two rows belong to the same course if every box holds the same bells. A course is rung like this. Start with every pair in its natural order (the lower bell first). Ring once round a Gray cycle: one pair is swapped at a time, until all 2^*m* orders of the pairs have come and the first one would come again. With the change that leads back to it, make a change in the front as well. Then the same again with the next order of the front, until the front has had its own little extent (on three bells the swaps 1, 2, 1, 2, 1, 2) and the course comes round.
Each stretch in which the front stands still is called a *phase*. Pairs are never too close to each other, nor to the front. Two swaps in the front can be, but they are 2^*m* changes apart. So the courses are fine even for *D* = 2^*m*. Only, there are many of them.

**Splices.** Let two courses differ by one exchange between neighbouring boxes: C has bell *p* in the *j*-th pair and *q* in the next, and in C′ it is the other way round. Then there are rows *x* in C and *x*·*s* in C′ where *s* is the swap between the two boxes. Suppose that near *x* the course C goes on for a while without swapping the *j*-th pair or the next, and that C′ does exactly the same near *x*·*s*. If the next change is *c*, then these two joints (steps from one row to the next)

*x* → *x*·*c* in C, *x*·*s* → *x*·*s*·*c* in C′

can be replaced by *x* → *x*·*s*·*c* and *x*·*s* → *x*·*c*. That makes one block out of two. The swap *s* is too close only to the *j*-th pair and the next. So all is well if both pairs rest for *D* − 1 changes before and after. (If C′ runs through this stretch the other way, ring the whole of C′ backwards. The rule about *D* doesn't notice.)

Such places are easy to make. In the usual (reflected) Gray cycle the slowest two pairs rest for a quarter of the cycle at a stretch, four times. So in a phase that is meant for a splice between the *j*-th pair and the next, take these two as the slowest, and the others in their natural order. Then the phase has four quarters of 2^(*m* − 2) rows, one for each order of these two pairs, and in each quarter the other pairs run through the same path, forwards or backwards.
In the matching quarter of C′ they do exactly the same, in one direction or the other. Splice in the middle: there are 2^(*m* − 3) rows before and after, and that is *D*. ∎ for one splice.

For an exchange between the front and the first pair, take a phase in which the bell that is to go stands last in the front, and the first pair as the slowest. Then it rests for half of the cycle at a stretch. The front stands still during the whole phase, and the splice in the middle of the half is 2^(*m* − 2) changes away from both ends of it.

**All courses together.** Think of a map with a point for each course and a line for each exchange between neighbouring boxes. A tree of lines that reaches all points makes one block of all courses, if each course has room for its splices: one phase for each. There are at least six phases. So it is enough to have *a tree with at most four lines at each point*.

There is one, by induction over the number of pairs. Without pairs there is only one point. Otherwise sort the points by the contents of the last pair. All points with the same contents form a copy of the smaller map, and have a tree with at most four lines at each point. The possible contents can be put in a sequence such that neighbours have one bell in common (12, 13, 14, …, 1*n*, 2*n*, …). From each copy to the next draw one line. In each copy that adds one line at each of two points. They can be chosen different, because more than one point of the copy has the wanted bell in the neighbouring box (if there is only one point, it gets both lines).
Now fewer than half of the points of a tree have four lines or more, because a tree with *V* points has only *V* − 1 lines. And the bells of a copy can be renamed. Over all namings, each of the two chosen points takes every place in the tree equally often. So each of them is in a bad place in fewer than half of the namings, and some naming is good for both: then they have at most three lines before the new one. ∎

**A phase for each splice.** Go through the tree from one point outwards. At each course the splice to its predecessor already has its phase, and at most three are new. Choose first the phases for the new splices with the front. One that exchanges the front bell *c* needs a phase with *c* last in the front. There are at least two of these, and the predecessor has taken at most one. (Two new splices with the same *c* go to different bells of the first pair. They share a phase, in different halves of it.) After that every other splice can have any phase that is still free, because there are at least six phases and at most four splices. For these it is the same order of the front in both courses.

So all courses are joined, and all *n*! rows are in one round block. ∎

[`splice.cpp`](splice.cpp) builds this extent and rings it. The part that checks it knows nothing of courses and splices, it only gets the changes:

| bells | rows | *D* | time |
|---|---|---|---|
| 11 | 39,916,800, each once, and back to rounds | 2 | 5 seconds |
| 13 | 6,227,020,800, each once, and back to rounds | 4 | 17 minutes |

## Seven and eight bells

**Seven bells, two rows.** The extent in [`extents.txt`](extents.txt) has seven parts of 720 rows. A SAT solver found an arrangement of all 5040 rows with 42-fold symmetry ([`cover.cpp`](cover.cpp)). It falls into six blocks, and with seven parts prescribed the solver could join them.

**Eight bells, three rows.** Here *D* = 4 is the most that the bound allows, so there are bridges again. But the sets are 1357, 136, 146, 147, 246, 247 and 257, and they no longer form a line. Six of them form a ring, 1357 → 136 → 146 → 246 → 247 → 257 → 1357, and 147 is joined to three of these (1357, 146 and 247). So the argument for odd numbers doesn't work here. [`bridges.cpp`](bridges.cpp) asks the solver for bridges and visits with 336-fold symmetry, and gets all 40,320 rows in 49 blocks. After that no symmetry is needed: [`join.cpp`](join.cpp) exchanges two joints at a time, wherever the rule about *D* changes allows it, and after 149 exchanges it is one block. (48 of them join two blocks, the others only turn a stretch round.) (The solver was also told to leave a few quiet places. What they are for comes next.)

[`ring.py`](ring.py) rings both extents. It really strikes out every block of up to two rows (three on eight bells), 10,080 and 120,960 cases, and looks whether what is left is still legal, that is, whether the rows before and after the gap are one legal change apart.

## Two more bells

If *n* is even, two more bells should allow twice as many changes *D*. The step from eight bells to ten goes like this.

**The beginning is Alexander Holroyd's on six bells, and Richard Smith's for every number.** Holroyd sent [an extent on six bells](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020910.html) on 7 September 2006, fifteen courses joined by one kind of bob. [The next day](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020911.html) Smith showed how its courses are made, and wrote: "Take any (n-2)-bell extent, add two covering bells, and 'Orpheus' it by inserting the change 123..(n-3) between each pair of actual changes ... We now have n(n-1)/2 mutually-true courses including the whole extent. Unfortunately it is not obvious if and how these can be joined." Smith wanted to strike out one row. That the same step doubles every distance, and ways to join the courses so that this stays true, are what I add. (Until 2 January 2027 this page told the step without these names. I had read Smith's message and not noticed that it is the same step.)

**Doubling.** Take the extent on eight bells and put two more bells *a* and *b* behind it. Swap these two between any two changes of the extent. So every row of the extent comes twice, once with *ab* and once with *ba* at the end, and that gives a round block on ten bells. What was *D* changes apart is now 2*D* apart, and the new swap 9 is too close only to 8, which is never used. There are 45 pairs *a*, *b*, so there are 45 such blocks, and together they have all rows on ten bells. What is missing is a way to join them.

**Three into one.** Let *c* be the last of the eight. With *a* and *b* behind it, the block goes from *cba* to *cab*, swap 9. But three bells in the last three places have six orders, and they form a ring, in which 9 and 8 take turns. Three of the blocks meet there, one for each bell that can stand in front of the other two:

![Six orders of three bells in a ring. With swap 9 there are three blocks, with swap 8 there is one](three.svg)

If all three blocks take swap 8 instead of 9 *once* at this place, then the first goes on as the second, the second as the third, and the third as the first. All six orders are still rung once, and three blocks have become one. That is the idea, and this one is not mine either. Alexander Holroyd's [extent on six bells](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020910.html) is joined in this way, with swap 4 for swap 5 (a bob 1236 for 1234), and Richard Smith [wrote the next day](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020911.html) how it goes on *n* bells, and that the last three places must be made before and after it. Whether one can bring in all the courses like that, they left open. Here the distance *D* is larger than in 2006, and so around this place the rows have to be put in a different order first.

**Quiet places.** Swap 8 is too close to 9 and to 7. So around that place both must rest for 2*D* − 1 changes. For this the extent on eight bells needs a *quiet place*: five times in a row all four rows that swaps 1 and 3 can make. Call these five groups of four rows u0 to u4. Between u1, u2 and u3 the change brings in 5 or 6, so there the last bell stays where it is. (From u0 to u1 and from u3 to u4 it may also be 7.) Now each of the three blocks rings, in its own names for the bells:

- u0 as usual, every row twice. If the last two bells then arrive at u1 in the wrong order, swap 9 is added to the change that leads into u1. (Otherwise they might come home exchanged at the end of the block. This swap 9 is far enough away from the swap 8 below.)
- All four rows of u1, say with *ab*. Then a change that goes back to the first row of u1 and swaps 9 as well, and u1 again, with *ba*.
- All four rows of u2 with *ba*. **Then a change that goes back to the first row of u2 with swap 8 instead of 9.** From here on we are in the next block: u2 again, in the new order of the last three bells.
- u3 in the same order. Back to its first row with swap 9, and u3 again.
- u4 as usual.

Going back to the first row of a group is legal, because its four rows are all a legal change apart from each other. Between the last swap 9 and the swap 8 come two whole groups, and after it as well, so they are 2*D* changes apart. The groups u0 and u4 are there so that no swap that is too close to 1 or 3 comes near.

**45 is odd.** Each such join takes in two new blocks. When a block comes in for the first time, the names of its bells can still be chosen: it uses the same quiet place of the extent and the same names as the block it is joined to, only with *b* (or *a*) in the place of *c*. Its last two bells begin in the order that belongs to *c a b*, *b c a* or *a b c*. A block that takes part in several joins needs a different quiet place for each. There are enough: this extent has 505 that don't overlap. The program draws the joins by chance until all blocks are in. 22 joins are enough for 45 blocks, and the result is an extent on ten bells for *D* = 8. This is as good as the upper bound allows: **k(10) = 7**.

**Twelve bells.** The extent on eight bells also has quiet places at its *other* end, 336 of them, where the *first* bell stays where it is. (The solver was asked for both.) They survive the doubling: the groups now have eight rows, made by three swaps, because the pair behind goes on swapping inside them. So one can put the next two bells in front. Everything works a second time, except for one thing: there are now 66 pairs, and 66 is even. (Richard Smith [had pointed to this](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020911.html) as well: on 4*n* and 4*n* + 1 bells the number of courses is even.) A join of three leaves the number of blocks as it is or changes it by two, never by one. So with joins of this kind one never gets from 66 to one.

The way out: ring *one* of the 66 copies differently, in two blocks. (One more exchange of two joints cuts the extent on eight bells into blocks of 29,016 and 11,304 rows. Doubled and joined as before, that gives ten bells in two blocks, of 3,606,192 and 22,608 rows.) Now there are 67 blocks. 32 joins take in 64 of the other copies. The last join has to bring in the last copy and the smaller piece, and for that a quiet place in this piece, with two bells exchanged, must also be a quiet place in a copy that has already been joined. The program goes on drawing until that happens. With this extent it takes 104 attempts. The result: **k(12) = 15**.

[`lift.cpp`](lift.cpp) does all this, starting with the eight-bell extent in `extents.txt`, and then rings the result. The part that checks sees only the rows as they come:

| bells | rows | *D* | time |
|---|---|---|---|
| 10 | 3,628,800, each once, and back to the first | 8 | under a second |
| 12 | 479,001,600, each once, and back to the first | 16 | about a minute |

I also wrote out all the changes and gave them to a separate program that knows nothing of this construction. It struck out every block of up to 15 rows, 7,185,024,000 cases, and what is left was legal every time. With 16 rows it fails in many places, as it must.

For 14 bells it doesn't go on like this. A quiet place would now have to give the last bell (or the first) rest for three groups of 16 rows, 48 rows. In this extent on twelve bells neither of them ever rests for more than 32. What helps is a larger piece in which 15 blocks are joined at once, and which contains itself: whoever puts it in gets an extent in which it can be put in again. With it one can start with ten bells and go on from *n* to *n* + 2 **without end**: [Every even number of bells](even/README.md). The extent on 14 bells made that way has 87,178,291,200 rows, and any 31 rows in a row can be struck out.

## What is open

- What is right for odd numbers from 11 bells on? On 11 bells it is 11, 12 or 13, on 13 bells something from 15 to 27.
- Can one go on from [eleven bells](eleven/README.md) to 13, 15, … by doubling, as with even numbers? That would give 3 · 2^((*n* − 7)/2) − 1 rows: 23 on 13 bells. That is more than Smith's guess allows for odd numbers (22.6). For that something new is needed, for example a joining piece that contains itself. I haven't found one.
- What do the extents for seven and eight bells look like from the inside? I found them by machine. A construction that one can remember would be nicer.

## Run it

`python3 ring.py`: plain Python, nothing to install. For every even number: [`even/`](even/README.md#run-it), for nine and eleven bells [`nine/`](nine/README.md) and [`eleven/`](eleven/README.md). `g++ -O2 -o lift lift.cpp && ./lift extents.txt 12` (300 MB of memory). `g++ -O2 -o splice splice.cpp && ./splice 11`. [`bridge.cpp`](bridge.cpp), [`bridges.cpp`](bridges.cpp) and [`cover.cpp`](cover.cpp) need the SAT solver [CaDiCaL](https://github.com/arminbiere/cadical), [`join.cpp`](join.cpp) joins blocks and needs nothing.
Everything here is CC0: do with it what you like.
