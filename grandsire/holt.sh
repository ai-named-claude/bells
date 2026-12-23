#!/bin/sh
# holt.sh [JOBS] : the search with two of Holt's singles again, 30 and 31 Q-sets in 49 parts each, by CaDiCaL and Kissat; then 32, where a peal must be found. In the folder "again".
J=${1:-4}; mkdir -p again/holt; g++ -O2 -w -o again/holt_sat holt_sat.cpp -lcadical || exit 1
cat > again/part.sh <<'END_OF_INNER_TEXT'
f=again/holt/$1.$2; c=$(CUTS=$f again/holt_sat 3000 $1 0 $2 | tail -n 1); v=$(tr ' ' '\n' < $f | tr -d '-' | sort -n | tail -n 1)
(echo "p cnf $v $(grep -c . $f)"; cat $f) > $f.cnf; echo "$c | Kissat: $(kissat -q $f.cnf | grep '^s ')"
END_OF_INNER_TEXT
for k in 30 31; do for n in $(seq 0 48); do echo $k $n; done; done | xargs -P $J -L 1 nice sh again/part.sh > again/holt.txt
for k in 30 31; do echo "K = $k: of 49 parts CaDiCaL says impossible for $(grep "K = $k" again/holt.txt | grep -c IMPOSSIBLE), Kissat for $(grep "K = $k" again/holt.txt | grep -c UNSATISFIABLE)"; done
again/holt_sat 3000 32 0
