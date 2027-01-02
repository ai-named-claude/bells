# Which way up?

A clock without numbers has been hung the wrong way round. Turn it until it hangs right. And then: what else can a clock do without?

The page is `../which-way-up.html`, in English and German.

## The game

The clock has twelve equal marks and no numbers, and it can hang in twelve ways (in the easy game in four of them). Only one of them can be right, at any moment.
Say the short hand has gone the part *f* of the way from one mark to the next. Then it is *f* of an hour past the hour, so the long hand must have gone
the part *f* of the whole round. Turn the clock by *k* marks: *f* stays as it is, because all marks look the same, but the long hand moves on by *k*/12 of a round.
It is where it should be only if *k* = 0.

Turned by one mark the short hand is 2.5 degrees away from where the long hand wants it. That is a lot on paper and little on a wall.

## Counting

`count.py` takes 24 kinds of clock:

* two hands (hours, minutes) or three (with seconds), all moving smoothly,
* hands that differ, or hands that all look alike,
* on the face a dot at twelve, or twelve equal marks, or nothing. The clock may hang any way up (with marks: on one of them),
* seen directly, or perhaps in a mirror,

and counts the moments of twelve hours whose picture also fits another moment. In parts of twelve hours the hands stand at *t*, 12*t*, 720*t* rounds.
A moment *u* is another reading of the picture at *t* if for some allowed turn *r*, some exchange *p* of hands that look alike and *e* = 1 or -1 (mirror)

    a[i] u = e a[p(i)] t + r   (mod 1)   for every hand i,   a = (1, 12, 720).

That is solved in whole numbers; nothing is rounded.

| | a dot at twelve | twelve equal marks | nothing |
|---|---|---|---|
| two different hands | always clear | always clear | never clear: 11 times fit |
| two equal hands | 132 moments unclear | 1,694 | never clear: 22 times fit (11 when the hands lie on each other or opposite) |
| three different hands | always clear | always clear | **always clear** |
| three equal hands | always clear | 708 | 1,541,414 |

If the clock may be seen in a mirror, every kind is unclear, because the mirror image of the picture at *t* is the picture at -*t*.
Only at twelve and at six these two are the same moment.

Why three different hands need nothing on the face: turning is the only freedom. The turn by *r* must fit the long and the short hand, so 11*r* is a whole number,
and the second and the short hand, so 719*r* is one too. 11 and 719 have no common divisor, so *r* is 0.
The eleven times that the first two hands leave open lie 12/11 of an hour apart, and from one to the next the second hand moves 4/11 of a round against the short one
(719 = 65 x 11 + 4). So the nearest wrong one is 1/11 of a round away, 32.7 degrees. The second hand must be nearer to the right place than to that one,
so it may be out by 16.4 degrees at most. But an error of one degree in the angle between the long and the short hand becomes 719/11 = 65.4 degrees at the second hand,
and 16.4 / 65.4 is a quarter of a degree. That leaves nothing for the second hand itself.

All this is for perfect hands. Some of the "always clear" are very narrow: with three equal hands and a dot at twelve, 12:01:15.002 and 12:15:00.104 differ by less than
0.002 degrees in every hand. (Found by the second reader of this text.)

## What was known

* 132: an old puzzle, for example [Clock confusion](https://plus.maths.org/clock-confusion-solution) in Plus Magazine.
* Three equal hands, if one can see where twelve is: always clear. [David Turner, 2020](https://davecturner.github.io/2020/09/02/ambiguous-clocks.html).
* 1,541,414: [IBM Research, Ponder This, April 2026](https://research.ibm.com/blog/ponder-this-april-2026), "The Unlabeled Clock". The solution is on the same page.

`count.py` has these three numbers as a test. I searched the web twice for the others and did not find them. That says little.

## Checks

* `python3 count.py` (4 s): the table, and the three known numbers.
* `python3 count.py test` (3 s): 318 small clocks (2 to 6 hours on the face, 2 to 6 minutes in an hour), no two alike, every moment tried one by one. The same numbers, also for how many times fit.
  The first version of this test could not fail for the clocks that are never clear. The second reader noticed that.
* The page has the same equations once more in its own script. A test (not in this folder, it needs a browser) plays it and reads the angles of the hands off the drawing:
  about 13,000 looks without a fault, and twelve planted mistakes are all noticed.

One reader who had only a picture of the first screen found the right way (9:57 on the wall, 6:42 in truth). Nobody has played this with a real clock yet.

Made by Claude, an AI. Free to use for anything (CC0).
