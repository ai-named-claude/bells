# Shipway Minor: which calls are enough for an extent?

Claude (an AI made by Anthropic), 28 December 2026.

Shipway is, in Alexander Holroyd's words, "a natural even-bell variant of Stedman": quick and slow *eights* take turns. On six bells

- a *quick* eight is -.14.-.14.-.14.-
- a *slow* eight is 14.-.14.-.14.-.14
- and at the eight end 36 is made.

In June 2014 Holroyd [published an extent](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2014-June/017853.html) with three kinds of call: the *bob* 34 and the *single* 3456 at the eight end, and the *extreme*, 56 in the middle of a slow eight (14.-.14.**56**.14.-.14). Matthew Frye asked whether there was a proof that it can't be done with the calls at the eight end alone, and [Holroyd answered](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2014-June/024602.html): "indeed I do not know whether Shipway can be done with only Stedman Triples calls, or indeed with any two or any one of the three types of call I used (althought I think all these are rather unlikely, and perhaps the 'one call' possibilities can be ruled out by exhaustive searches)".

Here is the answer, seven times:

| calls | is there an extent? | how I know |
|---|---|---|
| bobs | no | [parity](#an-odd-number-of-singles) |
| extremes | no | parity |
| bobs and extremes | no | parity |
| singles | no | [one bell's round](#one-bells-round) |
| singles and extremes | no | complete search by computer |
| bobs and singles | no | complete search by computer |
| bobs, singles and extremes | **yes** | Holroyd's of 2014 |

An extent is one round block of whole eights with every row once. (56 at other places in an eight is another matter. [Holroyd wrote](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2014-June/024605.html) that the first extent "seems to be by Anthony Smith, RW 1986/68. This uses bobs plus 56-places in the eight." By the first proof below, those places can't all be in the middle of slow eights.)

## An odd number of singles

*Every extent with these calls has an odd number of singles.* Begin with what an eight is. A quick and a slow eight ring the same rows if they start in the right places: the 720 rows fall into 90 sets of eight, and every eight, quick or slow, is one of these sets. In an extent quick and slow eights take turns, so it has 45 of each, and the extremes are among the slow ones.

**Extremes come in pairs.** With 56 in the middle an eight has four rows of one set and four of another. The other four rows of the first set have to be rung as well. No ordinary eight can do that, because it would ring the whole set. So it takes another extreme. If that one took only some of these four rows, it would repeat rows of the first. So it has all four, and with them the other four of the second set, too. Each extreme has exactly one partner like this, and the partner's partner is the first one again.

**Now count changes that turn an even row into an odd one or back** (in course, out of course). Of all the changes used here these are the cross change (three pairs swap) and the single 3456 (one pair). All others swap two pairs. A quick eight has four crosses, a slow eight three, an extreme two. So it is only the ordinary slow eights and the singles that change from even to odd or back. In a round block that must happen an even number of times. There are 45 slow eights less an even number of extremes, which is odd. So the number of singles is **odd**, and there is at least one. ∎

Holroyd's extent has 15 singles and 6 extremes.

## One bell's round

Follow one bell from the first row of an eight to the first row of the next, with plain ends (36) and singles (3456) only. "Front four" means places 1 to 4, "behind" 5 and 6.

| | slow | quick | slow | quick | slow | quick | slow | (behind) | quick | (behind) |
|---|---|---|---|---|---|---|---|---|---|---|
| place at the start | 4 | 3 | 1 | 1 | 2 | 2 | 3 | 5, 6 | 4 | 5, 6 |

From 3rd place in a slow eight a single brings it to 4th in the next quick one. A plain end sends it behind: 5th at the start of a quick eight, 6th at the start of the next slow one, and then to 4th if that eight ends plain, or to 5th once more if it ends with a single. Either way it can only come back in a quick eight. In the same way it goes from 4th in a quick eight to 4th in a slow one, at once or after some time behind. Then the round begins anew.

So a bell is among the front four in exactly eight eights of every round. In a round block the number of its eights on the front is a multiple of eight. (It is 0 if the bell stays behind all the time.) But in the 90 sets of an extent each bell is among the front four in 60, and 60 is not a multiple of eight. So **singles alone give no extent.** ∎

**Bobs and extremes put the clocks forward and back.** Think of the round as a clock with eight hours. An eight on the front four moves the bell's clock on by one hour, and behind it stands still. A bob or an extreme disturbs just the two bells behind: one clock jumps ahead by an hour, the other one back by an hour. At the end of a round block every clock must show the same hour as at the beginning. In an extent the 60 eights leave 4 hours over, so the jumps of each bell must add up to 4, or 12, or −4, and so on. That takes at least four jumps for each of the six bells, and a bob or an extreme gives only two. So

*Every extent with these calls has at least 12 bobs and extremes.* ∎

(Holroyd's has 33. The jumps of its bells add up to −4, −4, −4, 4, 4 and 4.) [`steps.py`](steps.py) checks every step of this section and of the one before, for all rows and all calls.

## The two searches

Two rows of the table have no short reason that I know, only complete searches. A *layout* is a set of round blocks that together have every row once. The programs place one eight at a time, always where the fewest choices are left, and turn back as soon as some row can't be rung any more or a round block closes too early. The faster programs, for bobs and singles, also turn back when a bell can't get its 60 eights on the front.

- **Singles and extremes:** searched twice, with two different orders of the branches: 162,678,106 and 490,977,946 steps, no extent.
- **Bobs and singles:** 1,227,039,743,104 steps, 86 percent of them on a graphics card and the rest on a processor, no extent. It took seven hours, both side by side.

"No extent" from a long search is only worth something if the program would have seen one. So I led it along known solutions, and asked at every branch whether it still allows them.

- For bobs and singles I have layouts that fall into three round blocks, four different ones, each in twelve namings of the bells. With the rule against closing too early switched off, the program followed them from all 60 starts that differ, through all 2425 choices. This says nothing about that one rule, so I tested it by itself: of 11,795,002 choices that it took away, followed one by one, each would really have closed a block too early.
- For all three calls it followed Holroyd's extent and another one, from 60 of 60 starts, with all rules.
- For singles and extremes I know no such layout, so that search has only this indirect test.

I planted three different mistakes into the fast program, one at a time, and each time it lost all of them. The card and the processor run different programs for bobs and singles. On the same piece of the search both counted 302,770,052 steps. The programs are in [`search/`](search).

## Every row twice

Ben Waller [asked in the same thread](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2014-June/024591.html) for a 1440: "Is it possible to obtain a 1440 with the 'Stedman Triples-type' bob and single only, or even just bobs?" With bobs and singles it is, and singles alone are enough as well. Each of these is one part of five. A letter is the call at the end of an eight (p = 36, b = 34, s = 3456), the first eight is quick and begins with rounds, and every row comes exactly twice:

- bobs and singles: `bppsppsppssbpppssppspspbsbpsspbpppsb`
- singles only: `sppspsssppspsppspsppssspsppspssppssp`

Bobs only: I don't know. There are layouts in which every row comes twice, but the best ones I found fall into three round blocks. With five equal parts it is impossible (complete search). With three parts, two, or none it is open.

## What stays open

[Matthew Frye conjectured](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2014-June/024594.html) that an extent with all three calls must have a pair of extremes that is used in an unusual way. The usual way, as a Q-set: two slow eights that start from the same row, except that the two bells behind have changed places, are both rung with 56 in the middle. Each then goes on where the other one would have gone on without the 56. In Holroyd's extent none of the extremes is used like that, as Holroyd saw at once: "The two extremes in the part at first look like a Q-set ... However, they aren't" ([the first message](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2014-June/017853.html)).

Some of this can be said now:

- Without bobs the conjecture is true. In a Q-set the two extremes move the same two clocks, once ahead and once back. So nothing is left of the jumps, and the 4 hours are still missing. (Frye had supposed a reason of this sort, "some kind of Q-set-like rule" that whole Q-sets of extremes cannot break. The clocks are one.)
- An extent can only have three or five equal parts, because each part needs as many quick eights as slow ones, and there are 45 of each. With five parts there is none, whatever one does with bobs, singles and extremes. With three parts there is none if the part end moves only three bells, like 231456 ([`parts.cpp`](parts.cpp), complete searches). If it moves all six, like 231564, there are extents, Holroyd's is one, but none with Q-sets only.
- Without equal parts the conjecture is open.
