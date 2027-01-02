#!/bin/bash
# Everything from nothing. bash run.sh FOLDER : the large files go into FOLDER, islands.txt, year.txt and page.html into this one.
set -eu
here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; cd "$1"
for p in moves graph far year; do g++ -O2 -march=native -std=c++20 -pthread -o $p "$here/$p.cpp"; done
./moves 4 merge.txt pos.txt
python3 "$here/check.py" tree pos.txt merge.txt
for i in 0 1 2 3; do python3 "$here/check.py" moves pos.txt merge.txt 2 $i/4 & done; wait
for k in 1 2 3; do ./graph pos.txt $k g$k.bin; ./far g$k.bin; done
python3 "$here/islands.py"
for leap in 0 1; do ./year pos.txt pieces $leap; done
python3 "$here/lazy.py" pos.txt plan
python3 "$here/longer.py" pos.txt
# the seven-piece puzzle of 2026
g++ -O2 -march=native -std=c++20 -o any "$here/any.cpp"; OUT=seven ./any 3 '##.|##.|###' '##|##|##|#.' '##|##|#.|#.' '##|##|##' '#.|#.|#.|##' '##|##|#.' '#..|#..|###'
PIECES=1234567 python3 "$here/check.py" tree seven.pos.txt seven.merge.txt
PIECES=1234567 python3 "$here/check.py" moves seven.pos.txt seven.merge.txt 2 0/1
cd "$here"
(head -n 1 year.txt; cat "$1/plan.8") > "$1/year.txt"; cmp "$1/year.txt" year.txt
python3 data.py "$1"; python3 build.py
