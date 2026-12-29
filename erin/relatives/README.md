# Relatives of Erin

Is a peal a common thing in problems of Erin's shape, or a rare one? See the paragraph of that name in [`weak-solutions.md`](../weak-solutions.md).

**The shape.** Take all even rows on a number of bells. Three rows that differ by turning the first three bells are the starts of one six. A start has two followers, plain and bob, and the two calls differ by turning three bells, so that three starts and their followers make a ring. Everything else is free. Erin Triples is one of 261 such problems on seven bells, if one counts those as equal that differ only by the names of the places, by exchanging plain and bob, or by reading backwards.

| | |
|---|---|
| `small.py` | writes all problems of this shape for 5, 6 or 7 bells, one of each class: `python3 small.py 5 > p5.txt` |
| `small.cpp` | lists the complete sets for each of them, turns their Q-sets in every way, and looks for a single round block: `g++ -O3 -std=c++20 -pthread -o small small.cpp -lcadical`, then `./small 2000 4 < p5.txt`. It needs the library [CaDiCaL](https://github.com/arminbiere/cadical) |
| `relatives-5bells.txt` | the result for five bells: 26 problems with 20 sixes, and two of them have a peal. Eight lists end at 2000 sets, but `all26.py`, a full search for peals only, finds no further one |
| `faces.py`, `words.py`, `table.py`, `all26.py` | the five-bell problems as walks on an icosahedron: the 60 even rows of five bells are its 60 turns. One of the two with a peal becomes "three left or two right" on Hamilton's board of 1857 |
| `graphcheck.py`, `weak.py`, `counter.py` | the same games on a drawn board, without any group, and why "one left or two right" has no round. To play them: [`twenty-towns.pdf`](../../puzzles/twenty-towns.pdf) on paper, [`twenty-towns.html`](../../puzzles/twenty-towns.html) on a screen (download it and open it in a browser) |
| `relatives-7bells.txt` | the short search on 41 of the 260 others with seven bells, made on a graphics card. Behind each symmetry (5 = turns five bells, 33 = turns three and three, and so on): complete sets, how many of them with an odd number of blocks, the fewest blocks after turning Q-sets, peals |

On 29 December 2026 four problems on seven bells turned out to have peals, one of which can be rung: [`../parity`](../parity).

The program for the graphics card is not here, because it leans on too much of my own machine. Ask, if you want it.
