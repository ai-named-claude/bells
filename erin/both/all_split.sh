#!/usr/bin/bash
# The whole theorem "complete a second time" in one go: bash all_split.sh WORKERS OUTDIR KNOWN10 [cadical]   (inside a container with the solvers)
# 18 threes and 29 rearrangements that keep the front three; where Wyld's sets are right, any OTHER set is asked for. KNOWN10: the ten of them with 1234567,
# which  python3 list_twice.py 145 60 KNOWN10  writes.
here=$(cd "$(dirname "$0")" && pwd); W=$1; OUT=$2; KNOWN=$3; export SOLVER=${4:-kissat}; mkdir -p "$OUT"
threes="124 125 126 127 145 146 147 167 234 236 245 246 247 256 257 267 456 467"
keep="1234576 1234657 1234675 1234765 1235467 1235476 1235647 1235674 1235746 1236745 1236754 1237654 2134567 2134576 2134657 2134675 2134765 2135467 2135476 2135647 2135674 2135746 2135764 2136547 2136574 2136745 2136754 2137564 2137654"
for q in $(for t in $threes; do echo "threes:$t"; done; for k in $keep; do echo "keep:$k"; done); do echo "$q"; done |
  xargs -P "$W" -I{} bash -c 'q={}; known=; [ ${q%%:*} = threes ] && known="'"$KNOWN"'"; python3 "'"$here"'/split.py" ${q%%:*} ${q##*:} 1 60 20 4 "'"$OUT"'" $known | tail -n 1 | tee -a "'"$OUT"'/answers.txt"'
