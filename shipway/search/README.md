# The searches for Shipway Minor

These are the programs behind the two rows "complete search by computer" [on the page above](../README.md). `minor.py` writes the problem file: every way to ring an eight, and what may follow it. `fast.cpp` is the general search; `swift.cpp` is the fast one for bobs and singles; `card2.py` with `card2.cl` does the same on a graphics card (OpenCL, no Python packages needed). How the search divides the work and why nothing is left out is written at the head of `fast.cpp`.

    python3 minor.py shipway sx sx.txt free
    python3 minor.py shipway bs bs.txt free
    g++ -O3 -march=native -pthread -DNN=2160 -DNAT=360 -DKK=4 -o fast fast.cpp
    g++ -O3 -march=native -pthread -o swift swift.cpp

**Singles and extremes** (seconds, seed, threads, order of the branches, file for the finished pieces, steps per piece). The first line took 4 minutes with 6 threads. The number after the problem file says how many calls make a branch:

    ./fast sx.txt 3 run 3600 1 28 order-sx3.txt done3.txt 1e6
    ./fast sx.txt 1 run 3600 1 28 order-sx1.txt done1.txt 1e6

**Bobs and singles.** First 441,628 branches are written to a file of 190 MB. Then the processor or the card takes a range of them, and both can be stopped and taken up again. With 28 threads the processor did about 7 million steps a second and the card 49 million, so all of it is two days for the one and seven hours for the other:

    ./swift bs.txt 5 tips 300000 1 28 order-bs.txt branches.bin
    ./swift bs.txt 5 share 3600 1 28 order-bs.txt branches.bin done.txt 380000 441628
    RANGE="0 380000" python3 card2.py branches.bin 3600 32768 card.save

A line of the file of finished branches is: number of the branch, steps, extents. The card prints its sum. My shares were: branches 0 to 361,999 on the card (1,005,765,496,152 steps), 362,000 to 379,999 on the card (50,190,229,121), 380,000 to 441,627 on the processor (171,083,693,426), and 324,405 steps above the branches. No extent anywhere.

**The control.** `layouts-bs.txt` and `extents-bsx.txt` are lists of 90 eights each (first row, kind of eight, call). `python3 layouts.py` rings them. The search has to keep them alive to the end:

    g++ -O3 -march=native -pthread -DROUNDS=1 -o led swift.cpp
    ./led bs.txt 5 follow 0 1 1 order-bs.txt layouts-bs.txt

It says how many of the 60 it kept alive. With `-DPLANT=1`, `2` or `3` a mistake is built in, and then it must lose them. This control has to switch off the rule that no block may close too early. So that rule has a test of its own. With `-DWATCH=1` every choice that the rule takes away is followed along its piece, to see whether it really closes it (`-DWATCH=2` has a planted mistake, and the last number must not be 0):

    g++ -O3 -march=native -pthread -DWATCH=1 -o watch swift.cpp
    ./watch bs.txt 5 est 200000 2 8 order-bs.txt

It printed "options taken away 11795002, of them not closing their piece 0" (one minute with 8 threads).

For Holroyd's extent and the other one, with all three calls:

    python3 minor.py shipway bsx bsx.txt free
    g++ -O3 -march=native -pthread -DWIDE -DNN=2160 -DNAT=360 -DKK=4 -o ledx fast.cpp
    ./ledx bsx.txt 3 follow 0 1 1 extents-bsx.txt
