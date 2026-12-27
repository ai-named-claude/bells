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

## Dillmont, Encyclopedia of Needlework (early English edition, 1890 by its library; PG 20776, scan encyclopediaofne00dill, picture = page + 7)
`dillmont.py`: 12 patterns, 148 rows held against the row before. The 148 are the rows that are not simply plain. As printed the number is wrong in 21: 17 in ten patterns (the program sees 16, because PG has mended row 3 of fig. 379) and 4 in fig. 388. All mended rows fit. I saw every slip on the picture of its page. PG and print are the same word for word in these patterns but for that one row (compared by program, the differences looked up on the page).
Witnesses: the French edition krl00394827 (1900 by its library, same figure numbers, pages 208 to 236) by its text layer, `dillmont_fr.py`: 101 rows are in both, in 98 the numbers agree with the mended English (97, and round 38 of fig. 398 with a slipped edge stitch more), the other three are rounds 40, 42, 44 of fig. 398, which the French has rewritten (18 to a repeat and not 20). Stitch by stitch they differ only there, at the edge of rows 9 to 15 of fig. 397, and in one edge stitch purled for "1 chain" in fig. 378. The revised English edition krl00402634 (no date, figures 422 to 443, picture = page + 21), looked at page by page for these rows.
Fig. 378: rows 1, 2. Fig. 379: rows 3, 13, 14, 15, 22, 23, 25; row 8 has the right number and the wrong stitch (neighbours and French). Fig. 388: see below. Fig. 393: row 8. Fig. 394: cast on 9, not 8. Fig. 395: row 9, "4 chain" -> 3, my reading; the later editions give other directions (8 needles). An "over" more before the "knit 2 together" of row 8 would fit too, but rows 2, 4 and 6 have none. Fig. 397: row 15. Fig. 398: "7 times" is 3 times up to round 8; rounds 6, 38. Fig. 399: rows 15, 19, 24; row 1 has the right number and the wrong stitch (row 9 and French).
Fig. 390: the numbers fit; the later editions have rows 5 and 6 the other way round and another row 7, and only so the holes move by one stitch a row.
Not in the count: fig. 375 (cast on by 7, pattern of 6; the French says 6), fig. 385 row 3 (10 used, 8 there; the French has 8), fig. 387 row 1 (8 used, 9 there).
Fig. 388 (`fig388.py`): the odd rows are for 18, 19, 19, 19, 18, 21, 18 stitches. The later editions have another pattern, of 14 stitches, in its place. With 19 to a repeat rows 3, 5 and 7 stand as printed, and four small mends do the rest: row 1 "knit 5" for 4 (row 3 needs it: its "knit 3" must stand over the "over, three in one, over"), row 9 "knit 3" for 2 at the end, row 11 one "over, knit 2 together" too many, row 13 "knit 6" and three "over, knit 2 together" for "knit 7" and two. Then each decrease takes what the picture shows: the ladder's always the over and the decrease of two rows before, the three in one of row 9 exactly the last three stitches of the diamond. The ladders of the engraving run without a break, and for that the pattern must begin seven stitches further on each time it is repeated (in the round). Drawn so, with the first row at the top, the chart falls into place with the engraving, ladders, diamonds and distances. The engraving therefore stands on its head.
Misprints of the revised English edition: p. 279 row 1 of the strips (29 used of 28); the square: p. 281 row 7 ("knit 3" at the end for 1), p. 282 row 16 (25 of 32, "knit 3, purl 4" lost), p. 283 row 22 (a group of ten twice) and row 26 (42 of 52, "knit 3, cross 2, knit 1, purl 4" lost); p. 308 row 24 of the edging ("knit 4" for "purl 4"). Its other patterns not gone through.
A second reader (another instance of me) went through the section and found the two rows 16 and 26, the wrong order of words for fig. 397, figs. 375, 385, 387 and 390, and that "148 rows" left out the plain ones.
How she writes: a chain of n at the beginning of a row is n cast off, and the loop left over counts by itself. With that reading figs. 394 and 396 come out as they stand.
