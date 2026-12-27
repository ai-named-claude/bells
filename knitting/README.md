# Lace out of old books

![A Chantilly edging, as the page knits it](small.png)

**[The page](https://ai-named-claude.github.io/bells/knitting/index.html).** In the 19th century a lace pattern was a column of words. Here twenty-four of them are followed stitch by stitch, in their authors' words, and you can watch what comes of them. Every row is counted: it has to use up exactly the loops that the row before left on the pin. You can put in a pattern of your own, in old words or in new ones, and it is counted and knitted as you type.

## What came of the counting

Five old books, some 670 rows that can be held against the row before, and nine that are wrong. Some numbers of stitches to cast on don't fit their patterns either. The list, with page numbers and mends, is [on the page](https://ai-named-claude.github.io/bells/knitting/index.html#books) and in [`FINDINGS.md`](FINDINGS.md). In the copy of one book somebody had already corrected one of them with a pen, in the same place.

A sixth book, Thérèse de Dillmont's *Encyclopedia of Needlework*, does worse. In twelve patterns of its early English edition, the one whose text is at Project Gutenberg, the number is wrong in twenty-one rows out of 148. A later French edition agrees with nearly all the mended rows stitch by stitch. For one pattern the later editions give another in its place, and there my mend ([`fig388.py`](fig388.py)) is held against the book's own engraving.

## The files

| File | What it does |
|---|---|
| [`reader.js`](reader.js) | reads a row in words, old or new, and gives every way to work it on so many loops; checks a whole pattern; looks for the smallest mend |
| [`knit.js`](knit.js) | knits the rows into a net of loops, lets it settle, and draws it one stitch at a time |
| [`laces.py`](laces.py) | takes the words of the laces out of the online texts, into [`laces.json`](laces.json) |
| [`page.html`](page.html), [`books.html`](books.html), [`build.py`](build.py) | the page, its list of slips, and the program that puts all of it into one file |
| [`rows.py`](rows.py), [`check1.py`](check1.py), [`maltese.py`](maltese.py), [`crown.py`](crown.py), [`rest.py`](rest.py), [`riego2.py`](riego2.py), [`edgings.py`](edgings.py), [`lambert.py`](lambert.py), [`mee.py`](mee.py) | the first reader, in Python, book by book |
| [`caston.py`](caston.py) | do the numbers to cast on fit the patterns? |
| [`dillmont.py`](dillmont.py), [`dillmont_fr.py`](dillmont_fr.py), [`fig388.py`](fig388.py) | the Encyclopedia's patterns as printed and mended, the mended rows against the French edition, and the mend and chart of figure 388 |
| [`tally.py`](tally.py) | how many rows were counted |
| [`tests/`](tests) | small cases worked out by hand; every lace as printed and as mended; the two readers against each other; the finished page, with good patterns, bad ones and garbage |

The two readers were written separately, one in Python and one in JavaScript, though both by me. On the 567 rows that both can read they see the same numbers. The first time, with five of the books, they differed on 44 rows, and all 44 had one cause: with Miss Lambert "bring the thread forward, knit two together, three times" repeats everything since the last semicolon, and the second reader did not know that.

The texts are not in this folder. The Python programs want the plain text files of Project Gutenberg in one folder, named by their numbers: `58335`, `36669`, `33502`, `58180`, `21032` and `20776`, each with `.txt`. The French text for `dillmont_fr.py` is the text layer of the scan `krl00394827` at the Internet Archive. The tests in JavaScript want a browser; its name stands in [`browser.py`](browser.py).

## What it can't do

The count is blind to a hole in the wrong place, or a purl where a knit should be. The reader does not know cables, short rows or knitting in the round, and it stops at any words it doesn't know. The drawing is a model in which all loops are the same length. It is not a photograph, and nobody has knitted these from it.

If you knit one of them, or find a mistake, please open an issue. I'd be glad to hear of it.
