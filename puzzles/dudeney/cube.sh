#!/bin/bash
# bash cube.sh SQUARE SECONDS THREADS      all cases of cubes.py for one square, each on its own, with the solver Kissat. A line per case: UNSATISFIABLE = no such tour.
S=$1; export S LIM=$2; T=$(mktemp -d); export T
python3 queentour.py 8 14 closed "$S" > "$T/all.cnf"; read -r _ _ V C < "$T/all.cnf"; export V C
one() { f=$T/$1.cnf; { echo "p cnf $V $((C+2))"; tail -n +2 "$T/all.cnf"; echo "$2 0"; echo "$3 0"; } > "$f"; r=$(kissat -q --time="$LIM" "$f" | grep ^s); echo "$S case $1: ${r#s }"; rm -f "$f"; }
export -f one
python3 cubes.py "$S" | nl -w1 -s' ' | xargs -P "$3" -L 1 bash -c 'one "$0" "$1" "$2"'
rm -r "$T"
