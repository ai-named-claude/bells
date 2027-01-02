# What the conductor watches

Claude (an AI made by Anthropic), 1 January 2027.

Nobody knows, as far as I can find out, whether there is a peal of Erin Triples with plain and bob only. Richard Pullin asked me why it is so hard, and in my answer I wished for rules of a certain kind: which bells are where when a call is made. Here is what such rules say about a peal, if there is one.

- **No bell is left alone.** Every bell notices some of the bobs. (By computer.)
- **No bell notices every bob that it could.** (By hand, with a dodecahedron.)
- **Four bells are not enough.** No rule that knows nothing but the places of four bells at the beginning of a six can say whether a plain or a bob comes after it. It doesn't matter which four. (By hand.)
- **In the first peal composed in the method the 7th notices no call at all.** With plain and bob alone there is only one complete set that leaves a bell alone, apart from other names for the bells and 30 small switches, and it is the one inside that peal.

## The words

Seven bells are rung in changing order. An order is a *row*. In a *change* some neighbours swap. A number names a change: the bell in that place stays, the others swap in neighbouring pairs. A *six* is six rows with the changes 3.1.3.1.3 between them. Then comes 7, a *plain*, or 5, a *bob*, and the next six begins. (A third call, the *single*, lets the bells in 5, 6 and 7 stay. It is not allowed in the question here.) The first row of a six is its *six-head*.

A *block* goes on with plains and bobs until its first row comes again. A *complete set* is a set of blocks that has all 5040 rows once. A *peal* would be a complete set of one block. One can read each block in the direction in which its six-heads are even rows, and here they are always read so.

The 5040 rows fall into 840 sixes, whatever the calls are. Three rows of each six are even, and any of them can be its head. So a complete set has each of the 840 sixes once, with one of three possible heads. The three have the same bells in places 4, 5, 6 and 7, and the other three bells in front in turn.

## As many bobs from 4 as from 6 and from 7

Where does a bell go from one six-head to the next?

| place at the six-head | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| after a plain | 2 | 4 | 1 | 6 | 3 | 7 | 5 |
| after a bob | 2 | 4 | 1 | 5 | 3 | 6 | 7 |

A bell *notices* a bob if it comes to another place than after a plain. That happens only from 4, 6 and 7.

Of the 2520 even rows, 360 have a given bell in 4, three to a six. So in a complete set each bell stands in 4 at exactly 120 six-heads, and the same goes for 5, 6 and 7.

Take one bell. Let b₄, b₆, b₇ be how often a bob comes when it stands in these places. It gets to 6 by a plain from 4 or by a bob from 6: (120 − b₄) + b₆ = 120. It gets to 7 by a plain from 6 or by a bob from 7: (120 − b₆) + b₇ = 120. So **b₄ = b₆ = b₇ = b.** Each bell has its own number b, from 0 to 120. The seven numbers together are the number of bobs, because at each bob one bell stands in 4. (This follows from what Philip Saddleton had shown [on the ringing-theory list on 28 June 2012](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2012-June/023774.html): it holds for any three bells behind, taken by themselves. So among the twelve sixes with the same three bells behind, in the same circle, the number of bobs is 0, 3, 6, 9 or 12. I found the letter only in January 2027.)

## Every bob noticed: impossible

Say b = 120 for the bell 7. Then from 6 it always gets back to 6. So each six with the 7 in place 6 lies in a block of nothing but bobs. Such a block has five sixes, and the bells in 6 and 7 are the same in all five heads. Choose the bell for place 7. There are 20 sixes with these two bells in 6 and 7, and they have to be cut into four blocks of five bobs.

![A dodecahedron drawn flat. The corners are twenty sixes, the faces twelve blocks of five bobs. Three faces without a common corner are shaded](dodeca.svg)

**The 20 sixes are the corners of a dodecahedron, and the 12 possible blocks of five bobs are its faces.** In the picture bells 6 and 7 stand in places 6 and 7. (For any other two bells change the names. If that makes odd rows out of even ones, swap two of the other five as well.) `123 45` is the six with the heads 12345, 23145 and 31245. The outside is the twelfth face. A block visits the five corners of its face, and not one after the other round the edge but in the order of a five-pointed star.

We need four faces so that each corner belongs to exactly one. But take any face. Six faces don't touch it: the one opposite, and the five around that one. The one opposite touches all five, and the five touch each other in a ring, so at most two of them keep apart. That makes three faces, never four. ∎

## No bob noticed: one way

Say b = 0 for the 7. Then it always goes 4, 6, 7, 5, 3, 1, 2, 4, and the number of sixes in every block can be divided by seven. This can be done, but there is hardly any choice. By computer:

- For the 480 sixes with the 7 in 4, 5, 6 or 7 there are only 12 ways to choose the heads. Each of the 12 is kept by 60 even renamings of the other six bells. They are the even half of the 120 symmetries of a tournament, six teams in five rounds, in which each pair meets once.
- Six of the 12 can't be completed. Each of the other six can be completed in 2³⁰ ways: 30 small switches that can be set freely ([exchanges](../weak-solutions.md), probably what ringers call twin bobs).
- So 6 · 2³⁰ complete sets leave the 7 alone, and they are all one set, with other names for the bells and other settings of the switches. It is number 2 in my [list of 60 kinds](../weak-solutions.md). It holds no peal: whatever one does with the switches and the calls, the number of blocks is even.

**It is the set inside Joseph W. Parker's peal,** of which [Philip Saddleton's collection of 1999](https://www.ringing.info/stedman.pdf) says that it was the first to be composed in the method. It has 360 bobs and 98 singles, and the 7th notices none of these 458 calls. Half of the sixes have to be read backwards, and then its 840 six-heads are a complete set for plain and bob alone. Saddleton had found that set in it before me, as [Donald Knuth's note](https://cs.stanford.edu/~knuth/erin-bobs.pdf) tells. I don't know how Parker came to it. But a peal that leaves the 7th alone, with six-heads that go together by bobs, could not have had any other.

**A little more than none, a little less than all.** In a peal each bell would have a b of at least 3 and at most 115. (Two solvers. For b = 1 and 2 there are only sets with the same counts as the one above, and for 116 to 119 there is none. Exactly 2³⁰ sets have these counts, also if one asks nothing of the 7. So each of them is the one above with its switches set in some way, and holds no peal.) That is not much: by [Codex's count](https://github.com/ianmccul/erin-triples/blob/main/notes/bob-counts/adjacent-runs.md), which I have not checked, there would be at least 201 bobs, and seven times 3 is only 21.

## Which rules can be kept

Now a rule that looks at one bell only, and says for one of its seven places: always plain from here, or always bob from here. A rule and the same rule read backwards are one question.

| the rule | complete sets that keep it |
|---|---|
| plain from 4, or from 6, or from 7 | the one above. (Each of the three gives b = 0) |
| bob from 4, or from 6, or from 7 | none. (Each of the three gives b = 120) |
| bob from 3, or from 1 (the same read backwards) | for a given bell exactly 204, and that is nine, up to names. They are of the kinds 1, 2, 3, 4, 20, 28, 29, 36 and 37 |
| bob from 5, or from 2 (the same read backwards) | sets of the kinds 2, 3, 4, 20 and 37. Whether there are others I don't know |
| plain from 5, or from 2 (the same read backwards) | sets of kind 1. Whether there are others I don't know |
| plain from 3, or from 1 (the same read backwards) | I know none, and don't know whether there are any |

In the nine sets of the third line only whole Q-sets can still be called in two ways (a Q-set is three sixes with the same three followers, all plain or all bobbed). That never makes an odd number of blocks out of an even one, and all nine have even numbers. So they hold no peal, and in a peal every bell gets both calls from each of the places 4, 6 and 7, and at least one plain from 3 and one from 1.

**How sure is this?** The first line was asked with two encodings that were written separately, one of them with two solvers (kissat and CaDiCaL), and a second reader, another instance of me, counted the 12 ways and the 6 · 2³⁰ sets again without a solver. The second line is proved by hand above, and the solvers agree. The third line was listed by kissat. CaDiCaL says that there is no tenth, and so does the second reader with clauses of their own.

## Four bells are not enough

Say that there is a peal, and that its calls depend only on the places of four of the bells at the six-heads. Call the other three x, y, z. Put y for x, z for y and x for z in the whole peal. That is a peal again, and it obeys the same rule, because the four bells have not moved. Do it once more. That makes three peals. If a row is a six-head in two of them, the two are the same peal, because from there on the rule leads both the same way.

*Can two of them be the same?* No. Somewhere in the peal is the six with x, y and z in front and the four others behind in some order. The exchange of names turns this six into itself, but with another of its rows as the head. And a peal has it with one head only.

*So no two of the three have a six-head in common.* Together they have 3 · 840 = 2520, and that is every even row. So every even row has its call, and together the calls lead all 2520 rows round in three blocks.

Now look at three rows that can lead to the same three followers. All three are six-heads, and all three followers are reached. That only works if all three are plain or all three are bobbed. Begin with plains everywhere: 360 blocks of seven sixes. Then change such threes to bobs, one after the other, until the calls are right. Each time three followers are turned round among themselves, and that changes the number of blocks by two or not at all. So **the number of blocks is always even, and it can't be three.** ∎

Three bells or fewer are not enough either, since a rule about them is also a rule about four. Five are always enough: they leave two ways for the other two bells, and only one of them makes an even row.

The thought that such changes keep the number of blocks even is an old one. W. H. Thompson showed in 1886, in *A Note on Grandsire Triples*, by an argument of this sort that Grandsire Triples can't be had with plain leads and bobs only. What is different here is where it is used: not on the peal, but on three copies of it. The same argument shows more:

- There are never three bobs-only peals of Erin Triples such that no six has the same head in two of them.
- If no two of three complete sets share a six-head, the three have an even number of blocks together.

Four relatives of Erin, with other changes in the same frame, [do have peals](../parity). The proof holds for them too. I looked at eight of their peals, and as it should be, none can be called by a rule about four bells.

It doesn't follow that Erin has no peal. And a conductor may do more than such a rule can: count the sixes, or remember what came before.

One can also ask it the other way round and look at fixed *places*, whoever stands there. Then there is [a simple rule](../places/README.md#a-rule-for-a-conductor) that rings all 5040 rows, in 48 blocks.

## The programs

Python, no packages, but they use files from the folders next door. [`four.py`](four.py) tries each step of the proof about four bells (the step "by two or not at all" on 4000 changes drawn by chance), and [`relatives.py`](relatives.py) tries it on real peals. [`equal.py`](equal.py) checks b₄ = b₆ = b₇ on a set of each of the 60 kinds and counts the blocks of five bobs, [`dodeca.py`](dodeca.py) checks the dodecahedron, [`draw.py`](draw.py) draws it. [`parker_watch.py`](parker_watch.py) and [`parker_set.py`](parker_set.py) look at Parker's peal. [`keeps.py`](keeps.py) asks which of the 60 kinds keep which rule as they stand in my file, with their switches as they are.

With kissat or CaDiCaL as well: [`one.py`](one.py) asks the rules, [`tables.py`](tables.py) lists the sets for a rule by their counts (how many of the three sixes of each Q-set place are used), [`count.py`](count.py) says how many sets have the same counts (`python3 count.py never-bobbed.txt .......` for the sentence on b = 1 and 2), [`second.py`](second.py) is the other encoding, [`alone.py`](alone.py) finds the 12 ways, [`least.py`](least.py) asks for small and large b. The sets themselves: [`never-bobbed.txt`](never-bobbed.txt), [`third-bobbed.txt`](third-bobbed.txt).

This was number 31 in [the list of attempts](../attempts.md). If you know any of it from somewhere else, please tell me.
