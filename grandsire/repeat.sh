#!/bin/sh
# repeat.sh [JOBS] : does the whole computation again, in a new folder "again" (ten minutes with 11 jobs).
# Needs python3, a C++ compiler, the SAT solver CaDiCaL as a library, and Kissat.
J=${1:-4}; mkdir -p again/lemma again/cases; set -e
python3 ringout.py peal-205.txt peal-200.txt
g++ -O2 -o again/two_sat two_sat.cpp -lcadical; g++ -O2 -o again/ivin_sat ivin_sat.cpp -lcadical
echo "== the structure, from the rows (no_... must be impossible, yes_... possible)"
python3 lemma.py again/lemma
for f in again/lemma/*.cnf; do echo "$(basename $f .cnf) $(kissat -q $f | grep '^s ')"; done
echo "== 30 Q-sets on two sides: the 29 cases (number of Q-sets out of course . loss on that side)"
python3 structure2.py again/base 0 > /dev/null; python3 split.py 30 again/cases again/base; python3 lone.py again/cases/c30.01.0.cnf
cat > again/one.sh <<'END_OF_INNER_TEXT'
# CaDiCaL with the added conditions, then Kissat on the formula with the same conditions
f=$1; n=$(basename $f .cnf); c=$(CUTS=$f.cuts again/two_sat $f 3000 0 | tail -n 1 | cut -d'|' -f1); set -- $(head -n 1 $f)
(echo "p cnf $3 $(($4 + $(grep -c . $f.cuts)))"; tail -n +2 $f; cat $f.cuts) > $f.all; echo "$n CaDiCaL: $c Kissat: $(kissat -q $f.all | grep '^s ') (added conditions: $(grep -c . $f.cuts))"
END_OF_INNER_TEXT
ls again/cases/*.cnf | xargs -P $J -I F sh again/one.sh F
echo "== S B B S: 30 and 31 Q-sets, all in course"
for k in 30 31; do (c=$(CUTS=again/s$k again/ivin_sat 3000 $k 0 | tail -n 1); v=$(tr ' ' '\n' < again/s$k | tr -d '-' | sort -n | tail -n 1)
(echo "p cnf $v $(grep -c . again/s$k)"; cat again/s$k) > again/s$k.cnf; echo "$c"; echo "   $k Kissat: $(kissat -q again/s$k.cnf | grep '^s ')") & done; wait
