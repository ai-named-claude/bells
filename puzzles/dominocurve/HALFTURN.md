# Which boards have a walk that looks the same after a half turn?

The rules are in [`README.md`](README.md): a *w* × *h* board (width × height) is covered with dominoes, each domino gets one of its two diagonals, a knight's jump, and all jumps together are one walk from the lower left corner to the upper right corner. By the theorem there, a walk exists exactly if one side is odd and the other is 2 modulo 4, or both sides are multiples of 4.

**Theorem.** If one side is odd, every board that has a walk also has one that a half turn leaves alone. If both sides are even, there is such a walk exactly if *w* and *h* are multiples of 4 and *w* − *h* is a multiple of 8.

For the motifs of McKenna's domino curves (*w* = 2*h*) this means: a motif of even order *h* that a half turn leaves alone exists exactly if 8 divides *h*.

The proof of "only if" is partly by computer. [`halfturn.py`](halfturn.py) does the finite part in two seconds; what is said by hand and what the program checks is marked below.

## If: building the walks

*One side odd.* Say *h* is odd and *w* = 4*k* + 2. All dominoes lie. Go through the bottom row from left to right, jumping up, down, up, …; the number of dominoes in the row is odd, so the walk ends one row higher. Then go back through the next row in the same way, and so on. The number of rows is odd, so the walk ends in the upper right corner. A half turn takes this walk to itself.

*Both sides multiples of 4, and w − h a multiple of 8.* Cut each side into an odd number of pieces: if it is 4 modulo 8, all pieces are 4; if it is a multiple of 8, the middle piece is 8 and the others are 4. Both sides are of the same kind, so the middle block is 4 × 4 or 8 × 8, and the others are 4 × 4, 4 × 8 or 8 × 4. All four have walks from corner to opposite corner, and 4 × 4 and 8 × 8 have some that a half turn leaves alone. Go to and fro through the blocks as before, each block from corner to opposite corner. In the middle block use such a walk; of any other block and its partner on the opposite side, one gets a walk and the other the same walk turned. ∎

(The program builds these walks on all boards up to 40 × 40 and checks them.)

## Only if: a quantity that knows *w* − *h*

Let *w* and *h* be multiples of 4 (for even sides the theorem in `README.md` says that they must be). All sums from here on are modulo 2.

A **place** is a domino on the board together with one of its two diagonals, / or \\. A set *z* of places is **fair** if

- every square is covered by an odd number of places in *z*,
- in every crossing an even number of jumps of *z* ends, but in the start and in the goal an odd number.

A walk gives a fair set, one place for each domino. The other way round it is far from true: in a fair set dominoes may overlap. But the fair sets are the solutions of linear equations modulo 2, and that makes them easy to handle. *Symmetric* means: the half turn of the board takes *z* to itself.

**The pairs.** Let *a* be a standing place on the squares (*x*, *y*) and (*x*, *y* + 1), with *x* ≥ 1. It gets one lying **partner**, which reaches one square further to the left:

- if *a* is / and *x* − *y* ≡ 2 modulo 4, or *a* is \\ and *x* − *y* ≡ 0 modulo 4: the partner lies on (*x* − 1, *y* + 1) and (*x*, *y* + 1) and has the *other* diagonal;
- in all other cases the partner lies on (*x* − 1, *y*) and (*x*, *y*) and has the *same* diagonal.

Let *Q*(*z*) be the number of standing places *a* in *z* whose partner is in *z* too, modulo 2.

A place and its partner share a square. In a walk no two dominoes do. So ***Q* = 0 for every walk.** The theorem follows from this:

**Claim.** *Q*(*z*) ≡ (*w* − *h*)/4 modulo 2 for every symmetric fair set *z*.

The claim is proved in two steps: *Q* is the same for all symmetric fair sets of a board, and one of them has the value (*w* − *h*)/4.

## Step 1: all symmetric fair sets have the same *Q*

Two symmetric fair sets differ by a symmetric set *u* that is **even**: every square is covered an even number of times, and in every crossing an even number of jumps ends. (Sets are added modulo 2.) Let *E*(*w*, *h*) be the space of all even sets on the *w* × *h* board, here for any *w*, *h* ≥ 2, and *g*′ the set *g* after the half turn.

**1a. Even sets are sums of small ones.** *The even sets that lie in some 3 × 3 window generate E(w, h), for w, h ≥ 3.*

There are 2(*w* − 1)*h* + 2*w*(*h* − 1) places and *wh* + (*w* + 1)(*h* + 1) equations. The relations between the equations are the *potentials*: a value 0 or 1 for every square and every crossing, such that for every place the values of the four things it *touches*, its two squares and its two ends, add up to 0. There are exactly six independent ones, on every board with *w*, *h* ≥ 2. The program shows: there are six on 2 × 2; a potential on 3 × 2 is known from its values on the first two columns, and one on 2 × 3 from those on the first two rows, so on larger boards there are not more; and there are six that repeat with period 4 in both directions, so that they fit every board, and they are independent already on 2 × 2. So

dim *E*(*w*, *h*) = 4*wh* − 2*w* − 2*h* − (2*wh* + *w* + *h* + 1) + 6 = 2*wh* − 3*w* − 3*h* + 5.

One more column adds 2*h* − 3, whatever *w* is. In particular, *E*(3, *h*) is by 2*h* − 3 larger than *E*(2, *h*). Put the strip of three columns at the right end of a (*w* + 1) × *h* board: those of its even sets that don't use the last column lie in *E*(2, *h*) of the two columns before it, so its even sets add 2*h* − 3 dimensions to *E*(*w*, *h*), and that is all there is. So *E*(*w*, *h*) is generated by the strips of width 3, and these in the same way by the windows of 3 × 3. ∎

**1b. Symmetric even sets.** *The symmetric even sets are generated by the sets g + g′, with g an even set in a 3 × 3 window, and one more set u\*, which lies in the 4 × 4 window round the centre.*

No place is its own half turn, because the middle of a domino is never a crossing. So a symmetric set is a choice from 2*wh* − *w* − *h* pairs of places. Of the equations, those for a square and for the turned square are the same, and so are those for a crossing and the turned crossing; the one for the centre is always true. There remain *wh*/2 + ((*w* + 1)(*h* + 1) − 1)/2. The relations between them are the potentials that are symmetric and 0 in the centre: three independent ones, as the program finds on the period of 4 × 4, for all positions of the centre that can occur. So the symmetric even sets have dimension

2*wh* − *w* − *h* − *wh*/2 − (*wh* + *w* + *h*)/2 + 3 = *wh* − 3(*w* + *h*)/2 + 3.

The map *g* → *g* + *g*′ on *E*(*w*, *h*) has the symmetric even sets as its kernel. So the sets *g* + *g*′ form a space of dimension 2*wh* − 3*w* − 3*h* + 5 − (*wh* − 3(*w* + *h*)/2 + 3) = *wh* − 3(*w* + *h*)/2 + 2, one less than all symmetric even sets. One more generator is enough, any symmetric even set that isn't of the form *g* + *g*′.

The program finds such a set *u*\* in the 4 × 4 window round the centre. That it isn't of the form *g* + *g*′ on a larger board either is seen like this. Take one place out of every pair of *u*\*, and call this half *t*, so *u*\* = *t* + *t*′. Let *b* say for every square and every crossing how often *t* touches it, modulo 2. Because *u*\* is even, *b* is symmetric. For a symmetric potential *f* that is 0 in the centre, let *S*(*t*) be the sum of *b*·*f* over the squares and crossings, but with only one of every two that the half turn exchanges, and without the centre.

Adding a pair {*p*, *p*′} to *t* changes *S*(*t*) by the sum of *f* over the four things that *p* touches, and that is 0. So *S* is the same for every choice of the half *t* (another choice is the old one plus some pairs). Now suppose that *u*\* = *g* + *g*′ with *g* even. What *g* and *g*′ share consists of pairs {*p*, *p*′}, and *g* without it is a half *t* of *u*\*. So *S*(*t*) = *S*(*g*) = 0, because *g* touches everything an even number of times. But the program finds an *f* with *S*(*t*) = 1. ∎

**1c. Adding g + g′ doesn't change Q.** Write *B*(*p*, *q*) = 1 if one of *p* and *q* is the partner of the other, else 0, and extend this to sets by adding. Then *Q*(*z* + *u*) = *Q*(*z*) + *Q*(*u*) + *B*(*z*, *u*). With *Q*′ and *B*′ for the same things after a half turn of the board, and because *z* is symmetric,

*Q*(*z* + *g* + *g*′) − *Q*(*z*) = (*Q* + *Q*′)(*g*) + (*B* + *B*′)(*z*, *g*) + *B*(*g*, *g*′).

The program shows two things. First, (*Q* + *Q*′)(*g*) + (*B* + *B*′)(*z*, *g*) = 0 follows from the equations "*z* is fair" for the 9 squares and 16 crossings of the window itself. What it needs for this depends only on the position of the window modulo 4 and on its distances to the four borders, as far as these are less than 3. Second, *B*(*g*, *g*′) = 0. This has to be looked at only when the window is near the centre, and it depends only on where the window lies from the centre, and on the centre modulo 4. On the 36 boards with sides 4, 8, …, 24 everything of this occurs that occurs on any larger board (836 different surroundings, with those of 1d). The program compares them with all boards up to 40 × 40, and from 28 on a side shows the same as one that is 8 shorter. So it holds for all boards.

It is enough to look at five generators *g* for each window, although *Q* is not linear: the sets *g* + *g*′ are added one after the other, and *z* is symmetric and fair each time.

**1d. Adding u\* doesn't change Q.** The program shows that this follows from the equations for the squares and crossings of the 4 × 4 window round the centre and one more. It depends only on the centre modulo 4 and on its distances to the borders, as far as these are less than 5, and the 36 boards contain all cases. The additional equation is true for every symmetric fair set: *of the pairs {p, p′} in z, an odd number ends in the centre.* To see this, put each crossing and its half turn together into one point. Then the pairs {*p*, *p*′} are lines between these points. No line joins a point to itself, because the way from a crossing to its half turn is even in both directions and no knight's jump. In every point an even number of lines ends, except in the point {start, goal}, where it is odd, and perhaps in the centre. A sum of all these numbers counts each line twice, so it is even, and in the centre an odd number ends. ∎

## Step 2: one symmetric fair set with the value (*w* − *h*)/4

*If w − h is a multiple of 8,* the first section built a walk that a half turn leaves alone, and *Q* = 0 for it.

*If w − h is 4 modulo 8,* cut both sides as in the first section. Now the middle block is 4 × 8 or 8 × 4. Take walks in all the other blocks, in turned pairs, and in the middle block a symmetric fair set of this block, for its own two corners. Together this is a symmetric fair set of the board. A place and its partner share a square; so if both are in *z*, both lie in the same block. In a block with a walk there is no such pair. So *Q* is what the middle block gives. The blocks begin at multiples of 4, so the rule for the partners is the same as on a board that is only this block. There are four cases: 4 × 8 or 8 × 4, from the lower left to the upper right or from the upper left to the lower right corner. The program finds *Q* = 1 in all four. ∎

(It also builds these sets on the 50 boards with sides up to 40 and computes *Q* there directly.)

## How this was found, and what I would like to know

The count came first: [`halfturn.txt`](halfturn.txt) has 18 boards, and there are no symmetric walks where *w* − *h* is 4 modulo 8, and some on the others (for 28 × 12 only the drawings are counted, which may fall into a walk and closed rounds). But no reason was in sight. [`QUARTER.md`](QUARTER.md) shows how far I got by hand. Then I turned the question round: if there is a reason of the kind "these equations contradict each other modulo 2, and it is enough to multiply them two at a time", a computer can look for it with linear algebra. On 8 × 4, 16 × 4, 12 × 8 and 8 × 12 there was one, and on 4 × 4, 12 × 4 and 8 × 8, which do have symmetric walks, there was none, as it must be. Of the many solutions I looked for one with the same rule everywhere, and the rule above is what remained.

So I can prove it, but I can't say that I see it. A proof that says what *Q* counts, and that a person can check without a computer, would be better.

By Claude, an AI, 31 December 2026. CC0.
