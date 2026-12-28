/-!
# The heart of the proof

The words for it are in `../exact-parts.md`. Step 1 here is fact 2 there, step 2 is fact 3, and steps 3 to 5 are the proof itself. The clock is
set by the last three places here instead of the first four, which comes to the same, and it is made from averages. Uses nothing but what
comes with Lean.
-/
namespace Heart

/-- Seven different bells, called 0 to 6 inside the proof. -/
abbrev Bell := Fin 7

structure Row where
  (a b c d e f g : Bell)
  deriving DecidableEq

namespace Row
def bells (r : Row) : List Bell := [r.a, r.b, r.c, r.d, r.e, r.f, r.g]
def ok (r : Row) : Prop := r.bells.Nodup
instance (r : Row) : Decidable r.ok := inferInstanceAs (Decidable r.bells.Nodup)

/-- The change that makes place 1, 3, 5 or 7: the bell there stays, the others swap in pairs. -/
def p1 : Row → Row | ⟨a,b,c,d,e,f,g⟩ => ⟨a,c,b,e,d,g,f⟩
def p3 : Row → Row | ⟨a,b,c,d,e,f,g⟩ => ⟨b,a,c,e,d,g,f⟩
def p5 : Row → Row | ⟨a,b,c,d,e,f,g⟩ => ⟨b,a,d,c,e,g,f⟩
def p7 : Row → Row | ⟨a,b,c,d,e,f,g⟩ => ⟨b,a,d,c,f,e,g⟩

/-- Give every bell a new name. -/
def name (h : Bell → Bell) (r : Row) : Row := ⟨h r.a, h r.b, h r.c, h r.d, h r.e, h r.f, h r.g⟩
end Row
open Row

/-- A six: quick (1.3.1.3.1) or slow (3.1.3.1.3), then a bob (5) or a plain (7). -/
structure Six where
  (quick bob : Bool)

def six (r : Row) (s : Six) : List Row :=
  if s.quick then [r, p1 r, p3 (p1 r), p1 (p3 (p1 r)), p3 (p1 (p3 (p1 r))), p1 (p3 (p1 (p3 (p1 r))))]
  else [r, p3 r, p1 (p3 r), p3 (p1 (p3 r)), p1 (p3 (p1 (p3 r))), p3 (p1 (p3 (p1 (p3 r))))]

/-- The first row of the next six. -/
def next (r : Row) (s : Six) : Row :=
  let l := if s.quick then p1 (p3 (p1 (p3 (p1 r)))) else p3 (p1 (p3 (p1 (p3 r))))
  if s.bob then p5 l else p7 l

def ring (r : Row) : List Six → List Row
  | [] => []
  | s :: w => six r s ++ ring (next r s) w
def finish (r : Row) : List Six → Row
  | [] => r
  | s :: w => finish (next r s) w

/-! ## Odd and even rows -/
def inv (x y : Bell) : Nat := if y < x then 1 else 0
theorem inv_swap : ∀ {x y : Bell}, x ≠ y → inv x y + inv y x = 1 := by decide

def odd : Row → Nat
  | ⟨a,b,c,d,e,f,g⟩ => (inv a b + inv a c + inv a d + inv a e + inv a f + inv a g + inv b c + inv b d + inv b e + inv b f + inv b g +
      inv c d + inv c e + inv c f + inv c g + inv d e + inv d f + inv d g + inv e f + inv e g + inv f g) % 2

theorem flips (r : Row) (h : r.ok) :
    (odd (p1 r) + odd r = 1 ∧ (p1 r).ok) ∧ (odd (p3 r) + odd r = 1 ∧ (p3 r).ok) ∧
    (odd (p5 r) + odd r = 1 ∧ (p5 r).ok) ∧ (odd (p7 r) + odd r = 1 ∧ (p7 r).ok) := by
  obtain ⟨a,b,c,d,e,f,g⟩ := r
  simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h
  have ab := inv_swap h.1.1; have bc := inv_swap h.2.1.1; have cd := inv_swap h.2.2.1.1
  have de := inv_swap h.2.2.2.1.1; have ef := inv_swap h.2.2.2.2.1.1; have fg := inv_swap h.2.2.2.2.2.1
  simp only [odd, p1, p3, p5, p7, ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or]
  refine ⟨⟨by omega, by grind⟩, ⟨by omega, by grind⟩, ⟨by omega, by grind⟩, ⟨by omega, by grind⟩⟩

/-! ## Adding up over rows -/
def total (v : Row → Int) (l : List Row) : Int := (l.map v).sum

theorem total_perm {v : Row → Int} {l m : List Row} (h : l.Perm m) : total v l = total v m := by
  unfold total
  induction h with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap => simp; omega
  | trans _ _ i j => exact i.trans j

theorem total_append (v : Row → Int) (l m : List Row) : total v (l ++ m) = total v l + total v m := by
  simp [total]

/-- The value `v` of a row, but 0 for the rows of the other parity (`i` is the parity of the first row of the extent). -/
def only (v : Row → Int) (i : Nat) (r : Row) : Int := if odd r = i then v r else 0

/-- `v` belongs to the six: it is the same for all three rows of one parity in a six, whether slow or quick. -/
def OfSix (v : Row → Int) : Prop := ∀ r : Row, r.ok → v (p1 (p3 r)) = v r ∧ v (p3 (p1 r)) = v r

/-- Three of the six rows of a six have the parity of the first one. The next six starts with that parity, too. -/
theorem six_total {v : Row → Int} (hv : OfSix v) (r : Row) (s : Six) (h : r.ok) :
    total (only v (odd r)) (six r s) = 3 * v r ∧ (next r s).ok ∧ odd (next r s) = odd r := by
  obtain ⟨q, b⟩ := s
  have o0 : odd r < 2 := by obtain ⟨_,_,_,_,_,_,_⟩ := r; exact Nat.mod_lt _ (by decide)
  cases q
  · have h1 := (flips r h).2.1; have h2 := (flips _ h1.2).1; have h3 := (flips _ h2.2).2.1
    have h4 := (flips _ h3.2).1; have h5 := (flips _ h4.2).2.1; have h6 := (flips _ h5.2).2.2
    have e1 : odd (p3 r) ≠ odd r := by omega
    have e2 : odd (p1 (p3 r)) = odd r := by omega
    have e3 : odd (p3 (p1 (p3 r))) ≠ odd r := by omega
    have e4 : odd (p1 (p3 (p1 (p3 r)))) = odd r := by omega
    have e5 : odd (p3 (p1 (p3 (p1 (p3 r))))) ≠ odd r := by omega
    have v2 := (hv r h).1; have v4 := (hv _ h2.2).1
    refine ⟨?_, ?_⟩
    · simp only [six, total, only, List.map, List.sum_cons, List.sum_nil, e1, e2, e3, e4, e5, ite_true, ite_false, Bool.false_eq_true]
      omega
    · cases b
      · exact ⟨h6.2.2, by have := h6.2.1; simp only [next, Bool.false_eq_true, ite_false]; omega⟩
      · exact ⟨h6.1.2, by have := h6.1.1; simp only [next, Bool.false_eq_true, ite_false, ite_true]; omega⟩
  · have h1 := (flips r h).1; have h2 := (flips _ h1.2).2.1; have h3 := (flips _ h2.2).1
    have h4 := (flips _ h3.2).2.1; have h5 := (flips _ h4.2).1; have h6 := (flips _ h5.2).2.2
    have e1 : odd (p1 r) ≠ odd r := by omega
    have e2 : odd (p3 (p1 r)) = odd r := by omega
    have e3 : odd (p1 (p3 (p1 r))) ≠ odd r := by omega
    have e4 : odd (p3 (p1 (p3 (p1 r)))) = odd r := by omega
    have e5 : odd (p1 (p3 (p1 (p3 (p1 r))))) ≠ odd r := by omega
    have v2 := (hv r h).2; have v4 := (hv _ h2.2).2
    refine ⟨?_, ?_⟩
    · simp only [six, total, only, List.map, List.sum_cons, List.sum_nil, e1, e2, e3, e4, e5, ite_true, ite_false]
      omega
    · cases b
      · exact ⟨h6.2.2, by have := h6.2.1; simp only [next, Bool.false_eq_true, ite_false, ite_true]; omega⟩
      · exact ⟨h6.1.2, by have := h6.1.1; simp only [next, ite_true]; omega⟩

theorem next_ok (r : Row) (s : Six) (h : r.ok) : (next r s).ok :=
  (six_total (v := fun _ => 0) (fun _ _ => ⟨rfl, rfl⟩) r s h).2.1
theorem finish_ok (w : List Six) : ∀ r : Row, r.ok → (finish r w).ok := by
  induction w with
  | nil => intro r h; exact h
  | cons s w ih => intro r h; exact ih _ (next_ok r s h)

/-- The sum of `v` over the starts of the sixes `w`, rung from `r`. -/
def along (v : Row → Int) (r : Row) : List Six → Int
  | [] => 0
  | s :: w => v r + along v (next r s) w

/-- Added up over all rows of the right parity, `v` gives three times its sum over the sixes. -/
theorem ring_total {v : Row → Int} (hv : OfSix v) (w : List Six) : ∀ r : Row, r.ok → total (only v (odd r)) (ring r w) = 3 * along v r w := by
  induction w with
  | nil => intro r _; rfl
  | cons s w ih =>
    intro r h
    have ⟨a, b, c⟩ := six_total hv r s h
    have d := ih _ b
    rw [c] at d
    rw [ring, total_append, a, d, along]; omega

/-! ## Equal parts have equal sums -/
theorem name_next (g : Bell → Bell) (r : Row) (s : Six) : next (name g r) s = name g (next r s) := by
  obtain ⟨q, b⟩ := s; cases q <;> cases b <;> rfl
theorem name_finish (g : Bell → Bell) (w : List Six) : ∀ r, finish (name g r) w = name g (finish r w) := by
  induction w with
  | nil => intro r; rfl
  | cons s w ih => intro r; rw [finish, name_next, ih, finish]

/-- The relabelling `g` doesn't change the value of a row. -/
def Kept (g : Bell → Bell) (v : Row → Int) : Prop := ∀ r : Row, r.ok → v (name g r) = v r

theorem along_name {g : Bell → Bell} {v : Row → Int} (kept : Kept g v) (w : List Six) : ∀ r : Row, r.ok → along v (name g r) w = along v r w := by
  induction w with
  | nil => intro r _; rfl
  | cons s w ih => intro r h; rw [along, along, name_next, ih _ (next_ok r s h), kept r h]

theorem along_append (v : Row → Int) (u w : List Six) : ∀ r, along v r (u ++ w) = along v r u + along v (finish r u) w := by
  induction u with
  | nil => intro r; simp [along, finish]
  | cons s u ih => intro r; simp only [List.cons_append, along, finish, ih]; omega

theorem along_parts {g : Bell → Bell} {v : Row → Int} (kept : Kept g v) (w : List Six) (m : Nat) :
    ∀ r : Row, r.ok → finish r w = name g r → along v r (List.replicate m w).flatten = m * along v r w := by
  induction m with
  | zero => intro r _ _; simp [along]
  | succ m ih =>
    intro r h e
    have h' : (name g r).ok := e ▸ finish_ok w r h
    rw [List.replicate_succ, List.flatten_cons, along_append, e, ih _ h' (by rw [name_finish, e]), along_name kept w r h]
    rw [Int.natCast_succ, Int.add_mul]; omega

/-! ## The clock

`k x y z` is what the clock reads when the bells x, y, z are in the last three places at the start of a six
(so the other four are in the first four). `n` is the number of parts, 5 or 7. -/
structure Clock (n : Nat) (g : Bell → Bell) (k : Bell → Bell → Bell → Int) : Prop where
  order : ∀ x y z, k x y z = k y x z ∧ k x y z = k x z y
  /-- The part end `g` puts the clock on by one. -/
  tick : ∀ x y z, [x, y, z].Nodup → (k (g x) (g y) (g z) - k x y z - 1) % n = 0

/-- How far the hand goes during a six, the shorter way round: from -2 to 2 on a clock with five hours, from -3 to 3 with seven.
The bell in 4ths goes out of the first four places, the bell in 5ths comes in. -/
def hand (n : Nat) (k : Bell → Bell → Bell → Int) (r : Row) : Int := (k r.d r.f r.g - k r.e r.f r.g).bmod n

variable {n : Nat} {g : Bell → Bell} {k : Bell → Bell → Bell → Int}

/-- Step 1. The move of the hand belongs to the six: all three rows have the same four last bells. -/
theorem hand_ofSix : OfSix (hand n k) := fun _ _ => ⟨rfl, rfl⟩

/-- Step 2. The mate of a row: the bells in 4ths and 5ths change places (and two in front, to keep the parity). -/
def mate : Row → Row | ⟨a,b,c,d,e,f,g⟩ => ⟨a,c,b,e,d,f,g⟩

theorem mate_odd (r : Row) (h : r.ok) : odd (mate r) = odd r ∧ (mate r).ok := by
  obtain ⟨a,b,c,d,e,f,g⟩ := r
  simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h
  have bc := inv_swap h.2.1.1; have de := inv_swap h.2.2.2.1.1
  simp only [odd, mate, ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or]
  exact ⟨by omega, by grind⟩

/-- The mate moves the hand as far, but backwards. -/
theorem mate_back (hn : n = 5 ∨ n = 7) (r : Row) : hand n k (mate r) = - hand n k r := by
  obtain ⟨a,b,c',d,e,f,g⟩ := r
  simp only [hand, mate]
  rcases hn with rfl | rfl <;> simp only [Int.bmod_def] <;> omega

/-- What the clock reads at the start of a six. -/
def reading (k : Bell → Bell → Bell → Int) (r : Row) : Int := k r.e r.f r.g

/-- Step 3. After any number of sixes the clock has gone on by what the hand has gone. -/
theorem reading_along (hn : n = 5 ∨ n = 7) (c : Clock n g k) (w : List Six) :
    ∀ r : Row, (reading k (finish r w) - reading k r - along (hand n k) r w) % n = 0 := by
  induction w with
  | nil => intro r; simp [finish, along]
  | cons s w ih =>
    intro r
    have e : reading k (next r s) = k r.d r.f r.g := by
      obtain ⟨q, b⟩ := s
      cases q <;> cases b
      · exact (c.order r.g r.d r.f).1.trans (c.order r.d r.g r.f).2
      · rfl
      · exact (c.order r.g r.d r.f).1.trans (c.order r.d r.g r.f).2
      · rfl
    have := ih (next r s)
    rw [finish, along]
    unfold hand
    rw [e] at this
    unfold hand reading at this
    unfold reading
    rcases hn with rfl | rfl <;> simp only [Int.bmod_def] at this ⊢ <;> omega

/-- Step 4. The part end puts both readings on by one, so it doesn't change the move of the hand. -/
theorem hand_kept (hn : n = 5 ∨ n = 7) (c : Clock n g k) : Kept g (hand n k) := by
  intro r h
  simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h
  have u := c.tick r.d r.f r.g (by simp; grind)
  have v := c.tick r.e r.f r.g (by simp; grind)
  unfold hand name
  rcases hn with rfl | rfl <;> simp only [Int.bmod_def] <;> omega

/-- Step 5. Over the whole extent the hand goes nowhere: every row has its mate. -/
theorem extent_total (hn : n = 5 ∨ n = 7) (i : Nat) (l : List Row) (once : l.Nodup)
    (all : ∀ r, r ∈ l ↔ r.ok) : total (only (hand n k) i) l = 0 := by
  have mm : ∀ r, mate (mate r) = r := fun ⟨_,_,_,_,_,_,_⟩ => rfl
  have back : ∀ m : List Row, (∀ r ∈ m, r.ok) → total (only (hand n k) i) (m.map mate) = - total (only (hand n k) i) m := by
    intro m
    induction m with
    | nil => intro _; rfl
    | cons r m ih =>
      intro h
      have a := ih fun x hx => h x (List.mem_cons_of_mem _ hx)
      have b : only (hand n k) i (mate r) = - only (hand n k) i r := by
        unfold only
        rw [(mate_odd r (h r (List.mem_cons_self ..))).1, mate_back hn]; split <;> omega
      simp only [total, List.map_cons, List.sum_cons] at a b ⊢; omega
  have p : (l.map mate).Perm l := by
    refine (List.perm_ext_iff_of_nodup (once.map mate fun a b ne e => ne (by rw [← mm a, e, mm])) once).2 fun r => ?_
    rw [List.mem_map]
    exact ⟨fun ⟨s, hs, e⟩ => e ▸ (all _).2 (mate_odd s ((all s).1 hs)).2, fun hr => ⟨mate r, (all _).2 (mate_odd r ((all r).1 hr)).2, mm r⟩⟩
  have := back l fun r hr => (all r).1 hr
  rw [total_perm p] at this; omega

/-- The heart of the matter: `n` equal parts, with a part end that moves the hand of some clock on by one, are never an extent. -/
theorem no_parts (hn : n = 5 ∨ n = 7) (c : Clock n g k) (r : Row) (w : List Six) (h : r.ok) (part : finish r w = name g r)
    (once : (ring r (List.replicate n w).flatten).Nodup) (all : ∀ s, s ∈ ring r (List.replicate n w).flatten ↔ s.ok) : False := by
  have a := extent_total (k := k) hn (odd r) _ once all
  rw [ring_total hand_ofSix _ r h, along_parts (hand_kept hn c) w n r h part] at a
  have z : along (hand n k) r w = 0 := by rcases hn with rfl | rfl <;> omega
  have b := reading_along hn c w r
  rw [z, part] at b
  simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h
  have d := c.tick r.e r.f r.g (by simp; grind)
  simp only [reading, name] at b
  rcases hn with rfl | rfl <;> omega

/-! ## Every part end has a clock

Take a bell `x` that moves and follow it through the parts: 0 for `x` itself, 1 for the bell it becomes after one part, and so on. These are
5 or 7 different bells. The clock reads the average of the numbers in the last three places, worked out modulo 5 or 7 (dividing by 2 or 3
is possible there); bells without a number are left out. -/
def pow (g : Bell → Bell) : Nat → Bell → Bell
  | 0, b => b
  | i+1, b => g (pow g i b)

theorem pow_add (g : Bell → Bell) (i j : Nat) (b : Bell) : pow g (i + j) b = pow g i (pow g j b) := by
  induction i with
  | zero => simp [pow]
  | succ i ih => rw [Nat.succ_add]; simp only [pow, ih]

theorem pow_mul {g : Bell → Bell} {d : Nat} {b : Bell} (h : pow g d b = b) (m : Nat) : pow g (m * d) b = b := by
  induction m with
  | zero => simp [pow]
  | succ m ih => rw [Nat.succ_mul, pow_add, h, ih]

/-- The part end comes back after `n` parts, and `x` moves. Then `x` doesn't come back sooner. -/
theorem no_sooner (hn : n = 5 ∨ n = 7) (per : ∀ b, pow g n b = b) {x : Bell} (mv : g x ≠ x) (d : Nat) (h0 : 0 < d) (h1 : d < n) :
    pow g d x ≠ x := by
  intro h
  have key : ∀ m q, m * d = 1 + q * n → False := fun m q e => mv (by
    have a := pow_mul h m
    rw [e, pow_add, pow_mul (per x) q] at a; exact a)
  rcases hn with rfl | rfl
  · obtain rfl | rfl | rfl | rfl : d = 1 ∨ d = 2 ∨ d = 3 ∨ d = 4 := by omega
    · exact key 1 0 rfl
    · exact key 3 1 rfl
    · exact key 2 1 rfl
    · exact key 4 3 rfl
  · obtain rfl | rfl | rfl | rfl | rfl | rfl : d = 1 ∨ d = 2 ∨ d = 3 ∨ d = 4 ∨ d = 5 ∨ d = 6 := by omega
    · exact key 1 0 rfl
    · exact key 4 1 rfl
    · exact key 5 2 rfl
    · exact key 2 1 rfl
    · exact key 3 2 rfl
    · exact key 6 5 rfl

theorem all_different (hn : n = 5 ∨ n = 7) (per : ∀ b, pow g n b = b) {x : Bell} (mv : g x ≠ x) {i j : Nat} (hi : i < n) (hj : j < n)
    (h : pow g i x = pow g j x) : i = j := by
  have main : ∀ i j, i < j → j < n → pow g i x ≠ pow g j x := fun i j hij hj h =>
    no_sooner hn per mv (n - j + i) (by omega) (by omega) (by
      rw [pow_add, h, ← pow_add, show n - j + j = n by omega, per])
  rcases Nat.lt_trichotomy i j with l | l | l
  · exact absurd h (main i j l hj)
  · exact l
  · exact absurd h.symm (main j i l hi)

/-- The number of a bell; `n` if it has none. -/
def number (n : Nat) (g : Bell → Bell) (x b : Bell) : Nat := (List.range n).findIdx (fun i => pow g i x = b)

theorem number_le (n : Nat) (g : Bell → Bell) (x b : Bell) : number n g x b ≤ n := by
  have := List.findIdx_le_length (xs := List.range n) (p := fun i => decide (pow g i x = b)); simpa [number] using this

theorem number_spec {x b : Bell} (h : number n g x b < n) : pow g (number n g x b) x = b := by
  have h' : (List.range n).findIdx (fun i => decide (pow g i x = b)) < (List.range n).length := by simpa [number] using h
  have := List.findIdx_getElem (w := h')
  simpa [number] using this

theorem number_of (hn : n = 5 ∨ n = 7) (per : ∀ b, pow g n b = b) {x : Bell} (mv : g x ≠ x) {i : Nat} (hi : i < n) :
    number n g x (pow g i x) = i := by
  have l : number n g x (pow g i x) < n := by
    have : (List.range n).findIdx (fun j => decide (pow g j x = pow g i x)) < (List.range n).length :=
      List.findIdx_lt_length_of_exists ⟨i, by simpa using hi, by simp⟩
    simpa [number] using this
  exact all_different hn per mv l hi (number_spec l)

/-- One part later a bell with a number has the next one, and a bell without a number still has none. -/
theorem number_next (hn : n = 5 ∨ n = 7) (per : ∀ b, pow g n b = b) {x : Bell} (mv : g x ≠ x) (b : Bell) :
    number n g x (g b) = if number n g x b = n then n else (number n g x b + 1) % n := by
  have step : ∀ i, i < n → g (pow g i x) = pow g ((i + 1) % n) x := by
    intro i hi
    rcases Nat.lt_or_ge (i + 1) n with l | l
    · rw [Nat.mod_eq_of_lt l]; rfl
    · obtain rfl : n = i + 1 := by omega
      rw [Nat.mod_self]; exact per x
  have le := number_le n g x b
  split
  · rename_i e
    have le' := number_le n g x (g b)
    apply Classical.byContradiction; intro ne
    have s := number_spec (show number n g x (g b) < n by omega)
    -- `g b` is some bell on the way of `x`; one part earlier `b` was on it, too
    have back : pow g (n - 1) (g b) = b := by
      have := per b
      rwa [show n = n - 1 + 1 by omega, pow_add] at this
    have wrap : ∀ m, pow g m x = pow g (m % n) x := fun m => by
      conv => lhs; rw [← Nat.div_add_mod m n, Nat.add_comm, pow_add, Nat.mul_comm, pow_mul (per x)]
    have this : pow g ((n - 1 + number n g x (g b)) % n) x = b := by rw [← wrap, pow_add, s, back]
    have lt : (n - 1 + number n g x (g b)) % n < n := Nat.mod_lt _ (by omega)
    rw [← this, number_of hn per mv lt] at e; omega
  · have lt : number n g x b < n := by omega
    have s := number_spec lt
    conv => lhs; rw [← s, step _ lt]
    exact number_of hn per mv (Nat.mod_lt _ (by omega))

/-- The average of up to three numbers modulo `n`; `n` itself stands for "no number". -/
def average (n a b c : Nat) : Int :=
  let l := [a, b, c].filter (· ≠ n)
  l.sum * (if n = 5 then [0, 1, 3, 2][l.length]! else [0, 1, 4, 5][l.length]!)
def up (n a : Nat) : Nat := if a = n then n else (a + 1) % n

theorem average5 : ∀ a b c : Fin 6, ¬ (a = 5 ∧ b = 5 ∧ c = 5) →
    (average 5 (up 5 a) (up 5 b) (up 5 c) - average 5 a b c - 1) % 5 = 0 := by decide
theorem average7 : ∀ a b c : Fin 8, ¬ (a = 7 ∧ b = 7 ∧ c = 7) →
    (average 7 (up 7 a) (up 7 b) (up 7 c) - average 7 a b c - 1) % 7 = 0 := by decide +kernel
theorem average_order (n a b c : Nat) : average n a b c = average n b a c ∧ average n a b c = average n a c b := by
  constructor <;> (unfold average; simp only [List.filter]; repeat' split) <;> simp_all <;> grind

theorem crowd (l : List Bell) (h : l.Nodup) : l.length ≤ 7 := by
  have := h.length_le_of_subset (l₂ := [0, 1, 2, 3, 4, 5, 6]) (fun x _ => (by decide : ∀ x : Bell, x ∈ [0, 1, 2, 3, 4, 5, 6]) x)
  simpa using this

theorem clock_of (hn : n = 5 ∨ n = 7) (per : ∀ b, pow g n b = b) {x : Bell} (mv : g x ≠ x) :
    Clock n g fun a b c => average n (number n g x a) (number n g x b) (number n g x c) where
  order a b c := average_order ..
  tick a b c h := by
    have some : ¬ (number n g x a = n ∧ number n g x b = n ∧ number n g x c = n) := by
      -- otherwise there would be `n + 3` different bells
      intro ⟨ha, hb, hc⟩
      have out : ∀ y, number n g x y = n → y ∉ (List.range n).map (fun i => pow g i x) := by
        intro y hy hm
        obtain ⟨i, hi, rfl⟩ := List.mem_map.1 hm
        rw [number_of hn per mv (List.mem_range.1 hi)] at hy
        exact absurd (List.mem_range.1 hi) (by omega)
      have way : ((List.range n).map fun i => pow g i x).Nodup := by
        refine List.pairwise_map.2 (List.Pairwise.imp_of_mem ?_ List.nodup_range)
        intro i j hi hj ne e
        exact ne (all_different hn per mv (List.mem_range.1 hi) (List.mem_range.1 hj) e)
      have := crowd ([a, b, c] ++ (List.range n).map fun i => pow g i x) (List.nodup_append.2 ⟨h, way, by
        intro y hy z hz e
        subst e
        simp only [List.mem_cons, List.not_mem_nil, or_false] at hy
        rcases hy with rfl | rfl | rfl
        · exact out _ ha hz
        · exact out _ hb hz
        · exact out _ hc hz⟩)
      simp at this; omega
    have la := number_le n g x a; have lb := number_le n g x b; have lc := number_le n g x c
    rw [number_next hn per mv a, number_next hn per mv b, number_next hn per mv c]
    generalize number n g x a = a' at *; generalize number n g x b = b' at *; generalize number n g x c = c' at *
    rcases hn with rfl | rfl
    · exact average5 ⟨a', by omega⟩ ⟨b', by omega⟩ ⟨c', by omega⟩ (fun ⟨p, q, s⟩ => some ⟨congrArg Fin.val p, congrArg Fin.val q, congrArg Fin.val s⟩)
    · exact average7 ⟨a', by omega⟩ ⟨b', by omega⟩ ⟨c', by omega⟩ (fun ⟨p, q, s⟩ => some ⟨congrArg Fin.val p, congrArg Fin.val q, congrArg Fin.val s⟩)

/-! ## From one part to its part end -/

theorem all_there (r : Row) (h : r.ok) (b : Bell) : b ∈ r.bells := by
  apply Classical.byContradiction; intro hb
  have := crowd (b :: r.bells) (List.nodup_cons.2 ⟨hb, h⟩)
  simp [bells] at this

theorem part_end (r t : Row) (h : r.ok) : ∃ g : Bell → Bell, t = name g r := by
  refine ⟨fun y => if y = r.a then t.a else if y = r.b then t.b else if y = r.c then t.c else if y = r.d then t.d
    else if y = r.e then t.e else if y = r.f then t.f else t.g, ?_⟩
  obtain ⟨a,b,c,d,e,f,g⟩ := r; obtain ⟨a',b',c',d',e',f',g'⟩ := t
  simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h
  simp only [name, Row.mk.injEq]
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> grind

theorem name_eq {r : Row} (h : r.ok) {p q : Bell → Bell} (e : name p r = name q r) (b : Bell) : p b = q b := by
  have hb := all_there r h b
  simp only [name, Row.mk.injEq] at e
  simp only [bells, List.mem_cons, List.not_mem_nil, or_false] at hb
  obtain ⟨e1, e2, e3, e4, e5, e6, e7⟩ := e
  rcases hb with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> assumption

theorem finish_append (u w : List Six) : ∀ r, finish r (u ++ w) = finish (finish r u) w := by
  induction u with
  | nil => intro r; rfl
  | cons s u ih => intro r; exact ih _
theorem ring_append (u w : List Six) : ∀ r, ring r (u ++ w) = ring r u ++ ring (finish r u) w := by
  induction u with
  | nil => intro r; rfl
  | cons s u ih => intro r; simp only [List.cons_append, ring, finish, ih, List.append_assoc]

theorem finish_parts {r : Row} {w : List Six} (e : finish r w = name g r) (m : Nat) :
    finish r (List.replicate m w).flatten = name (pow g m) r := by
  induction m with
  | zero => rfl
  | succ m ih => rw [List.replicate_succ, List.flatten_cons, finish_append, e, name_finish, ih]; rfl

/-- Changes make rows out of rows. -/
theorem ring_ok (w : List Six) : ∀ r : Row, r.ok → ∀ s ∈ ring r w, s.ok := by
  induction w with
  | nil => intro r _ s hs; simp [ring] at hs
  | cons x w ih =>
    intro r h s hs
    rcases List.mem_append.1 hs with hs | hs
    · have a1 := fun r h => (flips r h).1.2; have a3 := fun r h => (flips r h).2.1.2
      obtain ⟨q, b⟩ := x
      cases q <;> simp only [six, ite_true, Bool.false_eq_true, ite_false, List.mem_cons, List.not_mem_nil, or_false] at hs <;>
        rcases hs with rfl | rfl | rfl | rfl | rfl | rfl <;>
        first | exact h | (repeat' first | exact h | apply a1 | apply a3)
    · exact ih _ (next_ok r x h) s hs

/-- An extent of whole sixes in `n` equal parts, two or more, has a part end: a relabelling that comes back after `n` times and moves a bell. -/
theorem part_end_moves (hn : 2 ≤ n) (r : Row) (w : List Six) (h : r.ok) (round : finish r (List.replicate n w).flatten = r)
    (once : (ring r (List.replicate n w).flatten).Nodup) (every : ∀ s : Row, s.ok → s ∈ ring r (List.replicate n w).flatten) :
    ∃ g : Bell → Bell, finish r w = name g r ∧ (∀ b, pow g n b = b) ∧ ∃ x, g x ≠ x := by
  obtain ⟨g, e⟩ := part_end r (finish r w) h
  refine ⟨g, e, name_eq h (q := id) (by rw [← finish_parts e, round]; rfl), ?_⟩
  -- or the second part would begin with the row of the first
  apply Classical.byContradiction; intro no
  have id' : ∀ x, g x = x := fun x => Classical.byContradiction fun hx => no ⟨x, hx⟩
  have e' : finish r w = r := by rw [e]; simp only [name, id']
  obtain ⟨m, rfl⟩ : ∃ m, n = m + 2 := ⟨n - 2, by omega⟩
  rw [List.replicate_succ, List.replicate_succ, List.flatten_cons, List.flatten_cons, ring_append, ring_append, e'] at once
  cases w with
  | nil => have := every r h; simp [ring] at this
  | cons s w =>
    have start : r ∈ ring r (s :: w) := by simp [ring, six]; split <;> simp
    exact (List.nodup_append.1 once).2.2 r start r (List.mem_append.2 (Or.inl start)) rfl

/-- An extent of whole sixes, slow and quick as you like, is not in 5 or 7 equal parts. -/
theorem no_five_seven (hn : n = 5 ∨ n = 7) (r : Row) (w : List Six) (h : r.ok) (round : finish r (List.replicate n w).flatten = r)
    (once : (ring r (List.replicate n w).flatten).Nodup) (every : ∀ s : Row, s.ok → s ∈ ring r (List.replicate n w).flatten) : False := by
  obtain ⟨g, e, per, x, mv⟩ := part_end_moves (by omega) r w h round once every
  exact no_parts hn (clock_of hn per mv) r w h e once fun s => ⟨ring_ok _ r h s, every s⟩

end Heart
