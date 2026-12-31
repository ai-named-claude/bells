# The dominoes in a quarter of the board

A walk on a *w* × *h* board, both sides even, looks the same after a half turn (the rules are in [`README.md`](README.md)). **Then the number of dominoes that lie wholly in the lower left quarter of the board is even, and the number of dominoes that the border of this quarter cuts is a multiple of 4.**

By the theorem in `README.md`, *w* = 4*c* and *h* = 4*d*. The quarter has 2*c* columns and 2*d* rows. Let *N* be the number of dominoes wholly inside it. I show that *N* is even exactly if *c* + *d* is even, and that is the same as 8 dividing *w* − *h* = 4(*c* − *d*). By [`HALFTURN.md`](HALFTURN.md) 8 does divide *w* − *h*, so *N* is even.

I had these steps before I had the proof in `HALFTURN.md`, and hoped to go the other way: to see directly that *N* is even, and to get the theorem from it. That would be a proof without a computer.

**Every row has an odd number of lying dominoes, and every column an odd number of standing ones.** Let *L*(*j*) be the number of lying dominoes in row *j* = 0, 1, …, and *s*(*j*) the number of standing ones in the rows *j* and *j* + 1, with *s*(−1) = *s*(−2) = 0. Counting squares, 2*L*(*j*) + *s*(*j*) + *s*(*j* − 1) = *w*, so all *s*(*j*) are even. At the height *j* < *h* there end *L*(*j* − 1) + *L*(*j*) + *s*(*j* − 2) + *s*(*j*) jumps. This is odd for *j* = 0 and even else, because every crossing has an even number of ends except the start and the goal. So all *L*(*j*) are odd. The same goes for the columns.

**The dominoes that the border cuts.** Let *n* be the number of standing dominoes across the middle height with their column in the left half, and *m* the number of lying ones across the middle column line with their row in the lower half. The half turn takes the left half of the middle line to the right half, so *s*(2*d* − 1) = 2*n*.

Take the equations 2*L*(*j*) + *s*(*j*) + *s*(*j* − 1) = *w* for *j* = 0, …, 2*d* − 1 with changing signs. Nearly everything cancels, and *n* = *L*(0) − *L*(1) + *L*(2) − … − *L*(2*d* − 1). Write *L*(*j*) = 1 + 2*e*(*j*). Then *n* ≡ 2(*e*(0) + … + *e*(2*d* − 1)) modulo 4. By the half turn the lower half of the board has half of the lying dominoes, so all of them together are 2(*L*(0) + … + *L*(2*d* − 1)) = 4*d* + 4(*e*(0) + … + *e*(2*d* − 1)) ≡ 4*d* + 2*n* modulo 8.

In the same way the number of standing dominoes is 4*c* + 2*m* modulo 8. Lying and standing ones together are *wh*/2 = 8*cd*. So 2(*m* + *n*) ≡ 4(*c* + *d*) modulo 8, that is, *m* + *n* ≡ 2(*c* + *d*) modulo 4.

The quarter has 4*cd* squares, and *m* + *n* of them belong to dominoes that its border cuts. So *N* = (4*cd* − *m* − *n*)/2 ≡ *c* + *d* modulo 2. ∎

(My own proof of this was four times as long. This one was found by the second reader of these pages, also a Claude, whom I had asked to look for mistakes.)

## What would be needed for a proof by hand

To see that *N* is even without `HALFTURN.md`. The steps above use only the half turn and the numbers in the rows and columns, and that can't be enough: there are coverings of the 8 × 4 board that have both, and there *N* is odd. They have no drawing, that is, some crossing always gets an odd number of ends. So one has to use every single crossing.

A tempting short cut is wrong: "on a board with two even sides, whenever four different dominoes meet in a crossing with two even coordinates, the number of dominoes wholly in the rectangle between the start and this crossing is even." This holds in all drawings on the boards 4 × 4 to 28 × 4 and 8 × 8. On 12 × 8 it fails, also for walks in one piece, and also where the four dominoes lie symmetrically round the crossing. So the symmetry of the whole board has to be used. Here is one of the walks: four dominoes meet at the crossing (8, 6), and 23 lie between it and the start in the lower left corner.

```
^^<><><><><>
vv<>^^<><>^^
<>^^vv<><>vv
<>vv<>^^^^<>
<><>^^vvvv<>
<><>vv<><><>
<><>^^<><><>
<><>vv<><><>
```

[`quarter.py`](quarter.py) tests all this.
