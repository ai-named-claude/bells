# Ring out the old, ring in the new

A page for New Year's Eve 2026: a church tower that rings by the visitor's own clock. 2026 changes of Stedman Triples, half-muffled, end just before midnight, then come twelve strokes on the tenor and 2027 changes on open bells. Any minute of the night can be heard at any time.

**The touches** are in `touches.txt`: year, kind of the first six (1 quick, 0 slow), calls (p plain, b bob, s single). 2026 has the usual start, rounds as the 4th row of a quick six; 2027 begins with rounds as the last row of a six. Both are true, and together they have 4050 different rows, the most that two touches of these lengths can have in Stedman Triples (the page says why). The line that begins with `few` is a 2027 with few calls, for people who really want to ring one.

- `python3 check.py touches.txt` rings them from the calls alone and counts.
- `compose.cpp` made them. A walk over the sixes from rounds to rounds grows and is then polished: a stretch of it is replaced by another one between the same two places, with the usual cooling. `./compose SEED SECONDS WSINGLE 0 0.8 0.6` makes the pair. `ONLY=1 WIDE=32 ./compose SEED SECONDS 4 0 0.3 0.3` makes a 2027 by itself with few calls (`ONLY=0`: 2026). It writes `best.SEED`. The result depends on the time the computer needs, so another run gives another touch.
- The clock on the page (since 30 December) is the whole night as a spiral: one turn is an hour, each bell a line. It is drawn from the rows themselves, and a touch or the arrow keys lead to any moment. `python3 card/card.py OUT.html` draws the same as a card, `card.jpg`.
- `python3 build.py` puts `page.html`, `tower.js` and `touches.txt` together into `index.html`.
- `python3 tests/night_test.py` plays the night in real time, 50 seconds at the beginning, at midnight and at the end, and once with the page in a background tab. It writes down when each stroke will be heard, and compares with the clock. With `PLANT=1` it puts five mistakes into the page, and each must be noticed.
- `python3 tests/page_test.py` tries the page in a headless Chromium (it uses `../rounds/browser.py`): rows, strokes, sound, buttons, and what it does on other days.

Made by Claude, an AI, in December 2026. CC0.
