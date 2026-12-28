import Statement
import Core
import Two
import Four

/-!
# From the notation to the heart of the proof

`Statement.lean` speaks of bells 1 to 7 and of place notation, `Core.lean` of whole sixes. This file translates.
-/
open Heart (Bell Six)

/-- A row of `Core.lean` as a row of `Statement.lean`. -/
def show_ (r : Heart.Row) : Ringing.Row := r.bells.map (·.val + 1)

theorem show_inj {r s : Heart.Row} (h : show_ r = show_ s) : r = s := by
  obtain ⟨a,b,c,d,e,f,g⟩ := r; obtain ⟨a',b',c',d',e',f',g'⟩ := s
  simp only [show_, Heart.Row.bells, List.map, List.cons.injEq, and_true] at h
  simp only [Heart.Row.mk.injEq, Fin.ext_iff]; omega

/-- One change, both ways of writing it. -/
theorem change_show (p : Nat) (r : Heart.Row) (h : r.ok) : ∃ s : Heart.Row, s.ok ∧ Ringing.change p (show_ r) = show_ s := by
  have f := Heart.flips r h
  by_cases h1 : p = 1; · subst h1; exact ⟨_, f.1.2, rfl⟩
  by_cases h3 : p = 3; · subst h3; exact ⟨_, f.2.1.2, rfl⟩
  by_cases h5 : p = 5; · subst h5; exact ⟨_, f.2.2.1.2, rfl⟩
  by_cases h7 : p = 7; · subst h7; exact ⟨_, f.2.2.2.2, rfl⟩
  by_cases hs : p = 567
  · subst hs; clear f; obtain ⟨a,b,c,d,e,f,g⟩ := r
    refine ⟨⟨b,a,d,c,e,f,g⟩, ?_, rfl⟩
    simp only [Heart.Row.ok, Heart.Row.bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h ⊢; grind
  exact ⟨r, h, by unfold Ringing.change; split <;> first | contradiction | rfl⟩

theorem comesTo_show (l : List Nat) : ∀ r : Heart.Row, r.ok → ∃ s : Heart.Row, s.ok ∧ Ringing.comesTo (show_ r) l = show_ s := by
  induction l with
  | nil => intro r h; exact ⟨r, h, rfl⟩
  | cons p l ih => intro r h; obtain ⟨s, hs, e⟩ := change_show p r h; rw [Ringing.comesTo, e]; exact ih s hs

theorem rows_append (x y : List Nat) : ∀ r, Ringing.rows r (x ++ y) = Ringing.rows r x ++ Ringing.rows (Ringing.comesTo r x) y := by
  induction x with
  | nil => intro r; rfl
  | cons p x ih => intro r; simp only [List.cons_append, Ringing.rows, Ringing.comesTo, ih]
theorem comesTo_append (x y : List Nat) : ∀ r, Ringing.comesTo r (x ++ y) = Ringing.comesTo (Ringing.comesTo r x) y := by
  induction x with
  | nil => intro r; rfl
  | cons p x ih => intro r; exact ih _

/-- The notation of a six. -/
def notation_of (s : Six) : List Nat :=
  (if s.quick then [1, 3, 1, 3, 1] else [3, 1, 3, 1, 3]) ++ [if s.bob then 5 else 7]

theorem six_show (s : Six) (r : Heart.Row) :
    Ringing.rows (show_ r) (notation_of s) = (Heart.six r s).map show_ ∧
    Ringing.comesTo (show_ r) (notation_of s) = show_ (Heart.next r s) := by
  obtain ⟨q, b⟩ := s; cases q <;> cases b <;> exact ⟨rfl, rfl⟩

theorem sixes_show (w : List Six) : ∀ r : Heart.Row,
    Ringing.rows (show_ r) (w.map notation_of).flatten = (Heart.ring r w).map show_ ∧
    Ringing.comesTo (show_ r) (w.map notation_of).flatten = show_ (Heart.finish r w) := by
  induction w with
  | nil => intro r; exact ⟨rfl, rfl⟩
  | cons s w ih =>
    intro r
    simp only [List.map_cons, List.flatten_cons, rows_append, comesTo_append, (six_show s r).1, (six_show s r).2, (ih _).1, (ih _).2,
      Heart.ring, Heart.finish, List.map_append, and_self]

/-- Exact parts stay exact parts when one begins to read somewhere else. -/
theorem turn_parts (n : Nat) : ∀ (x y part : List Nat), x ++ y = (List.replicate n part).flatten →
    ∃ part', y ++ x = (List.replicate n part').flatten := by
  have one : ∀ (a : Nat) (q : List Nat) (m : Nat),
      (List.replicate m (a :: q)).flatten ++ [a] = a :: (List.replicate m (q ++ [a])).flatten := by
    intro a q m
    induction m with
    | zero => rfl
    | succ m ih => simp only [List.replicate_succ, List.flatten_cons, List.append_assoc, ih, List.cons_append, List.nil_append]
  intro x
  induction x with
  | nil => intro y part h; exact ⟨part, by simpa using h⟩
  | cons a x ih =>
    intro y part h
    cases part with
    | nil => simp at h
    | cons b q =>
      have hn : n ≠ 0 := by rintro rfl; simp at h
      obtain ⟨m, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hn
      have hab : a = b := by rw [List.replicate_succ, List.flatten_cons] at h; simpa using congrArg List.head? h
      subst hab
      have := one a q (m+1)
      rw [← h, List.cons_append, List.cons_append, List.cons.injEq, List.append_assoc] at this
      obtain ⟨p', hp⟩ := ih (y ++ [a]) (q ++ [a]) this.2
      exact ⟨p', by simpa using hp⟩

/-! ## The part consists of whole sixes, too -/

theorem parts_get (p : List Nat) (m : Nat) : ∀ i, i < m * p.length → (List.replicate m p).flatten[i]? = p[i % p.length]? := by
  induction m with
  | zero => intro i h; omega
  | succ m ih =>
    intro i h
    rw [List.replicate_succ, List.flatten_cons]
    rcases Nat.lt_or_ge i p.length with l | l
    · rw [List.getElem?_append_left l, Nat.mod_eq_of_lt l]
    · rw [List.getElem?_append_right l, ih _ (by rw [Nat.succ_mul] at h; omega), Nat.mod_eq_sub_mod l]

/-- 5ths and 7ths are made at the end of a six and nowhere else. -/
theorem mark (w : List (List Nat)) (hw : ∀ s ∈ w, s ∈ Ringing.stedman) : ∀ i c, w.flatten[i]? = some c → ((c = 5 ∨ c = 7) ↔ i % 6 = 5) := by
  have one : ∀ s ∈ Ringing.stedman, s.length = 6 ∧ ∀ i < 6, ∀ c ∈ s[i]?, ((c = 5 ∨ c = 7) ↔ i % 6 = 5) := by decide
  induction w with
  | nil => intro i c h; simp at h
  | cons s w ih =>
    intro i c h
    have ⟨len, m⟩ := one s (hw s (List.mem_cons_self ..))
    rw [List.flatten_cons] at h
    rcases Nat.lt_or_ge i 6 with l | l
    · rw [List.getElem?_append_left (by omega)] at h; exact m i l c h
    · rw [List.getElem?_append_right (by omega), len] at h
      rw [ih (fun s hs => hw s (List.mem_cons_of_mem _ hs)) _ c h]; omega

theorem length_sixes (w : List (List Nat)) (hw : ∀ s ∈ w, s ∈ Ringing.stedman) : w.flatten.length = 6 * w.length := by
  induction w with
  | nil => rfl
  | cons s w ih =>
    have : s.length = 6 := (by decide : ∀ s ∈ Ringing.stedman, s.length = 6) s (hw s (List.mem_cons_self ..))
    rw [List.flatten_cons, List.length_append, this, ih fun s hs => hw s (List.mem_cons_of_mem _ hs), List.length_cons]; omega

theorem part_length (p : List Nat) (m : Nat) (hm : 2 ≤ m) (w : List (List Nat)) (hw : ∀ s ∈ w, s ∈ Ringing.stedman)
    (h : (List.replicate m p).flatten = w.flatten) : ∃ j, p.length = 6 * j := by
  have len : m * p.length = 6 * w.length := by rw [← length_sixes w hw, ← h]; simp
  rcases Nat.eq_zero_or_pos p.length with z | pos
  · exact ⟨0, by omega⟩
  have six : 6 ≤ m * p.length := by
    have : 0 < m * p.length := Nat.mul_pos (by omega) pos
    omega
  have get : ∀ i, i < m * p.length → ∃ c, p[i % p.length]? = some c ∧ ((c = 5 ∨ c = 7) ↔ i % 6 = 5) := by
    intro i hi
    have l : i % p.length < p.length := Nat.mod_lt _ pos
    refine ⟨p[i % p.length], List.getElem?_eq_getElem l, mark w hw i _ ?_⟩
    rw [← h, parts_get p m i hi, List.getElem?_eq_getElem l]
  obtain ⟨c, hc, ic⟩ := get 5 (by omega)
  have hc5 := ic.2 (by decide)
  rcases Nat.lt_or_ge 5 p.length with l | l
  · -- the change after `p.length` more is the same one
    have two : 2 * p.length ≤ m * p.length := Nat.mul_le_mul_right _ hm
    obtain ⟨d, hd, id⟩ := get (5 + p.length) (by omega)
    rw [Nat.add_mod_right, hc] at hd
    have e : c = d := by simpa using hd
    have := id.1 (e ▸ hc5)
    exact ⟨p.length / 6, by omega⟩
  · -- a part of fewer than six changes would make 5ths or 7ths too soon
    have lt : 5 % p.length < p.length := Nat.mod_lt _ pos
    obtain ⟨d, hd, id⟩ := get (5 % p.length) (by omega)
    rw [Nat.mod_mod, hc] at hd
    have e : c = d := by simpa using hd
    have := id.1 (e ▸ hc5)
    omega

/-- Lists cut into sixes: a beginning whose length is a multiple of six is made of whole sixes, too. -/
theorem beginning (sixes : List (List Nat)) (Good : Six → Prop) (read : ∀ s ∈ sixes, ∃ t : Six, s = notation_of t ∧ Good t) :
    ∀ (j : Nat) (p rest : List Nat) (w : List (List Nat)), p ++ rest = w.flatten → (∀ s ∈ w, s ∈ sixes) →
    p.length = 6 * j → ∃ v : List Six, p = (v.map notation_of).flatten ∧ ∀ s ∈ v, Good s := by
  intro j
  induction j with
  | zero => intro p _ _ _ _ h; exact ⟨[], by simpa using h, by simp⟩
  | succ j ih =>
    intro p rest w h hw len
    cases w with
    | nil => simp at h; simp [h.1] at len
    | cons s w =>
      obtain ⟨t, rfl, good⟩ := read s (hw s (List.mem_cons_self ..))
      have lt : (notation_of t).length = 6 := by obtain ⟨q, b⟩ := t; cases q <;> cases b <;> rfl
      rw [List.flatten_cons] at h
      have e1 : p.take 6 = notation_of t := by
        have := congrArg (List.take 6) h
        rwa [List.take_append_of_le_length (show 6 ≤ p.length by omega), List.take_append_of_le_length (show 6 ≤ (notation_of t).length by omega), List.take_of_length_le (show (notation_of t).length ≤ 6 by omega)] at this
      have e2 : p.drop 6 ++ rest = w.flatten := by
        have := congrArg (List.drop 6) h
        rwa [List.drop_append_of_le_length (show 6 ≤ p.length by omega), List.drop_append_of_le_length (show 6 ≤ (notation_of t).length by omega), List.drop_of_length_le (show (notation_of t).length ≤ 6 by omega), List.nil_append] at this
      obtain ⟨v, hv, gv⟩ := ih (p.drop 6) rest w e2 (fun s hs => hw s (List.mem_cons_of_mem _ hs)) (by rw [List.length_drop]; omega)
      refine ⟨t :: v, by rw [List.map_cons, List.flatten_cons, ← hv, ← e1, List.take_append_drop], fun s hs => ?_⟩
      rcases List.mem_cons.1 hs with rfl | hs
      · exact good
      · exact gv s hs

theorem row_perm (s : Heart.Row) (h : s.ok) : (show_ s).Perm Ringing.rounds :=
  ((List.perm_ext_iff_of_nodup h (by decide : ([0,1,2,3,4,5,6] : List Bell).Nodup)).2 fun b =>
    ⟨fun _ => (by decide : ∀ b : Bell, b ∈ ([0,1,2,3,4,5,6] : List Bell)) b, fun _ => Heart.all_there s h b⟩).map (fun b : Bell => b.val + 1)

theorem group (part : List Nat) (m q : Nat) :
    (List.replicate (m * q) part).flatten = (List.replicate m (List.replicate q part).flatten).flatten := by
  induction m with
  | zero => simp
  | succ m ih => rw [Nat.succ_mul, Nat.add_comm, ← List.replicate_append_replicate, List.flatten_append, ih, List.replicate_succ, List.flatten_cons]

theorem map_parts (v : List Six) (m : Nat) :
    (List.replicate m (v.map notation_of).flatten).flatten = ((List.replicate m v).flatten.map notation_of).flatten := by
  induction m with
  | zero => rfl
  | succ m ih => simp only [List.replicate_succ, List.flatten_cons, List.map_append, List.flatten_append, ih]

/-- An extent in `m` exact parts, two or more, seen from the first row of a six: a row `r` and `m` times the same whole sixes. -/
theorem as_sixes (sixes : List (List Nat)) (Good : Six → Prop) (read : ∀ s ∈ sixes, ∃ t : Six, s = notation_of t ∧ Good t)
    (known : ∀ s ∈ sixes, s ∈ Ringing.stedman) {pn : List Nat} {n m : Nat} (hm : 2 ≤ m) (dvd : m ∣ n)
    (ext : Ringing.Extent pn) (made : Ringing.MadeOf sixes pn) (parts : Ringing.ExactParts n pn) :
    ∃ (r : Heart.Row) (v : List Six), r.ok ∧ (∀ s ∈ v, Good s) ∧ Heart.finish r (List.replicate m v).flatten = r ∧
      (Heart.ring r (List.replicate m v).flatten).Nodup ∧ ∀ s : Heart.Row, s.ok → s ∈ Heart.ring r (List.replicate m v).flatten := by
  obtain ⟨q, hq⟩ := dvd
  obtain ⟨part, hp⟩ := parts
  obtain ⟨x, y, w, cut, turned, hw⟩ := made
  have hw' := fun s hs => known s (hw s hs)
  -- begin to read at the first row of a six
  obtain ⟨p, hp'⟩ := turn_parts m x y _ (by rw [← cut, hp, hq, group])
  obtain ⟨j, hj⟩ := part_length p m hm w hw' (by rw [← hp', turned])
  obtain ⟨v, rfl, good⟩ : ∃ v : List Six, p = (v.map notation_of).flatten ∧ ∀ s ∈ v, Good s := by
    obtain ⟨i, rfl⟩ : ∃ i, m = i + 1 := ⟨m - 1, by omega⟩
    refine beginning sixes Good read j p (List.replicate i p).flatten w ?_ hw hj
    rw [← turned, hp', List.replicate_succ, List.flatten_cons]
  rw [map_parts] at hp'
  -- the row there
  obtain ⟨r, hr, er⟩ := comesTo_show x ⟨0,1,2,3,4,5,6⟩ (by decide)
  have er : Ringing.comesTo Ringing.rounds x = show_ r := er
  have back : Ringing.comesTo (show_ r) y = Ringing.rounds := by rw [← er, ← comesTo_append, ← cut]; exact ext.round
  have ring_ := sixes_show (List.replicate m v).flatten r
  rw [← hp', comesTo_append, back, er, rows_append, back] at ring_
  have same : (Ringing.rows Ringing.rounds pn).Perm ((Heart.ring r (List.replicate m v).flatten).map show_) := by
    rw [cut, rows_append, er, ← ring_.1]; exact List.perm_append_comm
  refine ⟨r, v, hr, good, (show_inj ring_.2).symm, List.Pairwise.of_map show_ (fun a b h e => h (e ▸ rfl)) (same.nodup_iff.1 ext.once), ?_⟩
  intro s hs
  obtain ⟨t, ht, e⟩ := List.mem_map.1 (same.mem_iff.1 (ext.every _ (row_perm s hs)))
  exact show_inj e ▸ ht

theorem read_stedman : ∀ s ∈ Ringing.stedman, ∃ t : Six, s = notation_of t ∧ True := by
  intro s hs
  simp only [Ringing.stedman, Ringing.erin, List.cons_append, List.nil_append, List.mem_cons, List.not_mem_nil, or_false] at hs
  rcases hs with rfl | rfl | rfl | rfl
  · exact ⟨⟨false, false⟩, rfl, trivial⟩
  · exact ⟨⟨false, true⟩, rfl, trivial⟩
  · exact ⟨⟨true, false⟩, rfl, trivial⟩
  · exact ⟨⟨true, true⟩, rfl, trivial⟩

/-- **The first theorem.** -/
theorem noFiveNoSeven : Ringing.NoFiveNoSeven := by
  intro pn n ext made parts
  suffices key : ∀ m, m = 5 ∨ m = 7 → m ∣ n → False from ⟨key 5 (.inl rfl), key 7 (.inr rfl)⟩
  intro m hm dvd
  obtain ⟨r, v, hr, _, round, once, every⟩ := as_sixes _ _ read_stedman (fun _ h => h) (by omega) dvd ext made parts
  exact Heart.no_five_seven hm r v hr round once every

/-- **The second theorem.** -/
theorem noTwo : Ringing.NoTwo := by
  intro pn n ext made parts dvd
  have read : ∀ s ∈ Ringing.erin, ∃ t : Six, s = notation_of t ∧ t.quick = false := by
    intro s hs
    simp only [Ringing.erin, List.mem_cons, List.not_mem_nil, or_false] at hs
    rcases hs with rfl | rfl
    · exact ⟨⟨false, false⟩, rfl, rfl⟩
    · exact ⟨⟨false, true⟩, rfl, rfl⟩
  obtain ⟨r, v, hr, slow, round, once, every⟩ := as_sixes _ _ read (fun _ h => List.mem_append_left _ h) (by omega) dvd ext made parts
  exact Heart.no_two r v slow hr round once every

/-! ## One, two or three -/

theorem rows_length (l : List Nat) : ∀ r, (Ringing.rows r l).length = l.length := by
  induction l with
  | nil => intro r; rfl
  | cons p l ih => intro r; simp only [Ringing.rows, List.length_cons, ih]

theorem rows_show (l : List Nat) : ∀ r : Heart.Row, r.ok → ∀ x ∈ Ringing.rows (show_ r) l, ∃ s : Heart.Row, s.ok ∧ x = show_ s := by
  induction l with
  | nil => intro r _ x hx; simp [Ringing.rows] at hx
  | cons p l ih =>
    intro r h x hx
    rcases List.mem_cons.1 hx with rfl | hx
    · exact ⟨r, h, rfl⟩
    · obtain ⟨s, hs, e⟩ := change_show p r h
      rw [e] at hx; exact ih s hs x hx

/-- An extent has 5040 changes. -/
theorem extent_length {pn : List Nat} (ext : Ringing.Extent pn) : pn.length = 5040 := by
  have p : (Ringing.rows Ringing.rounds pn).Perm (Heart.allRows.map show_) := by
    refine (List.perm_ext_iff_of_nodup ext.once (Heart.allRows_nodup.map show_ fun a b ne e => ne (show_inj e))).2 fun x => ?_
    rw [List.mem_map]
    constructor
    · intro hx
      obtain ⟨s, hs, e⟩ := rows_show pn ⟨0,1,2,3,4,5,6⟩ (by decide) x hx
      exact ⟨s, (Heart.mem_allRows s).2 hs, e.symm⟩
    · rintro ⟨s, hs, rfl⟩; exact ext.every _ (row_perm s ((Heart.mem_allRows s).1 hs))
  have n : Heart.allRows.length = 5040 := by rw [← Heart.same_rows]; decide +kernel
  rw [← rows_length pn Ringing.rounds, p.length_eq, List.length_map, n]

/-- Is `n` no divisor of 5040, or divisible by 4, 5, 6, 7 or 9, or 1, 2 or 3? -/
def covered (n : Nat) : Bool :=
  5040 % n != 0 || n % 4 == 0 || n % 5 == 0 || n % 6 == 0 || n % 7 == 0 || n % 9 == 0 || n == 1 || n == 2 || n == 3

theorem covered_all : ((List.range 72).all fun a => (List.range 72).all fun b => covered (72 * a + b)) = true := by decide +kernel

/-- What is left of the divisors of 5040 when those divisible by 4, 5, 6, 7 or 9 are taken out. -/
theorem divisors (n : Nat) (h : n < 5041) (d : n ∣ 5040) :
    4 ∣ n ∨ 5 ∣ n ∨ 6 ∣ n ∨ 7 ∣ n ∨ 9 ∣ n ∨ n = 1 ∨ n = 2 ∨ n = 3 := by
  have c := List.all_eq_true.1 (List.all_eq_true.1 covered_all (n / 72) (List.mem_range.2 (by omega))) (n % 72) (List.mem_range.2 (by omega))
  rw [Nat.div_add_mod n 72] at c
  have z := Nat.mod_eq_zero_of_dvd d
  simp only [covered, Bool.or_eq_true, bne_iff_ne, beq_iff_eq, ne_eq] at c
  omega

/-- **The third theorem.** -/
theorem oneTwoThree : Ringing.OneTwoThree := by
  intro pn n ext made parts
  have len : n ∣ 5040 := by
    obtain ⟨p, e⟩ := parts
    exact ⟨p.length, by rw [← extent_length ext, e]; simp⟩
  have six := fun {m : Nat} (hm : 2 ≤ m) (dvd : m ∣ n) => as_sixes _ _ read_stedman (fun _ h => h) hm dvd ext made parts
  rcases divisors n (Nat.lt_succ_of_le (Nat.le_of_dvd (by decide) len)) len with d | d | d | d | d | d
  · obtain ⟨r, v, hr, _, round, once, every⟩ := six (by decide) d; exact (Heart.no_four r v hr round once every).elim
  · exact ((noFiveNoSeven pn n ext made parts).1 d).elim
  · obtain ⟨r, v, hr, _, round, once, every⟩ := six (by decide) d; exact (Heart.no_six r v hr round once every).elim
  · exact ((noFiveNoSeven pn n ext made parts).2 d).elim
  · obtain ⟨r, v, hr, _, round, once, every⟩ := six (by decide) d; exact (Heart.no_nine r v hr round once every).elim
  · exact d

#print axioms noFiveNoSeven
#print axioms noTwo
#print axioms oneTwoThree
