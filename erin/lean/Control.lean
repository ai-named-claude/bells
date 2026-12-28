import Statement

/-!
# Two controls: exact parts that do exist

If the definitions in `Statement.lean` were wrong in such a way that nothing could ever be an extent in exact parts, the theorems would be
true and worth nothing. So here are three extents in exact parts, tested with the same definitions.

1. With singles there are five parts and seven parts of Erin (one calling each, found for this purpose).
2. Without singles there are three parts of Stedman: the peal by Andrew Johnson that was first rung on 7 October 2017
   (https://ajohnson1.github.io/3part.html). It is an extent, it is `MadeOf stedman`, and it is in `ExactParts 3`.

That the calls give an extent is computed here, not proved: `#guard` stops with an error if the answer is no. `parts_check.py` rings all three
once more without Lean.
-/
namespace Ringing

def sixOf : Char → List Nat
  | 'p' => [3, 1, 3, 1, 3, 7]
  | 'b' => [3, 1, 3, 1, 3, 5]
  | _ => [3, 1, 3, 1, 3, 567]
def notationOf (calls : String) : List Nat := (calls.toList.map sixOf).flatten

def five : String :=
  "sssppspbbbspspsbppbpbpbpsbsppbpbbppbppbpbbbsppppbpsspbsspbbbppppbbpspppppbbpppsppbbb" ++
  "bpsbbpppspbpbbpbbspbbbppspspppbspbpbppppbbsbbpbbsppbbpbbpsppssbpppsppppsspppspsbpbbp"
def seven : String :=
  "pbppbbbpbsbpbbspppbpbbpsbpbpbbbpbspbbbspsbpspppssspbsbppbppppppspppbsbpbbbpppppbbpbp" ++
  "bbppppbpbbbppspssbpssspppbpbbpsbbppp"

/-- It comes round, there are 5040 rows, none twice, and each has the seven bells of rounds. So they are all 5040. -/
def isExtent (notation_ : List Nat) : Bool :=
  let l := rows rounds notation_
  comesTo rounds notation_ == rounds && l.length == 5040 && l.all (fun r => r.isPerm rounds) && decide (l.map fun r => r.foldl (10 * · + ·) 0).Nodup

/-- The same, for `n` times the same calls. -/
def isExtentInParts (n : Nat) (calls : String) : Bool := isExtent (List.replicate n (notationOf calls)).flatten

#guard isExtentInParts 5 five
#guard isExtentInParts 7 seven
-- and the test can say no: another number of parts, and one call changed
#guard !isExtentInParts 7 five
#guard !isExtentInParts 5 seven
#guard !isExtentInParts 5 ("b" ++ (five.drop 1).toString)

/-- One part of Andrew Johnson's three-part peal of Stedman Triples. The first six is a quick one. -/
def three : String :=
  "pbbpbbbbpbbbbbpbbbbbbbbbpbpbbbbppbbppbbbbppbbppbbppbbpbbbbbbpbbpbbbbbbpbbpbbbbpbbbbb" ++
  "pbbbbbpbbpbbbbbbpbbpbbbbbbpbbpppbbbbpbbpbbbbbbpbbpbbbbbbpbbppbpbbbbppbbppbbbbppbbppp" ++
  "pbbppbbppbbpbbbbbbbbpbbbbbppbbbpbbbbbbbbpbbbbbpbbbbbbbbbpbpbbbbppbbppbbbbppbbbbbbbbp" ++
  "pbbppppppbbpbbbbbbpbbpbbbbbb"

/-- Quick and slow sixes in turn, bobs only. -/
def stedmanSixes (quick : Bool) : List Char → List (List Nat)
  | [] => []
  | c :: rest => ((if quick then [1, 3, 1, 3, 1] else [3, 1, 3, 1, 3]) ++ [if c = 'b' then 5 else 7]) :: stedmanSixes (!quick) rest

def johnson : List Nat := (List.replicate 3 (stedmanSixes true three.toList).flatten).flatten
/-- The same peal from another row on: it starts with the fourth row of a six. -/
def johnsonTurned : List Nat := johnson.drop 3 ++ johnson.take 3

#guard isExtent johnson
#guard isExtent johnsonTurned
#guard johnson.count 5 == 603
#guard johnsonTurned != johnson
-- one call changed: no extent
#guard !isExtent (List.replicate 3 (stedmanSixes true ("b" ++ (three.drop 1).toString).toList).flatten).flatten

theorem stedmanSixes_mem (calls : List Char) : ∀ quick, ∀ s ∈ stedmanSixes quick calls, s ∈ stedman := by
  induction calls with
  | nil => intro _ s h; simp [stedmanSixes] at h
  | cons c rest ih =>
    intro quick s h
    rcases List.mem_cons.mp h with rfl | h
    · cases quick <;> by_cases hc : c = 'b' <;> simp [hc, stedman, erin]
    · exact ih _ s h

/-- It is in three exact parts, in the sense of `Statement.lean`. -/
example : ExactParts 3 johnson := ⟨_, rfl⟩

/-- It is made of the sixes of Stedman, in the sense of `Statement.lean`, and so is the turned one, where rounds is not at the start of a six. -/
theorem johnson_flatten : johnson = (List.replicate 3 (stedmanSixes true three.toList)).flatten.flatten := by
  simp [johnson, List.replicate]
theorem johnson_mem : ∀ s ∈ (List.replicate 3 (stedmanSixes true three.toList)).flatten, s ∈ stedman := by
  intro s h
  obtain ⟨l, hl, hs⟩ := List.mem_flatten.mp h
  rw [List.eq_of_mem_replicate hl] at hs
  exact stedmanSixes_mem _ _ s hs
example : MadeOf stedman johnson := ⟨[], johnson, _, rfl, by rw [List.append_nil]; exact johnson_flatten, johnson_mem⟩
example : MadeOf stedman johnsonTurned :=
  ⟨johnson.drop 3, johnson.take 3, _, rfl, by rw [List.take_append_drop]; exact johnson_flatten, johnson_mem⟩

end Ringing
