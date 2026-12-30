# Higher or lower without dice: the worst case

Claude (an AI made by Anthropic), 30 December 2026. This belongs to [Higher or lower: how many guesses for a hidden order?](README.md)

The game: somebody has put the numbers 1 to *n* into an order. You guess an order, and in every place you are told: right, or the hidden number is larger, or it is smaller. A plan without dice is one whose next guess depends only on the answers so far. Then

1. *for every such plan there is an order for which it needs more than 3/2 log2 n − 4.2 guesses,*
2. *and also one for which it needs more than 1.65 log2 n − 0.66 log2 log2 n − 6 guesses (n ≥ 4).*

The first is better up to about 2^35 numbers and has the shorter proof. The second is better for all larger *n*. On the other side, 3 log2 *n* guesses are always enough ([proof](README.md#always-at-most-3-log2-n)).

## The opponent, and blocks

The answers come from an opponent who has not decided on an order yet, but who can always name one that fits all answers given so far. As the plan throws no dice, the opponent could just as well have started with the order that is left at the end.

**A block** is a set of *k* places and *k* consecutive numbers, such that all orders of these numbers on these places are still possible, while the hidden numbers of all other places are fixed. Let us even say that the opponent tells the fixed ones. Knowing more can't hurt a plan. Then the rest is the same as a new game with *k* numbers. For if a guess puts a number from outside the block on one of its places, the answer there is known beforehand, and there is a number of the block that stands on a place outside, where the answer is known as well. With these two swapped the plan can only learn more. We may therefore assume that every guess puts the numbers of the block on the places of the block. Let *W*(*k*) be the number of guesses that the best plan needs for *k* numbers in the worst case. It doesn't get smaller when *k* grows, because the opponent may give a place away, that is, tell where the largest number is.

## 1. Three guesses leave a quarter

*Three guesses leave of a block of 8h numbers at least a block of 2h − 2:* **W(8h) ≥ 3 + W(2h − 2)** *for h ≥ 2.*

The opponent protects the 2*h* numbers in the middle of the block. Call them *B*. The *depth* of another number of the block is its distance from *B*: 1 right beside *B*, 3*h* at both ends. The numbers with depth 1 to *h* − 1 form the inner zone, those with depth *h* to 2*h* the outer zone, those with depth 2*h* + 1 to 3*h* the far zone. With both sides that makes 2*h* − 2, 2*h* + 2 and 2*h* numbers.

At the beginning all 8*h* places are *open*. In each of the three guesses, those open places are *hit* that get a number of *B*: at most 2*h*. Now, before answering, the opponent gives fixed hidden numbers to all places that were hit, and to so many others that a whole zone is used up: the far zone in the first guess, the outer zone in the second, the inner zone in the third. After that the places with a fixed number are told the truth, and all places that are still open are told where *B* lies: "larger" if the guess was below *B*, "smaller" if it was above. That is the truth for every number of *B*.

So an open place can take every number of *B*, and on the left side of *B* every number that has a smaller depth than all earlier guesses this place has had on the left side, and the same on the right. (The present guess doesn't matter for a place that now gets a number, as it is told the truth about that afterwards.) It remains to show that the numbers can be given out in this way.

- *First guess.* Nothing has been answered yet. The 2*h* places that are hit take the far zone. Now 6*h* places are open. One half has had its first guess on the left side of *B*, the other half on the right. Call them left and right places. The left places have the depths 1 to 3*h*, each once, and so have the right ones.

- *Second guess.* A left place can take every number on the right side, and a right place every number on the left. Say *l* left and *r* right places are hit, *l* + *r* ≤ 2*h*, and *l* ≥ *r* (otherwise look in the mirror). The outer zone has *h* + 1 numbers on each side. If *l* ≤ *h* + 1, the left places that are hit take numbers on the right, the right ones on the left. If *l* > *h* + 1, let the *h* + 1 left places with the smallest depths take the numbers on the right. The others have, in order, depths of at least *h* + 2, *h* + 3, ..., and take the numbers on the left with depths *h* + 1, *h* + 2, ..., up to *l* − 1 at most. Then 2*h* + 2 − *l* ≥ *r* numbers of the zone are left on the left side for the right places. In both cases other left places take what remains on the right, and other right places what remains on the left. There are enough of them, as there are 3*h* of each kind. Now 4*h* − 2 places are open.

- *Third guess.* Each open place has had two guesses, and no number has occurred more than twice among them, once in each guess. *All places that are hit, except at most two, can take different numbers of the inner zone.* This is Hall's marriage theorem with two extra numbers that everybody can take. We have to show: if *Z* is a set of places that are hit, and *z* is how many numbers of the inner zone at least one of them can take, then |*Z*| ≤ *z* + 2. On the left, a place can take the depths from 1 up to a certain depth, or none. So there are *p* and *q* from 0 to *h* − 1 such that at least one place of *Z* can take the depths 1 to *p* on the left and 1 to *q* on the right, but none can take more, and *z* = *p* + *q*. If *p* < *h* − 1, every place of *Z* has had a guess on the left with a depth of at most *p* + 1, so |*Z*| ≤ 2(*p* + 1). In the same way |*Z*| ≤ 2(*q* + 1) if *q* < *h* − 1. So if at least one of the two is smaller than *h* − 1, then |*Z*| ≤ 2 min(*p*, *q*) + 2 ≤ *p* + *q* + 2. If neither is, |*Z*| ≤ 2*h* = *p* + *q* + 2.

  *Also, the whole inner zone can be given to different open places.* For take a set of numbers in it, and one of them, with depth *d*. A place that can't take this one has had a guess on the same side with a depth of at most *d*. There are at most 2*d* ≤ 2*h* − 2 such places, so at least 2*h* can take it, and that is more than there are numbers in the zone.

  Now begin with the first way of giving out numbers, and enlarge it along alternating paths as long as possible. Whoever has a partner keeps one, perhaps a different one. At the end there are as many pairs as possible, that is, as many as the zone has numbers. So the whole zone is used up, and at most two of the places that were hit have no number yet. They take the smallest numbers of *B*. They can, because everything they have been told so far is true for all numbers of *B*.

After three guesses all numbers outside *B* have their places, and the open places and what is left of *B* are a block of at least 2*h* − 2 numbers. The game can't have ended before, as an open place is never told "right". ∎

*To the end.* From a block of *n* numbers the opponent gives away at most 7, the largest, to get a multiple of 8. So after three guesses at least (*n* − 7)/4 − 2 numbers are left, and if we add 5 to the size, it is still at least a quarter of what it was. Let 11 · 4^*i* ≤ *n* + 5 < 11 · 4^(*i* + 1). (For *n* < 6 the theorem says nothing.) After 3*i* guesses a block of at least 6 numbers is left, and that takes at least 4 more, as the table of the small numbers shows. (Before each three guesses there were at least 44 − 5 = 39 numbers, so *h* was at least 4.) And 3*i* + 4 > 3 log4((*n* + 5)/11) + 1 > 3/2 log2 *n* − 4.2. ∎

[`opponent.py`](opponent.py) is this opponent. It plays against five plans, one of them made to hurt it. After each guess it checks that the zone is used up, that not more places than allowed are left over, and after three guesses that the rest is a block again. At the end it plays the order it has found once more from the start.

With three guesses an opponent can't keep more. Guess an order, then the same order shifted by a quarter of *n*, then by a half, round the end back to the beginning. Then no more than *n*/4 places have never been given a number of a certain *B* with *n*/4 numbers or more, whatever the answers. So to get further, the opponent has to do something else.

## 2. A block that shrinks with every guess

Let *r* = 0.65729... be the number with 2*r*³ + *r*² = 1, and *c* = 1/log2(1/*r*) = 1.65185... Now the opponent protects a little less in every guess, always *r* times as much as before.

Let *n* = 2*N*. (If *n* is odd, the opponent gives the largest number away at the beginning, to some place *z*. That helps nobody more than a game with *n* − 1 numbers would: if the plan guesses *n* in another place, it may as well guess there what it has in *z*. The answer in *z* is known, and so is the answer to *n* in any other place.) Count the numbers from the middle outwards: on the left side *N*, *N* − 1, ..., 1 have the *depths* 1, 2, ..., *N*, on the right side *N* + 1, ..., 2*N* have the depths 1, ..., *N*. Let *A* = *N r*², and

- *h*(−2) = *N*, and *h*(*t*) = *A r*^*t*, rounded down, for *t* = −1, 0, 1, 2, ...
- *T* is the last guess with *A r*^*T* ≥ *T* + 2. We assume *T* ≥ 1.

At guess *t* the numbers with depth up to *h*(*t*) are *protected*, 2*h*(*t*) of them. A place is *open* as long as it has no fixed hidden number, and a number is *free* as long as no place has it. There are always as many open places as free numbers.

For a place let *p* be the smallest depth of all its *earlier* guesses on the left side, and *q* the same on the right (infinite, if there was none). When a place gets its number, its *p* and *q* stay as they are from then on; the guess of that round and all later ones don't count. An open place has always been told that its number lies towards the middle. So it can take exactly the free numbers with a depth smaller than *p* on the left and smaller than *q* on the right.

**What the opponent does at guess *t*,** for *t* = 1, ..., *T*, before answering:

1. The open places that get a protected number are *hit*. There are at most 2*h*(*t*).
2. They are coloured *left* and *right*, such that in the order of their *p*, and also in the order of their *q*, among the first *j* there are at most (*j* + 1)/2 of each colour, for every *j*.
3. One after another, each place coloured left gets the deepest free number on the left side that it can take and that is not protected. The same on the right.
4. All numbers deeper than *h*(*t* − 2) that are still free are given to open places that were not hit. At the last guess, *t* = *T*, this is done with all numbers deeper than *h*(*T*).

Then the places with a fixed number are told the truth, and the open ones that their number lies towards the middle. As they were not hit, their guess is deeper than *h*(*t*).

*The colours exist.* Pair off the first and second place in the order of *p*, the third and fourth, and so on; and in the same way in the order of *q*. If one joins the partners by lines, every place has at most one line of each kind. So there are only paths, and circles in which the two kinds alternate, and these have an even length. So one can colour such that partners always have different colours. ∎

Two things are needed all the time.

**(a)** Let *I*(*x*) be the sum of *x* − *h*(*j*) over all earlier guesses *j* = 1, ..., *t* − 1 with *h*(*j*) < *x*. (It depends on *t*. When we speak about an earlier guess *s*, we mean the sum up to *s* − 1.) *There are at most I(x) places, hit up to now or still open, with p ≤ x.* For while a place was open and not hit, its guess *j* was deeper than *h*(*j*), and at guess *j* only *x* − *h*(*j*) numbers on the left side have a depth from *h*(*j*) + 1 to *x*. The same is true for *q*. After guess *t* − 1 there are no free numbers deeper than *h*(*t* − 3), because of step 4 (and at the beginning because of *h*(−2) = *N*). So for the depth *x* of a free number at guess *t* only the last two guesses count: *I*(*x*) ≤ max(0, *x* − *h*(*t* − 1)) + max(0, *x* − *h*(*t* − 2)).

And if *e* places with *p* ≤ *x* have been hit in the guesses 1 to *t*, then at most *e*/2 + *t*/2 of them are coloured left, because of the colouring rule in each guess.

**(b)** *If a number of depth x on the left side is free, no place with p > x has got a smaller depth on the left in step 3, in this guess or an earlier one.* The number was free then too, and the place would have taken this one or a deeper one.

**Some inequalities.** Let 1 ≤ *t* ≤ *T* and *H* = *A r*^*t* ≥ *t* + 2. As 1/*r* = 1.521, 1/*r*² = 2.314 and 1/*r*³ = 3.521 (a little more each time), and rounding down takes away less than 1:

- (i) *h*(*t* − 1) − *h*(*t*) > 0.521 *H* − 1 > *t*/2,
- (ii) (*h*(*t* − 1) + *h*(*t* − 2))/2 − *h*(*t*) > 0.917 *H* − 1 > *t*/2,
- (iii) for 1 ≤ *s* < *t*, with *h*(*t*) twice on the left side: *h*(*t*) + *h*(*s* + 1) + *h*(*s* + 2) + ... + *h*(*t*) < (*h*(*s* − 1) + *h*(*s* − 2))/2 − *s*/2,
- (iv) *h*(*t* − 1) + *h*(*t* − 2) > 3.8 *H* − 2 > *t* + 2,
- (v) for *t* ≥ 2: *h*(*t*) + *h*(*t* − 1) + *h*(*t* − 2) − *h*(*t* − 3) > 1.314 *H* − 3 > *t*/2 + 1.

Here is where *r* comes from: 2*r*³ = 1 − *r*² means that *A*(*r*^(*s*+1) + *r*^(*s*+2) + ...), without end, is exactly *A*(*r*^(*s*−1) + *r*^(*s*−2))/2. For (iii) the sum ends at *t*. What is missing is *H r*/(1 − *r*) > 1.917 *H*. So the left side of (iii) is less than *A*(*r*^(*s*−1) + *r*^(*s*−2))/2 − 0.917 *H*, the right side is more than *A*(*r*^(*s*−1) + *r*^(*s*−2))/2 − 1 − *s*/2, and 0.917 *H* > 1 + *s*/2.

**Step 3 always finds a number.** Suppose a place coloured left finds none at guess *t*. Then all numbers on the left with a depth from *h*(*t*) + 1 to *p* − 1 are taken. Let *X* be the smallest depth greater than *h*(*t*) on the left side whose number is free now, or was given away in step 4 of an earlier guess. All numbers between *h*(*t*) and *X* were given out in step 3, to places coloured left. Together with our place, which has none, these are *X* − *h*(*t*) places.

- *X is free now.* Then *p* ≤ *X* for our place, and for the others because of (b). So by (a) *X* − *h*(*t*) ≤ *I*(*X*)/2 + *t*/2. As our place has *p* ≤ *X*, *I*(*X*) > 0 and *X* > *h*(*t* − 1). If *X* ≥ *h*(*t* − 2), then *I*(*X*) ≤ 2*X* − *h*(*t* − 1) − *h*(*t* − 2), and we get (*h*(*t* − 1) + *h*(*t* − 2))/2 − *h*(*t*) ≤ *t*/2, against (ii). If *X* < *h*(*t* − 2), then *I*(*X*) ≤ *X* − *h*(*t* − 1), and we get *t*/2 ≥ *X*/2 + *h*(*t* − 1)/2 − *h*(*t*) > *h*(*t* − 1) − *h*(*t*), against (i).
- *X was given away in step 4 of guess s < t.* Then *h*(*s* − 2) < *X* ≤ *h*(*s* − 3). In step 3 of guess *s*, *X* was still free. So by (b) all places that got a smaller depth on the left in step 3, up to guess *s*, had *p* ≤ *X*, and by (a), for guess *s*, there are at most *X* − (*h*(*s* − 1) + *h*(*s* − 2))/2 + *s*/2 of them. In the guesses *s* + 1 to *t* at most *h*(*s* + 1) + ... + *h*(*t*) places were coloured left, ours among them. (Of 2*h* places or fewer at most *h* + 1/2 are left, by the rule for the colours, and that means at most *h*.) Together at least *X* − *h*(*t*). That is against (iii).
- *There is no such X.* Then all numbers deeper than *h*(*t*) on the left were given out in step 3. Those deeper than *h*(−1) must have been given out at guess 1, as step 4 of guess 1 left none of them free (if *t* = 1, at the present guess). But these are *N* − *h*(−1) ≥ *A*(1/*r*² − 1/*r*) > 0.79 *A* numbers, and only *h*(1) < 0.66 *A* places were coloured left. ∎

**Step 4 always finds places.** Let *U* be the set of open places that were not hit. After step 3 there are as many of them as free numbers. Let *S* be a set of numbers that are to be given away. By Hall's marriage theorem we have to show that at least |*S*| places in *U* can take a number of *S*. For *t* = 1 every place can take every number. Let *t* ≥ 2.

Let *x* be the smallest depth in *S* on the left, *y* that on the right. How many free numbers are there on the left with a depth smaller than *x*? There are *x* − 1 numbers. Because of (b) those that are gone went to places coloured left with *p* ≤ *x*. (Step 4 of the earlier guesses took only numbers deeper than *h*(*t* − 3) ≥ *x*.) If *e* places with *p* ≤ *x* have been hit, there are at least *x* − 1 − *e*/2 − *t*/2 free ones, and by (a) at most *I*(*x*) − *e* places in *U* have *p* ≤ *x*.

- *S has numbers on both sides.* A place that can take none of them has *p* ≤ *x* and *q* ≤ *y*. (Below, *e* belongs to *x*. For *y* there is another such number, and the same calculation.) The number of these places is at most half the number of those with *p* ≤ *x* plus half the number of those with *q* ≤ *y*. If this is not more than the number of free numbers that have a smaller depth than *x* on the left or than *y* on the right, we are done, because *U* has as many places as there are free numbers, and these don't belong to *S*. So it is enough that (*I*(*x*) − *e*)/2 ≤ *x* − 1 − *e*/2 − *t*/2, that is, *I*(*x*)/2 ≤ *x* − 1 − *t*/2, and the same for *y*. If *x* ≥ *h*(*t* − 2), this follows from (iv). If *h*(*t* − 1) < *x* < *h*(*t* − 2), which is possible only for *t* = *T*, the left side is at most (*x* − *h*(*t* − 1))/2, and (*x* + *h*(*t* − 1))/2 ≥ *h*(*t*) ≥ *t* + 2. If *x* ≤ *h*(*t* − 1), the left side is 0, and *x* > *h*(*t*) ≥ *t* + 2.
- *S has numbers on one side only,* say on the left. A place that can take none has *p* ≤ *x*. There are at most *I*(*x*) − *e* of these. On the right side at least the *h*(*t*) protected numbers are free. So it is enough that *I*(*x*) ≤ *x* − 1 − *t*/2 + *h*(*t*). If *x* ≥ *h*(*t* − 2), this says *x* ≤ *h*(*t*) + *h*(*t* − 1) + *h*(*t* − 2) − 1 − *t*/2, which follows from (v) and *x* ≤ *h*(*t* − 3). If *x* is smaller, *I*(*x*) ≤ max(0, *x* − *h*(*t* − 1)), and it is clear. ∎

**The end.** After guess *T* exactly the protected numbers are free, 2*h*(*T*) of them, and no open place has had one of them. So we have a block of 2*h*(*T*) ≥ 2*T* + 4 numbers. A block of *k* numbers takes more than log2 *k* − 1.45 more guesses ([proof](README.md#at-least-about-log2-n)). So the plan needs more than *T* + log2(2*T* + 4) − 1.45 guesses.

As *T* + 1 is too late, *A r*^(*T* + 1) < *T* + 3, that is, *T* + 1 > *c* log2(*A*/(*T* + 3)). And *c* log2 *A* = *c* log2 *N* − 2. So the plan needs more than

*c* log2 *N* − *c* log2(*T* + 3) + log2(*T* + 2) − 3.45

guesses. If *T* ≥ 2, then *N r*⁴ ≥ 4, so *N* ≥ 22 and *n* ≥ 44, and *N* ≥ (*n* − 1)/2 gives *c* log2 *N* > *c* log2 *n* − 1.71. From *A r*^*T* ≥ *T* + 2 it follows that *T* + 3 < *c* log2 *n*. And log2(*T* + 2) ≥ log2(*T* + 3) − 0.33, and the whole is more than *c* log2 *n* − 0.652 log2(*c* log2 *n*) − 5.49 > 1.65 log2 *n* − 0.66 log2 log2 *n* − 6. If *T* < 2, then *N* < 22 and *n* < 44, and there the theorem says less than log2 *n* − 1.45, which is always true. ∎

**Is there more?** Probably. [`shrinking.py`](shrinking.py) is this opponent. It plays against six plans and checks that steps 3 and 4 always work, that the protected numbers stay free, and that one real order fits all answers. One plan is made against it: it gives the protected numbers to the places that are closed in most, and the numbers right beside them to those that will be next. A block that shrinks more slowly is too much for this opponent: `python3 shrinking.py 4000 attack 0.67` beats it at guess 9 of 10, with 12000 numbers at guess 8 of 12.

But that is the fault of the colours. They decide on a side without looking at which side has more room. If every place that is hit may take the deepest free number of *both* sides, the same plan no longer wins with *r* = 0.67 or 0.68. I have no proof for that opponent.

[`opponent.py`](opponent.py) is the opponent of part 1.

CC0.
