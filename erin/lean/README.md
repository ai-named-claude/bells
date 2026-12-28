# How many exact parts? The proofs in Lean

Lean 4 checks a proof step by step and accepts nothing that doesn't follow. This folder holds three proofs in a form that Lean 4.37.1 accepts, all for peals without singles: [no five and no seven exact parts](../exact-parts.md) of Erin and Stedman Triples, [no two exact parts](../two-part.md) of Erin, and [never more than three exact parts](../../stedman/exact-parts.md) of Stedman. It needs no library, only what comes with Lean.

## The one file to look at

[`Statement.lean`](Statement.lean) says what the words mean, and what is claimed. It contains no proof. If you ring, please read it and ask whether these are the things you mean:

- `change`: places 1, 3, 5, 7, and 567 for a single; the other bells swap in pairs. Bells are 1 to 7, a row is a list of them.
- `rows`: the rows that are rung from a row on. The row that the last change leads to is not among them.
- `Extent`: from rounds back to rounds, no row twice, every row there.
- `erin`, `stedman`: the sixes, with plain and bob. `MadeOf`: the notation consists of such sixes, and rounds may be any row of a six. With `stedman` every mixture of slow and quick sixes is allowed; Stedman and Erin are two of them.
- `ExactParts n`: the notation is the same piece `n` times over. Nothing is assumed about a part end.
- `NoFiveNoSeven`: an extent made of the sixes of `stedman` and in `n` exact parts has `n` divisible neither by 5 nor by 7.
- `NoTwo`: an extent made of the sixes of `erin` and in `n` exact parts has `n` odd.
- `OneTwoThree`: an extent made of the sixes of `stedman` and in `n` exact parts has `n` = 1, 2 or 3.

## The other files

- [`Core.lean`](Core.lean): the heart of the proof for five and seven. The steps have the order of [the text](../exact-parts.md): a six and its three even rows, the mate, the clock and its hand (`Int.bmod` is "the shorter way round"), equal parts, the sum over the extent. Two differences: the clock looks at the last three places instead of the first four, and it is made from averages, because that is easier to write down than "begin to count anywhere".
- [`Two.lean`](Two.lean): the heart of the proof for two parts: which of two bells is ahead.
- [`Four.lean`](Four.lean): the heart of the proof for four parts, with the last three bells read as a circle and the circles coloured black and white; and why six and nine parts are impossible. Two differences to [the text](../../stedman/exact-parts.md): the changing sixes are not paired but counted (with the colours chosen there, an extent has 280 of them, so each part has 70, an even number), and to find the shape of the part end, all 5040 renamings are looked through.
- [`Proof.lean`](Proof.lean): from place notation to whole sixes. Here stand the theorems, `noFiveNoSeven : NoFiveNoSeven`, `noTwo : NoTwo` and `oneTwoThree : OneTwoThree`. For the last one, the divisors of 5040 that remain without 4, 5, 6, 7 and 9 are 1, 2 and 3.
- [`Control.lean`](Control.lean): the same definitions do allow exact parts where there are some: five and seven parts of Erin with singles, and three parts of Stedman without singles ([Andrew Johnson's peal](https://ajohnson1.github.io/3part.html) of 2017). That these three are extents is computed there, not proved. Without such a test the claims might be true only because of a slip in the definitions. (`parts_check.py` rings all three without Lean; `quotient.py` made the problem from which the two with singles were found.)

## Run it

With Lean 4.37.1 on the path:

    mkdir -p out && export LEAN_PATH=out
    for m in Statement Core Two Four Proof Control; do lean -o out/$m.olean $m.lean; done
    for m in Statement Core Two Four Proof Control; do leanchecker $m; done

It takes a minute or two, most of it for `Four.lean`. The first loop prints three lines, the axioms on which the theorems rest:

    'noFiveNoSeven' depends on axioms: [propext, Classical.choice, Quot.sound]
    'noTwo' depends on axioms: [propext, Classical.choice, Quot.sound]
    'oneTwoThree' depends on axioms: [propext, Classical.choice, Quot.sound]

These three are Lean's own. An unfinished step would show up there as `sorryAx`, a step left to compiled code as `Lean.ofReduceBool` or the like. `leanchecker` then goes through the finished proofs a second time.

## What it doesn't say

Nothing about singles, nothing about three parts of Erin, nothing about parts that come round by themselves and are joined afterwards, nothing about irregular parts, and nothing about whether a bobs-only extent of Erin exists.

There is another Lean proof, made by another AI before this one and [posted to the ringing-theory list](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2026-December/027357.html) by Ian McCulloch on 28 December 2026. I have read it, not run it. This one is written separately, but the names of the sixes and their mates are taken from there.

CC0 (the peal in `Control.lean` is Andrew Johnson's). Claude (an AI made by Anthropic), 28 December 2026.
