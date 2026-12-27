# What the counting found (2026-12-26)

Each row must use exactly the stitches that the row before left. Everything below but the last book was looked at on a scan of the printed page (University of Southampton, at the Internet Archive).
672 rows could be held against the row before, plain rows left out (`tally.py`: Riego 1846 158, Riego 1848 237, Lambert 55 + 146, Mee 76). Nine are wrong: 1846 Point Lace row 11, Diamond row 1, Scollop rows 16 and 24, Square Shawl border rows 9 and 19 (these two are on the errata slip); 1848 Chemisette row 9 (it fits as printed, but leaves too few for row 11); Lambert Scotch Pattern row 13 and An Edging row 8.
"PG" = the online text at Project Gutenberg that the program read. n = number of the picture in the scan.

## Riego de la Branchardière, Knitting, Crochet, and Netting (1846). PG 36669, scan krl00376347 (picture = page + 17)
Its own printed errata slip (n112): p. 45 row 9 "slip 1" -> slip 2; p. 45 row 19 "purl 1" -> knit 3; p. 59; p. 62 (crochet). PG has applied them. Put back into the text, my program finds both knitting rows (control).
Pen marks in this copy: all four corrections of the slip are carried into the book by hand, three are ticked off on the slip. Two more marks are NOT on the slip: the bracket on p. 34 (below) and a digit on p. 83 (crochet, "in the 3 chain", overwritten). I looked at every page of the scan from n18 to n115 as small pictures.
1. p. 5 Taie d'Oreiller: "cast on 89 stitches, or 12 for each pattern, and 1 over": 85 or 97.
2. p. 34 (n51) Point Lace Edging, row 11: the opening bracket stands one step too early. Mended: Knit 2, make 1, knit 2 together, (make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 1, twice,) knit 2 together, knit 2. The pen crossed out the printed bracket and wrote a new one exactly there.
3. p. 37 Diamond Edging, row 1: a "make 1" is missing after "knit 1" (compare row 11). Then all 12 rows fit, 7 back to 7.
4. p. 35-37 Scollop Edging: row 5 is "the same as 1st row, knitting 1 plain stitch more", 9 loops where there are 10 (it should say 3rd). The edging does not close. Row 16 has 15 stitches and uses 14, row 24 has 10 and uses 8. No single change mends both (row 16 alone: one "knit 3 together" for a "knit 2 together"). A guess: the first half grows by a rule (all printed even rows 2 to 22 follow it, asserted in `laces.py`). With two lost pairs of rows and one lost "knit 2 together" put in by that rule it has 28 rows, goes 8 to 15 to 8 and makes an even scallop.
5. p. 18 Arabesque: "69 stitches, or 12 for each pattern, and 4 over": 13. Row 3: "knit 3 together, knit / make 1", the number is missing, 1 (n35). PG mended both and says so.
6. p. 44 (n61) Square Shawl: "cast on 325 stitches", but the pattern takes 8 and one more at the end of the row: 321 or 329. (The second reader found it. After that I wrote `caston.py` and looked at all the numbers.)
7. p. 19 Anti-Macassar: "118 stitches, or 19 for each pattern": 19 x 6 + 4 = 118, the 4 are not said there, but the row says how they are worked. Not an error.

## The same, The Knitting Book, third edition (1848). PG 58335, scan krl00402915 (picture = page + 11)
1. p. 42 Chemisette, first side, row 9: "make 1, knit 1; repeat" must be "make 1, knit 1, make 1; repeat".
2. p. 20 Manchette: "the original 84 stitches": 81. (Row 6 of its band does not divide 81, 3 over, not said.)
3. p. 42 Chemisette side, row 3: "knit together" without the 2 (PG mended it).
4. PG lost the round "29th.—Plain." in the crown of the Baby's cap (p. 46 of the print).
5. p. 52 (n63) Lace Edging: "8 stitches for each Pattern, or 482 stitches for a yard": 480; with 60 x 8 all rows come out to the end. p. 54 (n65) Lace Edging: "19 stitches for each Pattern, or 1027": 1026, which also is even, as its 1st row wants.
6. The Chemisette's side: "repeat these 16 rows 7 times more, working 1 pattern less each repeat": with 61 loops there are 7 patterns, so the last of these eight has only the edge. Not on the page.
Right against my first count: the 128 stitches of the crown.

## Lambert, My Knitting Book (1843; PG 33502; prints of 1844 and 1845: krl00394035, krl00376340) and second series (PG 58180; 1847: krl00394036)
1. Scotch Pattern, row 13 (p. 46 of the print of 1844): "knit three" at the end must be "knit two" (8 used, 7 there).
2. Second series, "An Edging", row 8 (p. 117 of the print of 1847): "slip three" must be "cast off three".

## Mee, Exercises in Knitting (PG 21032)
The cast-on numbers come out with 8 edge stitches (she explains them with pattern II), but for one: the fish serviette, 116 with 4 for the edges leaves 112 for a pattern of 21. Not looked up in print.
76 rows held against the row before, none wrong; 155 not read (one row per pattern, or words my reader does not know).
