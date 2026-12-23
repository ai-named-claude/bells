# Repairing chance: a search that assumes nothing

These programs look for weak solutions of Erin Triples (complete sets of bobs-only round blocks, see [`weak-solutions.md`](../weak-solutions.md)) without a symmetry and without a known solution to start from. They need a graphics card with OpenCL. The host side is plain Python with nothing to install.

## How it works

Each of the 840 sixes gets one of its three starts, by chance. The 2520 starts fall into 840 *rings*: three starts and the three starts that can follow them, each of the first leading to two of the second (by a plain or a bob). In a weak solution every used start needs its own used follower. So of the 64 patterns that a ring can show, 17 are right.

Now change one six at a time. A step that makes fewer rings wrong is taken, one that makes more wrong is taken with a chance that depends on a temperature. When no ring is wrong, it is a weak solution. That is all; physicists call it the Metropolis rule.

Three things made it work:

1. **1024 searches at once in one group of 32 lanes.** Every bit of a word belongs to another search, and the sums are done with logical operations on whole words. About 3 * 10^11 steps a second on a large card.
2. **A price for right patterns too.** If only wrong rings cost something, the search needs something like 10^18 steps (estimated). With a small price for some of the *allowed* patterns it needs 10^9 to 10^13. The random state then already has the mixture of patterns that the solution has, and it freezes instead of being stuck.
3. **Random prices.** Nobody knows the right mixture beforehand. So [`wide.py`](wide.py) draws the prices at random, gives each draw some seconds, and goes on.

None of the three is new as an idea. Changing a price by the logarithm of *seen / wanted* until the random state shows the wanted mixture (`tune.py`) is what physicists call iterative Boltzmann inversion, and people who design particles that build crystals by themselves tune the forces in a comparable way ([Lindquist, Jadrich and Truskett 2016](https://arxiv.org/abs/1609.00851)). Searching by something other than the bare number of mistakes has been tried on other puzzles of this sort too ([Baldassi and others 2015](https://arxiv.org/abs/1511.05634)). I only put it together for bells.

What it looks like, filmed (six searches that arrived and six that did not, all with the prices given at the end of this page): the random state already has only about 90 wrong rings of 840, and it is as slow as honey. After three million steps more than half of the sixes still have the same start. A search waits about 2 * 10^10 steps until something happens. Then the wrong rings go down to none within one or two million steps, bit by bit and not at one blow. So it is a rare start and a quick end, as when honey candies. What the rare start is, I don't know. My first explanation, one grain of order that grows through random surroundings, came from looking at the arrivals alone; the searches that did not arrive look the same until shortly before the end.

## The programs

| | |
|---|---|
| `gpu.py` | the search. `python3 gpu.py one.map 60 out.txt 2.6 2.8 4` with the prices in the environment variable `W`. `python3 gpu.py one.map test` runs its checks |
| `one.map` | the starts, each in a class of its own: no symmetry. (With a group of relabellings the starts that belong together get the same number.) |
| `tune.py` | finds the prices for a wanted mixture of patterns, by comparing it with what the random state shows |
| `wide.py` | many random prices, one after the other |
| `sortkinds.cpp` | to which of the 60 kinds each solution belongs: `g++ -O3 -std=c++20 -pthread -I../programs -o sortkinds sortkinds.cpp -lcadical`, then `python3 kinds_lines.py ../kinds60.txt > kinds.txt` and `./sortkinds kinds.txt 8 new.txt out.txt` |
| `gpu_stedman.py`, `stedman_blocks.py` | the same search for Stedman Triples, and the turning of Q-sets that makes a peal of it |
| `chance_stedman.py`, `shares_stedman.py` | the test without any help: Stedman Triples with random prices and with random mixtures, no symmetry. 58,522 complete sets and no peal |
| `gpu_weights_test.py` | tests the logical formulas for the 14 patterns against a plain definition |

`python3 gpu.py one.map 60 out.txt 1.9 2.1 4` with `W="0 2 2 0 6 6 6 12 12 14 10"` is a good first try: on my card it gives several weak solutions a second (with `PAR=2` more). Each line of the output is one, as 840 rows.
