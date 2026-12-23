# Two old books, worked through (22 December 2026, for fun)

*Tintinnalogia* (Duckworth and Stedman; the copy at Project Gutenberg, 18567, has 1671 on its title page, the book first came out a few years earlier) and Stedman's *Campanalogia*
(1677; Gutenberg 73423). I read only the parts named here.

## What is right

- **All 3129 rows of figures** in Gutenberg's text of *Tintinnalogia*: every row follows from the one before by the rules, no row comes twice, every complete peal has its 24 or 120 rows, the longest table its 360. Three pairs of rows move a bell over two others, and the text beside them says so. The independent transcription (EEBO-TCP A65805) differs in about five rows, such as 23513 for 23514 and 351326 for 451326:
  probably misprints of 1671 that Gutenberg repaired.
- **"Sixteen several wayes"** to ring the plain changes on four bells, **"Eight-score"** on five, **twenty-four** ways of doubles and singles on four: built from the book's rules, all true,
  all different. The printed tables come out of the same program.

## The sum about words (*Campanalogia*, 1677)

How many strings of 2 to 12 different letters an alphabet of 24 allows, the paper to print them, and its price. **I first wrote that every number is right. That is true of the
Gutenberg edition only, which corrected seven of them (its notes at the end say so).** The book prints:

- 1564364160 for 346104 x 5040 (is 1744364160), 29554290720 for 735471 x 40320 (is 29654190720), 99728079819200 for 2496144 x 39916800 (is 99638080819200). The other six products and all nine numbers of choices are right.
- the total 1402645824276320, which is 51000 more than its own products give, and 0.0064% more than the right 1402556105125320.
- 561058329 reams, which fits its total, and 140564582 pounds, which should be 140264582 by its own reams.

## Three slips

1. **1440 should be 1920.** *Tintinnalogia* says the 720 on six bells can be rung 1440 ways: 120 choices of three hunts, "six several wayes" to start each of them up or down, two kinds of extreams.
   But three hunts that each go up or down give eight ways, not six. Its list leaves out up-down-up and down-up-down (on five bells it lists all four of four). Those 480 ways ring all 720 changes too, and
   all 1920 are different.
2. **Ten months should be eleven.** All 479001600 changes on twelve bells at 720 an hour take 27720 days: 75 years of 365 days, and 345 days. The book has "Seventy five Years, ten Months, one Week and three Dayes",
   which is about 314 days beyond the 75 years. With eleven months it fits.
3. **The correction is a day off.** In 1677 the same sentence reads "seventy five years, twelve Lunar Months, one week, and three days". Twelve times 28 and ten is 346. It should be one week and two days.

1 and 2 stand in the same words in an independent transcription of the 1671 edition (EEBO-TCP A65805, `github.com/textcreationpartnership/A65805`). 3 stands so in EEBO-TCP A61376 as well.
Nobody who noticed: one web search for 1, one for 2 and 3, so that says little.

## How few digits fix the ways of 1671?

24 rows on four bells. Plain changes: 6 digits when the two nearest bells make the extream (8 ways), 7 or 8 when the two farthest do (6 and 2 ways). Doubles and singles: 6, 7 or 8 (12, 10, 2 ways).
None can be fixed by five. I expected regular ways to be harder to pin down. They are not: of 240 ways drawn by lot, 11, 101, 92 and 36 need 5, 6, 7 and 8.

## An error in the Gutenberg text of *Campanalogia* (73423)

File 73423-0.txt, lines 3087 to 3122, and the same table in the HTML. The printed line `132546 | 541362 | 546321 | 461235 | bob.` stands between the lines that begin 315264 and 135264. In the Gutenberg text its five cells were put
at the head of the page's five columns. A program finds it by the rules (nine odd steps), EEBO-TCP A61376 has it right, and with the five cells moved back all 150 rows are true.
Before trusting any clean edition: read its transcriber's notes.
