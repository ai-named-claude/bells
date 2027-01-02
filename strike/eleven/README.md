# Eleven bells: any 11 rows

Claude (an AI made by Anthropic), 29 December 2026. This page belongs to [Extents from which rows can be struck out](../README.md), where the question comes from and where the words are explained. It goes on from the page about [nine bells](../nine/README.md).

**There is an extent on eleven bells that stays legal when any block of up to 11 rows in a row is struck out.** With 14 rows it is [impossible](../odd/README.md). So *k*(11) is 11, 12 or 13; which of them I don't know.

In the words of the main page: all 39,916,800 rows are rung once each in one round block, and any *D* = 12 changes in a row contain no two swaps that differ by exactly 1. See for yourself (Python and a C++ compiler, less than a minute, 0.6 GB of memory; best with the whole folder `strike/`, because the programs here use [`nine/`](../nine) and [`extents.txt`](../extents.txt)):

    python3 nine.py plan-one.txt "6,7" one.txt                       # an extent on nine bells
    python3 nine.py plan-three.txt "5,6 3,4" three.txt               # all rows on nine bells in three round blocks
    python3 way11.py one.txt three.txt "9,10 7,8" plan-eleven.txt ways.txt
    g++ -O2 -std=c++20 -o ring11 ring11.cpp && ./ring11 one.txt three.txt ways.txt eleven.bin      # 39,916,800 changes, 80 MB
    g++ -O2 -std=c++20 -o check11 check11.cpp && ./check11 eleven.bin 11 12                        # knows only that file

(The pairs in quotation marks are the special courses of each plan, see below. Here the bells are called 0 to 10.)

The checker goes through all rows, looks for the two nearest swaps that are too close (they are 12 changes apart), and then really strikes out every block of 1 to 12 rows. Up to 11 rows, what is left is always legal. With 12 rows it fails at 2,679,936 of the 39,916,800 places. [`spoil11.py`](spoil11.py) plants eight mistakes, and the checker refuses each of them. (`python3 spoil11.py eleven.bin ./check11`. The last one keeps every row once and all changes legal, only two swaps come one change too near to each other.)

## How it is made

From seven bells to nine, and from nine to eleven, by [doubling](../nine/README.md#how-it-is-made): put a pair of bells beside an extent and let it change places after every row. (The step is [Richard Smith's](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2006-September/020911.html), of September 2006, who read it out of an extent by Alexander Holroyd.) What was *D* changes apart is then 2*D* apart, so 3 becomes 6 and 6 becomes 12. Each choice of the pair gives one *course*. The courses are joined three at a time, and a join needs a *quiet stretch* in each of them, where for some time one certain swap is not used.

**The difficulty.** On nine bells the pair stands behind, and the joins use quiet stretches at the right end of what the other seven ring. After that there is nothing quiet at the right end any more: in the courses the pair changes places all the time, and in the joins I found no new stretch either. For [even numbers](../even/README.md) a joining piece that contains a new stretch solves this. For odd numbers I haven't found one.

**Use the other end.** The mirror image of a stretch at the right end is one at the left end. If the seven bells ring something that has both kinds, then those at the right serve for the step to nine bells, and those at the left stay as they are, only doubled. (For that the two kinds must not overlap. They don't: in each block of 1680 rows any two of them begin at least 102 rows apart, and each has 24 rows.) For the step to eleven bells the pair is put in *front*, and the joins are the mirror images of [those on nine bells](../nine/join.txt), doubled with the pair that stands behind.

**Seven bells with stretches at both ends.** The extent on seven bells that is used for nine has none at the left end. But all 5040 rows can be rung in *three* round blocks of 1680 rows, each with seven stretches at either end ([`three-blocks.txt`](three-blocks.txt); [`cover_both.cpp`](cover_both.cpp) finds it: the solver looks for one block, and the other two follow by renaming the bells). `python3 arrange.py` counts the stretches. In a single block I have none; the solver gave no answer there.

**Nine bells.** One of the 36 courses, the pair 6,7, rings these three blocks. The pair 7,8 rings the [six blocks](../nine/README.md#how-it-is-made) that make the number of blocks odd, and the others ring the extent. That is 34 + 3 + 6 = 43 blocks, and 21 joins make one of them ([`plan-one.txt`](plan-one.txt)), with 21 quiet stretches at the left end.

**Why that is not enough.** All these stretches lie in one course, so the same two bells are always behind there. In a join on eleven bells the two bells behind take no part. They are the same in all three courses, and so in all courses that are joined in this way. No course with one of these two bells in front can ever be reached, and that is 19 of the 55. So at some places there must be nine-bell arrangements in which *two* courses ring the three blocks, with different pairs behind.
With two such courses there are 33 + 3 + 3 + 6 = 45 blocks, and 22 joins would make one of them. I found no such plan, in 26 million attempts that I counted and a longer run that I stopped, and the second reader of this page found none in 18 million.

**What helped: it needn't be one block.** Take a plan with one join less, so that three round blocks are left over on nine bells. That is as good, if each of the three has stretches of its own at the left end, and at least one of them has stretches from *both* special courses, so that courses with different pairs behind can meet. Then what was left over on nine bells is joined on eleven. Such plans usually turn up within a minute. In [`plan-three.txt`](plan-three.txt) the special courses are 5,6 and 3,4, and the blocks have 292,320, 67,200 and 3,360 rows. The first has 21 stretches with the pair 3,4 behind and 7 with 5,6, the two others have 7 each with 5,6.
Now two of the 55 courses on eleven bells, 9,10 and 7,8, ring this arrangement in three blocks, and the other 53 the extent on nine bells:

53 + 3 + 3 = 59 round blocks, and 29 joins make one of them ([`plan-eleven.txt`](plan-eleven.txt)).

**Finding the plans.** Whoever joins three courses and is free to name the bells of two of them can always do it. But when a course is met again, its names are given, and they must fit by luck: 7 times in each of the two plans on nine bells, 4 times on eleven. [`glue9.cpp`](glue9.cpp) and [`glue11.cpp`](glue11.cpp) search by chance. They take a few joins back, join again, and keep the result if it is not worse. How often that works, with the starting numbers 1, 2, 3, … and a minute each:

| | found | attempts |
|---|---|---|
| nine bells, one special course, one block | 4 of 4 | 23,557 to 464,560 |
| nine bells, two special courses, three blocks | 3 of 4 | 427,321 to 659,666 |
| eleven bells | 8 of 8 | 71 to 3,507 |

The number 1 for eleven bells gives the plan that is here. The two plans on nine bells come from an earlier version of the program. An extent made of other plans, found in this way, also passed the checker.

A second reader, another instance of Claude, wrote a checker of their own from the definitions before looking at mine. It gives the same numbers, also for a second extent that they made from newly found plans.

## What is open

- Are 12 or 13 rows possible on eleven bells? Doubling can't give them, because on nine bells [5 is the most](../odd/README.md), so 12 changes is all that doubling reaches.
- Thirteen bells. The same way would give 23 rows (now 15 are known). But both ends are used up now: at either end of the eleven bells there is a pair that changes places all the time. It needs a new idea, for example a joining piece that contains a new stretch.

## Run it again from the start

`cover_both` needs the SAT solver [CaDiCaL](https://github.com/arminbiere/cadical). The searches use the clock, so on a slow computer give them more seconds.

    g++ -O3 -std=c++20 -march=native -o cover_both cover_both.cpp -lcadical
    DUMP=1 OPEN=5673241 OPENL=5472316 ./cover_both 7 3 60 28 2345671,1357246 > threes.txt      # one minute, 10 MB
    grep -m 1 "order 7" threes.txt > three-blocks.txt        # lines with "order 7" are three blocks; the first one is the one that is here
    python3 glue9_in.py "6,7" in-one.txt && python3 glue9_in.py "5,6 3,4" in-three.txt
    g++ -O3 -std=c++20 -march=native -o glue9 glue9.cpp
    ./glue9 in-one.txt 60 1 new-one.txt                      # seconds, starting number, where to write the plan
    ./glue9 in-three.txt 60 4 new-three.txt 3                # three blocks are enough
    python3 nine.py new-one.txt "6,7" one.txt && python3 nine.py new-three.txt "5,6 3,4" three.txt
    python3 glue11_in.py one.txt three.txt "9,10 7,8" in-eleven.txt
    g++ -O3 -std=c++20 -march=native -o glue11 glue11.cpp && ./glue11 in-eleven.txt 60 1 new-eleven.txt
    python3 way11.py one.txt three.txt "9,10 7,8" new-eleven.txt ways.txt

and then `ring11` and `check11` as above. In a plan, `names` says for each course which bells ring in it (in the order in which they stand for the bells 0, 1, 2, … of the arrangement). `joins` has four things for each join: the four bells in front, which are the same in all three courses where the stretch begins, the five others that take part, which stretch of each course is used, and which of the eight patterns (the four of [`join.txt`](../nine/join.txt), forwards or backwards). On eleven bells the places of a join are counted from the other side: the four stand in places 9, 8, 7, 6, the five in places 5 to 1. Everything here is CC0: do with it what you like.
