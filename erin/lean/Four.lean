import Two

/-!
# No four parts, no six, no nine: the heart

The words are in `../../stedman/exact-parts.md`. The last three bells at the start of a six, read as a circle, are what counts: a six takes the
circle (e f g) to (d f g). For four parts the circles can be coloured black and white so that the part end changes the colour of each.
-/
namespace Heart
open Row

/-! ## All rows, one after the other -/
def seven : List Bell := [⟨0, by decide⟩, ⟨1, by decide⟩, ⟨2, by decide⟩, ⟨3, by decide⟩, ⟨4, by decide⟩, ⟨5, by decide⟩, ⟨6, by decide⟩]
def isIn (b : Bell) : List Bell → Bool
  | [] => false
  | c :: u => bif Nat.beq b.val c.val then true else isIn b u
def rest (u : List Bell) : List Bell := seven.filter fun b => !isIn b u
theorem isIn_iff (b : Bell) (u : List Bell) : (!isIn b u) = true ↔ b ∉ u := by
  induction u with
  | nil => simp [isIn]
  | cons c u ih =>
    have e : Nat.beq b.val c.val = decide (b = c) := by
      rw [Bool.eq_iff_iff, decide_eq_true_eq, Fin.ext_iff, Nat.beq_eq]
    rw [isIn, e]
    by_cases q : b = c <;> simp_all
def allRows : List Row :=
  seven.flatMap fun a => (rest [a]).flatMap fun b => (rest [a, b]).flatMap fun c => (rest [a, b, c]).flatMap fun d =>
  (rest [a, b, c, d]).flatMap fun e => (rest [a, b, c, d, e]).flatMap fun f => (rest [a, b, c, d, e, f]).map fun g => ⟨a, b, c, d, e, f, g⟩


/-- The same list made in a quicker way: one bell after the other is taken out of those that are left. The checks below use it. -/
def picks : List Bell → List Bell → List (Bell × List Bell)
  | _, [] => []
  | u, b :: l => (b, u ++ l) :: picks (u ++ [b]) l
def go : Nat → List Bell → List Bell → List Row → List Row
  | 0, [g, f, e, d, c, b, a], _, more => ⟨a, b, c, d, e, f, g⟩ :: more
  | 0, _, _, more => more
  | n+1, done, left, more => (picks [] left).foldr (fun p more => go n (p.1 :: done) p.2 more) more
def quickRows : List Row := go 7 [] seven []
theorem same_rows : quickRows = allRows := by decide +kernel

theorem in_seven : ∀ b : Bell, b ∈ seven := by decide
theorem mem_allRows (r : Row) : r ∈ allRows ↔ r.ok := by
  obtain ⟨a, b, c, d, e, f, g⟩ := r
  simp only [allRows, List.mem_flatMap, List.mem_map, rest, List.mem_filter, isIn_iff, in_seven, true_and, Row.mk.injEq,
    ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or]
  constructor
  · rintro ⟨a', b', hb, c', hc, d', hd, e', he, f', hf, g', hg, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩; grind
  · intro h; exact ⟨a, b, by grind, c, by grind, d, by grind, e, by grind, f, by grind, g, by grind, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/-- The rows stand there in rising order, so none stands there twice. -/
def code (r : Row) : Nat := r.bells.foldl (fun n b => 7 * n + b.val) 0
def rising : Nat → List Nat → Bool
  | _, [] => true
  | n, m :: l => decide (n < m) && rising m l
theorem rising_nodup : ∀ (l : List Nat) (n : Nat), rising n l = true → (n :: l).Nodup ∧ ∀ m ∈ l, n < m := by
  intro l
  induction l with
  | nil => intro n _; simp
  | cons m l ih =>
    intro n h
    simp only [rising, Bool.and_eq_true, decide_eq_true_eq] at h
    have ⟨a, b⟩ := ih m h.2
    have up : ∀ k ∈ m :: l, n < k := by
      intro k hk; rcases List.mem_cons.1 hk with rfl | hk
      · exact h.1
      · have := b k hk; omega
    exact ⟨List.nodup_cons.2 ⟨fun hn => by have := up n hn; omega, a⟩, up⟩
theorem allRows_nodup : allRows.Nodup := by
  have h : rising 0 (allRows.map code) = true := by rw [← same_rows]; decide +kernel
  exact List.Pairwise.of_map code (fun a b h e => h (e ▸ rfl)) (List.nodup_cons.1 (rising_nodup _ _ h).1).2

/-! ## New names keep the parity of every row or change it for every row -/
theorem name_ok {h : Bell → Bell} (inj : ∀ a b, h a = h b → a = b) (r : Row) (hr : r.ok) : (name h r).ok :=
  hr.map h fun a b ne e => ne (inj a b e)

theorem odd_lt (r : Row) : odd r < 2 := by obtain ⟨_,_,_,_,_,_,_⟩ := r; exact Nat.mod_lt _ (by decide)

/-- Do the new names `h` change the parity of `r`? 0 for no, 1 for yes. -/
def turned (h : Bell → Bell) (r : Row) : Nat := (odd (name h r) + odd r) % 2

theorem turned_change {h : Bell → Bell} (inj : ∀ a b, h a = h b → a = b) (r : Row) (hr : r.ok) :
    turned h (p1 r) = turned h r ∧ turned h (p3 r) = turned h r ∧ turned h (p5 r) = turned h r ∧ turned h (p7 r) = turned h r := by
  have a := flips r hr
  have b := flips _ (name_ok inj r hr)
  have e1 : name h (p1 r) = p1 (name h r) := rfl
  have e3 : name h (p3 r) = p3 (name h r) := rfl
  have e5 : name h (p5 r) = p5 (name h r) := rfl
  have e7 : name h (p7 r) = p7 (name h r) := rfl
  unfold turned
  rw [e1, e3, e5, e7]
  omega

theorem turned_ring {h : Bell → Bell} (inj : ∀ a b, h a = h b → a = b) (w : List Six) :
    ∀ r : Row, r.ok → (∀ s ∈ ring r w, turned h s = turned h r) ∧ turned h (finish r w) = turned h r := by
  induction w with
  | nil => intro r _; exact ⟨by simp [ring], rfl⟩
  | cons x w ih =>
    intro r hr
    have t := fun r hr => turned_change inj r hr
    have k := fun r hr => flips r hr
    have six_ : (∀ s ∈ six r x, turned h s = turned h r) ∧ turned h (next r x) = turned h r := by
      obtain ⟨q, b⟩ := x
      cases q
      · have o1 := (k r hr).2.1.2; have o2 := (k _ o1).1.2; have o3 := (k _ o2).2.1.2; have o4 := (k _ o3).1.2; have o5 := (k _ o4).2.1.2
        have e1 := (t r hr).2.1; have e2 := (t _ o1).1; have e3 := (t _ o2).2.1; have e4 := (t _ o3).1; have e5 := (t _ o4).2.1
        refine ⟨?_, ?_⟩
        · simp only [six, Bool.false_eq_true, ite_false, List.mem_cons, List.not_mem_nil, or_false]
          rintro s (rfl | rfl | rfl | rfl | rfl | rfl) <;> omega
        · cases b
          · have := (t _ o5).2.2.2; simp only [next, Bool.false_eq_true, ite_false]; omega
          · have := (t _ o5).2.2.1; simp only [next, Bool.false_eq_true, ite_false, ite_true]; omega
      · have o1 := (k r hr).1.2; have o2 := (k _ o1).2.1.2; have o3 := (k _ o2).1.2; have o4 := (k _ o3).2.1.2; have o5 := (k _ o4).1.2
        have e1 := (t r hr).1; have e2 := (t _ o1).2.1; have e3 := (t _ o2).1; have e4 := (t _ o3).2.1; have e5 := (t _ o4).1
        refine ⟨?_, ?_⟩
        · simp only [six, ite_true, List.mem_cons, List.not_mem_nil, or_false]
          rintro s (rfl | rfl | rfl | rfl | rfl | rfl) <;> omega
        · cases b
          · have := (t _ o5).2.2.2; simp only [next, Bool.false_eq_true, ite_false, ite_true]; omega
          · have := (t _ o5).2.2.1; simp only [next, ite_true]; omega
    have ⟨i1, i2⟩ := ih _ (next_ok r x hr)
    refine ⟨fun s hs => ?_, by rw [finish, i2, six_.2]⟩
    rcases List.mem_append.1 hs with hs | hs
    · exact six_.1 s hs
    · rw [i1 s hs, six_.2]

/-! ## Adding up over an extent after giving new names -/

/-- New names can be taken back. -/
theorem back_names {h : Bell → Bell} (inj : ∀ a b, h a = h b → a = b) : ∃ k : Bell → Bell, ∀ b, h (k b) = b := by
  have ex : ∀ b, ∃ a, h a = b := by
    intro b
    have := all_there (name h ⟨0, 1, 2, 3, 4, 5, 6⟩) (name_ok inj _ (by decide)) b
    simp only [bells, name, List.mem_cons, List.not_mem_nil, or_false] at this
    rcases this with e | e | e | e | e | e | e <;> exact ⟨_, e.symm⟩
  exact ⟨fun b => Classical.choose (ex b), fun b => Classical.choose_spec (ex b)⟩

/-- `u` added up over all rows of a parity: the same with new names, for the same parity or for the other one. -/
theorem total_named {h : Bell → Bell} (inj : ∀ a b, h a = h b → a = b) (u : Row → Int) (r : Row) (w : List Six) (hr : r.ok)
    (once : (ring r w).Nodup) (every : ∀ s : Row, s.ok → s ∈ ring r w) (c : Int)
    (all : ∀ i < 2, total (only u i) allRows = c) : total (only (fun s => u (name h s)) (odd r)) (ring r w) = c := by
  have t := (turned_ring inj w r hr).1
  -- the parity that the renamed rows have
  have j := odd_lt r; have j' := odd_lt (name h r)
  have a : total (only (fun s => u (name h s)) (odd r)) (ring r w) = total (only u (odd (name h r))) ((ring r w).map (name h)) := by
    unfold total
    rw [List.map_map]
    refine congrArg List.sum (List.map_congr_left fun s hs => ?_)
    have e := t s hs
    have k := odd_lt s; have k' := odd_lt (name h s)
    unfold turned at e
    simp only [only, Function.comp]
    by_cases q : odd s = odd r
    · rw [ite_eq_left q, ite_eq_left (by omega)]
    · rw [ite_eq_right q, ite_eq_right (by omega)]
  have injr : ∀ a b : Row, name h a = name h b → a = b := by
    intro ⟨_,_,_,_,_,_,_⟩ ⟨_,_,_,_,_,_,_⟩ e
    simp only [name, Row.mk.injEq] at e ⊢
    obtain ⟨e1, e2, e3, e4, e5, e6, e7⟩ := e
    exact ⟨inj _ _ e1, inj _ _ e2, inj _ _ e3, inj _ _ e4, inj _ _ e5, inj _ _ e6, inj _ _ e7⟩
  have okl := ring_ok w r hr
  obtain ⟨k, hk⟩ := back_names inj
  have injk : ∀ a b, k a = k b → a = b := fun a b e => by rw [← hk a, ← hk b, e]
  have p : ((ring r w).map (name h)).Perm allRows := by
    refine (List.perm_ext_iff_of_nodup (once.map (name h) fun a b ne e => ne (injr a b e)) allRows_nodup).2 fun s => ?_
    rw [mem_allRows, List.mem_map]
    refine ⟨fun ⟨x, hx, e⟩ => e ▸ name_ok inj x (okl x hx), fun hs => ⟨name k s, every _ (name_ok injk s hs), ?_⟩⟩
    simp only [name, hk]
  rw [a, total_perm p, all _ j']

/-! ## The part end of four parts -/

/-- 0 to 1 to 2 to 3 to 0, 4 and 5 swap, 6 stays. -/
def turn (p : Bell) : Bell := ([1, 2, 3, 0, 5, 4, 6] : List Bell).getD p.val 0

/-- A colouring of the 70 circles, 35 black and 35 white. The big number is a table: its binary digit no. 49p + 7q + s says whether the circle (p q s)
is white. It was made by going round each ring of circles that `turn` carries into each other, with the two colours in turn. That it is right is
proved in the next two lines. -/
def colour (p q s : Bell) : Bool :=
  Nat.testBit 5784283662643811631229707495380961268301193028345911557542953108214019155672590760788308744764045824 (49 * p.val + 7 * q.val + s.val)

/-- It is a colouring of circles: it doesn't matter where one begins to read. -/
theorem colour_circle : ∀ p q s : Bell, colour p q s = colour q s p := by decide +kernel
/-- The part end changes the colour of every circle. -/
theorem colour_turn : ∀ p q s : Bell, [p, q, s].Nodup → colour (turn p) (turn q) (turn s) = !colour p q s := by decide +kernel

/-- 1 for the rows with a property, 0 for the others. -/
def ones (u : Row → Bool) (r : Row) : Int := if u r then 1 else 0

/-- The rows of parity `i` with the property `u`, counted. (`total` does the same; this way Lean is quicker.) -/
def count (u : Row → Bool) (i : Nat) : List Row → Nat
  | [] => 0
  | r :: l => bif u r && Nat.beq (odd r) i then count u i l + 1 else count u i l
theorem count_total (u : Row → Bool) (i : Nat) (l : List Row) : total (only (ones u) i) l = count u i l := by
  induction l with
  | nil => rfl
  | cons r l ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    rw [ih]
    have e : Nat.beq (odd r) i = decide (odd r = i) := by
      by_cases q : odd r = i
      · rw [q]; simp
      · simp only [q, decide_false]; exact Bool.eq_false_iff.2 fun h => q (Nat.eq_of_beq_eq_true h)
    simp only [count, only, ones, e]
    cases u r <;> by_cases q : odd r = i <;> simp [q] <;> omega

/-- The six that starts with this row leads from a circle to one of the other colour. -/
def changing (r : Row) : Bool := colour r.d r.f r.g != colour r.e r.f r.g
theorem changing_count : count changing 0 allRows = 840 ∧ count changing 1 allRows = 840 := by
  rw [← same_rows]; decide +kernel

/-! ## Powers of the part end -/
theorem parts_of_parts {α : Type} (w : List α) (m q : Nat) :
    (List.replicate (m * q) w).flatten = (List.replicate m (List.replicate q w).flatten).flatten := by
  induction m with
  | zero => simp
  | succ m ih => rw [Nat.succ_mul, Nat.add_comm, ← List.replicate_append_replicate, List.flatten_append, ih, List.replicate_succ, List.flatten_cons]

theorem inj_of_pow {g : Bell → Bell} {n : Nat} (per : ∀ b, pow g (n + 1) b = b) : ∀ a b, g a = g b → a = b := by
  intro a b e
  have x := per a; have y := per b
  rw [pow_add] at x y
  rw [← x, ← y]; exact congrArg (pow g n) e

/-- `m` times `q` parts: `q` parts together have a part end, too, and it moves a bell. -/
theorem part_end_power {m q : Nat} (hm : 2 ≤ m) {g : Bell → Bell} (r : Row) (w : List Six) (h : r.ok) (e : finish r w = name g r)
    (round : finish r (List.replicate (m * q) w).flatten = r) (once : (ring r (List.replicate (m * q) w).flatten).Nodup)
    (every : ∀ s : Row, s.ok → s ∈ ring r (List.replicate (m * q) w).flatten) :
    finish r (List.replicate q w).flatten = name (pow g q) r ∧ ∃ x, pow g q x ≠ x := by
  rw [parts_of_parts] at round once every
  obtain ⟨g', e', _, x, mv⟩ := part_end_moves hm r _ h round once every
  have f := finish_parts e q
  exact ⟨f, x, by rw [← name_eq h (e'.symm.trans f) x]; exact mv⟩

theorem finish_odd (w : List Six) : ∀ r : Row, r.ok → odd (finish r w) = odd r := by
  induction w with
  | nil => intro r _; rfl
  | cons s w ih =>
    intro r h
    have ⟨_, b, c⟩ := six_total (v := fun _ => 0) (fun _ _ => ⟨rfl, rfl⟩) r s h
    rw [finish, ih _ b, c]

/-- The part end as a row: what it makes of 1234567. It is an even row. -/
def plainRow : Row := ⟨0, 1, 2, 3, 4, 5, 6⟩
theorem as_row (g : Bell → Bell) : bellIn (name g plainRow) = g := by
  funext p; match p with | 0 | 1 | 2 | 3 | 4 | 5 | 6 => rfl
theorem as_row_even {g : Bell → Bell} (inj : ∀ a b, g a = g b → a = b) (r : Row) (w u : List Six) (h : r.ok) (e : finish r w = name g r)
    (every : ∀ s : Row, s.ok → s ∈ ring r u) : odd (name g plainRow) = 0 := by
  have a := (turned_ring inj u r h).1 _ (every plainRow (by decide))
  have b := finish_odd w r h
  rw [e] at b
  have c : odd plainRow = 0 := by decide
  have d := odd_lt (name g plainRow)
  unfold turned at a; omega

/-! ## Four parts -/

/-- The bells in the order in which a part end `t` of order four carries them: four in a ring, two that swap, one that stays. -/
def order4 (t : Row) : Row :=
  let g := bellIn t
  let x := (seven.find? fun p => pow g 2 p != p).getD 0
  let u := (seven.find? fun p => pow g 2 p == p && g p != p).getD 0
  ⟨x, g x, pow g 2 x, pow g 3 x, u, g u, (seven.find? fun p => g p == p).getD 0⟩
def check4 (t : Row) : Bool :=
  !(Nat.beq (odd t) 0 && seven.all (fun p => pow (bellIn t) 4 p == p) && seven.any fun p => pow (bellIn t) 2 p != p) ||
    (decide (order4 t).ok && seven.all fun p => place (order4 t) (bellIn t p) == turn (place (order4 t) p))
/-- All 5040 renamings, looked through one by one. -/
theorem all4 : allRows.all check4 = true := by
  rw [← same_rows]; decide +kernel

/-- The circle at the back has its old colour again, or it hasn't, as the number of changing sixes is even or odd. -/
def back (r : Row) : Bool := colour r.e r.f r.g
theorem back_along (h : Bell → Bell) (w : List Six) : ∀ r : Row,
    back (name h (finish r w)) = (back (name h r) ^^ decide (along (ones fun s => changing (name h s)) r w % 2 = 1)) := by
  induction w with
  | nil => intro r; simp [finish, along]
  | cons s w ih =>
    intro r
    have e : back (name h (next r s)) = colour (h r.d) (h r.f) (h r.g) := by
      obtain ⟨q, b⟩ := s
      cases q <;> cases b
      · exact colour_circle _ _ _
      · rfl
      · exact colour_circle _ _ _
      · rfl
    rw [finish, ih, e, along]
    generalize along (ones fun s => changing (name h s)) (next r s) w = a
    have c : changing (name h r) = (colour (h r.d) (h r.f) (h r.g) != back (name h r)) := rfl
    simp only [ones, c]
    cases colour (h r.d) (h r.f) (h r.g) <;> cases back (name h r) <;> simp [odd_next]

/-- An extent of whole sixes, slow and quick as you like, is not in four equal parts. -/
theorem no_four (r : Row) (w : List Six) (h : r.ok) (round : finish r (List.replicate 4 w).flatten = r)
    (once : (ring r (List.replicate 4 w).flatten).Nodup) (every : ∀ s : Row, s.ok → s ∈ ring r (List.replicate 4 w).flatten) : False := by
  obtain ⟨g, e, per, _⟩ := part_end_moves (by omega) r w h round once every
  have inj := inj_of_pow per
  obtain ⟨_, x, mv⟩ := part_end_power (m := 2) (q := 2) (by omega) r w h e round once every
  -- the shape of the part end
  have ch := List.all_eq_true.1 all4 (name g plainRow) ((mem_allRows _).2 (name_ok inj _ (by decide)))
  have ev := as_row_even inj r w _ h e every
  simp only [check4, as_row, ev, Nat.beq_refl, Bool.true_and, Bool.or_eq_true, Bool.not_eq_true', Bool.and_eq_false_iff, Bool.and_eq_true,
    decide_eq_true_eq] at ch
  rcases ch with ch | ⟨ok4, sh⟩
  · rcases ch with ch | ch
    · rw [List.all_eq_false] at ch; obtain ⟨p, _, hp⟩ := ch; simp [per p] at hp
    · rw [List.any_eq_false] at ch; have := ch x (in_seven x); simp [mv] at this
  generalize order4 (name g plainRow) = s0 at ok4 sh
  have shape : ∀ p, place s0 (g p) = turn (place s0 p) := fun p => by simpa using List.all_eq_true.1 sh p (in_seven p)
  have injs : ∀ a b, place s0 a = place s0 b → a = b := fun a b q => by rw [← bellIn_place s0 ok4 a, q, bellIn_place s0 ok4]
  have three : ∀ a b c : Bell, a ≠ b → a ≠ c → b ≠ c →
      colour (place s0 (g a)) (place s0 (g b)) (place s0 (g c)) = !colour (place s0 a) (place s0 b) (place s0 c) := by
    intro a b c ab ac bc
    rw [shape, shape, shape]
    refine colour_turn _ _ _ ?_
    simp only [List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or, not_false_eq_true, List.nodup_nil, and_true]
    exact ⟨⟨fun q => ab (injs _ _ q), fun q => ac (injs _ _ q)⟩, fun q => bc (injs _ _ q)⟩
  -- the part end carries changing sixes to changing sixes
  have kept : Kept g (ones fun s => changing (name (place s0) s)) := by
    intro s hs
    simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at hs
    have a := three s.d s.f s.g (by grind) (by grind) (by grind)
    have b := three s.e s.f s.g (by grind) (by grind) (by grind)
    have c : changing (name (place s0) (name g s)) = changing (name (place s0) s) := by
      show (colour (place s0 (g s.d)) (place s0 (g s.f)) (place s0 (g s.g)) != colour (place s0 (g s.e)) (place s0 (g s.f)) (place s0 (g s.g))) = _
      rw [a, b]; show _ = (colour (place s0 s.d) (place s0 s.f) (place s0 s.g) != colour (place s0 s.e) (place s0 s.f) (place s0 s.g))
      cases colour (place s0 s.d) (place s0 s.f) (place s0 s.g) <;> cases colour (place s0 s.e) (place s0 s.f) (place s0 s.g) <;> rfl
    simp only [ones, c]
  have t := total_named injs (ones changing) r _ h once every 840 (by
    intro i hi
    rw [count_total]
    rcases (by omega : i = 0 ∨ i = 1) with rfl | rfl
    · rw [changing_count.1]; rfl
    · rw [changing_count.2]; rfl)
  have t : total (only (ones fun s => changing (name (place s0) s)) (odd r)) (ring r (List.replicate 4 w).flatten) = 840 := t
  rw [ring_total (fun _ _ => ⟨rfl, rfl⟩) _ r h, along_parts kept w 4 r h e] at t
  have l := back_along (place s0) w r
  rw [e, show along (ones fun s => changing (name (place s0) s)) r w = 70 by omega] at l
  simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h
  have b := three r.e r.f r.g (by grind) (by grind) (by grind)
  have b : back (name (place s0) (name g r)) = !back (name (place s0) r) := b
  rw [b] at l
  simp at l

/-! ## Six parts and nine -/

/-- Two parts of six together turn three bells and leave four alone. The three first, then the four. -/
def order6 (t : Row) : Row :=
  let h := pow (bellIn t) 2
  let x := (seven.find? fun p => h p != p).getD 0
  let l := seven.filter fun p => h p == p
  ⟨x, h x, h (h x), l.getD 0 0, l.getD 1 0, l.getD 2 0, l.getD 3 0⟩
def check6 (t : Row) : Bool :=
  !(Nat.beq (odd t) 0 && seven.all (fun p => pow (bellIn t) 6 p == p) && (seven.any fun p => pow (bellIn t) 2 p != p) &&
      seven.any fun p => pow (bellIn t) 3 p != p) ||
    (decide (order6 t).ok && [(3 : Bell), 4, 5, 6].all fun p => pow (bellIn t) 2 (bellIn (order6 t) p) == bellIn (order6 t) p)
theorem all6 : allRows.all check6 = true := by
  rw [← same_rows]; decide +kernel

/-- No renaming of seven bells comes back after nine times unless it comes back after three. -/
def check9 (t : Row) : Bool :=
  !(seven.all fun p => pow (bellIn t) 9 p == p) || seven.all fun p => pow (bellIn t) 3 p == p
theorem all9 : allRows.all check9 = true := by
  rw [← same_rows]; decide +kernel

/-- The six with these four bells at the back: each parity has three rows of it. -/
def named (r : Row) : Bool := r.d == 3 && r.e == 4 && r.f == 5 && r.g == 6
theorem named_count : count named 0 allRows = 3 ∧ count named 1 allRows = 3 := by
  rw [← same_rows]; decide +kernel

/-- An extent of whole sixes is not in six equal parts: two parts together would carry some six into itself, but the extent has it once. -/
theorem no_six (r : Row) (w : List Six) (h : r.ok) (round : finish r (List.replicate 6 w).flatten = r)
    (once : (ring r (List.replicate 6 w).flatten).Nodup) (every : ∀ s : Row, s.ok → s ∈ ring r (List.replicate 6 w).flatten) : False := by
  obtain ⟨g, e, per, _⟩ := part_end_moves (by omega) r w h round once every
  have inj := inj_of_pow per
  obtain ⟨e2, x, mx⟩ := part_end_power (m := 3) (q := 2) (by omega) r w h e round once every
  obtain ⟨_, y, my⟩ := part_end_power (m := 2) (q := 3) (by omega) r w h e round once every
  have ch := List.all_eq_true.1 all6 (name g plainRow) ((mem_allRows _).2 (name_ok inj _ (by decide)))
  have ev := as_row_even inj r w _ h e every
  simp only [check6, as_row, ev, Nat.beq_refl, Bool.true_and, Bool.or_eq_true, Bool.not_eq_true', Bool.and_eq_false_iff, Bool.and_eq_true,
    decide_eq_true_eq] at ch
  rcases ch with ch | ⟨ok6, sh⟩
  · rcases ch with (ch | ch) | ch
    · rw [List.all_eq_false] at ch; obtain ⟨p, _, hp⟩ := ch; simp [per p] at hp
    · rw [List.any_eq_false] at ch; have := ch x (in_seven x); simp [mx] at this
    · rw [List.any_eq_false] at ch; have := ch y (in_seven y); simp [my] at this
  generalize order6 (name g plainRow) = s0 at ok6 sh
  simp only [List.all_cons, List.all_nil, Bool.and_true, Bool.and_eq_true, beq_iff_eq] at sh
  obtain ⟨f3, f4, f5, f6⟩ := sh
  have injs : ∀ a b, place s0 a = place s0 b → a = b := fun a b q => by rw [← bellIn_place s0 ok6 a, q, bellIn_place s0 ok6]
  have inj2 : ∀ a b, pow g 2 a = pow g 2 b → a = b := fun a b q => inj _ _ (inj _ _ q)
  have stay : ∀ p b, pow g 2 (bellIn s0 p) = bellIn s0 p → (place s0 (pow g 2 b) = p ↔ place s0 b = p) := by
    intro p b fix
    constructor
    · intro q
      have : pow g 2 b = pow g 2 (bellIn s0 p) := by rw [fix, ← q, bellIn_place s0 ok6]
      rw [inj2 _ _ this, place_bellIn s0 ok6]
    · intro q
      have : b = bellIn s0 p := by rw [← q, bellIn_place s0 ok6]
      rw [this, fix, place_bellIn s0 ok6]
  have kept : Kept (pow g 2) (ones fun s => named (name (place s0) s)) := by
    intro s _
    have c : named (name (place s0) (name (pow g 2) s)) = named (name (place s0) s) := by
      rw [Bool.eq_iff_iff]
      simp only [named, name, Bool.and_eq_true, beq_iff_eq, stay _ _ f3, stay _ _ f4, stay _ _ f5, stay _ _ f6]
    simp only [ones, c]
  have t := total_named injs (ones named) r _ h once every 3 (by
    intro i hi
    rw [count_total]
    rcases (by omega : i = 0 ∨ i = 1) with rfl | rfl
    · rw [named_count.1]; rfl
    · rw [named_count.2]; rfl)
  have t : total (only (ones fun s => named (name (place s0) s)) (odd r)) (ring r (List.replicate (3 * 2) w).flatten) = 3 := t
  rw [ring_total (fun _ _ => ⟨rfl, rfl⟩) _ r h, parts_of_parts, along_parts kept _ 3 r h e2] at t
  omega

/-- Nor in nine: seven bells have no renaming that comes back after nine times and not after three. -/
theorem no_nine (r : Row) (w : List Six) (h : r.ok) (round : finish r (List.replicate 9 w).flatten = r)
    (once : (ring r (List.replicate 9 w).flatten).Nodup) (every : ∀ s : Row, s.ok → s ∈ ring r (List.replicate 9 w).flatten) : False := by
  obtain ⟨g, e, per, _⟩ := part_end_moves (by omega) r w h round once every
  have inj := inj_of_pow per
  obtain ⟨_, x, mv⟩ := part_end_power (m := 3) (q := 3) (by omega) r w h e round once every
  have ch := List.all_eq_true.1 all9 (name g plainRow) ((mem_allRows _).2 (name_ok inj _ (by decide)))
  simp only [check9, as_row, Bool.or_eq_true, Bool.not_eq_true'] at ch
  rcases ch with ch | ch
  · rw [List.all_eq_false] at ch; obtain ⟨p, _, hp⟩ := ch; simp [per p] at hp
  · have := List.all_eq_true.1 ch x (in_seven x); simp [mv] at this

end Heart
