import Core

/-!
# No two parts in Erin: the heart

The words are in `../two-part.md`. Two bells `x` and `y` change places at the part end. At the start of each six one of them is ahead, by a
rule about places. Whether the lead changes during a six depends on the six alone; it changes in 240 of the 840 sixes.
-/
namespace Heart
open Row

/-- Where the bell `b` stands: 0 for 1sts place to 6 for 7ths. -/
def place (r : Row) (b : Bell) : Bell :=
  if b = r.a then 0 else if b = r.b then 1 else if b = r.c then 2 else if b = r.d then 3 else if b = r.e then 4 else if b = r.f then 5 else 6

/-- Which of two places is ahead: 3 < 1 < 2 < 4 < 5, 6, 7, and 5 beats 7, 7 beats 6, 6 beats 5. (Here 0 stands for 1sts and so on.) -/
def rank : Bell → Nat | 0 => 1 | 1 => 2 | 2 => 0 | 3 => 3 | 4 => 4 | 5 => 5 | 6 => 6
def ahead (p q : Bell) : Bool := if p = 4 ∧ q = 6 then true else if p = 6 ∧ q = 4 then false else rank q < rank p

/-- The places in which two bells change the lead: {front, 5}, {4, 5}, {4, 7} or {5, 7}, whichever is where. -/
def flip (p q : Bell) : Bool := (p, q) ∈ ([(0,4), (1,4), (2,4), (3,4), (3,6), (4,6), (4,0), (4,1), (4,2), (4,3), (6,3), (6,4)] : List (Bell × Bell))

/-- Where a change, and where a slow six with its call takes the bell of a place. -/
inductive Makes where | one | three | five | seven
  deriving DecidableEq
def move : Makes → Bell → Bell
  | .one, p => ([0, 2, 1, 4, 3, 6, 5] : List Bell).getD p.val 0
  | .three, p => ([1, 0, 2, 4, 3, 6, 5] : List Bell).getD p.val 0
  | .five, p => ([1, 0, 3, 2, 4, 6, 5] : List Bell).getD p.val 0
  | .seven, p => ([1, 0, 3, 2, 5, 4, 6] : List Bell).getD p.val 0
def sixMove (bob : Bool) (p : Bell) : Bell := move (if bob then .five else .seven) (move .three (move .one (move .three (move .one (move .three p)))))

/-- The table of `two-part.md`: the lead changes exactly in the places of `flip`, after a plain and after a bob. -/
theorem lead : ∀ (bob : Bool) (p q : Bell), p ≠ q → ahead (sixMove bob p) (sixMove bob q) = (ahead p q ^^ flip p q) := by decide
theorem ahead_swap : ∀ p q : Bell, p ≠ q → ahead q p = !ahead p q := by decide
theorem flip_swap : ∀ p q : Bell, flip q p = flip p q := by decide

def chg : Makes → Row → Row
  | .one => p1 | .three => p3 | .five => p5 | .seven => p7

/-- The bell in a place. -/
def bellIn (r : Row) : Bell → Bell | 0 => r.a | 1 => r.b | 2 => r.c | 3 => r.d | 4 => r.e | 5 => r.f | 6 => r.g

theorem place_bellIn (r : Row) (h : r.ok) (p : Bell) : place r (bellIn r p) = p := by
  obtain ⟨a,b,c,d,e,f,g⟩ := r
  simp only [ok, bells, List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or] at h
  match p with
  | 0 | 1 | 2 | 3 | 4 | 5 | 6 => simp only [place, bellIn]; grind
theorem bellIn_place (r : Row) (h : r.ok) (x : Bell) : bellIn r (place r x) = x := by
  have hx := all_there r h x
  simp only [bells, List.mem_cons, List.not_mem_nil, or_false] at hx
  have e : ∃ p, bellIn r p = x := by
    rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl
    · exact ⟨0, rfl⟩
    · exact ⟨1, rfl⟩
    · exact ⟨2, rfl⟩
    · exact ⟨3, rfl⟩
    · exact ⟨4, rfl⟩
    · exact ⟨5, rfl⟩
    · exact ⟨6, rfl⟩
  obtain ⟨p, rfl⟩ := e
  rw [place_bellIn r h]

theorem chg_ok (c : Makes) (r : Row) (h : r.ok) : (chg c r).ok ∧ odd (chg c r) + odd r = 1 := by
  have f := flips r h
  cases c
  · exact ⟨f.1.2, f.1.1⟩
  · exact ⟨f.2.1.2, f.2.1.1⟩
  · exact ⟨f.2.2.1.2, f.2.2.1.1⟩
  · exact ⟨f.2.2.2.2, f.2.2.2.1⟩

theorem bellIn_chg (c : Makes) (r : Row) (p : Bell) : bellIn (chg c r) (move c p) = bellIn r p := by
  cases c <;> (match p with | 0 | 1 | 2 | 3 | 4 | 5 | 6 => rfl)

theorem place_chg (c : Makes) (r : Row) (h : r.ok) (x : Bell) : place (chg c r) x = move c (place r x) := by
  have e : bellIn (chg c r) (move c (place r x)) = x := by rw [bellIn_chg, bellIn_place r h]
  conv => lhs; rw [← e]
  exact place_bellIn _ (chg_ok c r h).1 _

/-! ## Counting

How many rows of a parity have `x` in place `p` and `y` in place `q`? The same number, wherever `p` and `q` are: a change carries the rows
of one sort into those of another, and a few changes lead from any two places to any other two. The lead changes in 12 pairs of places. -/
abbrev Spot := Bell × Bell × Nat
def after (c : Makes) (s : Spot) : Spot := (move c s.1, move c s.2.1, 1 - s.2.2)
def number_ (x y : Bell) (l : List Row) (s : Spot) : Nat := l.countP fun r => decide (place r x = s.1 ∧ place r y = s.2.1 ∧ odd r = s.2.2)

theorem chg_chg (c : Makes) (r : Row) : chg c (chg c r) = r := by cases c <;> rfl
theorem move_move (c : Makes) (p : Bell) : move c (move c p) = p := by revert p; cases c <;> decide

theorem number_after (x y : Bell) (l : List Row) (once : l.Nodup) (all : ∀ r, r ∈ l ↔ r.ok) (c : Makes) (s : Spot) (hs : s.2.2 < 2) :
    number_ x y l (after c s) = number_ x y l s := by
  have p : (l.map (chg c)).Perm l := by
    refine (List.perm_ext_iff_of_nodup (once.map (chg c) fun a b ne e => ne (by rw [← chg_chg c a, e, chg_chg])) once).2 fun r => ?_
    rw [List.mem_map]
    exact ⟨fun ⟨s, hs, e⟩ => e ▸ (all _).2 (chg_ok c s ((all s).1 hs)).1, fun hr => ⟨chg c r, (all _).2 (chg_ok c r ((all r).1 hr)).1, chg_chg c r⟩⟩
  unfold number_
  rw [← p.countP_eq, List.countP_map]
  refine List.countP_congr fun r hr => ?_
  have h := (all r).1 hr
  have o := (chg_ok c r h).2
  have inj : ∀ a b, move c a = move c b ↔ a = b := fun a b => ⟨fun e => by rw [← move_move c a, e, move_move], fun e => e ▸ rfl⟩
  simp only [Function.comp, place_chg c r h, after, inj, decide_eq_true_eq]
  constructor <;> (intro ⟨a, b, c⟩; exact ⟨a, b, by omega⟩)

theorem number_walk (x y : Bell) (l : List Row) (once : l.Nodup) (all : ∀ r, r ∈ l ↔ r.ok) (w : List Makes) :
    ∀ s : Spot, s.2.2 < 2 → number_ x y l (w.foldl (fun s c => after c s) s) = number_ x y l s := by
  induction w with
  | nil => intro s _; rfl
  | cons c w ih => intro s hs; rw [List.foldl_cons, ih _ (by simp only [after]; omega), number_after x y l once all c s hs]

def flips12 : List (Bell × Bell) := [(0,4), (1,4), (2,4), (3,4), (3,6), (4,6), (4,0), (4,1), (4,2), (4,3), (6,3), (6,4)]
/-- For each parity and each of the 12 pairs: changes that lead there from the places 1sts and 2nds, even. -/
def ways : List (List Makes) :=
  [[.one, .three, .five, .one], [.one, .three, .five, .three], [.one, .three, .five, .one, .three, .one], [.one, .five, .one, .five], [.one, .five, .one, .five, .seven, .five], [.one, .three, .five, .one, .three, .one, .seven, .one],
   [.three, .one, .five, .three], [.one, .three, .one, .five, .one, .five], [.three, .one, .five, .one], [.one, .three, .one, .five, .one, .three, .one, .five], [.one, .three, .one, .five, .one, .seven, .one, .seven], [.three, .one, .five, .one, .seven, .one],
   [.one, .five, .three], [.one, .three, .five, .one, .five], [.one, .five, .one], [.one, .three, .five, .one, .three, .one, .five], [.one, .three, .five, .one, .seven, .one, .seven], [.one, .five, .one, .seven, .one],
   [.one, .three, .one, .five, .one], [.one, .three, .one, .five, .three], [.one, .three, .one, .five, .one, .three, .one], [.one, .five, .one, .five, .one], [.one, .five, .one, .five, .one, .seven, .five], [.one, .three, .one, .five, .one, .three, .one, .seven, .one]]
theorem ways_right : ∀ i < 2, ∀ f ∈ flips12, ∃ w ∈ ways, w.foldl (fun s c => after c s) ((0, 1, 0) : Spot) = (f.1, f.2, i) := by decide

theorem number_same (x y : Bell) (l : List Row) (once : l.Nodup) (all : ∀ r, r ∈ l ↔ r.ok) (i : Nat) (hi : i < 2) (f : Bell × Bell) (hf : f ∈ flips12) :
    number_ x y l (f.1, f.2, i) = number_ x y l (0, 1, 0) := by
  obtain ⟨w, _, e⟩ := ways_right i hi f hf
  rw [← e]; exact number_walk x y l once all w (0, 1, 0) (by decide)

/-- Whether the lead changes in the six that starts with this row, as a number. -/
def change_ (x y : Bell) (r : Row) : Int := if flip (place r x) (place r y) then 1 else 0

theorem total_sorts (x y : Bell) (i : Nat) (l : List Row) :
    total (only (change_ x y) i) l = ((flips12.map fun f => number_ x y l (f.1, f.2, i)).sum : Nat) := by
  induction l with
  | nil => simp [total, number_, flips12]
  | cons r l ih =>
    have one : ∀ (p q : Bell) (j : Nat), (if j = i then (if flip p q then (1 : Int) else 0) else 0) =
        ((flips12.map fun f => if decide (p = f.1 ∧ q = f.2 ∧ j = i) then 1 else 0).sum : Nat) := by
      intro p q j
      by_cases hj : j = i
      · simp only [hj, and_true, ite_true]
        have : ∀ p q : Bell, (if flip p q then (1 : Int) else 0) = ((flips12.map fun f => if decide (p = f.1 ∧ q = f.2) then 1 else 0).sum : Nat) := by decide
        exact this p q
      · simp [hj, flips12]
    have := one (place r x) (place r y) (odd r)
    simp only [total, List.map_cons, List.sum_cons, only, change_] at ih ⊢
    rw [ih, this]
    simp only [number_, List.countP_cons, flips12, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil]
    omega

/-- In an extent the lead changes in a multiple of 12 rows, for either parity. -/
theorem total_twelve (x y : Bell) (l : List Row) (once : l.Nodup) (all : ∀ r, r ∈ l ↔ r.ok) (i : Nat) (hi : i < 2) :
    ∃ m : Nat, total (only (change_ x y) i) l = 12 * m := by
  refine ⟨number_ x y l (0, 1, 0), ?_⟩
  rw [total_sorts]
  have h := fun f hf => number_same x y l once all i hi f hf
  simp only [flips12, List.mem_cons, List.not_mem_nil, or_false, forall_eq_or_imp, forall_eq] at h
  simp only [flips12, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, h]
  omega

/-! ## The proof -/
def Slow (w : List Six) : Prop := ∀ s ∈ w, s.quick = false

theorem place_next (r : Row) (h : r.ok) (s : Six) (hs : s.quick = false) (x : Bell) : place (next r s) x = sixMove s.bob (place r x) := by
  obtain ⟨q, b⟩ := s; subst hs
  have a1 := (chg_ok .three r h).1; have a2 := (chg_ok .one _ a1).1; have a3 := (chg_ok .three _ a2).1; have a4 := (chg_ok .one _ a3).1; have a5 := (chg_ok .three _ a4).1
  cases b
  · show place (chg .seven (chg .three (chg .one (chg .three (chg .one (chg .three r)))))) x = _
    simp only [place_chg _ _ a5, place_chg _ _ a4, place_chg _ _ a3, place_chg _ _ a2, place_chg _ _ a1, place_chg _ _ h]; rfl
  · show place (chg .five (chg .three (chg .one (chg .three (chg .one (chg .three r)))))) x = _
    simp only [place_chg _ _ a5, place_chg _ _ a4, place_chg _ _ a3, place_chg _ _ a2, place_chg _ _ a1, place_chg _ _ h]; rfl

theorem change_ofSix (x y : Bell) : OfSix (change_ x y) := by
  have t1 : ∀ p q : Bell, flip (move .one (move .three p)) (move .one (move .three q)) = flip p q := by decide
  have t2 : ∀ p q : Bell, flip (move .three (move .one p)) (move .three (move .one q)) = flip p q := by decide
  intro r h
  constructor
  · show change_ x y (chg .one (chg .three r)) = _
    simp only [change_, place_chg _ _ (chg_ok .three r h).1, place_chg _ _ h, t1]
  · show change_ x y (chg .three (chg .one r)) = _
    simp only [change_, place_chg _ _ (chg_ok .one r h).1, place_chg _ _ h, t2]

theorem place_ne (r : Row) (h : r.ok) {x y : Bell} (ne : x ≠ y) : place r x ≠ place r y := fun e => ne (by
  rw [← bellIn_place r h x, e, bellIn_place r h y])

theorem odd_next (a : Int) : decide ((1 + a) % 2 = 1) = !decide (a % 2 = 1) := by
  rcases Int.emod_two_eq a with h | h
  · have : (1 + a) % 2 = 1 := by omega
    simp [h, this]
  · have : (1 + a) % 2 = 0 := by omega
    simp [h, this]

/-- After some slow sixes the lead is what it was, or it isn't, as the number of changes of the lead is even or odd. -/
theorem lead_along {x y : Bell} (ne : x ≠ y) (w : List Six) : ∀ r : Row, r.ok → Slow w →
    ahead (place (finish r w) x) (place (finish r w) y) = (ahead (place r x) (place r y) ^^ decide (along (change_ x y) r w % 2 = 1)) := by
  induction w with
  | nil => intro r _ _; simp [finish, along]
  | cons s w ih =>
    intro r h sl
    have hs := sl s (List.mem_cons_self ..)
    rw [finish, ih _ (next_ok r s h) fun s hs => sl s (List.mem_cons_of_mem _ hs), place_next r h s hs, place_next r h s hs, lead _ _ _ (place_ne r h ne), along]
    generalize along (change_ x y) (next r s) w = a
    unfold change_
    cases flip (place r x) (place r y)
    · simp
    · simp only [ite_true, odd_next]
      cases ahead (place r x) (place r y) <;> cases decide (a % 2 = 1) <;> rfl

/-- An extent of slow sixes is not in two equal parts. -/
theorem no_two (r : Row) (w : List Six) (sl : Slow w) (h : r.ok) (round : finish r (List.replicate 2 w).flatten = r)
    (once : (ring r (List.replicate 2 w).flatten).Nodup) (every : ∀ s : Row, s.ok → s ∈ ring r (List.replicate 2 w).flatten) : False := by
  obtain ⟨g, e, per, x, mv⟩ := part_end_moves (by omega) r w h round once every
  have gg : g (g x) = x := per x
  have ne : x ≠ g x := fun e => mv e.symm
  -- the part end carries a bell to the place of the bell that it becomes
  have ok' : (name g r).ok := e ▸ finish_ok w r h
  have carry : ∀ s : Row, s.ok → (name g s).ok → ∀ b, place (name g s) (g b) = place s b := by
    intro s hs hs' b
    have : bellIn (name g s) (place s b) = g b := by
      conv => rhs; rw [← bellIn_place s hs b]
      match place s b with | 0 | 1 | 2 | 3 | 4 | 5 | 6 => rfl
    rw [← this, place_bellIn _ hs']
  have named : ∀ s : Row, s.ok → (name g s).ok := by
    intro s hs
    have inj : ∀ a b, g a = g b → a = b := fun a b e => by rw [← per a, ← per b]; exact congrArg g e
    exact hs.map g fun a b ne e => ne (inj a b e)
  have kept : Kept g (change_ x (g x)) := by
    intro s hs
    have a := carry s hs (named s hs) x; have b := carry s hs (named s hs) (g x)
    rw [gg] at b
    unfold change_; rw [a, b, flip_swap]
  have all : ∀ s, s ∈ ring r (List.replicate 2 w).flatten ↔ s.ok := fun s => ⟨ring_ok _ r h s, every s⟩
  obtain ⟨m, hm⟩ := total_twelve x (g x) _ once all (odd r) (by obtain ⟨_,_,_,_,_,_,_⟩ := r; exact Nat.mod_lt _ (by decide))
  rw [ring_total (change_ofSix x (g x)) _ r h, along_parts kept w 2 r h e] at hm
  have l := lead_along ne w r h sl
  have a := carry r h ok' x; have b := carry r h ok' (g x)
  rw [gg] at b
  rw [e, a, b, ahead_swap _ _ (place_ne r h ne), show along (change_ x (g x)) r w = 2 * (m : Int) by omega] at l
  simp at l

end Heart
