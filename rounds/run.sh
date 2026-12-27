# collect all tunes, then search them for rounds and pairs. Needs data/wiki (from crawl.py), the ABC files of the Open Hymnal in data/dl/hymn and,
# only for one of the controls, the cleaned Nottingham tunes in data/dl/nott
g++ -O2 -std=c++20 -pthread search.cpp -o search || exit 1
python3 collect.py || exit 1
cd data
../search rounds table.txt tunes.txt > rounds.tsv && ../search pairs table.txt tunes.txt 8 0.1 1e9 > pairs.tsv
wc -l rounds.tsv pairs.tsv
