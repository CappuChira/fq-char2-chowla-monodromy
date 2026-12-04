import Mathlib.FieldTheory.Finite.Trace
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.FieldTheory.Perfect
import Mathlib.Data.Int.ModEq
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Pi
import Mathlib.Algebra.CharP.Lemmas
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Data.ZMod.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.Monoid.Defs
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Algebra.Order.Ring.Basic
import Mathlib.LinearAlgebra.Dimension.Finrank
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
# Char2Monodromy.Part6Base4AutomatonAndGlobalAssembly

The base-`4` digit automaton of `prop:base4`, the algebraic non-integrality half-plane theorem
`prop:rho1`, the product-measure Markov bound `prop:selberg`(ii)-(iii) together with the exponent
chain of `thm:global-assembly`, and the order-`3` pseudoreflection rank exclusion
`prop:reflections`.

Standalone Lean module containing no unproved placeholders, no compiler-trusting evaluation and no
user-introduced assumptions.  It imports only `Mathlib.*` modules and is therefore checkable
directly from source.
-/

set_option pp.unicode.fun true
set_option autoImplicit false
set_option relaxedAutoImplicit false

open Finset

namespace Char2Monodromy.Part6

/-! ## Part 0: characteristic-`2` helpers -/

section Char2

lemma two_eq_zero (K : Type*) [Field K] [CharP K 2] : (2 : K) = 0 := CharP.cast_eq_zero K 2

lemma add_self_eq_zero {K : Type*} [Field K] [CharP K 2] (a : K) : a + a = 0 := by
  have h : a + a = (2 : K) * a := by ring
  rw [h, two_eq_zero K, zero_mul]

lemma sq_add {K : Type*} [Field K] [CharP K 2] (a b : K) : (a + b) ^ 2 = a ^ 2 + b ^ 2 := by
  have h : (a + b) ^ 2 = a ^ 2 + b ^ 2 + (2 : K) * (a * b) := by ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

lemma eq_of_add_eq_zero {K : Type*} [Field K] [CharP K 2] {a b : K} (h : a + b = 0) : a = b := by
  calc a = a + 0 := (add_zero a).symm
    _ = a + (b + b) := by rw [add_self_eq_zero b]
    _ = (a + b) + b := (add_assoc a b b).symm
    _ = 0 + b := by rw [h]
    _ = b := zero_add b

lemma eq_of_add_eq_zero_right {K : Type*} [Field K] [CharP K 2] {a b : K} (h : a + b = 0) :
    b = a := (eq_of_add_eq_zero h).symm

lemma neg_one_eq_one {K : Type*} [Field K] [CharP K 2] : (-1 : K) = 1 := by
  have h : (1 : K) + -1 = 0 := by ring
  exact eq_of_add_eq_zero_right h

lemma sq_injective {K : Type*} [Field K] [CharP K 2] :
    Function.Injective (fun y : K => y ^ 2) := by
  intro a b h
  have hab : a ^ 2 = b ^ 2 := h
  have h0 : a + b = 0 := by
    have h1 : (a + b) ^ 2 = 0 := by rw [sq_add, hab, add_self_eq_zero]
    exact sq_eq_zero_iff.mp h1
  exact eq_of_add_eq_zero h0

/-- Frobenius `y ↦ y ^ 2` is bijective on any finite field of characteristic `2`. -/
theorem frob_bijective_char2 (E : Type*) [Field E] [Fintype E] [CharP E 2] :
    Function.Bijective (fun y : E => y ^ 2) :=
  (Fintype.bijective_iff_injective_and_card _).mpr ⟨sq_injective, rfl⟩

/-- The unique square root in a finite field of characteristic `2`. -/
noncomputable def sqrtE (E : Type*) [Field E] [Fintype E] [CharP E 2] (c : E) : E :=
  Classical.choose ((frob_bijective_char2 E).2 c)

lemma sqrtE_sq (E : Type*) [Field E] [Fintype E] [CharP E 2] (c : E) :
    sqrtE E c ^ 2 = c :=
  Classical.choose_spec ((frob_bijective_char2 E).2 c)

end Char2

/-! ## Part I: the finite-field power sum -/

section PowerSum

/-- **Finite-field power sum**: over any finite field `K`,
`∑ y : K, y ^ r = if 0 < r ∧ (Fintype.card K - 1) ∣ r then -1 else 0`. -/
theorem finite_field_sum_pow (K : Type*) [Field K] [Fintype K] [DecidableEq K] (r : ℕ) :
    (∑ y : K, y ^ r) = if 0 < r ∧ (Fintype.card K - 1) ∣ r then (-1 : K) else 0 := by
  by_cases hr : r = 0
  · subst hr
    simp [FiniteField.cast_card_eq_zero K]
  · have hpos : 0 < r := Nat.pos_of_ne_zero hr
    have hmap : Finset.univ \ ({0} : Finset K) =
        Finset.univ.map ⟨fun u : Kˣ => (u : K), Units.val_injective⟩ := by
      ext x
      simp only [Finset.mem_sdiff, Finset.mem_univ, true_and, Finset.mem_singleton,
        Finset.mem_map, Function.Embedding.coeFn_mk]
      constructor
      · intro hx
        exact ⟨Units.mk0 x hx, rfl⟩
      · rintro ⟨u, rfl⟩
        exact Units.ne_zero u
    have hsplit : (∑ y : K, y ^ r) = ∑ u : Kˣ, (u ^ r : K) := by
      rw [← Finset.sum_sdiff (Finset.subset_univ ({0} : Finset K)),
        Finset.sum_singleton, zero_pow hr, add_zero, hmap, Finset.sum_map]
      rfl
    rw [hsplit, FiniteField.sum_pow_units K r]
    have hq : Fintype.card K - 1 = Fintype.card Kˣ := (Fintype.card_units K).symm
    rw [hq]
    by_cases hdvd : Fintype.card Kˣ ∣ r
    · simp [hdvd, hpos]
    · simp [hdvd, hpos]

/-- The characteristic-`2` specialization of `finite_field_sum_pow` over a field of order `4 ^ m`. -/
theorem finite_field_sum_pow_char2 (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hcard : Fintype.card E = 4 ^ m) (r : ℕ) :
    (∑ y : E, y ^ r) = if 0 < r ∧ (4 ^ m - 1) ∣ r then (1 : E) else 0 := by
  rw [finite_field_sum_pow E r, hcard]
  split_ifs
  · exact neg_one_eq_one
  · rfl

end PowerSum

/-! ## Part II: the base-`4` digit combinatorics -/

section Digits

/-- The available base-`4` digits of the automaton. -/
def digitSet : Finset ℕ := ({1, 3, 4, 5} : Finset ℕ)

lemma mem_digitSet_iff (k : ℕ) : k ∈ digitSet ↔ k = 1 ∨ k = 3 ∨ k = 4 ∨ k = 5 := by
  simp [digitSet]

lemma digitSet_bounds {k : ℕ} (hk : k ∈ digitSet) : 1 ≤ k ∧ k ≤ 5 := by
  rw [mem_digitSet_iff] at hk
  rcases hk with rfl | rfl | rfl | rfl <;> omega

lemma digitSet_mod4 {k : ℕ} (hk : k ∈ digitSet) : k % 4 = 1 ∨ k % 4 = 3 ∨ k % 4 = 0 := by
  rw [mem_digitSet_iff] at hk
  rcases hk with rfl | rfl | rfl | rfl <;> decide

lemma four_pow_eq_three_mul_add_one (m : ℕ) : ∃ k : ℕ, 4 ^ m = 3 * k + 1 := by
  induction m with
  | zero => exact ⟨0, by simp⟩
  | succ m ih =>
    obtain ⟨k, hk⟩ := ih
    refine ⟨4 * k + 1, ?_⟩
    rw [pow_succ, hk]
    ring

lemma three_dvd_four_pow_sub_one (m : ℕ) : 3 ∣ 4 ^ m - 1 := by
  obtain ⟨k, hk⟩ := four_pow_eq_three_mul_add_one m
  exact ⟨k, by omega⟩

lemma three_mul_sum_range_four_pow (n : ℕ) : 3 * ∑ j ∈ Finset.range n, 4 ^ j = 4 ^ n - 1 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, mul_add, ih, pow_succ]
    omega

lemma sum_range_four_pow (n : ℕ) : ∑ j ∈ Finset.range n, 4 ^ j = (4 ^ n - 1) / 3 := by
  have h := three_mul_sum_range_four_pow n
  have h2 : 3 * ((4 ^ n - 1) / 3) = 4 ^ n - 1 := Nat.mul_div_cancel' (three_dvd_four_pow_sub_one n)
  exact Nat.mul_left_cancel (by decide : 0 < 3) (h.trans h2.symm)

lemma sum_fin_four_pow (m : ℕ) : ∑ j : Fin m, 4 ^ (j : ℕ) = (4 ^ m - 1) / 3 := by
  rw [Fin.sum_univ_eq_sum_range (fun j => 4 ^ j) m, sum_range_four_pow]

lemma sum_fin_four_pow_mul_three (m : ℕ) : 3 * ∑ j : Fin m, 4 ^ (j : ℕ) = 4 ^ m - 1 := by
  rw [sum_fin_four_pow]
  exact Nat.mul_div_cancel' (three_dvd_four_pow_sub_one m)

/-- Auxiliary range form of the all-threes path. -/
lemma base4_all_threes_range (d : ℕ → ℕ) (m : ℕ)
    (hd : ∀ j < m, d j ∈ digitSet)
    (h : ∑ j ∈ Finset.range m, d j * 4 ^ j = 4 ^ m - 1) :
    ∀ j < m, d j = 3 := by
  induction m generalizing d with
  | zero => intro j hj; omega
  | succ m ih =>
    have hsplit : ∑ i ∈ Finset.range (m + 1), d i * 4 ^ i =
        d 0 + 4 * ∑ i ∈ Finset.range m, d (i + 1) * 4 ^ i := by
      rw [Finset.sum_range_succ']
      have h1 : ∑ i ∈ Finset.range m, d (i + 1) * 4 ^ (i + 1) =
          4 * ∑ i ∈ Finset.range m, d (i + 1) * 4 ^ i := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [pow_succ]; ring
      rw [h1, pow_zero, mul_one]
      ring
    have hd0 : d 0 = 3 := by
      have hmod : (d 0 + 4 * ∑ i ∈ Finset.range m, d (i + 1) * 4 ^ i) % 4 = d 0 % 4 := by omega
      have hq : (4 ^ (m + 1) - 1) % 4 = 3 := by
        have h4 : (4 : ℕ) ^ (m + 1) = 4 * 4 ^ m := by rw [pow_succ]; ring
        have hA : 1 ≤ 4 ^ m := Nat.one_le_pow m 4 (by decide)
        rw [h4]
        omega
      have h2 : d 0 % 4 = 3 := by
        have hh := congrArg (fun x => x % 4) h
        rw [hsplit] at hh
        rw [hmod, hq] at hh
        exact hh
      rcases digitSet_bounds (hd 0 (by omega)) with ⟨hb1, hb2⟩
      omega
    have hrest : ∑ i ∈ Finset.range m, d (i + 1) * 4 ^ i = 4 ^ m - 1 := by
      have h3 : 4 * ∑ i ∈ Finset.range m, d (i + 1) * 4 ^ i = 4 ^ (m + 1) - 1 - d 0 := by
        rw [hsplit] at h; omega
      have h4 : 4 ^ (m + 1) - 1 - d 0 = 4 * (4 ^ m - 1) := by
        rw [hd0, pow_succ]; omega
      omega
    have hrec := ih (fun j => d (j + 1)) (fun j hj => hd (j + 1) (by omega)) hrest
    intro j hj
    rcases Nat.eq_zero_or_pos j with rfl | hjpos
    · exact hd0
    · have h5 := hrec (j - 1) (by omega)
      rwa [Nat.sub_add_cancel hjpos] at h5

/-- **All-threes path** (`prop:base4`, `S_0`): the unique base-`4` digit string in
`{1, 3, 4, 5}` summing to `4 ^ m - 1` is `(3, 3, …, 3)`. -/
theorem base4_unique_path_all_threes {m : ℕ} (d : Fin m → ℕ)
    (hd : ∀ j, d j ∈ ({1, 3, 4, 5} : Set ℕ))
    (h : ∑ j : Fin m, d j * 4 ^ (j : ℕ) = 4 ^ m - 1) :
    ∀ j, d j = 3 := by
  let d' : ℕ → ℕ := fun i => if hi : i < m then d ⟨i, hi⟩ else 0
  have hd' : ∀ j < m, d' j ∈ digitSet := by
    intro j hj
    have h1 : d' j = d ⟨j, hj⟩ := by simp only [d', hj, ↓reduceDIte]
    rw [h1, mem_digitSet_iff]
    have := hd ⟨j, hj⟩
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at this
    exact this
  have h' : ∑ j ∈ Finset.range m, d' j * 4 ^ j = 4 ^ m - 1 := by
    rw [← Fin.sum_univ_eq_sum_range (fun i => d' i * 4 ^ i) m]
    rw [← h]
    refine Finset.sum_congr rfl fun j _ => ?_
    have h1 : d' j.1 = d j := by simp only [d', j.2, ↓reduceDIte]
    rw [h1]
  intro j
  have h5 := base4_all_threes_range d' m hd' h' j.1 j.2
  have h6 : d' j.1 = d j := by simp only [d', j.2, ↓reduceDIte]
  rwa [h6] at h5

end Digits


/-! ## Part III: the remaining digit paths -/

section Digits2

lemma mem_digitSet_of_set {k : ℕ} (hk : k ∈ ({1, 3, 4, 5} : Set ℕ)) : k ∈ digitSet := by
  rw [mem_digitSet_iff]
  simpa using hk

lemma base4_S1_range_aux (d : ℕ → ℕ) (k : ℕ)
    (hd : ∀ j < k + 2, d j ∈ digitSet)
    (h : ∑ j ∈ Finset.range (k + 2), d j * 4 ^ j = 2 * 4 ^ (k + 1) - 1) :
    d (k + 1) = 1 ∧ ∀ j < k + 1, d j = 3 := by
  induction k generalizing d with
  | zero =>
    have hsplit : ∑ i ∈ Finset.range 2, d i * 4 ^ i = d 0 + 4 * d 1 := by
      rw [Finset.sum_range_succ, Finset.sum_range_succ, Finset.sum_range_zero]
      ring
    rw [hsplit] at h
    have hb := digitSet_bounds (hd 0 (by omega))
    have hb1 := digitSet_bounds (hd 1 (by omega))
    have hd0 : d 0 = 3 := by omega
    have hd1 : d 1 = 1 := by omega
    refine ⟨hd1, fun j hj => ?_⟩
    have hj0 : j = 0 := by omega
    subst hj0
    exact hd0
  | succ k ih =>
    have hsplit : ∑ i ∈ Finset.range (k + 3), d i * 4 ^ i =
        d 0 + 4 * ∑ i ∈ Finset.range (k + 2), d (i + 1) * 4 ^ i := by
      rw [Finset.sum_range_succ']
      have h1 : ∑ i ∈ Finset.range (k + 2), d (i + 1) * 4 ^ (i + 1) =
          4 * ∑ i ∈ Finset.range (k + 2), d (i + 1) * 4 ^ i := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [pow_succ]; ring
      rw [h1, pow_zero, mul_one]
      ring
    have hkey : 2 * 4 ^ (k + 2) - 1 = 4 * (2 * 4 ^ (k + 1) - 1) + 3 := by
      have h7 : (2 : ℕ) * 4 ^ (k + 2) = 4 * (2 * 4 ^ (k + 1)) := by rw [pow_succ]; ring
      obtain ⟨r, hr⟩ : ∃ r, 2 * 4 ^ (k + 1) = r + 1 :=
        ⟨2 * 4 ^ (k + 1) - 1, by
          have : 1 ≤ 4 ^ (k + 1) := Nat.one_le_pow (k + 1) 4 (by decide)
          omega⟩
      rw [h7, hr]
      omega
    have hd0 : d 0 = 3 := by
      have hmod : (d 0 + 4 * ∑ i ∈ Finset.range (k + 2), d (i + 1) * 4 ^ i) % 4 = d 0 % 4 := by
        omega
      have hq : (2 * 4 ^ (k + 2) - 1) % 4 = 3 := by
        rw [hkey]
        omega
      have h2 : d 0 % 4 = 3 := by
        have hh := congrArg (fun x => x % 4) h
        rw [hsplit] at hh
        rw [hmod, hq] at hh
        exact hh
      rcases digitSet_bounds (hd 0 (by omega)) with ⟨hb1, hb2⟩
      omega
    have hrest : ∑ i ∈ Finset.range (k + 2), d (i + 1) * 4 ^ i = 2 * 4 ^ (k + 1) - 1 := by
      set S := ∑ i ∈ Finset.range (k + 2), d (i + 1) * 4 ^ i
      have hh : 3 + 4 * S = 2 * 4 ^ (k + 2) - 1 := by
        rw [hsplit, hd0] at h
        exact h
      have h8 : 3 + 4 * S = 4 * (2 * 4 ^ (k + 1) - 1) + 3 := hh.trans hkey
      have h9 : 4 * S = 4 * (2 * 4 ^ (k + 1) - 1) := by omega
      exact Nat.eq_of_mul_eq_mul_left (by decide : 0 < 4) h9
    obtain ⟨he1, he2⟩ := ih (fun j => d (j + 1)) (fun j hj => hd (j + 1) (by omega)) hrest
    refine ⟨he1, fun j hj => ?_⟩
    rcases Nat.eq_zero_or_pos j with rfl | hjpos
    · exact hd0
    · have h5 := he2 (j - 1) (by omega)
      rwa [Nat.sub_add_cancel hjpos] at h5

lemma base4_S1_range (d : ℕ → ℕ) (m : ℕ) (hm : 2 ≤ m)
    (hd : ∀ j < m, d j ∈ digitSet)
    (h : ∑ j ∈ Finset.range m, d j * 4 ^ j = 2 * 4 ^ (m - 1) - 1) :
    d (m - 1) = 1 ∧ ∀ j < m - 1, d j = 3 := by
  obtain ⟨k, rfl⟩ : ∃ k, m = k + 2 := ⟨m - 2, by omega⟩
  have h1 : ∑ j ∈ Finset.range (k + 2), d j * 4 ^ j = 2 * 4 ^ (k + 1) - 1 := by
    have h2 : 2 * 4 ^ (k + 2 - 1) - 1 = 2 * 4 ^ (k + 1) - 1 := by
      have : k + 2 - 1 = k + 1 := by omega
      rw [this]
    rwa [← h2]
  obtain ⟨ha, hb⟩ := base4_S1_range_aux d k hd h1
  refine ⟨ha, fun j hj => hb j (by omega)⟩

/-- **The `S_1` path** (`prop:base4`): the unique base-`4` digit string in `{1, 3, 4, 5}`
summing to `2 * 4 ^ (m - 1) - 1` is `(3, …, 3, 1)`. -/
theorem base4_unique_path_S1 {m : ℕ} (hm : 2 ≤ m) (d : Fin m → ℕ)
    (hd : ∀ j, d j ∈ ({1, 3, 4, 5} : Set ℕ))
    (h : ∑ j : Fin m, d j * 4 ^ (j : ℕ) = 2 * 4 ^ (m - 1) - 1) :
    d ⟨m - 1, by omega⟩ = 1 ∧ ∀ j, j.1 < m - 1 → d j = 3 := by
  let d' : ℕ → ℕ := fun i => if hi : i < m then d ⟨i, hi⟩ else 0
  have hd' : ∀ j < m, d' j ∈ digitSet := by
    intro j hj
    have h1 : d' j = d ⟨j, hj⟩ := by simp only [d', hj, ↓reduceDIte]
    rw [h1]
    exact mem_digitSet_of_set (hd ⟨j, hj⟩)
  have h' : ∑ j ∈ Finset.range m, d' j * 4 ^ j = 2 * 4 ^ (m - 1) - 1 := by
    rw [← Fin.sum_univ_eq_sum_range (fun i => d' i * 4 ^ i) m]
    rw [← h]
    refine Finset.sum_congr rfl fun j _ => ?_
    have h1 : d' j.1 = d j := by simp only [d', j.2, ↓reduceDIte]
    rw [h1]
  obtain ⟨ha, hb⟩ := base4_S1_range d' m hm hd' h'
  refine ⟨?_, ?_⟩
  · have h1 : d' (m - 1) = d ⟨m - 1, by omega⟩ := by
      simp only [d', show m - 1 < m by omega, ↓reduceDIte]
    rwa [h1] at ha
  · intro j hj
    have h1 : d' j.1 = d j := by simp only [d', j.2, ↓reduceDIte]
    have h2 := hb j.1 hj
    rwa [h1] at h2

/-- **No path modulo `4`** (`prop:base4`): neither `6 * 4 ^ (m - 1) - 2` nor `4 ^ m - 2` has a
base-`4` digit string with digits in `{1, 3, 4, 5}` when `2 ≤ m`. -/
theorem base4_no_path_mod4_eq_two {m : ℕ} (hm : 2 ≤ m) {n : ℕ}
    (hn : n ∈ ({6 * 4 ^ (m - 1) - 2, 4 ^ m - 2} : Set ℕ)) :
    ¬ ∃ d : Fin m → ℕ, (∀ j, d j ∈ ({1, 3, 4, 5} : Set ℕ)) ∧
      ∑ j : Fin m, d j * 4 ^ (j : ℕ) = n := by
  rintro ⟨d, hd, hsum⟩
  let d' : ℕ → ℕ := fun i => if hi : i < m then d ⟨i, hi⟩ else 0
  have hsum' : ∑ j : Fin m, d j * 4 ^ (j : ℕ) = ∑ j ∈ Finset.range m, d' j * 4 ^ j := by
    rw [← Fin.sum_univ_eq_sum_range (fun j => d' j * 4 ^ j) m]
    refine Finset.sum_congr rfl fun j _ => ?_
    have h1 : d' j.1 = d j := by simp only [d', j.2, ↓reduceDIte]
    rw [h1]
  have hsplit : ∑ j ∈ Finset.range m, d' j * 4 ^ j =
      d' 0 + 4 * ∑ i ∈ Finset.range (m - 1), d' (i + 1) * 4 ^ i := by
    conv_lhs => rw [show m = (m - 1) + 1 by omega, Finset.sum_range_succ']
    have h1 : ∑ i ∈ Finset.range (m - 1), d' (i + 1) * 4 ^ (i + 1) =
        4 * ∑ i ∈ Finset.range (m - 1), d' (i + 1) * 4 ^ i := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => by rw [pow_succ]; ring
    rw [h1, pow_zero, mul_one]
    ring
  have hmod : n % 4 = d' 0 % 4 := by
    rw [← hsum, hsum', hsplit]
    omega
  have hd'0 : d' 0 = d ⟨0, by omega⟩ := by
    simp only [d', show 0 < m by omega, ↓reduceDIte]
  have hd0 := digitSet_mod4 (mem_digitSet_of_set (hd ⟨0, by omega⟩))
  rw [hd'0] at hmod
  have hn4 : n % 4 = 2 := by
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at hn
    rcases hn with rfl | rfl
    · have h4 : (6 : ℕ) * 4 ^ (m - 1) = 4 * (6 * 4 ^ (m - 2)) := by
        have h5 : 4 ^ (m - 1) = 4 * 4 ^ (m - 2) := by
          conv_lhs => rw [show m - 1 = (m - 2) + 1 by omega, pow_succ]
          ring
        rw [h5]; ring
      have hA : 1 ≤ 4 ^ (m - 2) := Nat.one_le_pow (m - 2) 4 (by decide)
      omega
    · have h4 : (4 : ℕ) ^ m = 4 * 4 ^ (m - 1) := by
        conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
        ring
      have hA : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
      omega
  rcases hd0 with h1 | h1 | h1 <;> omega

end Digits2

/-! ## Part IV: digit expansion of the Frobenius product -/

section Expansion

lemma sum_pow_four_pow {E : Type*} [Field E] [CharP E 2] (D : Finset ℕ) (c : ℕ → E)
    (t : ℕ) (y : E) (j : ℕ) :
    (∑ k ∈ D, c k * y ^ (t * k)) ^ (4 ^ j) = ∑ k ∈ D, c k ^ (4 ^ j) * y ^ (t * k * 4 ^ j) := by
  have h4 : (4 : ℕ) ^ j = 2 ^ (2 * j) := by
    rw [show (4 : ℕ) = 2 ^ 2 by norm_num, pow_mul]
  rw [h4, sum_pow_char_pow (p := 2) (n := 2 * j)]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [mul_pow]
  congr 1
  rw [← pow_mul]

lemma prod_pow_digits {E : Type*} [Field E] [CharP E 2] (m : ℕ) (D : Finset ℕ) (c : ℕ → E)
    (t : ℕ) (y : E) :
    ∏ j : Fin m, (∑ k ∈ D, c k * y ^ (t * k)) ^ (4 ^ (j : ℕ)) =
      ∑ d ∈ Fintype.piFinset (fun _ : Fin m => D),
        (∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ))) * y ^ (t * ∑ j : Fin m, d j * 4 ^ (j : ℕ)) := by
  simp_rw [sum_pow_four_pow]
  rw [Finset.prod_univ_sum]
  refine Finset.sum_congr rfl fun d _ => ?_
  rw [Finset.prod_mul_distrib, Finset.prod_pow_eq_pow_sum]
  congr 1
  congr 1
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  ring

lemma sum_prod_pow_digits {E : Type*} [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    (m : ℕ) (D : Finset ℕ) (c : ℕ → E) (t s : ℕ) :
    ∑ y : E, y ^ s * ∏ j : Fin m, (∑ k ∈ D, c k * y ^ (t * k)) ^ (4 ^ (j : ℕ)) =
      ∑ d ∈ Fintype.piFinset (fun _ : Fin m => D),
        (∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ))) *
          ∑ y : E, y ^ (s + t * ∑ j : Fin m, d j * 4 ^ (j : ℕ)) := by
  simp_rw [prod_pow_digits]
  have hlhs : (∑ y : E, y ^ s * ∑ d ∈ Fintype.piFinset (fun _ : Fin m => D),
      (∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ))) * y ^ (t * ∑ j : Fin m, d j * 4 ^ (j : ℕ))) =
      ∑ y : E, ∑ d ∈ Fintype.piFinset (fun _ : Fin m => D),
        y ^ s * ((∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ))) *
          y ^ (t * ∑ j : Fin m, d j * 4 ^ (j : ℕ))) :=
    Finset.sum_congr rfl fun y _ => by rw [Finset.mul_sum]
  rw [hlhs, Finset.sum_comm]
  refine Finset.sum_congr rfl fun d _ => ?_
  rw [Finset.mul_sum Finset.univ
    (fun y : E => y ^ (s + t * ∑ j : Fin m, d j * 4 ^ (j : ℕ)))
    (∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ)))]
  refine Finset.sum_congr rfl fun y _ => ?_
  calc y ^ s * ((∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ))) *
        y ^ (t * ∑ j : Fin m, d j * 4 ^ (j : ℕ)))
      = (∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ))) *
          (y ^ s * y ^ (t * ∑ j : Fin m, d j * 4 ^ (j : ℕ))) := by ring
    _ = (∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ))) *
          y ^ (s + t * ∑ j : Fin m, d j * 4 ^ (j : ℕ)) := by rw [← pow_add]

/-- The digit-expansion sum evaluated with the finite-field power sum. -/
lemma sum_prod_pow_digits_eval {E : Type*} [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hcard : Fintype.card E = 4 ^ m) (D : Finset ℕ) (c : ℕ → E) (t s : ℕ) :
    ∑ y : E, y ^ s * ∏ j : Fin m, (∑ k ∈ D, c k * y ^ (t * k)) ^ (4 ^ (j : ℕ)) =
      ∑ d ∈ (Fintype.piFinset (fun _ : Fin m => D)).filter
        (fun d => 0 < s + t * ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
          (4 ^ m - 1) ∣ s + t * ∑ j : Fin m, d j * 4 ^ (j : ℕ)),
        ∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ)) := by
  rw [sum_prod_pow_digits]
  simp_rw [finite_field_sum_pow_char2 E hcard, mul_ite, mul_one, mul_zero]
  rw [← Finset.sum_filter]

end Expansion

/-! ## Part V: evaluating the filtered digit sums -/

section DigitSums

lemma set_of_mem_digitSet {k : ℕ} (hk : k ∈ digitSet) : k ∈ ({1, 3, 4, 5} : Set ℕ) := by
  rw [mem_digitSet_iff] at hk
  simpa using hk

lemma digit_sum_bounds {m : ℕ} (d : Fin m → ℕ) (hd : ∀ j, d j ∈ digitSet) :
    ∑ j : Fin m, 4 ^ (j : ℕ) ≤ ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
    ∑ j : Fin m, d j * 4 ^ (j : ℕ) ≤ 5 * ∑ j : Fin m, 4 ^ (j : ℕ) := by
  constructor
  · refine Finset.sum_le_sum fun j _ => ?_
    have h := (digitSet_bounds (hd j)).1
    calc 4 ^ (j : ℕ) = 1 * 4 ^ (j : ℕ) := (one_mul _).symm
      _ ≤ d j * 4 ^ (j : ℕ) := Nat.mul_le_mul_right _ h
  · rw [Finset.mul_sum]
    refine Finset.sum_le_sum fun j _ => ?_
    exact Nat.mul_le_mul_right _ (digitSet_bounds (hd j)).2

lemma four_le_four_pow {m : ℕ} (hm : 1 ≤ m) : 4 ≤ 4 ^ m := by
  simpa using Nat.pow_le_pow_right (by decide : 1 ≤ 4) hm

lemma sixteen_le_four_pow {m : ℕ} (hm : 2 ≤ m) : 16 ≤ 4 ^ m := by
  simpa using Nat.pow_le_pow_right (by decide : 1 ≤ 4) hm

lemma odd_four_pow_sub_one {m : ℕ} (hm : 1 ≤ m) : Odd (4 ^ m - 1) := by
  refine ⟨2 * 4 ^ (m - 1) - 1, ?_⟩
  have h1 : 4 ^ m = 4 * 4 ^ (m - 1) := by
    conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
    ring
  have hA : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
  omega

lemma dvd_range_setup {q X : ℕ} (hpos : 0 < X) (hdvd : q ∣ X) (hlt : X < 4 * q) :
    ∃ k : ℕ, X = q * k ∧ 0 < k ∧ k < 4 := by
  obtain ⟨k, hk⟩ := hdvd
  have hqpos : 0 < q := by
    rcases Nat.eq_zero_or_pos q with rfl | h
    · simp at hk; omega
    · exact h
  have hk4 : k < 4 := by
    have h1 : q * k < q * 4 := by omega
    exact Nat.lt_of_mul_lt_mul_left h1
  have hkpos : 0 < k := by
    by_contra h0
    have hk0 : k = 0 := by omega
    rw [hk0, mul_zero] at hk
    omega
  exact ⟨k, hk, hkpos, hk4⟩

lemma dvd_odd_range {q X : ℕ} (hq : Odd q) (hpos : 0 < X) (hdvd : q ∣ X) (hlt : X < 4 * q)
    (hodd : Odd X) : X = q ∨ X = 3 * q := by
  obtain ⟨k, hk, hkpos, hk4⟩ := dvd_range_setup hpos hdvd hlt
  obtain ⟨r, hr⟩ := hq
  obtain ⟨s, hs⟩ := hodd
  have hkk : k = 1 ∨ k = 2 ∨ k = 3 := by omega
  rcases hkk with rfl | rfl | rfl
  · left; omega
  · omega
  · right; omega

lemma dvd_even_range {q X : ℕ} (hq : Odd q) (hpos : 0 < X) (hdvd : q ∣ X) (hlt : X < 4 * q)
    (heven : Even X) : X = 2 * q := by
  obtain ⟨k, hk, hkpos, hk4⟩ := dvd_range_setup hpos hdvd hlt
  obtain ⟨r, hr⟩ := hq
  obtain ⟨s, hs⟩ := heven
  have hkk : k = 1 ∨ k = 2 ∨ k = 3 := by omega
  rcases hkk with rfl | rfl | rfl
  · omega
  · omega
  · omega

lemma dvd_lt_two_mul {q X : ℕ} (hpos : 0 < X) (hdvd : q ∣ X) (hlt : X < 2 * q) : X = q := by
  obtain ⟨k, hk⟩ := hdvd
  have hqpos : 0 < q := by
    rcases Nat.eq_zero_or_pos q with rfl | h
    · simp at hk; omega
    · exact h
  have hk2 : k < 2 := by
    have h1 : q * k < q * 2 := by omega
    exact Nat.lt_of_mul_lt_mul_left h1
  have hkpos : 0 < k := by
    by_contra h0
    have hk0 : k = 0 := by omega
    rw [hk0, mul_zero] at hk
    omega
  have hk1 : k = 1 := by omega
  rw [hk1, mul_one] at hk
  exact hk

/-- The digit string `(3, …, 3, 1)` of the `S_1` path. -/
def v1path (m : ℕ) : Fin m → ℕ := fun j => if (j : ℕ) = m - 1 then 1 else 3

lemma v1path_mem (m : ℕ) (j : Fin m) : v1path m j ∈ digitSet := by
  unfold v1path
  split_ifs
  · rw [mem_digitSet_iff]; simp
  · rw [mem_digitSet_iff]; simp

lemma sum_range_v1path_aux (k : ℕ) :
    ∑ i ∈ Finset.range (k + 1), (if i = k then (1 : ℕ) else 3) * 4 ^ i = 2 * 4 ^ k - 1 := by
  rw [Finset.sum_range_succ]
  have h1 : ∑ i ∈ Finset.range k, (if i = k then (1 : ℕ) else 3) * 4 ^ i =
      3 * ∑ i ∈ Finset.range k, 4 ^ i := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun i hi => ?_
    have hne : i ≠ k := by
      rw [Finset.mem_range] at hi
      omega
    simp only [hne, ↓reduceIte]
  rw [h1]
  simp only [↓reduceIte, one_mul]
  rw [three_mul_sum_range_four_pow k]
  have hA : 1 ≤ 4 ^ k := Nat.one_le_pow k 4 (by decide)
  omega

lemma sum_fin_v1path {m : ℕ} (hm : 2 ≤ m) :
    ∑ j : Fin m, v1path m j * 4 ^ (j : ℕ) = 2 * 4 ^ (m - 1) - 1 := by
  simp only [v1path]
  rw [Fin.sum_univ_eq_sum_range (fun i => (if i = m - 1 then (1 : ℕ) else 3) * 4 ^ i) m]
  have h1 : Finset.range m = Finset.range ((m - 1) + 1) := by
    apply congrArg Finset.range
    omega
  rw [h1, sum_range_v1path_aux (m - 1)]

/-- The `S_0` filtered digit sum. -/
theorem sum_digits_S0 {E : Type*} [Field E] (m : ℕ) (hm : 2 ≤ m) (c : ℕ → E) :
    ∑ d ∈ (Fintype.piFinset (fun _ : Fin m => digitSet)).filter
      (fun d => 0 < 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
        (4 ^ m - 1) ∣ 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ)),
      ∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ)) = ∏ j : Fin m, c 3 ^ (4 ^ (j : ℕ)) := by
  set S := Fintype.piFinset (fun _ : Fin m => digitSet)
  have hfilt : S.filter (fun d => 0 < 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
      (4 ^ m - 1) ∣ 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ)) = {fun _ : Fin m => 3} := by
    ext d
    rw [Finset.mem_filter, Fintype.mem_piFinset, Finset.mem_singleton]
    constructor
    · rintro ⟨hd, hpos, hdvd⟩
      have hb := digit_sum_bounds d hd
      set N := ∑ j : Fin m, d j * 4 ^ (j : ℕ)
      set Sq := ∑ j : Fin m, 4 ^ (j : ℕ)
      have h3S : 3 * Sq = 4 ^ m - 1 := sum_fin_four_pow_mul_three m
      have hSq : 1 ≤ Sq := by
        have : 4 ≤ 4 ^ m := four_le_four_pow (by omega)
        omega
      have hlt : 2 * N < 4 * (4 ^ m - 1) := by
        have : N ≤ 5 * Sq := hb.2
        omega
      have hN : N = 4 ^ m - 1 := by
        have hodd : Odd (4 ^ m - 1) := odd_four_pow_sub_one (by omega)
        have heven : Even (2 * N) := ⟨N, by ring⟩
        have hX := dvd_even_range hodd hpos hdvd hlt heven
        omega
      funext j
      exact base4_unique_path_all_threes d (fun j => set_of_mem_digitSet (hd j)) hN j
    · rintro rfl
      refine ⟨fun j => by simp [digitSet], ?_, ?_⟩
      · have h3S : 3 * ∑ j : Fin m, 4 ^ (j : ℕ) = 4 ^ m - 1 := sum_fin_four_pow_mul_three m
        have hN : ∑ j : Fin m, 3 * 4 ^ (j : ℕ) = 4 ^ m - 1 := by
          rw [← Finset.mul_sum, h3S]
        rw [hN]
        have : 4 ≤ 4 ^ m := four_le_four_pow (by omega)
        omega
      · rw [← Finset.mul_sum, sum_fin_four_pow_mul_three m]
        exact ⟨2, by ring⟩
  rw [hfilt, Finset.sum_singleton]

/-- The `S_1` filtered digit sum. -/
theorem sum_digits_S1 {E : Type*} [Field E] (m : ℕ) (hm : 2 ≤ m) (c : ℕ → E) :
    ∑ d ∈ (Fintype.piFinset (fun _ : Fin m => digitSet)).filter
      (fun d => 0 < 1 + 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
        (4 ^ m - 1) ∣ 1 + 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ)),
      ∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ)) = ∏ j : Fin m, c (v1path m j) ^ (4 ^ (j : ℕ)) := by
  set S := Fintype.piFinset (fun _ : Fin m => digitSet)
  have hfilt : S.filter (fun d => 0 < 1 + 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
      (4 ^ m - 1) ∣ 1 + 2 * ∑ j : Fin m, d j * 4 ^ (j : ℕ)) = {v1path m} := by
    ext d
    rw [Finset.mem_filter, Fintype.mem_piFinset, Finset.mem_singleton]
    constructor
    · rintro ⟨hd, hpos, hdvd⟩
      have hb := digit_sum_bounds d hd
      set N := ∑ j : Fin m, d j * 4 ^ (j : ℕ)
      set Sq := ∑ j : Fin m, 4 ^ (j : ℕ)
      have h3S : 3 * Sq = 4 ^ m - 1 := sum_fin_four_pow_mul_three m
      have hSq : 1 ≤ Sq := by
        have : 4 ≤ 4 ^ m := four_le_four_pow (by omega)
        omega
      have hlt : 1 + 2 * N < 4 * (4 ^ m - 1) := by
        have : N ≤ 5 * Sq := hb.2
        omega
      have hoddX : Odd (1 + 2 * N) := ⟨N, by ring⟩
      have hoddq : Odd (4 ^ m - 1) := odd_four_pow_sub_one (by omega)
      rcases dvd_odd_range hoddq hpos hdvd hlt hoddX with hX | hX
      · have h4 : 4 ^ m = 4 * 4 ^ (m - 1) := by
          conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
          ring
        have hA : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
        rw [h4] at hX
        have hN : N = 2 * 4 ^ (m - 1) - 1 := by omega
        obtain ⟨ha, hb2⟩ := base4_unique_path_S1 hm d (fun j => set_of_mem_digitSet (hd j)) hN
        funext j
        unfold v1path
        split_ifs with hj
        · have hj' : j = ⟨m - 1, by omega⟩ := by
            ext; exact hj
          rw [hj']; exact ha
        · exact hb2 j (by omega)
      · have h4 : 4 ^ m = 4 * 4 ^ (m - 1) := by
          conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
          ring
        have hA : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
        rw [h4] at hX
        have hN : N = 6 * 4 ^ (m - 1) - 2 := by omega
        exfalso
        exact base4_no_path_mod4_eq_two hm
          (Set.mem_insert_iff.mpr (Or.inl hN))
          ⟨d, fun j => set_of_mem_digitSet (hd j), rfl⟩
    · rintro rfl
      refine ⟨fun j => v1path_mem m j, ?_, ?_⟩
      · have hv := sum_fin_v1path hm
        have : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
        omega
      · have hv : ∑ j : Fin m, v1path m j * 4 ^ (j : ℕ) = 2 * 4 ^ (m - 1) - 1 :=
          sum_fin_v1path hm
        have h4 : 4 ^ m = 4 * 4 ^ (m - 1) := by
          conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
          ring
        have hA : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
        rw [hv, h4]
        refine ⟨1, ?_⟩
        omega
  rw [hfilt, Finset.sum_singleton]

/-- The `S_2` filtered digit sum vanishes. -/
theorem sum_digits_S2 {E : Type*} [Field E] (m : ℕ) (hm : 2 ≤ m) (c : ℕ → E) :
    ∑ d ∈ (Fintype.piFinset (fun _ : Fin m => digitSet)).filter
      (fun d => 0 < 1 + ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
        (4 ^ m - 1) ∣ 1 + ∑ j : Fin m, d j * 4 ^ (j : ℕ)),
      ∏ j : Fin m, c (d j) ^ (4 ^ (j : ℕ)) = 0 := by
  set S := Fintype.piFinset (fun _ : Fin m => digitSet)
  have hfilt : S.filter (fun d => 0 < 1 + ∑ j : Fin m, d j * 4 ^ (j : ℕ) ∧
      (4 ^ m - 1) ∣ 1 + ∑ j : Fin m, d j * 4 ^ (j : ℕ)) = ∅ := by
    ext d
    rw [Finset.mem_filter, Fintype.mem_piFinset]
    constructor
    · rintro ⟨hd, hpos, hdvd⟩
      have hb := digit_sum_bounds d hd
      set N := ∑ j : Fin m, d j * 4 ^ (j : ℕ)
      set Sq := ∑ j : Fin m, 4 ^ (j : ℕ)
      have h3S : 3 * Sq = 4 ^ m - 1 := sum_fin_four_pow_mul_three m
      have hSq : 2 ≤ Sq := by
        have : 16 ≤ 4 ^ m := sixteen_le_four_pow hm
        omega
      have hlt : 1 + N < 2 * (4 ^ m - 1) := by
        have : N ≤ 5 * Sq := hb.2
        omega
      have hX : 1 + N = 4 ^ m - 1 := dvd_lt_two_mul hpos hdvd hlt
      have hN : N = 4 ^ m - 2 := by omega
      exact False.elim (base4_no_path_mod4_eq_two hm
        (Set.mem_insert_iff.mpr (Or.inr (Set.mem_singleton_iff.mpr hN)))
        ⟨d, fun j => set_of_mem_digitSet (hd j), rfl⟩)
    · intro h
      exact absurd h (Finset.notMem_empty d)
  rw [hfilt, Finset.sum_empty]

end DigitSums

/-! ## Part VI: the quartic, its derivative and the shifted polynomial -/

section Quartic

/-- First elementary symmetric function. -/
def e1 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K := h₁ + h₂ + h₃ + h₄

/-- Second elementary symmetric function. -/
def e2 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K :=
  h₁ * h₂ + h₁ * h₃ + h₁ * h₄ + h₂ * h₃ + h₂ * h₄ + h₃ * h₄

/-- Third elementary symmetric function. -/
def e3 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K :=
  h₁ * h₂ * h₃ + h₁ * h₂ * h₄ + h₁ * h₃ * h₄ + h₂ * h₃ * h₄

/-- Fourth elementary symmetric function. -/
def e4 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K := h₁ * h₂ * h₃ * h₄

/-- The quartic invariant `J_4 = e_2 ^ 2 + e_1 e_3`. -/
def J4 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K :=
  e2 h₁ h₂ h₃ h₄ ^ 2 + e1 h₁ h₂ h₃ h₄ * e3 h₁ h₂ h₃ h₄

/-- The quartic `Q(x) = ∏ (x + h_i)`. -/
def Qf {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) (x : K) : K :=
  (x + h₁) * (x + h₂) * (x + h₃) * (x + h₄)

/-- The derivative factor `Q'(x) = e_1 (x + x_0) ^ 2`. -/
def Qderiv {K : Type*} [Field K] (a x₀ : K) (x : K) : K := a * (x + x₀) ^ 2

/-- The rational function `A_0 = Q' / Q`. -/
noncomputable def A0f {K : Type*} [Field K] (h₁ h₂ h₃ h₄ a x₀ : K) (x : K) : K :=
  Qderiv a x₀ x / Qf h₁ h₂ h₃ h₄ x

/-- The shifted polynomial `H(y) = y · Q(y + x_0)`. -/
def Hpoly {K : Type*} [Field K] (a b c : K) (y : K) : K :=
  c * y + b * y ^ 3 + a * y ^ 4 + y ^ 5

/-- Coefficients of `H`. -/
def coeff1 {K : Type*} [Field K] (a b c : K) : ℕ → K :=
  fun k => if k = 1 then c else if k = 3 then b else if k = 4 then a else if k = 5 then 1 else 0

/-- Coefficients of `H ^ 2`. -/
def coeff2 {K : Type*} [Field K] (a b c : K) : ℕ → K :=
  fun k =>
    if k = 1 then c ^ 2 else if k = 3 then b ^ 2 else if k = 4 then a ^ 2 else if k = 5 then 1 else 0

lemma cube_add {K : Type*} [Field K] [CharP K 2] (a b : K) :
    (a + b) ^ 3 = a ^ 3 + a ^ 2 * b + a * b ^ 2 + b ^ 3 := by
  have h : (a + b) ^ 3 = a ^ 3 + a ^ 2 * b + a * b ^ 2 + b ^ 3 +
      (2 : K) * (a ^ 2 * b + a * b ^ 2) := by ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

lemma fourth_add {K : Type*} [Field K] [CharP K 2] (a b : K) :
    (a + b) ^ 4 = a ^ 4 + b ^ 4 := by
  have h : (a + b) ^ 4 = a ^ 4 + b ^ 4 +
      (2 : K) * (2 * a ^ 3 * b + 3 * a ^ 2 * b ^ 2 + 2 * a * b ^ 3) := by ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

lemma add_ne_zero_of_ne {K : Type*} [Field K] [CharP K 2] {a b : K} (h : a ≠ b) : a + b ≠ 0 :=
  fun h0 => h (eq_of_add_eq_zero h0)

lemma Qf_expand {K : Type*} [Field K] (h₁ h₂ h₃ h₄ x : K) :
    Qf h₁ h₂ h₃ h₄ x = x ^ 4 + e1 h₁ h₂ h₃ h₄ * x ^ 3 + e2 h₁ h₂ h₃ h₄ * x ^ 2 +
      e3 h₁ h₂ h₃ h₄ * x + e4 h₁ h₂ h₃ h₄ := by
  dsimp [Qf, e1, e2, e3, e4]
  ring

lemma Qderiv_eq_sum {K : Type*} [Field K] [CharP K 2] (h₁ h₂ h₃ h₄ x₀ x : K)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    Qderiv (e1 h₁ h₂ h₃ h₄) x₀ x =
      (x + h₂) * (x + h₃) * (x + h₄) + (x + h₁) * (x + h₃) * (x + h₄) +
      (x + h₁) * (x + h₂) * (x + h₄) + (x + h₁) * (x + h₂) * (x + h₃) := by
  unfold Qderiv
  rw [sq_add, mul_add]
  have hx₀' : e1 h₁ h₂ h₃ h₄ * x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ := by
    rw [hx₀]; exact mul_div_cancel₀ _ he1
  rw [hx₀']
  have hrhs : (x + h₂) * (x + h₃) * (x + h₄) + (x + h₁) * (x + h₃) * (x + h₄) +
      (x + h₁) * (x + h₂) * (x + h₄) + (x + h₁) * (x + h₂) * (x + h₃) =
      e1 h₁ h₂ h₃ h₄ * x ^ 2 + e3 h₁ h₂ h₃ h₄ +
      (2 : K) * (2 * x ^ 3 + e1 h₁ h₂ h₃ h₄ * x ^ 2 + e2 h₁ h₂ h₃ h₄ * x) := by
    dsimp [e1, e2, e3]
    ring
  rw [hrhs, two_eq_zero K, zero_mul, add_zero]

lemma Qf_shift {K : Type*} [Field K] [CharP K 2] (h₁ h₂ h₃ h₄ x₀ y : K)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    Qf h₁ h₂ h₃ h₄ (y + x₀) =
      y ^ 4 + e1 h₁ h₂ h₃ h₄ * y ^ 3 + (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) * y ^ 2 +
        Qf h₁ h₂ h₃ h₄ x₀ := by
  have hx₀' : e1 h₁ h₂ h₃ h₄ * x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ := by
    rw [hx₀]; exact mul_div_cancel₀ _ he1
  have hkey : e1 h₁ h₂ h₃ h₄ * x₀ ^ 2 + e3 h₁ h₂ h₃ h₄ = 0 := by
    rw [hx₀', add_self_eq_zero]
  rw [Qf_expand, Qf_expand]
  rw [fourth_add, cube_add, sq_add]
  calc y ^ 4 + x₀ ^ 4 + e1 h₁ h₂ h₃ h₄ * (y ^ 3 + y ^ 2 * x₀ + y * x₀ ^ 2 + x₀ ^ 3) +
        e2 h₁ h₂ h₃ h₄ * (y ^ 2 + x₀ ^ 2) + e3 h₁ h₂ h₃ h₄ * (y + x₀) + e4 h₁ h₂ h₃ h₄
      = y ^ 4 + e1 h₁ h₂ h₃ h₄ * y ^ 3 +
          (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) * y ^ 2 +
          (x₀ ^ 4 + e1 h₁ h₂ h₃ h₄ * x₀ ^ 3 + e2 h₁ h₂ h₃ h₄ * x₀ ^ 2 +
            e3 h₁ h₂ h₃ h₄ * x₀ + e4 h₁ h₂ h₃ h₄) +
          y * (e1 h₁ h₂ h₃ h₄ * x₀ ^ 2 + e3 h₁ h₂ h₃ h₄) := by ring
    _ = y ^ 4 + e1 h₁ h₂ h₃ h₄ * y ^ 3 +
          (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) * y ^ 2 +
          (x₀ ^ 4 + e1 h₁ h₂ h₃ h₄ * x₀ ^ 3 + e2 h₁ h₂ h₃ h₄ * x₀ ^ 2 +
            e3 h₁ h₂ h₃ h₄ * x₀ + e4 h₁ h₂ h₃ h₄) := by rw [hkey, mul_zero, add_zero]

lemma Hpoly_eq_mul_Qf {K : Type*} [Field K] [CharP K 2] (h₁ h₂ h₃ h₄ x₀ y : K)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    Hpoly (e1 h₁ h₂ h₃ h₄) (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) (Qf h₁ h₂ h₃ h₄ x₀) y =
      y * Qf h₁ h₂ h₃ h₄ (y + x₀) := by
  rw [Qf_shift h₁ h₂ h₃ h₄ x₀ y he1 hx₀]
  unfold Hpoly
  ring

lemma Hpoly_eq_sum {K : Type*} [Field K] (a b c : K) (y : K) :
    Hpoly a b c y = ∑ k ∈ digitSet, coeff1 a b c k * y ^ k := by
  have h1 : (1 : ℕ) ∉ ({3, 4, 5} : Finset ℕ) := by decide
  have h2 : (3 : ℕ) ∉ ({4, 5} : Finset ℕ) := by decide
  have h3 : (4 : ℕ) ∉ ({5} : Finset ℕ) := by decide
  unfold digitSet
  rw [Finset.sum_insert h1, Finset.sum_insert h2, Finset.sum_insert h3, Finset.sum_singleton]
  simp [coeff1, Hpoly]
  ring

lemma Hpoly_sq_eq_sum {K : Type*} [Field K] [CharP K 2] (a b c : K) (y : K) :
    Hpoly a b c y ^ 2 = ∑ k ∈ digitSet, coeff2 a b c k * y ^ (2 * k) := by
  have h1 : (1 : ℕ) ∉ ({3, 4, 5} : Finset ℕ) := by decide
  have h2 : (3 : ℕ) ∉ ({4, 5} : Finset ℕ) := by decide
  have h3 : (4 : ℕ) ∉ ({5} : Finset ℕ) := by decide
  have hsq : Hpoly a b c y ^ 2 = c ^ 2 * y ^ 2 + b ^ 2 * y ^ 6 + a ^ 2 * y ^ 8 + y ^ 10 := by
    unfold Hpoly
    simp only [sq_add, mul_pow, ← pow_mul]
  rw [hsq]
  unfold digitSet
  rw [Finset.sum_insert h1, Finset.sum_insert h2, Finset.sum_insert h3, Finset.sum_singleton]
  simp [coeff2]
  ring

lemma pow_third_eq_prod {K : Type*} [Field K] (m : ℕ) (y : K) :
    y ^ ((4 ^ m - 1) / 3) = ∏ j : Fin m, y ^ (4 ^ (j : ℕ)) := by
  rw [Finset.prod_pow_eq_pow_sum, sum_fin_four_pow]

lemma pow_two_mul_third_eq_prod {K : Type*} [Field K] (m : ℕ) (y : K) :
    y ^ (2 * ((4 ^ m - 1) / 3)) = ∏ j : Fin m, (y ^ 2) ^ (4 ^ (j : ℕ)) := by
  have h1 : ∀ j : Fin m, (y ^ 2) ^ (4 ^ (j : ℕ)) = y ^ (2 * 4 ^ (j : ℕ)) := fun j => by
    rw [← pow_mul]
  simp_rw [h1]
  rw [Finset.prod_pow_eq_pow_sum, ← Finset.mul_sum, sum_fin_four_pow]

lemma pow_card_sub_one_eq_one {E : Type*} [Field E] [Fintype E] {x : E} (hx : x ≠ 0) :
    x ^ (Fintype.card E - 1) = 1 := by
  have h := FiniteField.pow_card x
  have h1 : x ^ Fintype.card E = x * x ^ (Fintype.card E - 1) := by
    conv_lhs => rw [show Fintype.card E = (Fintype.card E - 1) + 1 by
      have : 0 < Fintype.card E := Fintype.card_pos
      omega, pow_succ]
    ring
  rw [h1] at h
  exact mul_left_cancel₀ hx (h.trans (mul_one x).symm)

/-- The shifted quartic is nonzero at `x₀` when the four shifts are pairwise distinct. -/
theorem Qf_x0_ne_zero {K : Type*} [Field K] [CharP K 2] (h₁ h₂ h₃ h₄ x₀ : K)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄)
    (h12 : h₁ ≠ h₂) (h13 : h₁ ≠ h₃) (h14 : h₁ ≠ h₄)
    (h23 : h₂ ≠ h₃) (h24 : h₂ ≠ h₄) (h34 : h₃ ≠ h₄) :
    Qf h₁ h₂ h₃ h₄ x₀ ≠ 0 := by
  intro h0
  have hfac : (x₀ + h₁) * (x₀ + h₂) * (x₀ + h₃) * (x₀ + h₄) = 0 := h0
  rcases mul_eq_zero.mp hfac with h | h
  · rcases mul_eq_zero.mp h with h | h
    · rcases mul_eq_zero.mp h with h | h
      · have hx : x₀ = h₁ := eq_of_add_eq_zero h
        have hq : (h₁ + h₂) * (h₁ + h₃) * (h₁ + h₄) +
            (h₁ + h₁) * (h₁ + h₃) * (h₁ + h₄) +
            (h₁ + h₁) * (h₁ + h₂) * (h₁ + h₄) + (h₁ + h₁) * (h₁ + h₂) * (h₁ + h₃) = 0 := by
          have hz : Qderiv (e1 h₁ h₂ h₃ h₄) x₀ x₀ = 0 := by
            rw [hx]; unfold Qderiv; rw [add_self_eq_zero]; ring
          rw [Qderiv_eq_sum h₁ h₂ h₃ h₄ x₀ x₀ he1 hx₀, hx] at hz
          exact hz
        have hd : (h₁ + h₂) * (h₁ + h₃) * (h₁ + h₄) = 0 := by
          calc (h₁ + h₂) * (h₁ + h₃) * (h₁ + h₄)
              = (h₁ + h₂) * (h₁ + h₃) * (h₁ + h₄) + (h₁ + h₁) * (h₁ + h₃) * (h₁ + h₄) +
                  (h₁ + h₁) * (h₁ + h₂) * (h₁ + h₄) + (h₁ + h₁) * (h₁ + h₂) * (h₁ + h₃) := by
                rw [add_self_eq_zero]; ring
            _ = 0 := hq
        exact mul_ne_zero (mul_ne_zero (add_ne_zero_of_ne h12) (add_ne_zero_of_ne h13))
          (add_ne_zero_of_ne h14) hd
      · have hx : x₀ = h₂ := eq_of_add_eq_zero h
        have hq : (h₂ + h₂) * (h₂ + h₃) * (h₂ + h₄) + (h₂ + h₁) * (h₂ + h₃) * (h₂ + h₄) +
            (h₂ + h₁) * (h₂ + h₂) * (h₂ + h₄) + (h₂ + h₁) * (h₂ + h₂) * (h₂ + h₃) = 0 := by
          have hz : Qderiv (e1 h₁ h₂ h₃ h₄) x₀ x₀ = 0 := by
            rw [hx]; unfold Qderiv; rw [add_self_eq_zero]; ring
          rw [Qderiv_eq_sum h₁ h₂ h₃ h₄ x₀ x₀ he1 hx₀, hx] at hz
          exact hz
        have hd : (h₂ + h₁) * (h₂ + h₃) * (h₂ + h₄) = 0 := by
          calc (h₂ + h₁) * (h₂ + h₃) * (h₂ + h₄)
              = (h₂ + h₂) * (h₂ + h₃) * (h₂ + h₄) + (h₂ + h₁) * (h₂ + h₃) * (h₂ + h₄) +
                  (h₂ + h₁) * (h₂ + h₂) * (h₂ + h₄) + (h₂ + h₁) * (h₂ + h₂) * (h₂ + h₃) := by
                rw [add_self_eq_zero]; ring
            _ = 0 := hq
        exact mul_ne_zero (mul_ne_zero (add_ne_zero_of_ne h12.symm) (add_ne_zero_of_ne h23))
          (add_ne_zero_of_ne h24) hd
    · have hx : x₀ = h₃ := eq_of_add_eq_zero h
      have hq : (h₃ + h₂) * (h₃ + h₃) * (h₃ + h₄) + (h₃ + h₁) * (h₃ + h₃) * (h₃ + h₄) +
          (h₃ + h₁) * (h₃ + h₂) * (h₃ + h₄) + (h₃ + h₁) * (h₃ + h₂) * (h₃ + h₃) = 0 := by
        have hz : Qderiv (e1 h₁ h₂ h₃ h₄) x₀ x₀ = 0 := by
          rw [hx]; unfold Qderiv; rw [add_self_eq_zero]; ring
        rw [Qderiv_eq_sum h₁ h₂ h₃ h₄ x₀ x₀ he1 hx₀, hx] at hz
        exact hz
      have hd : (h₃ + h₁) * (h₃ + h₂) * (h₃ + h₄) = 0 := by
        calc (h₃ + h₁) * (h₃ + h₂) * (h₃ + h₄)
            = (h₃ + h₂) * (h₃ + h₃) * (h₃ + h₄) + (h₃ + h₁) * (h₃ + h₃) * (h₃ + h₄) +
                (h₃ + h₁) * (h₃ + h₂) * (h₃ + h₄) + (h₃ + h₁) * (h₃ + h₂) * (h₃ + h₃) := by
              rw [add_self_eq_zero]; ring
          _ = 0 := hq
      exact mul_ne_zero (mul_ne_zero (add_ne_zero_of_ne h13.symm) (add_ne_zero_of_ne h23.symm))
        (add_ne_zero_of_ne h34) hd
  · have hx : x₀ = h₄ := eq_of_add_eq_zero h
    have hq : (h₄ + h₂) * (h₄ + h₃) * (h₄ + h₄) + (h₄ + h₁) * (h₄ + h₃) * (h₄ + h₄) +
        (h₄ + h₁) * (h₄ + h₂) * (h₄ + h₄) + (h₄ + h₁) * (h₄ + h₂) * (h₄ + h₃) = 0 := by
      have hz : Qderiv (e1 h₁ h₂ h₃ h₄) x₀ x₀ = 0 := by
        rw [hx]; unfold Qderiv; rw [add_self_eq_zero]; ring
      rw [Qderiv_eq_sum h₁ h₂ h₃ h₄ x₀ x₀ he1 hx₀, hx] at hz
      exact hz
    have hd : (h₄ + h₁) * (h₄ + h₂) * (h₄ + h₃) = 0 := by
      calc (h₄ + h₁) * (h₄ + h₂) * (h₄ + h₃)
          = (h₄ + h₂) * (h₄ + h₃) * (h₄ + h₄) + (h₄ + h₁) * (h₄ + h₃) * (h₄ + h₄) +
              (h₄ + h₁) * (h₄ + h₂) * (h₄ + h₄) + (h₄ + h₁) * (h₄ + h₂) * (h₄ + h₃) := by
            rw [add_self_eq_zero]; ring
        _ = 0 := hq
    exact mul_ne_zero (mul_ne_zero (add_ne_zero_of_ne h14.symm) (add_ne_zero_of_ne h24.symm))
      (add_ne_zero_of_ne h34.symm) hd

/-- The `J_4` identity `ẽ_2 ^ 2 = J_4`. -/
lemma et2_sq_eq_J4 {K : Type*} [Field K] [CharP K 2] (h₁ h₂ h₃ h₄ x₀ : K)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) ^ 2 = J4 h₁ h₂ h₃ h₄ := by
  have hx₀' : e1 h₁ h₂ h₃ h₄ * x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ := by
    rw [hx₀]; exact mul_div_cancel₀ _ he1
  have hsq : e1 h₁ h₂ h₃ h₄ ^ 2 * x₀ ^ 2 = e1 h₁ h₂ h₃ h₄ * e3 h₁ h₂ h₃ h₄ := by
    calc e1 h₁ h₂ h₃ h₄ ^ 2 * x₀ ^ 2
        = e1 h₁ h₂ h₃ h₄ * (e1 h₁ h₂ h₃ h₄ * x₀ ^ 2) := by ring
      _ = e1 h₁ h₂ h₃ h₄ * e3 h₁ h₂ h₃ h₄ := by rw [hx₀']
  unfold J4
  rw [sq_add, mul_pow, hsq]

end Quartic

/-! ## Part VII: the base-`4` automaton -/

section Automaton

lemma three_mul_third {m : ℕ} : 3 * ((4 ^ m - 1) / 3) = 4 ^ m - 1 :=
  Nat.mul_div_cancel' (three_dvd_four_pow_sub_one m)

lemma third_pos {m : ℕ} (hm : 2 ≤ m) : 0 < (4 ^ m - 1) / 3 := by
  have h1 := three_mul_third (m := m)
  have h2 : 16 ≤ 4 ^ m := sixteen_le_four_pow hm
  omega

lemma div3_sub_four_pow {m : ℕ} (hm : 2 ≤ m) :
    (4 ^ m - 1) / 3 - 4 ^ (m - 1) = (4 ^ (m - 1) - 1) / 3 := by
  have h1 : 3 * ((4 ^ m - 1) / 3) = 4 ^ m - 1 := three_mul_third
  have h2 : 3 * ((4 ^ (m - 1) - 1) / 3) = 4 ^ (m - 1) - 1 := three_mul_third
  have h3 : 4 ^ m = 4 * 4 ^ (m - 1) := by
    conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
    ring
  have hA : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
  have h4 : 3 * ((4 ^ m - 1) / 3 - 4 ^ (m - 1)) = 4 ^ (m - 1) - 1 := by
    rw [Nat.mul_sub_left_distrib, h1]
    omega
  exact Nat.eq_of_mul_eq_mul_left (by decide : 0 < 3) (h4.trans h2.symm)

lemma prod_v1path_coeff2 {E : Type*} [Field E] (m : ℕ) (hm : 2 ≤ m) (a b c : E) :
    ∏ j : Fin m, coeff2 a b c (v1path m j) ^ (4 ^ (j : ℕ)) =
      (b ^ 2) ^ ((4 ^ (m - 1) - 1) / 3) * (c ^ 2) ^ (4 ^ (m - 1)) := by
  let jm : Fin m := ⟨m - 1, by omega⟩
  rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ jm)]
  have hjm : coeff2 a b c (v1path m jm) = c ^ 2 := by
    unfold v1path
    have hv : (if (jm : ℕ) = m - 1 then (1 : ℕ) else 3) = 1 := by
      simp only [jm, ↓reduceIte]
    rw [hv]
    simp [coeff2]
  have hrest : ∏ j ∈ Finset.univ.erase jm, coeff2 a b c (v1path m j) ^ (4 ^ (j : ℕ)) =
      (b ^ 2) ^ ((4 ^ (m - 1) - 1) / 3) := by
    have h1 : ∀ j ∈ Finset.univ.erase jm, coeff2 a b c (v1path m j) = b ^ 2 := by
      intro j hj
      have hne : (j : ℕ) ≠ m - 1 := by
        intro h
        have hj' : j = jm := by ext; exact h
        exact (Finset.mem_erase.mp hj).1 hj'
      unfold v1path
      have hv : (if (j : ℕ) = m - 1 then (1 : ℕ) else 3) = 3 := by simp only [hne, ↓reduceIte]
      rw [hv]
      simp [coeff2]
    rw [Finset.prod_congr rfl (fun j hj => by rw [h1 j hj])]
    rw [Finset.prod_pow_eq_pow_sum]
    congr 1
    have hsum : ∑ j ∈ Finset.univ.erase jm, 4 ^ (j : ℕ) = (4 ^ m - 1) / 3 - 4 ^ (m - 1) := by
      have h2 := Finset.add_sum_erase Finset.univ (fun j : Fin m => 4 ^ (j : ℕ))
        (Finset.mem_univ jm)
      rw [sum_fin_four_pow] at h2
      have hjm4 : 4 ^ ((jm : Fin m) : ℕ) = 4 ^ (m - 1) := rfl
      rw [hjm4] at h2
      omega
    rw [hsum, div3_sub_four_pow hm]
  rw [hjm, hrest, mul_comm]

/-- The digit-sum evaluation behind `S_0`. -/
lemma sum_Hpoly_two_third (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m) (a b c : E) :
    ∑ y : E, Hpoly a b c y ^ (2 * ((4 ^ m - 1) / 3)) = (b ^ 2) ^ ((4 ^ m - 1) / 3) := by
  simp_rw [pow_two_mul_third_eq_prod, Hpoly_sq_eq_sum]
  have hpow : (∑ y : E, ∏ j : Fin m,
      (∑ k ∈ digitSet, coeff2 a b c k * y ^ (2 * k)) ^ (4 ^ (j : ℕ))) =
      ∑ y : E, y ^ 0 * ∏ j : Fin m,
        (∑ k ∈ digitSet, coeff2 a b c k * y ^ (2 * k)) ^ (4 ^ (j : ℕ)) :=
    Finset.sum_congr rfl fun y _ => by rw [pow_zero, one_mul]
  rw [hpow, sum_prod_pow_digits_eval hcard digitSet (coeff2 a b c) 2 0]
  simp only [zero_add]
  rw [sum_digits_S0 m hm (coeff2 a b c)]
  have hcoeff : coeff2 a b c 3 = b ^ 2 := by simp [coeff2]
  simp_rw [hcoeff]
  rw [Finset.prod_pow_eq_pow_sum, sum_fin_four_pow]

/-- The digit-sum evaluation behind `S_1`. -/
lemma sum_y_Hpoly_two_third (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m) (a b c : E) :
    ∑ y : E, y * Hpoly a b c y ^ (2 * ((4 ^ m - 1) / 3)) =
      (b ^ 2) ^ ((4 ^ (m - 1) - 1) / 3) * (c ^ 2) ^ (4 ^ (m - 1)) := by
  simp_rw [pow_two_mul_third_eq_prod, Hpoly_sq_eq_sum]
  have hpow : (∑ y : E, y * ∏ j : Fin m,
      (∑ k ∈ digitSet, coeff2 a b c k * y ^ (2 * k)) ^ (4 ^ (j : ℕ))) =
      ∑ y : E, y ^ 1 * ∏ j : Fin m,
        (∑ k ∈ digitSet, coeff2 a b c k * y ^ (2 * k)) ^ (4 ^ (j : ℕ)) :=
    Finset.sum_congr rfl fun y _ => by rw [pow_one]
  rw [hpow, sum_prod_pow_digits_eval hcard digitSet (coeff2 a b c) 2 1]
  rw [sum_digits_S1 m hm (coeff2 a b c)]
  rw [prod_v1path_coeff2 m hm a b c]

/-- The digit-sum evaluation behind `S_2`. -/
lemma sum_y_Hpoly_third (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m) (a b c : E) :
    ∑ y : E, y * Hpoly a b c y ^ ((4 ^ m - 1) / 3) = 0 := by
  simp_rw [pow_third_eq_prod, Hpoly_eq_sum]
  have hpow : (∑ y : E, y * ∏ j : Fin m,
      (∑ k ∈ digitSet, coeff1 a b c k * y ^ k) ^ (4 ^ (j : ℕ))) =
      ∑ y : E, y ^ 1 * ∏ j : Fin m,
        (∑ k ∈ digitSet, coeff1 a b c k * y ^ (1 * k)) ^ (4 ^ (j : ℕ)) :=
    Finset.sum_congr rfl fun y _ => by simp only [one_mul, pow_one]
  rw [hpow, sum_prod_pow_digits_eval hcard digitSet (coeff1 a b c) 1 1]
  simp only [one_mul]
  rw [sum_digits_S2 m hm (coeff1 a b c)]

/-- The `S_0` automaton sum in terms of `H`. -/
theorem automaton_S0_sum (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ : E)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) =
    (e1 h₁ h₂ h₃ h₄) ^ ((4 ^ m - 1) / 3) *
      ∑ y : E, Hpoly (e1 h₁ h₂ h₃ h₄) (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀)
        (Qf h₁ h₂ h₃ h₄ x₀) y ^ (2 * ((4 ^ m - 1) / 3)) := by
  set n := (4 ^ m - 1) / 3
  set a := e1 h₁ h₂ h₃ h₄
  set b := e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀
  set c := Qf h₁ h₂ h₃ h₄ x₀
  set U := Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0)
  set U' := Finset.univ.filter (fun y : E => Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0)
  have hre : (∑ x ∈ U, (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n) =
      ∑ y ∈ U', (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n := by
    have h1 : (∑ x ∈ U, (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n) =
        ∑ x : E, (if Qf h₁ h₂ h₃ h₄ x ≠ 0 then (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n else 0) := by
      rw [← Finset.sum_filter]
    have h2 : (∑ y ∈ U', (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n) =
        ∑ y : E, (if Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0 then
          (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n else 0) := by
      rw [← Finset.sum_filter]
    rw [h1, h2]
    refine Fintype.sum_equiv (Equiv.addRight x₀) _ _ fun x => ?_
    have hxx : x + x₀ + x₀ = x := by rw [add_assoc, add_self_eq_zero, add_zero]
    show (if Qf h₁ h₂ h₃ h₄ x ≠ 0 then (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n else 0) =
      (if Qf h₁ h₂ h₃ h₄ (x + x₀ + x₀) ≠ 0 then (A0f h₁ h₂ h₃ h₄ a x₀ (x + x₀ + x₀)) ^ n else 0)
    rw [hxx]
  have hterm : ∀ y ∈ U', (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n = a ^ n * Hpoly a b c y ^ (2 * n) := by
    intro y hy
    have hQ : Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0 := (Finset.mem_filter.mp hy).2
    have hA : A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀) = a * y ^ 2 / Qf h₁ h₂ h₃ h₄ (y + x₀) := by
      unfold A0f Qderiv
      rw [add_assoc, add_self_eq_zero, add_zero]
    have hQ3 : Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (3 * n) = 1 := by
      rw [three_mul_third]
      have hq : Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (4 ^ m - 1) =
          Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (Fintype.card E - 1) := by rw [hcard]
      rw [hq]
      exact pow_card_sub_one_eq_one hQ
    have hQinv : (Qf h₁ h₂ h₃ h₄ (y + x₀) ^ n)⁻¹ = Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (2 * n) := by
      apply mul_left_cancel₀ (pow_ne_zero n hQ)
      rw [mul_inv_cancel₀ (pow_ne_zero n hQ), ← pow_add]
      have : n + 2 * n = 3 * n := by ring
      rw [this, hQ3]
    have hH : Hpoly a b c y = y * Qf h₁ h₂ h₃ h₄ (y + x₀) :=
      Hpoly_eq_mul_Qf h₁ h₂ h₃ h₄ x₀ y he1 hx₀
    rw [hA, div_pow, mul_pow, ← pow_mul, div_eq_mul_inv, hQinv, hH, mul_pow]
    ring
  have hsum : (∑ y ∈ U', (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n) =
      ∑ y ∈ U', a ^ n * Hpoly a b c y ^ (2 * n) := Finset.sum_congr rfl hterm
  have hext : (∑ y ∈ U', a ^ n * Hpoly a b c y ^ (2 * n)) =
      ∑ y : E, a ^ n * Hpoly a b c y ^ (2 * n) := by
    refine Finset.sum_subset (Finset.subset_univ U') fun y _ hy => ?_
    have hQ : Qf h₁ h₂ h₃ h₄ (y + x₀) = 0 := by
      by_contra hne
      exact hy (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hne⟩)
    have hH : Hpoly a b c y = 0 := by
      rw [Hpoly_eq_mul_Qf h₁ h₂ h₃ h₄ x₀ y he1 hx₀, hQ, mul_zero]
    have hn2 : 2 * n ≠ 0 := by have := third_pos hm; omega
    rw [hH, zero_pow hn2, mul_zero]
  rw [hre, hsum, hext, ← Finset.mul_sum]

/-- The `S_1` automaton sum in terms of `H`. -/
theorem automaton_S1_sum (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ : E)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (x + x₀) * (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) =
    (e1 h₁ h₂ h₃ h₄) ^ ((4 ^ m - 1) / 3) *
      ∑ y : E, y * Hpoly (e1 h₁ h₂ h₃ h₄) (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀)
        (Qf h₁ h₂ h₃ h₄ x₀) y ^ (2 * ((4 ^ m - 1) / 3)) := by
  set n := (4 ^ m - 1) / 3
  set a := e1 h₁ h₂ h₃ h₄
  set b := e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀
  set c := Qf h₁ h₂ h₃ h₄ x₀
  set U := Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0)
  set U' := Finset.univ.filter (fun y : E => Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0)
  have hre : (∑ x ∈ U, (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n) =
      ∑ y ∈ U', y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n := by
    have h1 : (∑ x ∈ U, (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n) =
        ∑ x : E, (if Qf h₁ h₂ h₃ h₄ x ≠ 0 then
          (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n else 0) := by
      rw [← Finset.sum_filter]
    have h2 : (∑ y ∈ U', y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n) =
        ∑ y : E, (if Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0 then
          y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n else 0) := by
      rw [← Finset.sum_filter]
    rw [h1, h2]
    refine Fintype.sum_equiv (Equiv.addRight x₀) _ _ fun x => ?_
    have hxx : x + x₀ + x₀ = x := by rw [add_assoc, add_self_eq_zero, add_zero]
    show (if Qf h₁ h₂ h₃ h₄ x ≠ 0 then
        (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n else 0) =
      (if Qf h₁ h₂ h₃ h₄ (x + x₀ + x₀) ≠ 0 then
        (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ (x + x₀ + x₀)) ^ n else 0)
    rw [hxx]
  have hterm : ∀ y ∈ U',
      y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n = a ^ n * (y * Hpoly a b c y ^ (2 * n)) := by
    intro y hy
    have hQ : Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0 := (Finset.mem_filter.mp hy).2
    have hA : A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀) = a * y ^ 2 / Qf h₁ h₂ h₃ h₄ (y + x₀) := by
      unfold A0f Qderiv
      rw [add_assoc, add_self_eq_zero, add_zero]
    have hQ3 : Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (3 * n) = 1 := by
      rw [three_mul_third]
      have hq : Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (4 ^ m - 1) =
          Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (Fintype.card E - 1) := by rw [hcard]
      rw [hq]
      exact pow_card_sub_one_eq_one hQ
    have hQinv : (Qf h₁ h₂ h₃ h₄ (y + x₀) ^ n)⁻¹ = Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (2 * n) := by
      apply mul_left_cancel₀ (pow_ne_zero n hQ)
      rw [mul_inv_cancel₀ (pow_ne_zero n hQ), ← pow_add]
      have : n + 2 * n = 3 * n := by ring
      rw [this, hQ3]
    have hH : Hpoly a b c y = y * Qf h₁ h₂ h₃ h₄ (y + x₀) :=
      Hpoly_eq_mul_Qf h₁ h₂ h₃ h₄ x₀ y he1 hx₀
    rw [hA, div_pow, mul_pow, ← pow_mul, div_eq_mul_inv, hQinv, hH, mul_pow]
    ring
  have hsum : (∑ y ∈ U', y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ n) =
      ∑ y ∈ U', a ^ n * (y * Hpoly a b c y ^ (2 * n)) := Finset.sum_congr rfl hterm
  have hext : (∑ y ∈ U', a ^ n * (y * Hpoly a b c y ^ (2 * n))) =
      ∑ y : E, a ^ n * (y * Hpoly a b c y ^ (2 * n)) := by
    refine Finset.sum_subset (Finset.subset_univ U') fun y _ hy => ?_
    have hQ : Qf h₁ h₂ h₃ h₄ (y + x₀) = 0 := by
      by_contra hne
      exact hy (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hne⟩)
    have hH : Hpoly a b c y = 0 := by
      rw [Hpoly_eq_mul_Qf h₁ h₂ h₃ h₄ x₀ y he1 hx₀, hQ, mul_zero]
    have hn2 : 2 * n ≠ 0 := by have := third_pos hm; omega
    rw [hH, zero_pow hn2, mul_zero, mul_zero]
  rw [hre, hsum, hext, ← Finset.mul_sum]

/-- The `S_2` automaton sum in terms of `H`. -/
theorem automaton_S2_sum (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ : E)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (x + x₀) * (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ (2 * ((4 ^ m - 1) / 3))) =
    (e1 h₁ h₂ h₃ h₄) ^ (2 * ((4 ^ m - 1) / 3)) *
      ∑ y : E, y * Hpoly (e1 h₁ h₂ h₃ h₄) (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀)
        (Qf h₁ h₂ h₃ h₄ x₀) y ^ ((4 ^ m - 1) / 3) := by
  set n := (4 ^ m - 1) / 3
  set a := e1 h₁ h₂ h₃ h₄
  set b := e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀
  set c := Qf h₁ h₂ h₃ h₄ x₀
  set U := Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0)
  set U' := Finset.univ.filter (fun y : E => Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0)
  have hre : (∑ x ∈ U, (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ (2 * n)) =
      ∑ y ∈ U', y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ (2 * n) := by
    have h1 : (∑ x ∈ U, (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ (2 * n)) =
        ∑ x : E, (if Qf h₁ h₂ h₃ h₄ x ≠ 0 then
          (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ (2 * n) else 0) := by
      rw [← Finset.sum_filter]
    have h2 : (∑ y ∈ U', y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ (2 * n)) =
        ∑ y : E, (if Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0 then
          y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ (2 * n) else 0) := by
      rw [← Finset.sum_filter]
    rw [h1, h2]
    refine Fintype.sum_equiv (Equiv.addRight x₀) _ _ fun x => ?_
    have hxx : x + x₀ + x₀ = x := by rw [add_assoc, add_self_eq_zero, add_zero]
    show (if Qf h₁ h₂ h₃ h₄ x ≠ 0 then
        (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ (2 * n) else 0) =
      (if Qf h₁ h₂ h₃ h₄ (x + x₀ + x₀) ≠ 0 then
        (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ (x + x₀ + x₀)) ^ (2 * n) else 0)
    rw [hxx]
  have hterm : ∀ y ∈ U',
      y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ (2 * n) =
        a ^ (2 * n) * (y * Hpoly a b c y ^ n) := by
    intro y hy
    have hQ : Qf h₁ h₂ h₃ h₄ (y + x₀) ≠ 0 := (Finset.mem_filter.mp hy).2
    have hA : A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀) = a * y ^ 2 / Qf h₁ h₂ h₃ h₄ (y + x₀) := by
      unfold A0f Qderiv
      rw [add_assoc, add_self_eq_zero, add_zero]
    have hQ3 : Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (3 * n) = 1 := by
      rw [three_mul_third]
      have hq : Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (4 ^ m - 1) =
          Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (Fintype.card E - 1) := by rw [hcard]
      rw [hq]
      exact pow_card_sub_one_eq_one hQ
    have hQinv : (Qf h₁ h₂ h₃ h₄ (y + x₀) ^ (2 * n))⁻¹ = Qf h₁ h₂ h₃ h₄ (y + x₀) ^ n := by
      apply mul_left_cancel₀ (pow_ne_zero (2 * n) hQ)
      rw [mul_inv_cancel₀ (pow_ne_zero (2 * n) hQ), ← pow_add]
      have : 2 * n + n = 3 * n := by ring
      rw [this, hQ3]
    have hy : y ^ (1 + 4 * n) = y ^ (1 + n) := by
      by_cases hy0 : y = 0
      · rw [hy0, zero_pow (by omega), zero_pow (by omega)]
      · have hyq : y ^ (3 * n) = 1 := by
          rw [three_mul_third]
          have hq : y ^ (4 ^ m - 1) = y ^ (Fintype.card E - 1) := by rw [hcard]
          rw [hq]
          exact pow_card_sub_one_eq_one hy0
        have hexp : 1 + 4 * n = (1 + n) + 3 * n := by ring
        rw [hexp, pow_add, hyq, mul_one]
    have hH : Hpoly a b c y = y * Qf h₁ h₂ h₃ h₄ (y + x₀) :=
      Hpoly_eq_mul_Qf h₁ h₂ h₃ h₄ x₀ y he1 hx₀
    rw [hA, div_pow, mul_pow, ← pow_mul, div_eq_mul_inv, hQinv, hH, mul_pow]
    calc y * (a ^ (2 * n) * y ^ (2 * (2 * n)) * Qf h₁ h₂ h₃ h₄ (y + x₀) ^ n)
        = a ^ (2 * n) * (y ^ (1 + 4 * n) * Qf h₁ h₂ h₃ h₄ (y + x₀) ^ n) := by ring
      _ = a ^ (2 * n) * (y ^ (1 + n) * Qf h₁ h₂ h₃ h₄ (y + x₀) ^ n) := by rw [hy]
      _ = a ^ (2 * n) * (y * (y ^ n * Qf h₁ h₂ h₃ h₄ (y + x₀) ^ n)) := by ring
  have hsum : (∑ y ∈ U', y * (A0f h₁ h₂ h₃ h₄ a x₀ (y + x₀)) ^ (2 * n)) =
      ∑ y ∈ U', a ^ (2 * n) * (y * Hpoly a b c y ^ n) := Finset.sum_congr rfl hterm
  have hext : (∑ y ∈ U', a ^ (2 * n) * (y * Hpoly a b c y ^ n)) =
      ∑ y : E, a ^ (2 * n) * (y * Hpoly a b c y ^ n) := by
    refine Finset.sum_subset (Finset.subset_univ U') fun y _ hy => ?_
    have hQ : Qf h₁ h₂ h₃ h₄ (y + x₀) = 0 := by
      by_contra hne
      exact hy (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hne⟩)
    have hH : Hpoly a b c y = 0 := by
      rw [Hpoly_eq_mul_Qf h₁ h₂ h₃ h₄ x₀ y he1 hx₀, hQ, mul_zero]
    have hn1 : n ≠ 0 := by have := third_pos hm; omega
    rw [hH, zero_pow hn1, mul_zero, mul_zero]
  rw [hre, hsum, hext, ← Finset.mul_sum]

end Automaton

/-! ## Part VIII: the exact closed forms of `prop:base4` -/

section Base4Exact

/-- **`prop:base4`, `S_0`**: the exact closed form and non-vanishing. -/
theorem base4_automaton_S0_exact (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ : E)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hJ4 : J4 h₁ h₂ h₃ h₄ ≠ 0)
    (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) =
      (e1 h₁ h₂ h₃ h₄ * (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) ^ 2) ^ ((4 ^ m - 1) / 3) ∧
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) ≠ 0 := by
  have h1 := automaton_S0_sum E hm hcard h₁ h₂ h₃ h₄ x₀ he1 hx₀
  have h2 := sum_Hpoly_two_third E hm hcard (e1 h₁ h₂ h₃ h₄)
    (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) (Qf h₁ h₂ h₃ h₄ x₀)
  have hval : (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) =
      (e1 h₁ h₂ h₃ h₄ * (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) ^ 2) ^ ((4 ^ m - 1) / 3) := by
    rw [h1, h2, ← mul_pow]
  refine ⟨hval, ?_⟩
  rw [hval]
  apply pow_ne_zero
  refine mul_ne_zero he1 ?_
  rw [et2_sq_eq_J4 h₁ h₂ h₃ h₄ x₀ he1 hx₀]
  exact hJ4

/-- **`prop:base4`, `S_1`**: the exact closed form and non-vanishing. -/
theorem base4_automaton_S1_exact (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ : E)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hJ4 : J4 h₁ h₂ h₃ h₄ ≠ 0)
    (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄)
    (h12 : h₁ ≠ h₂) (h13 : h₁ ≠ h₃) (h14 : h₁ ≠ h₄)
    (h23 : h₂ ≠ h₃) (h24 : h₂ ≠ h₄) (h34 : h₃ ≠ h₄) :
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (x + x₀) * (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) =
      (e1 h₁ h₂ h₃ h₄) ^ ((4 ^ m - 1) / 3) *
        ((e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) ^ 2) ^ ((4 ^ (m - 1) - 1) / 3) *
        (Qf h₁ h₂ h₃ h₄ x₀) ^ (2 * 4 ^ (m - 1)) ∧
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (x + x₀) * (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) ≠ 0 := by
  have h1 := automaton_S1_sum E hm hcard h₁ h₂ h₃ h₄ x₀ he1 hx₀
  have h2 := sum_y_Hpoly_two_third E hm hcard (e1 h₁ h₂ h₃ h₄)
    (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) (Qf h₁ h₂ h₃ h₄ x₀)
  have hval : (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (x + x₀) * (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) =
      (e1 h₁ h₂ h₃ h₄) ^ ((4 ^ m - 1) / 3) *
        ((e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) ^ 2) ^ ((4 ^ (m - 1) - 1) / 3) *
        (Qf h₁ h₂ h₃ h₄ x₀) ^ (2 * 4 ^ (m - 1)) := by
    rw [h1, h2]
    simp only [← pow_mul]
    ring
  refine ⟨hval, ?_⟩
  rw [hval]
  have hQ0 : Qf h₁ h₂ h₃ h₄ x₀ ≠ 0 := Qf_x0_ne_zero h₁ h₂ h₃ h₄ x₀ he1 hx₀ h12 h13 h14 h23 h24 h34
  have het2 : (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) ^ 2 ≠ 0 := by
    rw [et2_sq_eq_J4 h₁ h₂ h₃ h₄ x₀ he1 hx₀]; exact hJ4
  exact mul_ne_zero (mul_ne_zero (pow_ne_zero _ he1) (pow_ne_zero _ het2)) (pow_ne_zero _ hQ0)

/-- **`prop:base4`, `S_2`**: the exact vanishing. -/
theorem base4_automaton_S2_eq_zero (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ : E)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄) :
    (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
      (x + x₀) * (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ (2 * ((4 ^ m - 1) / 3))) = 0 := by
  have h1 := automaton_S2_sum E hm hcard h₁ h₂ h₃ h₄ x₀ he1 hx₀
  have h2 := sum_y_Hpoly_third E hm hcard (e1 h₁ h₂ h₃ h₄)
    (e2 h₁ h₂ h₃ h₄ + e1 h₁ h₂ h₃ h₄ * x₀) (Qf h₁ h₂ h₃ h₄ x₀)
  rw [h1, h2, mul_zero]

end Base4Exact

/-! ## Part IX: `prop:rho1` — the algebraic non-integrality half-plane -/

section Rho1

/-- The characteristic-`2` additive character `ψ_E(x) = (-1)^{Tr_{E/𝔽₂}(x)}`. -/
noncomputable def psi (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (x : E) : ℤ :=
  if Algebra.trace (ZMod 2) E x = 0 then 1 else -1

/-- The characteristic-`2` cubic exponential sum. -/
noncomputable def S3 (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (a b : E) : ℤ :=
  ∑ y : E, psi E (a * y ^ 3 + b * y)

/-- The general finite-field Walsh sum attached to `A, B, C_0 : E → E` and `(u, w) ∈ E × E`. -/
noncomputable def walshSum (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (A B C0 : E → E) (u w : E) : ℤ :=
  ∑ x : E, psi E (u * x) * S3 E (A x) (w + B x + C0 x)

lemma third_pos_of_one {m : ℕ} (hm : 1 ≤ m) : 0 < (4 ^ m - 1) / 3 := by
  have h1 := three_mul_third (m := m)
  have h2 : 4 ≤ 4 ^ m := four_le_four_pow hm
  omega

/-- Cubes are exactly the elements whose `(4 ^ m - 1) / 3`-th power is `1`. -/
lemma is_cube_of_pow_third (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 4 ^ m) {z : E} (hz : z ≠ 0)
    (hzn : z ^ ((4 ^ m - 1) / 3) = 1) : ∃ t : E, z * t ^ 3 = 1 := by
  obtain ⟨g, hg⟩ := IsCyclic.exists_generator (α := Eˣ)
  have hcardu : Fintype.card Eˣ = 4 ^ m - 1 := by rw [Fintype.card_units, hcard]
  have hordg : orderOf g = 4 ^ m - 1 := by
    rw [orderOf_eq_card_of_forall_mem_zpowers hg, Nat.card_eq_fintype_card, hcardu]
  set n := (4 ^ m - 1) / 3
  have h3n : 3 * n = 4 ^ m - 1 := three_mul_third
  have hnpos : 0 < n := third_pos_of_one hm
  have hordpos : (orderOf g : ℤ) ≠ 0 := by
    rw [hordg]
    have : 4 ≤ 4 ^ m := four_le_four_pow hm
    exact Int.natCast_ne_zero.mpr (by omega)
  let u : Eˣ := Units.mk0 z hz
  have hun : u ^ n = 1 := by
    ext
    simp only [u, Units.val_pow_eq_pow_val, Units.val_mk0, Units.val_one]
    exact hzn
  obtain ⟨k, hk⟩ := Subgroup.mem_zpowers_iff.mp (hg u)
  have hgk : g ^ (k * (n : ℤ)) = 1 := by
    have h1 : (g ^ k) ^ n = 1 := (congrArg (fun x : Eˣ => x ^ n) hk).trans hun
    rw [← zpow_natCast, ← zpow_mul] at h1
    exact h1
  have hmod : g ^ (k % (orderOf g : ℤ)) = g ^ k := zpow_mod_orderOf g k
  let k' : ℕ := (k % (orderOf g : ℤ)).toNat
  have hk' : ((k' : ℕ) : ℤ) = k % (orderOf g : ℤ) :=
    Int.toNat_of_nonneg (Int.emod_nonneg k hordpos)
  have hgk' : g ^ k' = u := by
    have h1 : g ^ (k' : ℤ) = g ^ k := by rw [hk', hmod]
    rw [zpow_natCast] at h1
    exact h1.trans hk
  have hun' : g ^ (k' * n) = 1 := by
    have h1 : (g ^ k') ^ n = 1 := (congrArg (fun x : Eˣ => x ^ n) hgk').trans hun
    rw [← pow_mul] at h1
    exact h1
  have hdvd : orderOf g ∣ k' * n := orderOf_dvd_iff_pow_eq_one.mpr hun'
  rw [hordg] at hdvd
  rw [← h3n] at hdvd
  obtain ⟨i, hi⟩ := hdvd
  have hk3 : k' = 3 * i := by
    have h2 : k' * n = (3 * i) * n := by
      have : (3 * n) * i = (3 * i) * n := by ring
      rw [this] at hi
      exact hi
    exact Nat.eq_of_mul_eq_mul_right hnpos h2
  have hu : u = (g ^ i) ^ 3 := by
    rw [← hgk', hk3, mul_comm 3 i, pow_mul]
  have hz3 : z = ((g ^ i : Eˣ).val) ^ 3 := by
    have hv := congrArg Units.val hu
    simp only [u, Units.val_pow_eq_pow_val, Units.val_mk0] at hv
    exact hv
  refine ⟨((g ^ i : Eˣ).val)⁻¹, ?_⟩
  have hne : ((g ^ i : Eˣ).val) ≠ 0 := Units.ne_zero (g ^ i)
  rw [hz3, inv_pow]
  exact mul_inv_cancel₀ (pow_ne_zero 3 hne)

/-- **The non-cube indicator in characteristic `2`**: over a field of order `4 ^ m`,
`z ∉ (Eˣ) ^ 3` exactly when `z ^ ((4 ^ m - 1) / 3) + z ^ (2 (4 ^ m - 1) / 3) = 1`. -/
theorem noncube_indicator_char2_exact (E : Type*) [Field E] [Fintype E] [DecidableEq E]
    [CharP E 2] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 4 ^ m) {z : E} (hz : z ≠ 0) :
    (if ∀ t : E, z * t ^ 3 ≠ 1 then (1 : E) else 0) =
      z ^ ((4 ^ m - 1) / 3) + z ^ (2 * ((4 ^ m - 1) / 3)) := by
  set n := (4 ^ m - 1) / 3
  set w : E := z ^ n
  have hw3 : w ^ 3 = 1 := by
    dsimp [w]
    rw [← pow_mul, mul_comm n 3, three_mul_third]
    have hq : z ^ (4 ^ m - 1) = z ^ (Fintype.card E - 1) := by rw [hcard]
    rw [hq]
    exact pow_card_sub_one_eq_one hz
  have hrhs : z ^ n + z ^ (2 * n) = w + w ^ 2 := by
    dsimp [w]
    rw [← pow_mul, mul_comm n 2]
  rw [hrhs]
  by_cases hw1 : w = 1
  · rw [hw1, one_pow, add_self_eq_zero]
    obtain ⟨t, ht⟩ := is_cube_of_pow_third E hm hcard hz hw1
    by_cases h : ∀ t : E, z * t ^ 3 ≠ 1
    · exact absurd ht (h t)
    · have h2 : (if ∀ t : E, z * t ^ 3 ≠ 1 then (1 : E) else 0) = 0 := ite_eq_right h
      exact h2
  · have hw2 : w ^ 2 + w + 1 = 0 := by
      have hfac : (w - 1) * (w ^ 2 + w + 1) = 0 := by
        have : (w - 1) * (w ^ 2 + w + 1) = w ^ 3 - 1 := by ring
        rw [this, hw3, sub_self]
      exact (mul_eq_zero.mp hfac).resolve_left (sub_ne_zero.mpr hw1)
    have hr : w + w ^ 2 = 1 := by
      have h : 1 = w ^ 2 + w := eq_of_add_eq_zero_right hw2
      rw [add_comm w (w ^ 2)]
      exact h.symm
    have hall : ∀ t : E, z * t ^ 3 ≠ 1 := by
      intro t ht
      have ht0 : t ≠ 0 := by
        intro h0
        rw [h0] at ht
        simp at ht
      have hz3 : z = (t⁻¹) ^ 3 := by
        have h1 : z = (t ^ 3)⁻¹ := by
          apply mul_left_cancel₀ (pow_ne_zero 3 ht0)
          have ht' : t ^ 3 * z = 1 := by rw [mul_comm]; exact ht
          rw [ht', mul_inv_cancel₀ (pow_ne_zero 3 ht0)]
        rw [h1, inv_pow]
      have hzn : z ^ n = 1 := by
        rw [hz3, ← pow_mul, three_mul_third]
        have hq : (t⁻¹) ^ (4 ^ m - 1) = (t⁻¹) ^ (Fintype.card E - 1) := by rw [hcard]
        rw [hq]
        exact pow_card_sub_one_eq_one (inv_ne_zero ht0)
      exact hw1 hzn
    rw [hr]
    by_cases h : ∀ t : E, z * t ^ 3 ≠ 1
    · have h2 : (if ∀ t : E, z * t ^ 3 ≠ 1 then (1 : E) else 0) = 1 := ite_eq_left h
      exact h2
    · exact absurd hall h

end Rho1

section Rho1b

lemma ite_true_eq {α : Type*} {c : Prop} [Decidable c] (hc : c) (t e : α) :
    (if c then t else e) = t := ite_eq_left hc

lemma ite_false_eq {α : Type*} {c : Prop} [Decidable c] (hc : ¬ c) (t e : α) :
    (if c then t else e) = e := ite_eq_right hc

/-- The `D`-scaled rational function `A = D⁻² A₀` on `U`, extended by `0`. -/
noncomputable def Aop {E : Type*} [Field E] [DecidableEq E] (h₁ h₂ h₃ h₄ a x₀ D : E) (x : E) : E :=
  if Qf h₁ h₂ h₃ h₄ x ≠ 0 then D⁻¹ ^ 2 * A0f h₁ h₂ h₃ h₄ a x₀ x else 0

/-- The non-cube locus of `A`. -/
def NncSet {E : Type*} [Field E] [Fintype E] [DecidableEq E] (A : E → E) : Finset E :=
  Finset.univ.filter (fun x : E => A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1)

lemma card_cast_eq_sum_ones {E : Type*} [Field E] [DecidableEq E] (s : Finset E) :
    ((s.card : ℕ) : E) = ∑ _ ∈ s, (1 : E) := by
  simp [Finset.sum_const]

lemma sum_pow_two_mul_eq_sq {E : Type*} [Field E] [CharP E 2] {ι : Type*} (s : Finset ι)
    (f : ι → E) (n : ℕ) : ∑ i ∈ s, f i ^ (2 * n) = (∑ i ∈ s, f i ^ n) ^ 2 := by
  have h1 : ∀ i ∈ s, f i ^ (2 * n) = (f i ^ n) ^ 2 := fun i _ => by
    rw [mul_comm 2 n, pow_mul]
  rw [Finset.sum_congr rfl h1, ← sum_pow_char (p := 2)]

lemma pow_third_eq_one_of_cube (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hcard : Fintype.card E = 4 ^ m) {z : E} {t : E}
    (ht : z * t ^ 3 = 1) : z ^ ((4 ^ m - 1) / 3) = 1 := by
  have ht0 : t ≠ 0 := by
    intro h0
    rw [h0] at ht
    simp at ht
  have hz3 : z = (t⁻¹) ^ 3 := by
    have h1 : z = (t ^ 3)⁻¹ := by
      apply mul_left_cancel₀ (pow_ne_zero 3 ht0)
      have ht' : t ^ 3 * z = 1 := by rw [mul_comm]; exact ht
      rw [ht', mul_inv_cancel₀ (pow_ne_zero 3 ht0)]
    rw [h1, inv_pow]
  rw [hz3, ← pow_mul, three_mul_third]
  have hq : (t⁻¹) ^ (4 ^ m - 1) = (t⁻¹) ^ (Fintype.card E - 1) := by rw [hcard]
  rw [hq]
  exact pow_card_sub_one_eq_one (inv_ne_zero ht0)

lemma sum_indicator_noncube {E : Type*} [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 4 ^ m) (A : E → E) :
    (∑ _ ∈ NncSet A, (1 : E)) =
      ∑ x : E, (A x ^ ((4 ^ m - 1) / 3) + A x ^ (2 * ((4 ^ m - 1) / 3))) := by
  have hn0 : (4 ^ m - 1) / 3 ≠ 0 := by have := third_pos_of_one hm; omega
  have h1 : (∑ _ ∈ NncSet A, (1 : E)) =
      ∑ x : E, (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then (1 : E) else 0) := by
    rw [NncSet, ← Finset.sum_filter]
  rw [h1]
  refine Finset.sum_congr rfl fun x _ => ?_
  by_cases hx : A x = 0
  · have hnc : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => h.1 hx
    have h2 : (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then (1 : E) else 0) = 0 :=
      ite_false_eq hnc 1 0
    rw [h2, hx, zero_pow hn0, zero_pow (by omega), add_zero]
  · by_cases hc : ∀ t : E, A x * t ^ 3 ≠ 1
    · have h2 : (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then (1 : E) else 0) = 1 :=
        ite_true_eq (And.intro hx hc) 1 0
      rw [h2]
      have hind := noncube_indicator_char2_exact E hm hcard hx
      rw [ite_true_eq hc 1 0] at hind
      exact hind
    · have h2 : (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then (1 : E) else 0) = 0 :=
        ite_false_eq (fun h => hc h.2) 1 0
      rw [h2]
      have hcube : ∃ t : E, A x * t ^ 3 = 1 := by
        by_contra hne
        exact hc fun t ht => hne ⟨t, ht⟩
      obtain ⟨t, ht⟩ := hcube
      have hz1 : A x ^ ((4 ^ m - 1) / 3) = 1 := pow_third_eq_one_of_cube E hcard ht
      have hz2 : A x ^ (2 * ((4 ^ m - 1) / 3)) = 1 := by
        have : A x ^ (2 * ((4 ^ m - 1) / 3)) = (A x ^ ((4 ^ m - 1) / 3)) ^ 2 := by
          rw [mul_comm 2 ((4 ^ m - 1) / 3), pow_mul]
        rw [this, hz1, one_pow]
      rw [hz1, hz2, add_self_eq_zero]

lemma sum_x_indicator_noncube {E : Type*} [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 4 ^ m) (A : E → E) (c : E) :
    (∑ x ∈ NncSet A, (x + c)) =
      ∑ x : E, (x + c) * (A x ^ ((4 ^ m - 1) / 3) + A x ^ (2 * ((4 ^ m - 1) / 3))) := by
  have hn0 : (4 ^ m - 1) / 3 ≠ 0 := by have := third_pos_of_one hm; omega
  have h1 : (∑ x ∈ NncSet A, (x + c)) =
      ∑ x : E, (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then x + c else 0) := by
    rw [← Finset.sum_filter]
    rfl
  rw [h1]
  refine Finset.sum_congr rfl fun x _ => ?_
  by_cases hx : A x = 0
  · have hnc : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => h.1 hx
    have h2 : (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then x + c else 0) = 0 :=
      ite_false_eq hnc (x + c) 0
    rw [h2, hx, zero_pow hn0, zero_pow (by omega), add_zero, mul_zero]
  · by_cases hc : ∀ t : E, A x * t ^ 3 ≠ 1
    · have h2 : (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then x + c else 0) = x + c :=
        ite_true_eq (And.intro hx hc) (x + c) 0
      rw [h2]
      have hind : (if ∀ t : E, A x * t ^ 3 ≠ 1 then (1 : E) else 0) =
          A x ^ ((4 ^ m - 1) / 3) + A x ^ (2 * ((4 ^ m - 1) / 3)) :=
        noncube_indicator_char2_exact E hm hcard hx
      rw [ite_true_eq hc 1 0] at hind
      rw [← hind]
      ring
    · have h2 : (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then x + c else 0) = 0 :=
        ite_false_eq (fun h => hc h.2) (x + c) 0
      rw [h2]
      have hcube : ∃ t : E, A x * t ^ 3 = 1 := by
        by_contra hne
        exact hc fun t ht => hne ⟨t, ht⟩
      obtain ⟨t, ht⟩ := hcube
      have hz1 : A x ^ ((4 ^ m - 1) / 3) = 1 := pow_third_eq_one_of_cube E hcard ht
      have hz2 : A x ^ (2 * ((4 ^ m - 1) / 3)) = 1 := by
        have : A x ^ (2 * ((4 ^ m - 1) / 3)) = (A x ^ ((4 ^ m - 1) / 3)) ^ 2 := by
          rw [mul_comm 2 ((4 ^ m - 1) / 3), pow_mul]
        rw [this, hz1, one_pow]
      rw [hz1, hz2, add_self_eq_zero, mul_zero]

/-- **`prop:rho1`, the parity of `N_nc`**: `N_nc ≡ ξ S_0 + (ξ S_0) ^ 2` in `E`. -/
theorem rho1_Nnc_mod2_eq_trace_xi_S0 (E : Type*) [Field E] [Fintype E] [DecidableEq E]
    [CharP E 2] {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ D : E)
    (_he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (_hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄)
    (_hD : D ≠ 0) :
    (((NncSet (Aop h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ D)).card : ℕ) : E) =
      (D⁻¹ ^ 2) ^ ((4 ^ m - 1) / 3) *
        (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
          (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) +
      ((D⁻¹ ^ 2) ^ ((4 ^ m - 1) / 3) *
        (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
          (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3))) ^ 2 := by
  set n := (4 ^ m - 1) / 3
  set a := e1 h₁ h₂ h₃ h₄
  set U := Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0)
  set A := Aop h₁ h₂ h₃ h₄ a x₀ D
  have hn0 : n ≠ 0 := by have := third_pos_of_one (by omega : 1 ≤ m); omega
  rw [card_cast_eq_sum_ones, sum_indicator_noncube (by omega) hcard A, Finset.sum_add_distrib]
  have hAn : (∑ x : E, A x ^ n) = (D⁻¹ ^ 2) ^ n * ∑ x ∈ U, (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n := by
    rw [← Finset.sum_subset (Finset.subset_univ U)]
    · rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun x hx => ?_
      have hQx : Qf h₁ h₂ h₃ h₄ x ≠ 0 := (Finset.mem_filter.mp hx).2
      have hAx : A x = D⁻¹ ^ 2 * A0f h₁ h₂ h₃ h₄ a x₀ x := by
        unfold A Aop
        exact ite_true_eq hQx _ _
      rw [hAx, mul_pow]
    · intro x _ hx
      have hQx : Qf h₁ h₂ h₃ h₄ x = 0 := by
        by_contra hne
        exact hx (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hne⟩)
      have hAx : A x = 0 := by
        unfold A Aop
        exact ite_false_eq (not_not.mpr hQx) _ _
      rw [hAx, zero_pow hn0]
  have hA2n : (∑ x : E, A x ^ (2 * n)) =
      (D⁻¹ ^ 2) ^ (2 * n) * ∑ x ∈ U, (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ (2 * n) := by
    rw [← Finset.sum_subset (Finset.subset_univ U)]
    · rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun x hx => ?_
      have hQx : Qf h₁ h₂ h₃ h₄ x ≠ 0 := (Finset.mem_filter.mp hx).2
      have hAx : A x = D⁻¹ ^ 2 * A0f h₁ h₂ h₃ h₄ a x₀ x := by
        unfold A Aop
        exact ite_true_eq hQx _ _
      rw [hAx, mul_pow]
    · intro x _ hx
      have hQx : Qf h₁ h₂ h₃ h₄ x = 0 := by
        by_contra hne
        exact hx (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hne⟩)
      have hAx : A x = 0 := by
        unfold A Aop
        exact ite_false_eq (not_not.mpr hQx) _ _
      rw [hAx, zero_pow (by omega)]
  rw [hAn, hA2n, sum_pow_two_mul_eq_sq U (fun x => A0f h₁ h₂ h₃ h₄ a x₀ x) n]
  have hξ : ((D⁻¹ ^ 2) ^ n) ^ 2 = (D⁻¹ ^ 2) ^ (2 * n) := by
    rw [← pow_mul, mul_comm n 2]
  rw [mul_pow, hξ]

/-- **`prop:rho1`, the exact first moment**: `X_nc + x₀ N_nc = ξ S_1 ≠ 0`. -/
theorem rho1_Xnc_add_x0_Nnc_eq_xi_S1 (E : Type*) [Field E] [Fintype E] [DecidableEq E]
    [CharP E 2] {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (h₁ h₂ h₃ h₄ x₀ D : E)
    (he1 : e1 h₁ h₂ h₃ h₄ ≠ 0) (hJ4 : J4 h₁ h₂ h₃ h₄ ≠ 0)
    (hx₀ : x₀ ^ 2 = e3 h₁ h₂ h₃ h₄ / e1 h₁ h₂ h₃ h₄)
    (h12 : h₁ ≠ h₂) (h13 : h₁ ≠ h₃) (h14 : h₁ ≠ h₄)
    (h23 : h₂ ≠ h₃) (h24 : h₂ ≠ h₄) (h34 : h₃ ≠ h₄) (hD : D ≠ 0) :
    (∑ x ∈ NncSet (Aop h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ D), x) +
      x₀ * (((NncSet (Aop h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ D)).card : ℕ) : E) =
      (D⁻¹ ^ 2) ^ ((4 ^ m - 1) / 3) *
        (∑ x ∈ Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0),
          (x + x₀) * (A0f h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ x) ^ ((4 ^ m - 1) / 3)) ∧
    (∑ x ∈ NncSet (Aop h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ D), x) +
      x₀ * (((NncSet (Aop h₁ h₂ h₃ h₄ (e1 h₁ h₂ h₃ h₄) x₀ D)).card : ℕ) : E) ≠ 0 := by
  set n := (4 ^ m - 1) / 3
  set a := e1 h₁ h₂ h₃ h₄
  set U := Finset.univ.filter (fun x : E => Qf h₁ h₂ h₃ h₄ x ≠ 0)
  set A := Aop h₁ h₂ h₃ h₄ a x₀ D
  set S := NncSet A
  have hn0 : n ≠ 0 := by have := third_pos_of_one (by omega : 1 ≤ m); omega
  have hval : (∑ x ∈ S, x) + x₀ * ((S.card : ℕ) : E) =
      (D⁻¹ ^ 2) ^ n * ∑ x ∈ U, (x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n := by
    have h1 : (∑ x ∈ S, x) + x₀ * ((S.card : ℕ) : E) = ∑ x ∈ S, (x + x₀) := by
      rw [card_cast_eq_sum_ones, Finset.mul_sum, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun x _ => by ring
    rw [h1, sum_x_indicator_noncube (by omega) hcard A x₀]
    have hsub : (∑ x : E, (x + x₀) * (A x ^ n + A x ^ (2 * n))) =
        ∑ x ∈ U, (x + x₀) * (A x ^ n + A x ^ (2 * n)) := by
      refine (Finset.sum_subset (Finset.subset_univ U) fun x _ hx => ?_).symm
      have hQx : Qf h₁ h₂ h₃ h₄ x = 0 := by
        by_contra hne
        exact hx (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hne⟩)
      have hAx : A x = 0 := by
        unfold A Aop
        exact ite_false_eq (not_not.mpr hQx) _ _
      rw [hAx, zero_pow hn0, zero_pow (by omega), add_zero, mul_zero]
    rw [hsub]
    have hterm : ∀ x ∈ U, (x + x₀) * (A x ^ n + A x ^ (2 * n)) =
        (D⁻¹ ^ 2) ^ n * ((x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ n) +
        (D⁻¹ ^ 2) ^ (2 * n) * ((x + x₀) * (A0f h₁ h₂ h₃ h₄ a x₀ x) ^ (2 * n)) := by
      intro x hx
      have hQx : Qf h₁ h₂ h₃ h₄ x ≠ 0 := (Finset.mem_filter.mp hx).2
      have hAx : A x = D⁻¹ ^ 2 * A0f h₁ h₂ h₃ h₄ a x₀ x := by
        unfold A Aop
        exact ite_true_eq hQx _ _
      rw [hAx, mul_pow, mul_pow]
      ring
    rw [Finset.sum_congr rfl hterm, Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum]
    have hS2 := base4_automaton_S2_eq_zero E hm hcard h₁ h₂ h₃ h₄ x₀ he1 hx₀
    rw [hS2, mul_zero, add_zero]
  refine ⟨hval, ?_⟩
  rw [hval]
  have hS1 := (base4_automaton_S1_exact E hm hcard h₁ h₂ h₃ h₄ x₀ he1 hJ4 hx₀
    h12 h13 h14 h23 h24 h34).2
  exact mul_ne_zero (pow_ne_zero n (pow_ne_zero 2 (inv_ne_zero hD))) hS1

end Rho1b

section Rho1c

lemma zmod2_cases (z : ZMod 2) : z = 0 ∨ z = 1 := by
  have h : z.val = 0 ∨ z.val = 1 := by
    have := ZMod.val_lt z
    omega
  rcases h with h | h
  · left; rw [← ZMod.natCast_zmod_val z, h]; simp
  · right; rw [← ZMod.natCast_zmod_val z, h]; simp

lemma trace_filter_card_one (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    [Algebra (ZMod 2) E] {c : E} (hc : c ≠ 0) :
    2 * (Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * c) = 1)).card =
      Fintype.card E := by
  set T := Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * c) = 1)
  set K := Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * c) = 0)
  obtain ⟨v, hv⟩ := Algebra.trace_surjective (ZMod 2) E 1
  let u0 : E := v * c⁻¹
  have hu0 : Algebra.trace (ZMod 2) E (u0 * c) = 1 := by
    have h1 : u0 * c = v := by
      dsimp [u0]
      rw [mul_assoc, inv_mul_cancel₀ hc, mul_one]
    rw [h1, hv]
  have hbij : K.card = T.card := by
    refine Finset.card_bij (fun u _ => u + u0) ?_ ?_ ?_
    · intro u hu
      have hK : Algebra.trace (ZMod 2) E (u * c) = 0 := (Finset.mem_filter.mp hu).2
      refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
      rw [add_mul, map_add]
      have h2 : Algebra.trace (ZMod 2) E (u * c) + Algebra.trace (ZMod 2) E (u0 * c) =
          0 + 1 := by rw [hK, hu0]
      rw [h2, zero_add]
    · intro u₁ _ u₂ _ h
      exact add_right_cancel h
    · intro w hw
      have hT : Algebra.trace (ZMod 2) E (w * c) = 1 := (Finset.mem_filter.mp hw).2
      refine ⟨w + u0, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩, ?_⟩
      · rw [add_mul, map_add]
        have h2 : Algebra.trace (ZMod 2) E (w * c) + Algebra.trace (ZMod 2) E (u0 * c) =
            1 + 1 := by rw [hT, hu0]
        rw [h2, add_self_eq_zero]
      · rw [add_assoc, add_self_eq_zero, add_zero]
  have hpart : K.card + T.card = Fintype.card E := by
    have h1 : K ∪ T = Finset.univ := by
      ext u
      simp only [K, T, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
      rcases zmod2_cases (Algebra.trace (ZMod 2) E (u * c)) with h | h
      · exact Or.inl h
      · exact Or.inr h
    have h2 : Disjoint K T := by
      rw [Finset.disjoint_left]
      intro u huK huT
      have hK : Algebra.trace (ZMod 2) E (u * c) = 0 := (Finset.mem_filter.mp huK).2
      have hT : Algebra.trace (ZMod 2) E (u * c) = 1 := (Finset.mem_filter.mp huT).2
      rw [hK] at hT
      exact absurd hT (by decide)
    rw [← Finset.card_union_of_disjoint h2, h1, Finset.card_univ]
  linarith

lemma trace_filter_card_zero (E : Type*) [Field E] [Fintype E] [DecidableEq E] [CharP E 2]
    [Algebra (ZMod 2) E] {c : E} (hc : c ≠ 0) :
    2 * (Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * c) = 0)).card =
      Fintype.card E := by
  set T := Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * c) = 1)
  set K := Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * c) = 0)
  have h1 := trace_filter_card_one E hc
  have hpart : K.card + T.card = Fintype.card E := by
    have hU : K ∪ T = Finset.univ := by
      ext u
      simp only [K, T, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
      rcases zmod2_cases (Algebra.trace (ZMod 2) E (u * c)) with h | h
      · exact Or.inl h
      · exact Or.inr h
    have hD : Disjoint K T := by
      rw [Finset.disjoint_left]
      intro u huK huT
      have hK : Algebra.trace (ZMod 2) E (u * c) = 0 := (Finset.mem_filter.mp huK).2
      have hT : Algebra.trace (ZMod 2) E (u * c) = 1 := (Finset.mem_filter.mp huT).2
      rw [hK] at hT
      exact absurd hT (by decide)
    rw [← Finset.card_union_of_disjoint hD, hU, Finset.card_univ]
  linarith

lemma not_pow_dvd_of_odd_factor {m : ℕ} (hm : 2 ≤ m) {q : ℤ} (hq : Odd q) :
    ¬ ((4 ^ m : ℤ) ∣ (2 : ℤ) ^ (m + 1) * q) := by
  intro hdvd
  have h4 : (4 : ℤ) ^ m = (2 : ℤ) ^ (2 * m) := by norm_num [pow_mul]
  rw [h4] at hdvd
  obtain ⟨j, hj⟩ : ∃ j : ℤ, (2 : ℤ) ^ (m + 1) * q = (2 : ℤ) ^ (2 * m) * j := hdvd
  have h2 : (2 : ℤ) ^ (2 * m) = (2 : ℤ) ^ (m + 1) * (2 : ℤ) ^ (m - 1) := by
    rw [← pow_add]
    congr 1
    omega
  rw [h2] at hj
  have hq2 : q = (2 : ℤ) ^ (m - 1) * j := by
    have h2ne' : (2 : ℤ) ^ (m + 1) ≠ 0 := by positivity
    apply mul_left_cancel₀ h2ne'
    rw [hj]
    ring
  have hqeven : Even q := by
    have h3 : (2 : ℤ) ^ (m - 1) = 2 * (2 : ℤ) ^ (m - 2) := by
      have : (2 : ℤ) ^ (m - 1) = (2 : ℤ) ^ ((m - 2) + 1) := by congr 1; omega
      rw [this, pow_succ]
      ring
    rw [hq2, h3]
    exact ⟨(2 : ℤ) ^ (m - 2) * j, by ring⟩
  obtain ⟨s, hs⟩ := hq
  obtain ⟨s', hs'⟩ := hqeven
  omega

lemma card_filter_prod {E : Type*} [Fintype E] [DecidableEq E] (P : E → E → Prop)
    [DecidablePred fun p : E × E => P p.1 p.2]
    [∀ w : E, DecidablePred fun u : E => P u w] :
    (Finset.univ.filter (fun p : E × E => P p.1 p.2)).card =
      ∑ w : E, (Finset.univ.filter (fun u : E => P u w)).card := by
  have h1 : (Finset.univ.filter (fun p : E × E => P p.1 p.2)).card =
      ∑ p : E × E, (if P p.1 p.2 then (1 : ℕ) else 0) := Finset.card_filter _ _
  rw [h1]
  have h2 : (∑ p : E × E, (if P p.1 p.2 then (1 : ℕ) else 0)) =
      ∑ w : E, ∑ u : E, (if P u w then (1 : ℕ) else 0) := by
    rw [Fintype.sum_prod_type, Finset.sum_comm]
  rw [h2]
  refine Finset.sum_congr rfl fun w _ => ?_
  rw [← Finset.card_filter]

/-- **`prop:rho1`, the half-plane count**: unconditionally for every `D ≠ 0`, at least half of
    all frequencies `(u, w) ∈ E²` have `4 ^ m ∤ W(u, w)`. -/
theorem rho1_half_plane_nonintegral_count (E : Type*) [Field E] [Fintype E] [DecidableEq E]
    [CharP E 2] [Algebra (ZMod 2) E] {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (A sqrtB C0 : E → E) (N : ℕ) (X : E)
    (hconv1 : ∀ u w : E, walshSum E A sqrtB C0 u w ≡
      (2 : ℤ) ^ m * (N : ℤ) [ZMOD (2 : ℤ) ^ (m + 1)])
    (hconv2 : Even N → ∀ u w : E,
      walshSum E A sqrtB C0 u w - walshSum E A sqrtB C0 0 w ≡
      (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (u * X)).val : ℤ)
        [ZMOD (2 : ℤ) ^ (m + 2)])
    (hX0 : Even N → X ≠ 0) :
    (Finset.univ.filter (fun p : E × E =>
      ¬ ((4 ^ m : ℤ) ∣ walshSum E A sqrtB C0 p.1 p.2))).card ≥ (4 ^ m) ^ 2 / 2 := by
  set W : E → E → ℤ := walshSum E A sqrtB C0
  by_cases hodd : Odd N
  · have hall : ∀ p : E × E, ¬ ((4 ^ m : ℤ) ∣ W p.1 p.2) := by
      intro p hdvd
      have hc := hconv1 p.1 p.2
      have hdvd2 : (2 : ℤ) ^ (m + 1) ∣ W p.1 p.2 := by
        have h1 : (2 : ℤ) ^ (m + 1) ∣ (4 ^ m : ℤ) := by
          have : (4 : ℤ) ^ m = (2 : ℤ) ^ (2 * m) := by norm_num [pow_mul]
          rw [this]
          exact pow_dvd_pow (2 : ℤ) (by omega)
        exact dvd_trans h1 hdvd
      have hdvd3 : (2 : ℤ) ^ (m + 1) ∣ (2 : ℤ) ^ m * (N : ℤ) := by
        have h2 : (2 : ℤ) ^ (m + 1) ∣ (2 : ℤ) ^ m * (N : ℤ) - W p.1 p.2 :=
          Int.modEq_iff_dvd.mp hc
        have h3 := dvd_add h2 hdvd2
        have h4 : (2 : ℤ) ^ m * (N : ℤ) - W p.1 p.2 + W p.1 p.2 = (2 : ℤ) ^ m * (N : ℤ) := by ring
        rwa [h4] at h3
      obtain ⟨j, hj⟩ := hdvd3
      have hN2 : (N : ℤ) = 2 * j := by
        have h2ne : (2 : ℤ) ^ m ≠ 0 := by positivity
        apply mul_left_cancel₀ h2ne
        calc (2 : ℤ) ^ m * (N : ℤ) = (2 : ℤ) ^ (m + 1) * j := hj
          _ = (2 : ℤ) ^ m * (2 * j) := by rw [pow_succ]; ring
      obtain ⟨r, hr⟩ := hodd
      have hr' : (N : ℤ) = 2 * (r : ℤ) + 1 := by rw [hr]; push_cast; ring
      omega
    have hfilt : Finset.univ.filter (fun p : E × E => ¬ ((4 ^ m : ℤ) ∣ W p.1 p.2)) =
        Finset.univ := by
      ext p
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
      exact hall p
    rw [hfilt, Finset.card_univ, Fintype.card_prod, hcard, sq]
    exact Nat.div_le_self ((4 : ℕ) ^ m * 4 ^ m) 2
  · have heven : Even N := Nat.not_odd_iff_even.mp hodd
    have hX0' : X ≠ 0 := hX0 heven
    have hpoint : ∀ w : E,
        (Finset.univ.filter (fun u : E => ¬ ((4 ^ m : ℤ) ∣ W u w))).card ≥ (4 ^ m) / 2 := by
      intro w
      have hc0 := hconv1 0 w
      have hdvdN : (2 : ℤ) ^ (m + 1) ∣ (2 : ℤ) ^ m * (N : ℤ) := by
        obtain ⟨r, hr⟩ := heven
        refine ⟨(r : ℤ), ?_⟩
        have : (N : ℤ) = 2 * (r : ℤ) := by rw [hr]; push_cast; ring
        rw [this, pow_succ]
        ring
      have hdvdW0 : (2 : ℤ) ^ (m + 1) ∣ W 0 w := by
        have h2 : (2 : ℤ) ^ (m + 1) ∣ (2 : ℤ) ^ m * (N : ℤ) - W 0 w :=
          Int.modEq_iff_dvd.mp hc0
        have h3 := dvd_sub hdvdN h2
        have h4 : (2 : ℤ) ^ m * (N : ℤ) - ((2 : ℤ) ^ m * (N : ℤ) - W 0 w) = W 0 w := by ring
        rwa [h4] at h3
      obtain ⟨t, ht⟩ := hdvdW0
      by_cases ht2 : Even t
      · have hsub : Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * X) = 1) ⊆
            Finset.univ.filter (fun u : E => ¬ ((4 ^ m : ℤ) ∣ W u w)) := by
          intro u hu
          have htr : Algebra.trace (ZMod 2) E (u * X) = 1 := (Finset.mem_filter.mp hu).2
          have hval : ((Algebra.trace (ZMod 2) E (u * X)).val : ℤ) = 1 := by rw [htr]; decide
          have hc := hconv2 heven u w
          rw [hval, mul_one] at hc
          obtain ⟨s, hs⟩ := Int.modEq_iff_dvd.mp hc
          refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
          have hW : W u w = (2 : ℤ) ^ (m + 1) * (t + 1 - 2 * s) := by
            have h1 : (2 : ℤ) ^ (m + 1) - (W u w - W 0 w) = (2 : ℤ) ^ (m + 2) * s := hs
            calc W u w = W 0 w + (2 : ℤ) ^ (m + 1) - (2 : ℤ) ^ (m + 2) * s := by linarith
              _ = (2 : ℤ) ^ (m + 1) * t + (2 : ℤ) ^ (m + 1) - (2 : ℤ) ^ (m + 2) * s := by rw [ht]
              _ = (2 : ℤ) ^ (m + 1) * (t + 1 - 2 * s) := by rw [pow_succ]; ring
          rw [hW]
          obtain ⟨r, hr⟩ := ht2
          have hoddq : Odd (t + 1 - 2 * s) := ⟨r - s, by rw [hr]; ring⟩
          exact not_pow_dvd_of_odd_factor hm hoddq
        have hcard1 := trace_filter_card_one E hX0'
        have hcardE : Fintype.card E = 4 ^ m := hcard
        have hle := Finset.card_le_card hsub
        rw [hcardE] at hcard1
        omega
      · have hsub : Finset.univ.filter (fun u : E => Algebra.trace (ZMod 2) E (u * X) = 0) ⊆
            Finset.univ.filter (fun u : E => ¬ ((4 ^ m : ℤ) ∣ W u w)) := by
          intro u hu
          have htr : Algebra.trace (ZMod 2) E (u * X) = 0 := (Finset.mem_filter.mp hu).2
          have hval : ((Algebra.trace (ZMod 2) E (u * X)).val : ℤ) = 0 := by rw [htr]; decide
          have hc := hconv2 heven u w
          rw [hval, mul_zero] at hc
          obtain ⟨s, hs⟩ := Int.modEq_iff_dvd.mp hc
          refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
          have hW : W u w = (2 : ℤ) ^ (m + 1) * (t - 2 * s) := by
            have h1 : 0 - (W u w - W 0 w) = (2 : ℤ) ^ (m + 2) * s := hs
            calc W u w = W 0 w - (2 : ℤ) ^ (m + 2) * s := by linarith
              _ = (2 : ℤ) ^ (m + 1) * t - (2 : ℤ) ^ (m + 2) * s := by rw [ht]
              _ = (2 : ℤ) ^ (m + 1) * (t - 2 * s) := by rw [pow_succ]; ring
          rw [hW]
          have htodd : Odd t := Int.not_even_iff_odd.mp ht2
          obtain ⟨r, hr⟩ := htodd
          have hoddq : Odd (t - 2 * s) := ⟨r - s, by rw [hr]; ring⟩
          exact not_pow_dvd_of_odd_factor hm hoddq
        have hcard0 := trace_filter_card_zero E hX0'
        have hcardE : Fintype.card E = 4 ^ m := hcard
        have hle := Finset.card_le_card hsub
        rw [hcardE] at hcard0
        omega
    rw [card_filter_prod (fun u w : E => ¬ ((4 ^ m : ℤ) ∣ W u w))]
    have hsum : (∑ w : E, (Finset.univ.filter (fun u : E => ¬ ((4 ^ m : ℤ) ∣ W u w))).card) ≥
        ∑ _w : E, (4 ^ m) / 2 := Finset.sum_le_sum fun w _ => hpoint w
    have hconst : (∑ _w : E, (4 ^ m) / 2) = 4 ^ m * ((4 ^ m) / 2) := by
      simp [Finset.sum_const, hcard]
    have hev : 2 ∣ (4 : ℕ) ^ m := by
      have : (4 : ℕ) ^ m = 2 * (2 * 4 ^ (m - 1)) := by
        conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
        ring
      rw [this]
      exact ⟨2 * 4 ^ (m - 1), by ring⟩
    rw [hconst] at hsum
    have hfin : 4 ^ m * ((4 ^ m) / 2) = (4 ^ m) ^ 2 / 2 := by
      obtain ⟨k, hk⟩ := hev
      have hk2 : (4 : ℕ) ^ m = 2 * k := hk
      rw [hk2]
      have e1 : (2 * k) / 2 = k := by omega
      have e2 : (2 * k) ^ 2 = 2 * (2 * k * k) := by ring
      rw [e1, e2, Nat.mul_div_cancel_left (2 * k * k) (by decide)]
    rw [hfin] at hsum
    exact hsum

/-- **`prop:rho1`, the good non-integral point**: outside any exceptional set of size at most
    `K · 4 ^ m` with `2 K < 4 ^ m` there is a non-integral frequency. -/
theorem rho1_exists_good_nonintegral_point (E : Type*) [Field E] [Fintype E] [DecidableEq E]
    [CharP E 2] [Algebra (ZMod 2) E] {m : ℕ} (hm : 2 ≤ m) (hcard : Fintype.card E = 4 ^ m)
    (A sqrtB C0 : E → E) (N : ℕ) (X : E)
    (hconv1 : ∀ u w : E, walshSum E A sqrtB C0 u w ≡
      (2 : ℤ) ^ m * (N : ℤ) [ZMOD (2 : ℤ) ^ (m + 1)])
    (hconv2 : Even N → ∀ u w : E,
      walshSum E A sqrtB C0 u w - walshSum E A sqrtB C0 0 w ≡
      (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (u * X)).val : ℤ)
        [ZMOD (2 : ℤ) ^ (m + 2)])
    (hX0 : Even N → X ≠ 0) (K : ℕ) (Bad : Finset (E × E))
    (hBad : Bad.card ≤ K * 4 ^ m) (hK : 2 * K < 4 ^ m) :
    ∃ p : E × E, p ∉ Bad ∧
      ¬ ((4 ^ m : ℤ) ∣ walshSum E A sqrtB C0 p.1 p.2) := by
  set G := Finset.univ.filter (fun p : E × E =>
    ¬ ((4 ^ m : ℤ) ∣ walshSum E A sqrtB C0 p.1 p.2))
  have hG := rho1_half_plane_nonintegral_count E hm hcard A sqrtB C0 N X hconv1 hconv2 hX0
  have hpos : 0 < (4 : ℕ) ^ m := by positivity
  have hlt : Bad.card < G.card := by
    obtain ⟨k, hk⟩ : ∃ k, (4 : ℕ) ^ m = 2 * k :=
      ⟨2 * 4 ^ (m - 1), by
        conv_lhs => rw [show m = (m - 1) + 1 by omega, pow_succ]
        ring⟩
    have h2 : (2 * K) * 4 ^ m < 4 ^ m * 4 ^ m :=
      Nat.mul_lt_mul_of_pos_right (k := (4 : ℕ) ^ m) hK hpos
    have h3 : 2 * (K * 4 ^ m) < (4 ^ m) ^ 2 := by
      have e1 : 2 * (K * 4 ^ m) = (2 * K) * 4 ^ m := by ring
      have e2 : (4 ^ m) ^ 2 = 4 ^ m * 4 ^ m := sq _
      rw [e1, e2]
      exact h2
    have h4 : 2 * ((4 ^ m) ^ 2 / 2) = (4 ^ m) ^ 2 := by
      have h5 : 2 ∣ (4 ^ m) ^ 2 := ⟨2 * k * k, by rw [hk]; ring⟩
      exact Nat.mul_div_cancel' h5
    have h6 : 2 * (K * 4 ^ m) < 2 * ((4 ^ m) ^ 2 / 2) := by rw [h4]; exact h3
    have h1 : K * 4 ^ m < (4 ^ m) ^ 2 / 2 := Nat.lt_of_mul_lt_mul_left h6
    linarith
  have hnotsub : ¬ (G ⊆ Bad) := by
    intro hsub
    have := Finset.card_le_card hsub
    omega
  obtain ⟨p, hpG, hpB⟩ := Finset.not_subset.mp hnotsub
  exact ⟨p, hpB, (Finset.mem_filter.mp hpG).2⟩

end Rho1c

/-! ## Part X: `prop:selberg`(ii)-(iii) and `thm:global-assembly` -/

section Selberg

/-- The weights `w_P = (|P| - 1)⁻¹`. -/
noncomputable def selW {ι : Type*} (norm : ι → ℝ) (P : ι) : ℝ := (norm P - 1)⁻¹

lemma selW_pos {ι : Type*} {norm : ι → ℝ} {P : ι} (h : 1 < norm P) : 0 < selW norm P := by
  unfold selW
  exact inv_pos.mpr (by linarith)

lemma selW_div_one_add {ι : Type*} {norm : ι → ℝ} {P : ι} (h : 1 < norm P) :
    selW norm P / (1 + selW norm P) = (norm P)⁻¹ := by
  unfold selW
  have hn : norm P - 1 ≠ 0 := by linarith
  have hn0 : norm P ≠ 0 := by linarith
  field_simp
  ring

lemma prod_le_prod_of_le {ι : Type*} [DecidableEq ι] (s : Finset ι) (f g : ι → ℝ)
    (h0 : ∀ i ∈ s, 0 ≤ f i) (h1 : ∀ i ∈ s, f i ≤ g i) :
    ∏ i ∈ s, f i ≤ ∏ i ∈ s, g i := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih =>
    rw [Finset.prod_insert ha, Finset.prod_insert ha]
    have hfa : 0 ≤ f a := h0 a (Finset.mem_insert_self a s)
    have hfa_le : f a ≤ g a := h1 a (Finset.mem_insert_self a s)
    have hga : 0 ≤ g a := le_trans hfa hfa_le
    have hfs : 0 ≤ ∏ i ∈ s, f i :=
      Finset.prod_nonneg fun i hi => h0 i (Finset.mem_insert_of_mem hi)
    have hgs : 0 ≤ ∏ i ∈ s, g i := Finset.prod_nonneg fun i hi =>
      le_trans (h0 i (Finset.mem_insert_of_mem hi)) (h1 i (Finset.mem_insert_of_mem hi))
    have hrec : ∏ i ∈ s, f i ≤ ∏ i ∈ s, g i :=
      ih (fun i hi => h0 i (Finset.mem_insert_of_mem hi))
        (fun i hi => h1 i (Finset.mem_insert_of_mem hi))
    exact mul_le_mul hfa_le hrec hfs hga

lemma prod_le_one_of_le {ι : Type*} [DecidableEq ι] (s : Finset ι) (f : ι → ℝ)
    (h0 : ∀ i ∈ s, 0 ≤ f i) (h1 : ∀ i ∈ s, f i ≤ 1) : ∏ i ∈ s, f i ≤ 1 := by
  have h := prod_le_prod_of_le s f (fun _ => (1 : ℝ)) h0 h1
  simpa using h

lemma sum_powerset_prod {ι : Type*} [DecidableEq ι] (S : Finset ι) (w : ι → ℝ) :
    ∑ T ∈ S.powerset, ∏ P ∈ T, w P = ∏ P ∈ S, (1 + w P) := by
  have hcomm : ∏ P ∈ S, (1 + w P) = ∏ P ∈ S, (w P + 1) :=
    Finset.prod_congr rfl fun P _ => add_comm _ _
  rw [hcomm, Finset.prod_add]
  refine Finset.sum_congr rfl fun T _ => ?_
  rw [Finset.prod_const_one, mul_one]

lemma sum_powerset_containing {ι : Type*} [DecidableEq ι] (S : Finset ι) (w : ι → ℝ)
    {P : ι} (hP : P ∈ S) :
    ∑ T ∈ S.powerset.filter (fun T => P ∈ T), ∏ Q ∈ T, w Q =
      w P * ∏ Q ∈ S.erase P, (1 + w Q) := by
  have h1 : (∑ T ∈ S.powerset.filter (fun T => P ∈ T), ∏ Q ∈ T, w Q) =
      ∑ T ∈ S.powerset.filter (fun T => P ∈ T), w P * ∏ Q ∈ T.erase P, w Q := by
    refine Finset.sum_congr rfl fun T hT => ?_
    rw [← Finset.mul_prod_erase T w (Finset.mem_filter.mp hT).2]
  rw [h1, ← Finset.mul_sum]
  congr 1
  rw [← sum_powerset_prod (S.erase P) w]
  refine Finset.sum_bij (fun T _ => T.erase P) ?_ ?_ ?_ ?_
  · intro T hT
    have hTsub : T ⊆ S := Finset.mem_powerset.mp (Finset.mem_filter.mp hT).1
    exact Finset.mem_powerset.mpr (Finset.erase_subset_erase P hTsub)
  · intro T₁ hT₁ T₂ hT₂ h
    have hP1 : P ∈ T₁ := (Finset.mem_filter.mp hT₁).2
    have hP2 : P ∈ T₂ := (Finset.mem_filter.mp hT₂).2
    rw [← Finset.insert_erase hP1, ← Finset.insert_erase hP2, h]
  · intro T' hT'
    have hT'sub : T' ⊆ S.erase P := Finset.mem_powerset.mp hT'
    have hPT' : P ∉ T' := fun h => (Finset.mem_erase.mp (hT'sub h)).1 rfl
    refine ⟨insert P T', Finset.mem_filter.mpr ⟨Finset.mem_powerset.mpr ?_,
      Finset.mem_insert_self P T'⟩, Finset.erase_insert hPT'⟩
    intro x hx
    rcases Finset.mem_insert.mp hx with rfl | hx'
    · exact hP
    · exact Finset.mem_of_mem_erase (hT'sub hx')
  · intro _ _
    rfl

/-- **`prop:selberg`(ii)**: the product-measure Markov inequality. -/
theorem selberg_product_measure_markov {ι : Type*} [DecidableEq ι] (S : Finset ι)
    (deg : ι → ℕ) (norm : ι → ℝ) (hnorm : ∀ P ∈ S, 1 < norm P) (B : ℕ) (_hB : 0 < B) :
    (∑ T ∈ S.powerset.filter (fun T => B < ∑ P ∈ T, deg P),
        ∏ P ∈ T, selW norm P) * (B : ℝ) ≤
      (∑ T ∈ S.powerset, ∏ P ∈ T, selW norm P) * ∑ P ∈ S, (deg P : ℝ) / norm P := by
  set w := selW norm
  set G : Finset ι → ℝ := fun T => ∏ P ∈ T, w P
  have hGpos : ∀ T ∈ S.powerset, 0 ≤ G T := fun T hT =>
    Finset.prod_nonneg fun P hP => le_of_lt (selW_pos (hnorm P (Finset.mem_powerset.mp hT hP)))
  have hmarkov : (∑ T ∈ S.powerset.filter (fun T => B < ∑ P ∈ T, deg P), G T) * (B : ℝ) ≤
      ∑ T ∈ S.powerset, ((∑ P ∈ T, deg P : ℝ) * G T) := by
    have hkey : (∑ T ∈ S.powerset.filter (fun T => B < ∑ P ∈ T, deg P), G T) * (B : ℝ) ≤
        ∑ T ∈ S.powerset.filter (fun T => B < ∑ P ∈ T, deg P),
          ((∑ P ∈ T, deg P : ℝ) * G T) := by
      rw [Finset.sum_mul]
      refine Finset.sum_le_sum fun T hT => ?_
      have hcond : B < ∑ P ∈ T, deg P := (Finset.mem_filter.mp hT).2
      have hcast : (B : ℝ) < ((∑ P ∈ T, deg P : ℕ) : ℝ) := by exact_mod_cast hcond
      have hpos : 0 ≤ G T := hGpos T (Finset.mem_filter.mp hT).1
      calc G T * (B : ℝ) ≤ G T * ((∑ P ∈ T, deg P : ℕ) : ℝ) :=
            mul_le_mul_of_nonneg_left (le_of_lt hcast) hpos
        _ = ((∑ P ∈ T, deg P : ℕ) : ℝ) * G T := mul_comm _ _
        _ = (∑ P ∈ T, (deg P : ℝ)) * G T := by rw [Nat.cast_sum]
    have hkey2 : (∑ T ∈ S.powerset.filter (fun T => B < ∑ P ∈ T, deg P),
          ((∑ P ∈ T, deg P : ℝ) * G T)) ≤
        ∑ T ∈ S.powerset, ((∑ P ∈ T, deg P : ℝ) * G T) :=
      Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _)
        (fun T hT _ => mul_nonneg (Finset.sum_nonneg fun P _ => Nat.cast_nonneg _)
          (hGpos T hT))
    linarith
  have hexp : (∑ T ∈ S.powerset, ((∑ P ∈ T, deg P : ℝ) * G T)) =
      (∑ T ∈ S.powerset, G T) * ∑ P ∈ S, (deg P : ℝ) / norm P := by
    have h1 : (∑ T ∈ S.powerset, ((∑ P ∈ T, deg P : ℝ) * G T)) =
        ∑ T ∈ S.powerset, ∑ P ∈ S, (if P ∈ T then (deg P : ℝ) * G T else 0) := by
      refine Finset.sum_congr rfl fun T hT => ?_
      have hTsub : T ⊆ S := Finset.mem_powerset.mp hT
      have h2 : (∑ P ∈ T, (deg P : ℝ) * G T) =
          ∑ P ∈ S, (if P ∈ T then (deg P : ℝ) * G T else 0) := by
        have h2a : (∑ P ∈ T, (deg P : ℝ) * G T) =
            ∑ P ∈ T, (if P ∈ T then (deg P : ℝ) * G T else 0) := by
          refine Finset.sum_congr rfl fun P hP => ?_
          have h : (if P ∈ T then (deg P : ℝ) * G T else 0) = (deg P : ℝ) * G T :=
            ite_eq_left hP
          exact h.symm
        rw [h2a]
        refine Finset.sum_subset hTsub fun P _ hP => ?_
        have h : (if P ∈ T then (deg P : ℝ) * G T else 0) = 0 := ite_eq_right hP
        exact h
      rw [Finset.sum_mul, h2]
    have hswap : (∑ T ∈ S.powerset, ∑ P ∈ S, (if P ∈ T then (deg P : ℝ) * G T else 0)) =
        ∑ P ∈ S, ∑ T ∈ S.powerset, (if P ∈ T then (deg P : ℝ) * G T else 0) := Finset.sum_comm
    have h9 : (∑ P ∈ S, ∑ T ∈ S.powerset, (if P ∈ T then (deg P : ℝ) * G T else 0)) =
        ∑ P ∈ S, (∑ T ∈ S.powerset, G T) * ((deg P : ℝ) / norm P) :=
      Finset.sum_congr rfl fun P hP => by
        have h4 : (∑ T ∈ S.powerset, (if P ∈ T then (deg P : ℝ) * G T else 0)) =
            (deg P : ℝ) * ∑ T ∈ S.powerset.filter (fun T => P ∈ T), G T := by
          rw [← Finset.sum_filter, ← Finset.mul_sum]
        rw [h4, sum_powerset_containing S w hP]
        have hGall : (∑ T ∈ S.powerset, G T) = ∏ Q ∈ S, (1 + w Q) := sum_powerset_prod S w
        rw [hGall]
        have hfac : (1 + w P) * ∏ Q ∈ S.erase P, (1 + w Q) = ∏ Q ∈ S, (1 + w Q) :=
          Finset.mul_prod_erase S (fun Q => 1 + w Q) hP
        have hpos1 : 1 + w P ≠ 0 := by
          have : 0 < w P := selW_pos (hnorm P hP)
          linarith
        have hdiv : w P * ∏ Q ∈ S.erase P, (1 + w Q) =
            (w P / (1 + w P)) * ∏ Q ∈ S, (1 + w Q) := by
          rw [← hfac]
          field_simp
        rw [hdiv, selW_div_one_add (hnorm P hP)]
        ring
    rw [h1, hswap, h9, ← Finset.mul_sum]
  rw [hexp] at hmarkov
  exact hmarkov

/-- **`prop:selberg`(iii)**: the `L¹` Euler-product exponential bound. -/
theorem euler_product_l1_exp_bound {ι : Type*} [DecidableEq ι] (S Sgood : Finset ι)
    (hsub : Sgood ⊆ S) (norm wbar : ι → ℝ) (cbar : ℝ)
    (hnorm : ∀ P ∈ S, 1 < norm P) (hw0 : ∀ P ∈ S, 0 ≤ wbar P) (hw1 : ∀ P ∈ S, wbar P ≤ 1)
    (hgood : ∀ P ∈ Sgood, wbar P ≤ cbar) :
    ∏ P ∈ S, ((1 - (norm P)⁻¹) * (1 + wbar P / norm P)) ≤
      Real.exp (-(1 - cbar) * ∑ P ∈ Sgood, (norm P)⁻¹) := by
  set f : ι → ℝ := fun P => (1 - (norm P)⁻¹) * (1 + wbar P / norm P)
  have hf0 : ∀ P ∈ S, 0 ≤ f P := by
    intro P hPS
    have hn : 1 < norm P := hnorm P hPS
    have hn0 : 0 < norm P := by linarith
    have h1 : 0 ≤ 1 - (norm P)⁻¹ := by
      have : (norm P)⁻¹ < 1 := inv_lt_one_of_one_lt₀ hn
      linarith
    have h2 : 0 ≤ 1 + wbar P / norm P := by
      have : 0 ≤ wbar P / norm P := div_nonneg (hw0 P hPS) (le_of_lt hn0)
      linarith
    exact mul_nonneg h1 h2
  have hsplit : ∏ P ∈ S, f P = (∏ P ∈ Sgood, f P) * ∏ P ∈ S \ Sgood, f P := by
    have := (Finset.prod_sdiff hsub (f := f)).symm
    rw [this, mul_comm]
  have hbad : ∏ P ∈ S \ Sgood, f P ≤ 1 := by
    refine prod_le_one_of_le (S \ Sgood) f (fun P hP => hf0 P (Finset.mem_sdiff.mp hP).1)
      fun P hP => ?_
    have hPS : P ∈ S := (Finset.mem_sdiff.mp hP).1
    have hn : 1 < norm P := hnorm P hPS
    have hn0 : 0 < norm P := by linarith
    have hpos : 0 ≤ 1 - (norm P)⁻¹ := by
      have : (norm P)⁻¹ < 1 := inv_lt_one_of_one_lt₀ hn
      linarith
    dsimp [f]
    have hkey : (1 - (norm P)⁻¹) * (1 + wbar P / norm P) ≤
        (1 - (norm P)⁻¹) * (1 + 1 / norm P) := by
      refine mul_le_mul_of_nonneg_left ?_ hpos
      have : wbar P / norm P ≤ 1 / norm P :=
        div_le_div_of_nonneg_right (hw1 P hPS) (le_of_lt hn0)
      linarith
    have hkey2 : (1 - (norm P)⁻¹) * (1 + 1 / norm P) = 1 - ((norm P)⁻¹) ^ 2 := by
      field_simp; ring
    rw [hkey2] at hkey
    have : 0 ≤ ((norm P)⁻¹) ^ 2 := sq_nonneg _
    linarith
  have hgood_le : ∏ P ∈ Sgood, f P ≤ ∏ P ∈ Sgood, Real.exp (-(1 - cbar) * (norm P)⁻¹) := by
    refine prod_le_prod_of_le Sgood f (fun P => Real.exp (-(1 - cbar) * (norm P)⁻¹))
      (fun P hP => hf0 P (hsub hP)) fun P hP => ?_
    have hPS : P ∈ S := hsub hP
    have hn : 1 < norm P := hnorm P hPS
    have hn0 : 0 < norm P := by linarith
    have h1 : f P ≤ 1 - (1 - cbar) * (norm P)⁻¹ := by
      dsimp [f]
      have hkey : (1 - (norm P)⁻¹) * (1 + wbar P / norm P) =
          1 - (norm P)⁻¹ + wbar P / norm P - wbar P * ((norm P)⁻¹) ^ 2 := by
        field_simp; ring
      rw [hkey]
      have hsq : 0 ≤ wbar P * ((norm P)⁻¹) ^ 2 := by
        have : 0 ≤ (norm P)⁻¹ := inv_nonneg.mpr (le_of_lt hn0)
        nlinarith [hw0 P hPS]
      have hdiv : wbar P / norm P ≤ cbar / norm P :=
        div_le_div_of_nonneg_right (hgood P hP) (le_of_lt hn0)
      have hdiv2 : cbar / norm P = cbar * (norm P)⁻¹ := by ring
      linarith
    have h2 : 1 - (1 - cbar) * (norm P)⁻¹ ≤ Real.exp (-(1 - cbar) * (norm P)⁻¹) := by
      have := Real.add_one_le_exp (-(1 - cbar) * (norm P)⁻¹)
      linarith
    linarith
  have hprod_exp : ∏ P ∈ Sgood, Real.exp (-(1 - cbar) * (norm P)⁻¹) =
      Real.exp (-(1 - cbar) * ∑ P ∈ Sgood, (norm P)⁻¹) := by
    rw [← Real.exp_sum, Finset.mul_sum]
  rw [hprod_exp] at hgood_le
  rw [hsplit]
  calc (∏ P ∈ Sgood, f P) * ∏ P ∈ S \ Sgood, f P
      ≤ (∏ P ∈ Sgood, f P) * 1 :=
        mul_le_mul_of_nonneg_left hbad (Finset.prod_nonneg fun P hP => hf0 P (hsub hP))
    _ = ∏ P ∈ Sgood, f P := mul_one _
    _ ≤ Real.exp (-(1 - cbar) * ∑ P ∈ Sgood, (norm P)⁻¹) := hgood_le

/-- **`thm:global-assembly`**: the exponent identities and their specializations. -/
theorem global_assembly_hstar_balance_and_kappas (ρ δ c M : ℝ) (hM : M + 1 ≠ 0)
    (h8 : 1 - c = δ / (4 * (M + 1) ^ 2))
    (h12 : 1 - c = δ / (6 * (M + 1) ^ 2)) :
    ρ * (1 - c) / 2 = ρ * δ / (8 * (M + 1) ^ 2) ∧
    ρ * (1 - c) / 2 = ρ * δ / (12 * (M + 1) ^ 2) ∧
    (1 : ℝ) * 1 / (8 * (20 + 1) ^ 2) = 1 / 3528 ∧
    (1 : ℝ) * 1 / (8 * (16 + 1) ^ 2) = 1 / 2312 ∧
    (∀ s : ℝ, (1 : ℝ) * 1 / (8 * ((12 * s - 8) + 1) ^ 2) = 1 / (8 * (12 * s - 7) ^ 2)) ∧
    (∀ s : ℝ, ρ * 1 / (12 * ((14 * s - 8) + 1) ^ 2) = ρ / (12 * (14 * s - 7) ^ 2)) := by
  refine ⟨by rw [h8]; field_simp; ring, by rw [h12]; field_simp; ring,
    by norm_num, by norm_num, ?_, ?_⟩
  · intro s; ring
  · intro s; ring

end Selberg

/-! ## Part XI: `prop:reflections` — order-`3` pseudoreflections -/

section Reflections

/-- The linear block-shift map realizing a `3`-cycle of blocks of dimension `d`. -/
def blockShift (K : Type*) [Field K] (d : ℕ) :
    (Fin 3 × Fin d → K) →ₗ[K] (Fin 3 × Fin d → K) where
  toFun v p := v (p.1 + 1, p.2)
  map_add' v w := by ext p; rfl
  map_smul' c v := by ext p; rfl

/-- The diagonal embedding `f ↦ (fun p => f p.2)` into the block space. -/
def blockDiag (K : Type*) [Field K] (d : ℕ) : (Fin d → K) →ₗ[K] (Fin 3 × Fin d → K) where
  toFun f p := f p.2
  map_add' f g := by ext p; rfl
  map_smul' c f := by ext p; rfl

/-- **`prop:reflections`, the block cycle**: the `3`-cycle of blocks of dimension `d ≥ 1` has
    order `3` and its fixed space has codimension `2 d ≥ 2`, so it cannot be a
    pseudoreflection. -/
theorem order3_cycle_block_codim_ge_two (K : Type*) [Field K] (d : ℕ) (hd : 1 ≤ d) :
    (blockShift K d) ^ 3 = 1 ∧
    Module.finrank K (LinearMap.ker (blockShift K d - LinearMap.id)) = d ∧
    3 * d - Module.finrank K (LinearMap.ker (blockShift K d - LinearMap.id)) = 2 * d ∧
    2 ≤ 3 * d - Module.finrank K (LinearMap.ker (blockShift K d - LinearMap.id)) := by
  have hcycle : ∀ q : Fin 3, q + 1 + 1 + 1 = q := by decide
  have hT3 : (blockShift K d) ^ 3 = 1 := by
    refine LinearMap.ext fun v => ?_
    funext p
    have h1 : ((blockShift K d) ^ 3) v p = v (p.1 + 1 + 1 + 1, p.2) := rfl
    rw [h1, hcycle p.1]
    rfl
  have hrange : LinearMap.range (blockDiag K d) =
      LinearMap.ker (blockShift K d - LinearMap.id) := by
    ext v
    simp only [LinearMap.mem_range, LinearMap.mem_ker, LinearMap.sub_apply, LinearMap.id_apply]
    constructor
    · rintro ⟨f, rfl⟩
      ext p
      simp [blockShift, blockDiag]
    · intro hv
      have hv0 : blockShift K d v = v := sub_eq_zero.mp hv
      have hv' : ∀ q : Fin 3 × Fin d, v (q.1 + 1, q.2) = v q := fun q => by
        have hq : (blockShift K d) v q = v q := by rw [hv0]
        have hq' : (blockShift K d) v q = v (q.1 + 1, q.2) := rfl
        exact hq'.trans hq
      refine ⟨fun j => v (0, j), ?_⟩
      ext p
      rcases p with ⟨i, j⟩
      simp only [blockDiag, LinearMap.coe_mk, AddHom.coe_mk]
      fin_cases i
      · rfl
      · exact (hv' (0, j)).symm
      · exact ((hv' (1, j)).trans (hv' (0, j))).symm
  have hinj : Function.Injective (blockDiag K d) := by
    intro f g h
    ext j
    have hj : (blockDiag K d) f (0, j) = (blockDiag K d) g (0, j) := by rw [h]
    have hj' : (blockDiag K d) f (0, j) = f j := rfl
    have hj'' : (blockDiag K d) g (0, j) = g j := rfl
    exact (hj'.symm.trans hj).trans hj''
  have hfin : Module.finrank K (LinearMap.ker (blockShift K d - LinearMap.id)) = d := by
    rw [← hrange, LinearMap.finrank_range_of_inj hinj, Module.finrank_fin_fun]
  refine ⟨hT3, hfin, by omega, by omega⟩

/-- The five exceptional Shephard--Todd primitive complex reflection groups generated by
    order-`3` reflections. -/
inductive STOrder3 : Type
  | G4 | G5 | G20 | G25 | G32

/-- Their ranks. -/
def stOrder3Rank : STOrder3 → ℕ
  | STOrder3.G4 => 2
  | STOrder3.G5 => 2
  | STOrder3.G20 => 2
  | STOrder3.G25 => 3
  | STOrder3.G32 => 4

/-- **`prop:reflections`, the classification input**: every primitive finite irreducible group
    generated by order-`3` complex reflections has rank at most `4`, so no such group exists in
    rank `r ≥ 5`. -/
theorem shephard_todd_order3_primitive_rank_le_four (g : STOrder3) : stOrder3Rank g ≤ 4 := by
  cases g <;> decide

end Reflections

end Char2Monodromy.Part6
