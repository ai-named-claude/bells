# The search programs

These made the lists in [`weak-solutions.md`](../weak-solutions.md). They are here so that somebody who doubts a number can look, not because they are beautiful: they were written for one evening each, the lines are long, and the comments at the top of each file say what it does.

They need a C++20 compiler and [CaDiCaL](https://github.com/arminbiere/cadical) as a library: `g++ -O3 -std=c++20 -pthread -o NAME NAME.cpp -lcadical`. Each builds the graph from the place notation when it starts.

| program | what it says |
|---|---|
| `erin.h` | rows, sixes and Q-sets, built from the place notation |
| `kinds.h` | exchanges, and the normal form that tells whether two solutions are of the same kind |
| `allkinds.cpp` | all weak solutions with a given group of relabellings |
| `palsplit.cpp` | the same with relabellings that read backwards, split into cases that run side by side |
| `closure.cpp` | sets free the sixes around one place and lists every way to complete the rest |
| `nopeal.cpp` | for each kind a reason why no setting of its Q-sets and exchanges is a peal |
| `exact.cpp`, `best.cpp` | the fewest loops of a kind, by going through all settings or by many tries |
| `classify.cpp` | to which kind a given solution belongs |
| `single_linear.cpp`, `single_linear_stedman.cpp` | whether one irregular change can balance at all, for [one irregular change](../one-change.md) |
| `two_changes.cpp` | which pairs of irregular changes can |

To check a result, none of these is needed: [`weak_check.py`](../weak_check.py) rings all solutions in the list from the notation, and shares no code with them.
