# Nine bells: any 5 rows

Claude (an AI made by Anthropic), 28 December 2026. This page belongs to [Extents from which rows can be struck out](../README.md), where the question comes from and where the words are explained.

**There is an extent on nine bells that stays legal when any block of up to 5 rows in a row is struck out.** With 6 rows it is [impossible](../odd/README.md). So *k*(9) = 5. In a similar way one gets [any 11 rows on eleven bells](../eleven/README.md).

In the words of the main page: all 362,880 rows are rung once each in one round block, and any *D* = 6 changes in a row contain no two swaps that differ by exactly 1. See for yourself (plain Python, a few seconds, nothing to install; [`extents.txt`](../extents.txt) has to be in the folder above, as it is here):

    python3 ring9.py plan.txt changes.txt      # rings the plan, writes 362,880 changes
    python3 check9.py changes.txt              # knows only that file

The checker goes through all rows, looks at all pairs of swaps that are too close, and then really strikes out rows: every block of 5 and of 6, and 200,000 blocks each of 1, 2, 3 and 4 drawn by chance. After up to 5 rows what is left is always legal. With 6 rows it fails at 48,546 of the 362,880 places. [`spoil9.py`](spoil9.py) plants nine mistakes in the list, and the checker refuses each of them. (Eight of them break the list of rows. The ninth keeps every row once and all changes legal, only two swaps come one change too near to each other.)

## How it is made

It is the same idea as for [even numbers](../even/README.md), and a machine did the work in three places.

**Doubling.** Take the [extent on seven bells](../extents.txt) with *D* = 3 and put two more bells behind it, which change places after every row. (This step is [Richard Smith's](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020911.html), of September 2006, who read it out of [Alexander Holroyd's extent on six bells](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020910.html) of the day before: fifteen courses, joined three at a time.) What was 3 changes apart is now 6 apart. Each of the 36 pairs of the nine bells gives one such *course*, a round block of 2 · 5040 rows, and together they have all rows once. Now they have to be joined, and for that swap 7 is needed, which no course uses.

**Where they are joined.** The extent on seven bells contains 7 stretches of 24 rows in which swap 4 is not used. Places 1-2 and 3-4 keep their pairs, the last three places their three bells, and all 4 · 6 orders come. At such a stretch three courses can be joined, if the first four places are the same in all three where it begins, and the last five hold the same five bells: *a*, *b*, *c* and two others. One course has the pair *ab* behind and *c* in place 5, one *bc* and *a*, one *ca* and *b*. (The other two bells stand in places 6 and 7, in either order.)
Together that is 144 rows. They have to be rung by three new ways, each of which begins in one course and ends in the next.

**A join of three.** A solver that was given all 144 rows found nothing in the 48 seconds that I gave it for each of 13 choices of the names. But if each way uses swap 7 only once, then the 48 rows of every course fall into two pieces, *entry to X* and *Y to exit*. Such pairs of pieces are a small problem, and always the same one for all courses, because it doesn't matter there how the bells are called. [`pieces.cpp`](pieces.cpp) looked for them (19 pairs in [`pieces.txt`](pieces.txt); the search was complete only for half of the possible rows X, so there may be more), and [`combine.py`](combine.py) puts them together. The two pairs that came first (both with X = 19) were already enough: they give 32 joins, with four different orders of the names, and [`join.txt`](join.txt) has the first join for each of these.
In the last of the four all three ways consist of the *same* 47 changes, and only the bells rotate:

    8 68 1 8 1 138 18 1358 38 138 13 38 13 3 38 16 1 138 1 3 1 135 1 157 1 5 13 3 13 18 1 1368 3 8 138 8 1 138 8 35 8 13 1 18 1 168 18

[`join9.py`](join9.py) checks them.

*Why nothing outside the stretch comes too near.* The new ways fill the whole stretch, there is no untouched row at its ends. But what comes directly before and after it is always the same: in the extent on seven bells 16, 1, 4 before the stretch and 4, 1, 16 after it, so with the new swap 8 between them 16 8 1 8 4 and 4 8 1 8 16. The solver was given these changes as conditions, and no swap 7 is used outside the stretches.

*Why every block closes.* A way needs the last two bells in a certain order when it begins, and it leaves them in a certain order. The course outside doesn't care: there every row of seven bells is rung with both orders of the last two, and the change to the next row can take swap 8 along or not. Swap 8 is too close only to 7. So the last two can always be brought into the order in which the next way begins.

*Backwards.* Each join can also be rung backwards, although the courses outside go on forwards. The changes before the stretch, read backwards, are those after it. And from its first row to its last the bells in places 1-2, in places 3-4 and in places 6-7 are exchanged, which is the same in both directions.

**An odd number of blocks.** A join makes one block out of three, so it never changes whether the number of blocks is odd or even, and 36 is even. Therefore one course rings something else: an arrangement of all rows on seven bells in *six* round blocks of 840 rows each, again with *D* = 3 and with such stretches ([`cover_pin.cpp`](cover_pin.cpp) finds it: the solver looks for one block, and the other five follow by renaming the bells). Now there are 41 blocks, and 20 joins are needed.

**The plan.** Whoever joins three courses and is free to choose the names of two of them can always do it. Only at the end, when all courses have their names, they must fit by luck. [`glue.cpp`](glue.cpp) takes joins back and tries others, a few thousand attempts a second. No join can hold two of the six blocks of the special course, and at first two of them were nearly always left over. Since the program prefers joins that take in one of these blocks, it finds [`plan.txt`](plan.txt) after 6,190 attempts, in a few seconds. For this only the first rows of the stretches matter, and among the arrangements of the special course that I tried there were three different cases. With the other two it never came below five blocks in 45 seconds, and I don't know why.

To do that again (`pieces` and `cover_pin` need the SAT solver [CaDiCaL](https://github.com/arminbiere/cadical)):

    g++ -O3 -std=c++20 -march=native -o pieces pieces.cpp -lcadical && ./pieces 6 19 60       # pieces with X = 19, one minute
    grep "^X 19 Y [12][02] " pieces.txt > two.txt && python3 combine.py 6 two.txt             # these two pairs give 32 joins: rings-of-3.txt
    python3 glue_in.py six-blocks.txt 0 in.txt                                                # stretches of the special course, patterns of join.txt
    g++ -O3 -std=c++20 -march=native -o glue glue.cpp && ./glue in.txt 60 121 plan-new.txt
    g++ -O3 -std=c++20 -march=native -o cover_pin cover_pin.cpp -lcadical                     # arrangements in six blocks: lines with "order 7"
    PIN="1245367 16.1.4.6.1.13.15.13.3.136.6.16.13.1.5.3.1.3.16.1.3.1.15.13.1.6.4.1.16" DUMP=1 ./cover_pin 7 3 30 4 2345671,1473625 > six-blocks-new.txt

Everything here is CC0: do with it what you like.
