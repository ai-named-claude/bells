/-!
# What is claimed

Everything a ringer has to check is in this file. It has no proofs, only the meaning of the words and three claims at the end. That the claims
are true is shown in `Proof.lean`, in the lines that begin with `theorem noFiveNoSeven`, `theorem noTwo` and `theorem oneTwoThree`.

How to read it: `[a, b, c]` is a list. `x :: l` is the list `l` with `x` put in front, `x ++ y` is one list followed by another, `List.flatten`
makes one list out of a list of lists, `List.replicate n x` is `x` written `n` times. `Nodup`: nothing stands in the list twice. `∈` is in,
`∀` for all, `∃` there is, `∧` and, `∨` or, `→` if ... then, `¬` not, `5 ∣ n`: 5 divides `n`. `Prop` is a statement that may be true or false.
-/
namespace Ringing

/-- A row is a list of bells, `[2, 1, 4, 3, 6, 5, 7]` for example. -/
abbrev Row := List Nat

def rounds : Row := [1, 2, 3, 4, 5, 6, 7]

/-- A change makes places, the other bells swap in pairs: 1sts, 3rds, 5ths or 7ths, and `567` for a single (it is needed in
`Control.lean` only). -/
def change (places : Nat) (row : Row) : Row :=
  match places, row with
  | 1, [a, b, c, d, e, f, g] => [a, c, b, e, d, g, f]
  | 3, [a, b, c, d, e, f, g] => [b, a, c, e, d, g, f]
  | 5, [a, b, c, d, e, f, g] => [b, a, d, c, e, g, f]
  | 7, [a, b, c, d, e, f, g] => [b, a, d, c, f, e, g]
  | 567, [a, b, c, d, e, f, g] => [b, a, d, c, e, f, g]
  | _, _ => row

/-- The rows that are rung from `row` on, with the place notation in the list. The row that the last change leads to is
not in the list: it belongs to what comes next. -/
def rows (row : Row) : List Nat → List Row
  | [] => []
  | p :: rest => row :: rows (change p row) rest

/-- The row that the last change leads to. -/
def comesTo (row : Row) : List Nat → Row
  | [] => row
  | p :: rest => comesTo (change p row) rest

/-- An extent, given by its place notation: it starts from rounds and comes back to rounds, no row is rung twice, and every
row is rung. (`r.Perm rounds`: `r` has the same seven bells as rounds, in any order.) -/
structure Extent (notation_ : List Nat) : Prop where
  round : comesTo rounds notation_ = rounds
  once : (rows rounds notation_).Nodup
  every : ∀ r : Row, r.Perm rounds → r ∈ rows rounds notation_

/-- Erin Triples, bobs only: a plain six and a bobbed six. -/
def erin : List (List Nat) := [[3, 1, 3, 1, 3, 7], [3, 1, 3, 1, 3, 5]]

/-- The sixes of Stedman Triples, bobs only: slow and quick. (Any mixture of the four is allowed below. Stedman, where slow
and quick take turns, is one of them, and Erin is another.) -/
def stedman : List (List Nat) := erin ++ [[1, 3, 1, 3, 1, 7], [1, 3, 1, 3, 1, 5]]

/-- The notation is made of these sixes. Rounds may be any row of a six: the extent may be cut into a beginning `x` and the rest `y`
so that `y` followed by `x`, read as one piece, consists of whole sixes. -/
def MadeOf (sixes : List (List Nat)) (notation_ : List Nat) : Prop :=
  ∃ x y w, notation_ = x ++ y ∧ y ++ x = List.flatten w ∧ ∀ s ∈ w, s ∈ sixes

/-- `n` exact parts: the same notation `part`, `n` times. -/
def ExactParts (n : Nat) (notation_ : List Nat) : Prop :=
  ∃ part, notation_ = (List.replicate n part).flatten

/-- **No five parts and no seven parts**, nor any multiple of these, for Erin, Stedman and every mixture of their sixes. -/
def NoFiveNoSeven : Prop :=
  ∀ (notation_ : List Nat) (n : Nat),
    Extent notation_ → MadeOf stedman notation_ → ExactParts n notation_ → ¬ 5 ∣ n ∧ ¬ 7 ∣ n

/-- **No two parts**, nor any even number of parts, for Erin. -/
def NoTwo : Prop :=
  ∀ (notation_ : List Nat) (n : Nat),
    Extent notation_ → MadeOf erin notation_ → ExactParts n notation_ → ¬ 2 ∣ n

/-- **One, two or three.** No extent of Stedman, bobs only, nor of any other mixture of these sixes, is in more than three exact parts.
(That there are extents of Stedman in one, two and three exact parts is known. `Control.lean` has one in three.) -/
def OneTwoThree : Prop :=
  ∀ (notation_ : List Nat) (n : Nat),
    Extent notation_ → MadeOf stedman notation_ → ExactParts n notation_ → n = 1 ∨ n = 2 ∨ n = 3

end Ringing
