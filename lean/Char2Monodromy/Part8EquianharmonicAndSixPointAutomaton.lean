import Mathlib.FieldTheory.Finite.Trace
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.FieldTheory.Perfect
import Mathlib.Data.Int.ModEq
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Pi
import Mathlib.Algebra.CharP.Lemmas
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Polynomial.Basic
import Mathlib.Algebra.Polynomial.Coeff
import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Algebra.Polynomial.Div
import Mathlib.Algebra.Polynomial.Eval.Defs
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Rat.Defs
import Mathlib.Algebra.Order.Field.Rat

/-!
# Char2Monodromy.Part8EquianharmonicAndSixPointAutomaton

The equianharmonic (cube-stratum) exact support of the characteristic-`2` cubic sum, the exact
fibre decomposition of the local Walsh coefficient, the bit-packed integer formula for the row
`u = 0`, the non-integrality closure route, and the structural `2s = 6` base-`4` carry automaton.

Standalone Lean module: it imports only `Mathlib.*` modules and contains no unproved placeholders,
no compiler-trusting evaluation and no user-introduced assumptions.

## Part 0 -- characteristic-`2` helpers, the additive character `ψ`, orthogonality
## Part I -- the `𝔽₄`-trace and the exact cube-stratum support of `S₃` (Lemma C.2)
## Part II -- Lemma C.1: the exact fibre decomposition of `W(u,w)`
## Part III -- Theorem W0: the bit-packed integer formula for the row `u = 0`
## Part IV -- Theorem E: the equianharmonic non-integrality closure route
## Part V -- the `2s = 6` base-`4` carry automaton and its exact path counts
## Part VI -- the `6`-tuple invariant `J₆`, the `H̃` digit-`3` identity and the parity dictionary
-/

set_option pp.unicode.fun true
set_option autoImplicit false
set_option relaxedAutoImplicit false

open Finset

namespace Char2Monodromy.Part8

open Classical

/-! ## Part 0: characteristic-`2` helpers, the additive character `ψ` and its orthogonality -/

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

lemma add_ne_zero_of_ne {K : Type*} [Field K] [CharP K 2] {a b : K} (h : a ≠ b) : a + b ≠ 0 := by
  intro h0
  exact h (eq_of_add_eq_zero h0)

lemma add_self_eq_zero_ring {K : Type*} [CommRing K] [CharP K 2] (a : K) : a + a = 0 := by
  have h : a + a = (2 : K) * a := by ring
  have h2 : (2 : K) = 0 := CharP.cast_eq_zero K 2
  rw [h, h2, zero_mul]

lemma sq_add_ring {K : Type*} [CommRing K] [CharP K 2] (a b : K) : (a + b) ^ 2 = a ^ 2 + b ^ 2 := by
  have h : (a + b) ^ 2 = a ^ 2 + b ^ 2 + (2 : K) * (a * b) := by ring
  have h2 : (2 : K) = 0 := CharP.cast_eq_zero K 2
  rw [h, h2, zero_mul, add_zero]

lemma fourth_add {K : Type*} [Field K] [CharP K 2] (a b : K) :
    (a + b) ^ 4 = a ^ 4 + b ^ 4 := by
  have h : (a + b) ^ 4 = ((a + b) ^ 2) ^ 2 := by ring
  rw [h, sq_add, sq_add (a ^ 2) (b ^ 2)]
  ring

lemma cube_add {K : Type*} [Field K] [CharP K 2] (a b : K) :
    (a + b) ^ 3 = a ^ 3 + a ^ 2 * b + a * b ^ 2 + b ^ 3 := by
  have h : (a + b) ^ 3 = a ^ 3 + a ^ 2 * b + a * b ^ 2 + b ^ 3 + (2 : K) * (a ^ 2 * b + a * b ^ 2) := by
    ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

/-- Frobenius is additive in characteristic `2`: `(∑ f)² = ∑ f²`. -/
lemma sq_sum {K : Type*} [Field K] [CharP K 2] {ι : Type*} (s : Finset ι) (f : ι → K) :
    (∑ i ∈ s, f i) ^ 2 = ∑ i ∈ s, (f i) ^ 2 := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih => rw [Finset.sum_insert ha, Finset.sum_insert ha, sq_add, ih]

/-- Frobenius is additive in characteristic `2`: `(∑ f)⁴ = ∑ f⁴`. -/
lemma fourth_sum {K : Type*} [Field K] [CharP K 2] {ι : Type*} (s : Finset ι) (f : ι → K) :
    (∑ i ∈ s, f i) ^ 4 = ∑ i ∈ s, (f i) ^ 4 := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih => rw [Finset.sum_insert ha, Finset.sum_insert ha, fourth_add, ih]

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

lemma sqrtE_pow_two (E : Type*) [Field E] [Fintype E] [CharP E 2] (c : E) :
    sqrtE E (c ^ 2) = c := by
  apply sq_injective
  exact sqrtE_sq E (c ^ 2)

lemma sqrtE_mul (E : Type*) [Field E] [Fintype E] [CharP E 2] (c d : E) :
    sqrtE E (c * d) = sqrtE E c * sqrtE E d := by
  apply sq_injective
  dsimp only
  rw [mul_pow, sqrtE_sq, sqrtE_sq, sqrtE_sq]

lemma sqrtE_zero (E : Type*) [Field E] [Fintype E] [CharP E 2] : sqrtE E 0 = 0 := by
  apply sq_injective
  dsimp only
  rw [sqrtE_sq, sq, zero_mul]

lemma sqrtE_one (E : Type*) [Field E] [Fintype E] [CharP E 2] : sqrtE E 1 = 1 := by
  apply sq_injective
  dsimp only
  rw [sqrtE_sq, one_pow]

lemma zmod2_cases (z : ZMod 2) : z = 0 ∨ z = 1 := by
  have h : z.val = 0 ∨ z.val = 1 := by
    have := ZMod.val_lt z
    omega
  rcases h with h | h
  · left; rw [← ZMod.natCast_zmod_val z, h]; simp
  · right; rw [← ZMod.natCast_zmod_val z, h]; simp

/-- The characteristic-`2` additive character `ψ_E(x) = (-1)^{Tr_{E/𝔽₂}(x)}`. -/
noncomputable def psi (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (x : E) : ℤ :=
  if Algebra.trace (ZMod 2) E x = 0 then 1 else -1

theorem psi_add (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (x y : E) : psi E (x + y) = psi E x * psi E y := by
  unfold psi
  have htr : Algebra.trace (ZMod 2) E (x + y) =
      Algebra.trace (ZMod 2) E x + Algebra.trace (ZMod 2) E y := map_add _ x y
  have h11 : (1 : ZMod 2) + 1 = 0 := by decide
  rw [htr]
  rcases zmod2_cases (Algebra.trace (ZMod 2) E x) with hx | hx <;>
    rcases zmod2_cases (Algebra.trace (ZMod 2) E y) with hy | hy
  · simp [hx, hy]
  · simp [hx, hy]
  · simp [hx, hy]
  · simp [hx, hy, h11]

theorem psi_zero (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] :
    psi E 0 = 1 := by
  simp [psi]

theorem psi_sum {ι : Type*} (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (s : Finset ι) (f : ι → E) :
    psi E (∑ i ∈ s, f i) = ∏ i ∈ s, psi E (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [psi_zero]
  | @insert a s ha ih => rw [Finset.sum_insert ha, Finset.prod_insert ha, psi_add, ih]

theorem psi_eq_one_sub_two_val (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] (x : E) :
    psi E x = 1 - 2 * ((Algebra.trace (ZMod 2) E x).val : ℤ) := by
  unfold psi
  rcases zmod2_cases (Algebra.trace (ZMod 2) E x) with hx | hx
  · have hv : ((Algebra.trace (ZMod 2) E x).val : ℤ) = 0 := by rw [hx]; decide
    rw [hv]; simp [hx]
  · have hv : ((Algebra.trace (ZMod 2) E x).val : ℤ) = 1 := by rw [hx]; decide
    rw [hv]; simp [hx]

theorem psi_eq_one_or_neg_one (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] (x : E) :
    psi E x = 1 ∨ psi E x = -1 := by
  unfold psi
  split_ifs <;> simp

/-- The trace is invariant under Frobenius in characteristic `2`. -/
theorem trace_sq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] (x : E) :
    Algebra.trace (ZMod 2) E (x ^ 2) = Algebra.trace (ZMod 2) E x := by
  have hinj : Function.Injective (algebraMap (ZMod 2) E) :=
    FaithfulSMul.algebraMap_injective (ZMod 2) E
  apply hinj
  rw [FiniteField.algebraMap_trace_eq_sum_pow (ZMod 2) E (x ^ 2),
      FiniteField.algebraMap_trace_eq_sum_pow (ZMod 2) E x]
  simp only [Nat.card_eq_fintype_card, ZMod.card]
  set d := Module.finrank (ZMod 2) E
  set g : ℕ → E := fun i => x ^ (2 ^ i)
  have hcard : Fintype.card E = 2 ^ d := by
    rw [Module.card_eq_pow_finrank (K := ZMod 2), ZMod.card]
  have hgd : g d = g 0 := by
    simp only [g, pow_zero, pow_one]
    rw [← hcard]
    exact FiniteField.pow_card x
  have hlhs : (∑ i ∈ Finset.range d, (x ^ 2) ^ (2 ^ i)) = ∑ i ∈ Finset.range d, g (i + 1) := by
    refine Finset.sum_congr rfl fun i _ => ?_
    simp only [g]
    rw [← pow_mul, Nat.pow_succ']
  have hsum : ∑ i ∈ Finset.range d, g (i + 1) = ∑ i ∈ Finset.range d, g i := by
    have h1 : ∑ i ∈ Finset.range d, g (i + 1) + g 0 = ∑ i ∈ Finset.range (d + 1), g i :=
      (Finset.sum_range_succ' g d).symm
    have h2 : ∑ i ∈ Finset.range (d + 1), g i = ∑ i ∈ Finset.range d, g i + g d :=
      Finset.sum_range_succ g d
    rw [hgd] at h2
    calc ∑ i ∈ Finset.range d, g (i + 1)
        = (∑ i ∈ Finset.range d, g (i + 1) + g 0) - g 0 := (add_sub_cancel_right _ _).symm
      _ = (∑ i ∈ Finset.range (d + 1), g i) - g 0 := by rw [h1]
      _ = (∑ i ∈ Finset.range d, g i + g 0) - g 0 := by rw [h2]
      _ = ∑ i ∈ Finset.range d, g i := add_sub_cancel_right _ _
  rw [hlhs, hsum]

theorem psi_sq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] (x : E) :
    psi E (x ^ 2) = psi E x := by
  unfold psi
  rw [trace_sq]

theorem psi_mul_sq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (c y : E) : psi E (c * y ^ 2) = psi E (sqrtE E c * y) := by
  have h : c * y ^ 2 = (sqrtE E c * y) ^ 2 := by rw [mul_pow, sqrtE_sq]
  rw [h, psi_sq]

/-- Orthogonality: `∑_y ψ(c y) = 0` for `c ≠ 0`. -/
theorem sum_psi_eq_zero_of_ne_zero (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] (c : E) (hc : c ≠ 0) :
    ∑ y : E, psi E (c * y) = 0 := by
  have hbij : Function.Bijective (fun y : E => c * y) :=
    (Fintype.bijective_iff_injective_and_card _).mpr ⟨mul_right_injective₀ hc, rfl⟩
  have h1 : ∑ y : E, psi E (c * y) = ∑ z : E, psi E z :=
    Fintype.sum_bijective _ hbij (fun y => psi E (c * y)) (fun z => psi E z) (fun _ => rfl)
  obtain ⟨u, hu⟩ := Algebra.trace_surjective (ZMod 2) E 1
  have h2 : ∑ z : E, psi E z = ∑ z : E, psi E (z + u) :=
    (Fintype.sum_bijective _ (Equiv.addRight u).bijective
      (fun z => psi E (z + u)) (fun z => psi E z) (fun _ => rfl)).symm
  have h3 : ∑ z : E, psi E (z + u) = psi E u * ∑ z : E, psi E z := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun z _ => ?_
    rw [psi_add, mul_comm]
  have hpu : psi E u = -1 := by simp [psi, hu]
  rw [h1]
  have key : ∑ z : E, psi E z = psi E u * ∑ z : E, psi E z := h2.trans h3
  rw [hpu] at key
  have hS : (2 : ℤ) * ∑ z : E, psi E z = 0 := by linarith
  linarith

theorem sum_psi_eq_card_of_zero (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] :
    ∑ y : E, psi E (0 * y) = (Fintype.card E : ℤ) := by
  simp [psi_zero]

theorem sum_psi_mul (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] (c : E) :
    ∑ y : E, psi E (c * y) = if c = 0 then (Fintype.card E : ℤ) else 0 := by
  split_ifs with hc
  · rw [hc]; exact sum_psi_eq_card_of_zero E
  · exact sum_psi_eq_zero_of_ne_zero E c hc

/-- For `|E| = 2^{2m}` the absolute trace of `1` vanishes. -/
lemma trace_one_eq_zero_of_even (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] {m : ℕ} (hd : Module.finrank (ZMod 2) E = 2 * m) :
    Algebra.trace (ZMod 2) E 1 = 0 := by
  have hinj : Function.Injective (algebraMap (ZMod 2) E) :=
    FaithfulSMul.algebraMap_injective (ZMod 2) E
  apply hinj
  rw [FiniteField.algebraMap_trace_eq_sum_pow (ZMod 2) E 1, map_zero]
  simp only [one_pow, Finset.sum_const, Finset.card_range, nsmul_eq_mul, mul_one]
  rw [hd, Nat.cast_mul, CharP.cast_eq_zero E 2, zero_mul]

/-- `Module.finrank (ZMod 2) E = 2m` when `|E| = 2^{2m}`. -/
lemma finrank_eq_two_mul (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    {m : ℕ} (hcard : Fintype.card E = 2 ^ (2 * m)) :
    Module.finrank (ZMod 2) E = 2 * m := by
  have h1 : (2 : ℕ) ^ Module.finrank (ZMod 2) E = 2 ^ (2 * m) := by
    have h2 : Fintype.card E = (2 : ℕ) ^ Module.finrank (ZMod 2) E := by
      rw [Module.card_eq_pow_finrank (K := ZMod 2), ZMod.card]
    omega
  exact Nat.pow_right_injective (by decide) h1

end Char2

/-! ## Part I: the `𝔽₄`-trace and the exact cube-stratum support of `S₃` (Lemma C.2) -/

section Cubic

/-- The characteristic-`2` cubic exponential sum `S_3(a,b) = ∑_y ψ(a y³ + b y)`. -/
noncomputable def cubicSum (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (a b : E) : ℤ :=
  ∑ y : E, psi E (a * y ^ 3 + b * y)

/-- The relative trace `Tr_{E/𝔽₄}(b) = ∑_{j<m} b^{4^j}` for `|E| = 4^m`. -/
noncomputable def traceF4 (E : Type*) [Field E] (m : ℕ) (b : E) : E :=
  ∑ j ∈ Finset.range m, b ^ (4 ^ j)

lemma four_pow_mod_three (m : ℕ) : (4 : ℕ) ^ m % 3 = 1 := by
  have h4 : (4 : ℕ) % 3 = 1 := by decide
  induction m with
  | zero => simp
  | succ m ih => rw [pow_succ, Nat.mul_mod, ih, h4]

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

lemma three_dvd_two_pow_even {m : ℕ} (hm : 1 ≤ m) : 3 ∣ 2 ^ (2 * m) - 1 := by
  obtain ⟨k, rfl⟩ : ∃ k, m = k + 1 := ⟨m - 1, by omega⟩
  have h : (2 : ℕ) ^ (2 * (k + 1)) = (4 : ℕ) ^ (k + 1) := by rw [pow_mul]; norm_num
  rw [h]
  exact three_dvd_four_pow_sub_one (k + 1)

lemma exists_prim_cube_root_of_dvd_three (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [DecidableEq E] (h : 3 ∣ Fintype.card E - 1) : ∃ ω : E, ω ^ 2 + ω + 1 = 0 := by
  have : Fact (Nat.Prime 3) := ⟨by decide⟩
  have h3 : 3 ∣ Fintype.card Eˣ := by rw [Fintype.card_units]; exact h
  obtain ⟨u, hu⟩ := exists_prime_orderOf_dvd_card 3 h3
  have hu3 : u ^ 3 = 1 := by
    have hord : orderOf u = 3 := hu
    rw [← hord]
    exact pow_orderOf_eq_one u
  have hu1 : u ≠ 1 := by
    intro h1
    rw [h1, orderOf_one] at hu
    omega
  refine ⟨u.val, ?_⟩
  have hv3 : u.val ^ 3 = 1 := by
    have hv := congrArg Units.val hu3
    simpa [Units.val_pow_eq_pow_val, Units.val_one] using hv
  have hv1 : u.val ≠ 1 := by
    intro h1
    exact hu1 (Units.ext (by simpa using h1))
  have hfac : (u.val - 1) * (u.val ^ 2 + u.val + 1) = 0 := by
    have : (u.val - 1) * (u.val ^ 2 + u.val + 1) = u.val ^ 3 - 1 := by ring
    rw [this, hv3, sub_self]
  exact (mul_eq_zero.mp hfac).resolve_left (sub_ne_zero.mpr hv1)

lemma sum_ite_singleton {α : Type*} [Fintype α] [DecidableEq α] [Zero α] (P : α → Prop)
    [DecidablePred P] (f : α → ℤ) (hP : ∀ t, P t ↔ t = 0) :
    ∑ t : α, (if P t then f t else 0) = f 0 := by
  rw [← Finset.sum_filter]
  have hs : Finset.univ.filter P = ({0} : Finset α) := by
    ext t
    simp [hP t]
  rw [hs, Finset.sum_singleton]

lemma sum_insert_four {α β : Type*} [DecidableEq α] [AddCommMonoid β] (f : α → β)
    {a b c d : α} (hab : a ≠ b) (hac : a ≠ c) (had : a ≠ d) (hbc : b ≠ c) (hbd : b ≠ d)
    (hcd : c ≠ d) :
    ∑ x ∈ ({a, b, c, d} : Finset α), f x = f a + f b + f c + f d := by
  have h1 : a ∉ ({b, c, d} : Finset α) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨hab, hac, had⟩
  have h2 : b ∉ ({c, d} : Finset α) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨hbc, hbd⟩
  have h3 : c ∉ ({d} : Finset α) := by
    simp only [Finset.mem_singleton]
    exact hcd
  rw [Finset.sum_insert h1, Finset.sum_insert h2, Finset.sum_insert h3, Finset.sum_singleton]
  abel

/-- **Polarization identity for `S_3`**: squaring and re-indexing `z = y + t` gives
    `S_3(a,b)² = |E| · ∑_{t : a t (1 + a t³) = 0} ψ(a t³ + b t)`. -/
theorem cubic_sum_sq_polar (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] (a b : E) :
    cubicSum E a b ^ 2 = (Fintype.card E : ℤ) *
      ∑ t : E, if a * t * (1 + a * t ^ 3) = 0 then psi E (a * t ^ 3 + b * t) else 0 := by
  have hsq : cubicSum E a b ^ 2 = ∑ y : E, ∑ t : E,
      psi E (a * y ^ 3 + b * y) * psi E (a * t ^ 3 + b * t) := by
    unfold cubicSum
    rw [sq, Finset.sum_mul_sum]
  have hre : ∀ y : E, ∑ t : E, psi E (a * y ^ 3 + b * y + (a * t ^ 3 + b * t)) =
      ∑ t : E, psi E (a * y ^ 3 + b * y + (a * (y + t) ^ 3 + b * (y + t))) := by
    intro y
    symm
    refine Fintype.sum_bijective _ (Equiv.addRight y).bijective
      (fun t => psi E (a * y ^ 3 + b * y + (a * (y + t) ^ 3 + b * (y + t))))
      (fun t => psi E (a * y ^ 3 + b * y + (a * t ^ 3 + b * t))) fun t => ?_
    have heq : a * y ^ 3 + b * y + (a * (y + t) ^ 3 + b * (y + t)) =
        a * y ^ 3 + b * y + (a * ((Equiv.addRight y) t) ^ 3 + b * ((Equiv.addRight y) t)) := by
      show a * y ^ 3 + b * y + (a * (y + t) ^ 3 + b * (y + t)) =
        a * y ^ 3 + b * y + (a * (t + y) ^ 3 + b * (t + y))
      rw [add_comm y t]
    exact congrArg (psi E) heq
  have hid : ∀ y t : E, a * y ^ 3 + b * y + (a * (y + t) ^ 3 + b * (y + t)) =
      (a * t ^ 3 + b * t) + (a * t * y ^ 2 + a * y * t ^ 2) := by
    intro y t
    rw [cube_add y t]
    have h : a * y ^ 3 + b * y + (a * (y ^ 3 + y ^ 2 * t + y * t ^ 2 + t ^ 3) + b * (y + t)) =
        (a * t ^ 3 + b * t) + (a * t * y ^ 2 + a * y * t ^ 2) +
        (2 : E) * (a * y ^ 3 + b * y) := by ring
    rw [h, two_eq_zero E, zero_mul, add_zero]
  have hsq2 : cubicSum E a b ^ 2 = ∑ t : E, ∑ y : E,
      psi E ((a * t ^ 3 + b * t) + (a * t * y ^ 2 + a * y * t ^ 2)) := by
    rw [hsq]
    simp_rw [← psi_add]
    simp_rw [hre, hid]
    exact Finset.sum_comm
  have hinner : ∀ t : E, ∑ y : E, psi E (a * t * y ^ 2 + a * y * t ^ 2) =
      if a * t * (1 + a * t ^ 3) = 0 then (Fintype.card E : ℤ) else 0 := by
    intro t
    have hpt : ∀ y : E, psi E (a * t * y ^ 2 + a * y * t ^ 2) =
        psi E ((sqrtE E (a * t) + a * t ^ 2) * y) := by
      intro y
      rw [psi_add]
      have h1 : psi E (a * t * y ^ 2) = psi E (sqrtE E (a * t) * y) := by
        have : a * t * y ^ 2 = (a * t) * y ^ 2 := by ring
        rw [this, psi_mul_sq]
      have h2 : psi E (a * y * t ^ 2) = psi E (a * t ^ 2 * y) := by
        congr 1; ring
      rw [h1, h2, ← psi_add]
      congr 1; ring
    simp_rw [hpt]
    have hcond : sqrtE E (a * t) + a * t ^ 2 = 0 ↔ a * t * (1 + a * t ^ 3) = 0 := by
      constructor
      · intro h
        have h1 : sqrtE E (a * t) = a * t ^ 2 := eq_of_add_eq_zero h
        have h2 : a * t = (a * t ^ 2) ^ 2 := by
          have hv := congrArg (fun z => z ^ 2) h1
          rw [sqrtE_sq] at hv
          exact hv
        calc a * t * (1 + a * t ^ 3) = a * t + a * t * a * t ^ 3 := by ring
          _ = (a * t ^ 2) ^ 2 + a * t * a * t ^ 3 := by rw [h2]
          _ = 0 := by
            have h3 : (a * t ^ 2) ^ 2 + a * t * a * t ^ 3 = a ^ 2 * t ^ 4 + a ^ 2 * t ^ 4 := by ring
            rw [h3, add_self_eq_zero]
      · intro h
        have h0 : a * t + a * t * a * t ^ 3 = 0 := by
          have : a * t + a * t * a * t ^ 3 = a * t * (1 + a * t ^ 3) := by ring
          rw [this, h]
        have h1 : a * t = a * t * a * t ^ 3 := eq_of_add_eq_zero h0
        have h2 : a * t = (a * t ^ 2) ^ 2 := by rw [h1]; ring
        have h3 : sqrtE E (a * t) = a * t ^ 2 := by rw [h2, sqrtE_pow_two]
        rw [h3, add_self_eq_zero]
    rw [sum_psi_mul E (sqrtE E (a * t) + a * t ^ 2)]
    by_cases hc : a * t * (1 + a * t ^ 3) = 0
    · simp only [hc, hcond.mpr hc, ite_true]
    · have hnc : sqrtE E (a * t) + a * t ^ 2 ≠ 0 := fun h => hc (hcond.mp h)
      simp only [hc, hnc, ite_false]
  have hsum : ∑ t : E, ∑ y : E, psi E ((a * t ^ 3 + b * t) + (a * t * y ^ 2 + a * y * t ^ 2)) =
      ∑ t : E, psi E (a * t ^ 3 + b * t) * ∑ y : E, psi E (a * t * y ^ 2 + a * y * t ^ 2) := by
    refine Finset.sum_congr rfl fun t _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [psi_add, mul_comm]
  rw [hsq2, hsum]
  simp_rw [hinner]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun t _ => ?_
  split_ifs <;> ring

/-! ### The even/odd splitting of `Finset.range (2m)` -/

lemma sum_range_two_mul {α : Type*} [AddCommMonoid α] (f : ℕ → α) (m : ℕ) :
    ∑ i ∈ Finset.range (2 * m), f i =
      ∑ j ∈ Finset.range m, f (2 * j) + ∑ j ∈ Finset.range m, f (2 * j + 1) := by
  induction m with
  | zero => simp
  | succ m ih =>
    have h2 : 2 * (m + 1) = 2 * m + 2 := by ring
    rw [h2, Finset.sum_range_succ, Finset.sum_range_succ, ih]
    rw [Finset.sum_range_succ, Finset.sum_range_succ]
    abel

lemma pow_four_pow_fixed {E : Type*} [Field E] {t : E} (ht : t ^ 4 = t) (j : ℕ) :
    t ^ (4 ^ j) = t := by
  induction j with
  | zero => simp
  | succ j ih =>
    have h : 4 ^ (j + 1) = 4 ^ j * 4 := by ring
    rw [h, pow_mul, ih, ht]

lemma pow_two_mul_four_pow_fixed {E : Type*} [Field E] {t : E} (ht : t ^ 4 = t) (j : ℕ) :
    t ^ (2 * 4 ^ j) = t ^ 2 := by
  have h : 2 * 4 ^ j = 4 ^ j * 2 := by ring
  rw [h, pow_mul, pow_four_pow_fixed ht j]

/-- `Tr_{E/𝔽₄}` commutes with squaring. -/
lemma traceF4_sq (E : Type*) [Field E] [CharP E 2] (m : ℕ) (b : E) :
    traceF4 E m (b ^ 2) = traceF4 E m b ^ 2 := by
  unfold traceF4
  rw [sq_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  have h : 2 * 4 ^ j = 4 ^ j * 2 := by ring
  rw [← pow_mul, h, pow_mul]

/-- `Tr_{E/𝔽₄}(b)` lies in the subfield `𝔽₄ = {z : z⁴ = z}`. -/
lemma traceF4_pow_four (E : Type*) [Field E] [Fintype E] [CharP E 2] {m : ℕ}
    (hcard : Fintype.card E = 4 ^ m) (b : E) :
    traceF4 E m b ^ 4 = traceF4 E m b := by
  unfold traceF4
  rw [fourth_sum]
  have hstep : (∑ j ∈ Finset.range m, (b ^ (4 ^ j)) ^ 4) =
      ∑ j ∈ Finset.range m, b ^ (4 ^ (j + 1)) := by
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [← pow_mul, ← pow_succ]
  rw [hstep]
  set g : ℕ → E := fun j => b ^ (4 ^ j)
  have h1 : ∑ j ∈ Finset.range m, g (j + 1) + g 0 = ∑ j ∈ Finset.range (m + 1), g j :=
    (Finset.sum_range_succ' g m).symm
  have h2 : ∑ j ∈ Finset.range (m + 1), g j = ∑ j ∈ Finset.range m, g j + g m :=
    Finset.sum_range_succ g m
  have hgm : g m = b := by
    simp only [g]
    rw [← hcard]
    exact FiniteField.pow_card b
  have hg0 : g 0 = b := by simp [g]
  have h3 : ∑ j ∈ Finset.range m, g (j + 1) = ∑ j ∈ Finset.range m, g j + g m + g 0 := by
    calc ∑ j ∈ Finset.range m, g (j + 1)
        = (∑ j ∈ Finset.range m, g (j + 1) + g 0) + g 0 := by
          rw [add_assoc, add_self_eq_zero, add_zero]
      _ = (∑ j ∈ Finset.range (m + 1), g j) + g 0 := by rw [h1]
      _ = (∑ j ∈ Finset.range m, g j + g m) + g 0 := by rw [h2]
  rw [h3, hgm, hg0, add_assoc, add_self_eq_zero, add_zero]

/-- **The tower trace identity**: for `t ∈ 𝔽₄`,
    `Tr_{E/𝔽₂}(b t) = t · Tr_{E/𝔽₄}(b) + (t · Tr_{E/𝔽₄}(b))²`. -/
theorem trace_mul_of_pow_four_eq (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] {m : ℕ} (hcard : Fintype.card E = 2 ^ (2 * m)) (b t : E)
    (ht : t ^ 4 = t) :
    algebraMap (ZMod 2) E (Algebra.trace (ZMod 2) E (b * t)) =
      t * traceF4 E m b + (t * traceF4 E m b) ^ 2 := by
  rw [FiniteField.algebraMap_trace_eq_sum_pow (ZMod 2) E (b * t)]
  simp only [Nat.card_eq_fintype_card, ZMod.card]
  rw [finrank_eq_two_mul E hcard]
  rw [sum_range_two_mul (fun i => (b * t) ^ (2 ^ i)) m]
  have hev : ∑ j ∈ Finset.range m, (b * t) ^ (2 ^ (2 * j)) = t * traceF4 E m b := by
    have h1 : ∀ j, (b * t) ^ (2 ^ (2 * j)) = b ^ (4 ^ j) * t := by
      intro j
      have hp : (2 : ℕ) ^ (2 * j) = 4 ^ j := by rw [pow_mul]; norm_num
      rw [hp, mul_pow, pow_four_pow_fixed ht j]
    simp_rw [h1]
    unfold traceF4
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => by ring
  have hod : ∑ j ∈ Finset.range m, (b * t) ^ (2 ^ (2 * j + 1)) = (t * traceF4 E m b) ^ 2 := by
    have h1 : ∀ j, (b * t) ^ (2 ^ (2 * j + 1)) = b ^ (2 * 4 ^ j) * t ^ 2 := by
      intro j
      have hp : (2 : ℕ) ^ (2 * j + 1) = 2 * 4 ^ j := by
        have : (2 : ℕ) ^ (2 * j + 1) = 2 ^ (2 * j) * 2 := by rw [pow_succ]
        rw [this, pow_mul]; norm_num; ring
      rw [hp, mul_pow, pow_two_mul_four_pow_fixed ht j]
    simp_rw [h1]
    have h2 : ∑ j ∈ Finset.range m, b ^ (2 * 4 ^ j) * t ^ 2 = (traceF4 E m b) ^ 2 * t ^ 2 := by
      rw [← traceF4_sq]
      unfold traceF4
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [← pow_mul]
    rw [h2]
    ring
  rw [hev, hod]

lemma trace_eq_zero_iff_four (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] {m : ℕ} (hcard : Fintype.card E = 2 ^ (2 * m)) (b t : E)
    (ht : t ^ 4 = t) :
    Algebra.trace (ZMod 2) E (b * t) = 0 ↔ t * traceF4 E m b + (t * traceF4 E m b) ^ 2 = 0 := by
  have hinj : Function.Injective (algebraMap (ZMod 2) E) :=
    FaithfulSMul.algebraMap_injective (ZMod 2) E
  have h := trace_mul_of_pow_four_eq E hcard b t ht
  constructor
  · intro h0
    rw [h0, map_zero] at h
    exact h.symm
  · intro h0
    rw [h0] at h
    have h' : algebraMap (ZMod 2) E (Algebra.trace (ZMod 2) E (b * t)) =
        algebraMap (ZMod 2) E 0 := by rw [map_zero]; exact h
    exact hinj h'

lemma psi_mul_of_pow_four_eq (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] {m : ℕ} (hcard : Fintype.card E = 2 ^ (2 * m)) (b t : E)
    (ht : t ^ 4 = t) :
    (t * traceF4 E m b + (t * traceF4 E m b) ^ 2 = 0 → psi E (b * t) = 1) ∧
      (t * traceF4 E m b + (t * traceF4 E m b) ^ 2 ≠ 0 → psi E (b * t) = -1) := by
  unfold psi
  have h := trace_eq_zero_iff_four E hcard b t ht
  constructor
  · intro h0
    simp only [h.mpr h0, ite_true]
  · intro h0
    simp only [mt h.mp h0, ite_false]

/-- The four elements `𝔽₄ = {0, 1, ω, ω²}` of `E`. -/
noncomputable def fourSet {E : Type*} [Field E] [DecidableEq E] (ω : E) : Finset E :=
  {0, 1, ω, ω ^ 2}

lemma pow_four_eq_self_iff_mem_fourSet {E : Type*} [Field E] [CharP E 2] [DecidableEq E]
    {ω : E} (hω : ω ^ 2 + ω + 1 = 0) (t : E) :
    t ^ 4 = t ↔ t ∈ fourSet ω := by
  have hω0 : ω ≠ 0 := by
    intro h0; rw [h0] at hω; norm_num at hω
  have hω1 : ω ≠ 1 := by
    intro h1
    rw [h1] at hω
    have h3 : (1 : E) ^ 2 + 1 + 1 = (2 : E) + 1 := by ring
    rw [h3, two_eq_zero E, zero_add] at hω
    exact one_ne_zero hω
  have hωsum1 : ω ^ 2 + ω = 1 := eq_of_add_eq_zero hω
  have hω3 : ω ^ 3 = 1 := by
    have h2 : ω ^ 3 + (ω ^ 2 + ω) = 0 := by
      have hmul : ω * (ω ^ 2 + ω + 1) = 0 := by rw [hω, mul_zero]
      have hid : ω * (ω ^ 2 + ω + 1) = ω ^ 3 + (ω ^ 2 + ω) := by ring
      rw [hid] at hmul
      exact hmul
    rw [eq_of_add_eq_zero h2, hωsum1]
  have hω2 : ω ^ 2 ≠ 1 := by
    intro h1
    have h3 : ω ^ 3 = ω := by
      calc ω ^ 3 = ω ^ 2 * ω := by ring
        _ = 1 * ω := by rw [h1]
        _ = ω := one_mul ω
    rw [hω3] at h3
    exact hω1 h3.symm
  have hω2ω : ω ^ 2 ≠ ω := by
    intro h1
    have hfac : ω * (ω - 1) = 0 := by
      have : ω * (ω - 1) = ω ^ 2 - ω := by ring
      rw [this, h1, sub_self]
    have hz : ω - 1 = 0 := (mul_eq_zero.mp hfac).resolve_left hω0
    exact hω1 (sub_eq_zero.mp hz)
  constructor
  · intro ht
    have hfac : t * (t ^ 3 - 1) = 0 := by
      have : t * (t ^ 3 - 1) = t ^ 4 - t := by ring
      rw [this, ht, sub_self]
    rcases mul_eq_zero.mp hfac with h0 | h3
    · simp [fourSet, h0]
    · have ht3 : t ^ 3 = 1 := sub_eq_zero.mp h3
      by_cases ht1 : t = 1
      · simp [fourSet, ht1]
      · have ht0 : t ≠ 0 := by
          intro h0; rw [h0] at ht3; norm_num at ht3
        have hquad : t ^ 2 + t + 1 = 0 := by
          have hf : (t - 1) * (t ^ 2 + t + 1) = 0 := by
            have : (t - 1) * (t ^ 2 + t + 1) = t ^ 3 - 1 := by ring
            rw [this, ht3, sub_self]
          exact (mul_eq_zero.mp hf).resolve_left (sub_ne_zero.mpr ht1)
        have hfac2 : (t + ω) * (t + ω ^ 2) = 0 := by
          calc (t + ω) * (t + ω ^ 2) = t ^ 2 + (ω ^ 2 + ω) * t + ω ^ 3 := by ring
            _ = t ^ 2 + 1 * t + 1 := by rw [hωsum1, hω3]
            _ = t ^ 2 + t + 1 := by ring
            _ = 0 := hquad
        rcases mul_eq_zero.mp hfac2 with h | h
        · have htw : t = ω := eq_of_add_eq_zero h
          simp [fourSet, htw]
        · have htw : t = ω ^ 2 := eq_of_add_eq_zero h
          simp [fourSet, htw]
  · intro ht
    simp only [fourSet, Finset.mem_insert, Finset.mem_singleton] at ht
    rcases ht with h | h | h | h
    · rw [h]; norm_num
    · rw [h]; norm_num
    · rw [h]
      calc ω ^ 4 = ω ^ 3 * ω := by ring
        _ = 1 * ω := by rw [hω3]
        _ = ω := one_mul ω
    · rw [h]
      calc (ω ^ 2) ^ 4 = (ω ^ 3) ^ 2 * ω ^ 2 := by ring
        _ = 1 ^ 2 * ω ^ 2 := by rw [hω3]
        _ = ω ^ 2 := by ring

/-- The four elements of `fourSet ω` are pairwise distinct. -/
lemma fourSet_card {E : Type*} [Field E] [CharP E 2] [DecidableEq E] {ω : E}
    (hω : ω ^ 2 + ω + 1 = 0) :
    (fourSet ω).card = 4 := by
  have hω0 : ω ≠ 0 := by intro h0; rw [h0] at hω; norm_num at hω
  have hω1 : ω ≠ 1 := by
    intro h1
    rw [h1] at hω
    have h3 : (1 : E) ^ 2 + 1 + 1 = (2 : E) + 1 := by ring
    rw [h3, two_eq_zero E, zero_add] at hω
    exact one_ne_zero hω
  have hωsum1 : ω ^ 2 + ω = 1 := eq_of_add_eq_zero hω
  have hω3 : ω ^ 3 = 1 := by
    have h2 : ω ^ 3 + (ω ^ 2 + ω) = 0 := by
      have hmul : ω * (ω ^ 2 + ω + 1) = 0 := by rw [hω, mul_zero]
      have hid : ω * (ω ^ 2 + ω + 1) = ω ^ 3 + (ω ^ 2 + ω) := by ring
      rw [hid] at hmul
      exact hmul
    rw [eq_of_add_eq_zero h2, hωsum1]
  have hω2 : ω ^ 2 ≠ 1 := by
    intro h1
    have h3 : ω ^ 3 = ω := by
      calc ω ^ 3 = ω ^ 2 * ω := by ring
        _ = 1 * ω := by rw [h1]
        _ = ω := one_mul ω
    rw [hω3] at h3
    exact hω1 h3.symm
  have hω2ω : ω ^ 2 ≠ ω := by
    intro h1
    have hfac : ω * (ω - 1) = 0 := by
      have : ω * (ω - 1) = ω ^ 2 - ω := by ring
      rw [this, h1, sub_self]
    have hz : ω - 1 = 0 := (mul_eq_zero.mp hfac).resolve_left hω0
    exact hω1 (sub_eq_zero.mp hz)
  have h02 : (0 : E) ≠ ω ^ 2 := fun h => hω0 (sq_eq_zero_iff.mp h.symm)
  have hn0 : (0 : E) ∉ insert 1 (insert ω ({ω ^ 2} : Finset E)) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨zero_ne_one, hω0.symm, h02⟩
  have hn1 : (1 : E) ∉ insert ω ({ω ^ 2} : Finset E) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨hω1.symm, hω2.symm⟩
  have hn2 : ω ∉ ({ω ^ 2} : Finset E) := by
    simp only [Finset.mem_singleton]
    exact hω2ω.symm
  unfold fourSet
  rw [Finset.card_insert_of_notMem hn0, Finset.card_insert_of_notMem hn1,
      Finset.card_insert_of_notMem hn2, Finset.card_singleton]

/-- **The `𝔽₄` orthogonality sum**: `∑_{t ∈ 𝔽₄} ψ(b t) = 4 · [Tr_{E/𝔽₄}(b) = 0]`. -/
theorem sum_psi_fourSet (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {m : ℕ} (hcard : Fintype.card E = 2 ^ (2 * m)) {ω : E}
    (hω : ω ^ 2 + ω + 1 = 0) (b : E) :
    ∑ t ∈ fourSet ω, psi E (b * t) = if traceF4 E m b = 0 then 4 else 0 := by
  set T := traceF4 E m b
  have hcongr : ∀ t ∈ fourSet ω, psi E (b * t) =
      if t * T + (t * T) ^ 2 = 0 then (1 : ℤ) else -1 := by
    intro t ht
    have hh := psi_mul_of_pow_four_eq E hcard b t
      ((pow_four_eq_self_iff_mem_fourSet hω t).mpr ht)
    by_cases h0 : t * T + (t * T) ^ 2 = 0
    · simp only [h0, ite_true]; exact hh.1 h0
    · simp only [h0, ite_false]; exact hh.2 h0
  rw [Finset.sum_congr rfl hcongr]
  by_cases hT : T = 0
  · have h1 : (∑ t ∈ fourSet ω, (if t * T + (t * T) ^ 2 = 0 then (1 : ℤ) else -1)) =
        ∑ _t ∈ fourSet ω, (1 : ℤ) := by
      refine Finset.sum_congr rfl fun t _ => ?_
      simp [hT]
    rw [h1, Finset.sum_const, fourSet_card hω, nsmul_eq_mul, mul_one]
    simp [hT]
  · have hcond : ∀ t : E, t * T + (t * T) ^ 2 = 0 ↔ t = 0 ∨ t = T⁻¹ := by
      intro t
      have hf : t * T + (t * T) ^ 2 = t * T * (1 + t * T) := by ring
      rw [hf]
      constructor
      · intro h
        rcases mul_eq_zero.mp h with h1 | h2
        · left
          exact (mul_eq_zero.mp h1).resolve_right hT
        · right
          have h3 : t * T = 1 := eq_of_add_eq_zero_right h2
          calc t = t * 1 := (mul_one t).symm
            _ = t * (T * T⁻¹) := by rw [mul_inv_cancel₀ hT]
            _ = (t * T) * T⁻¹ := (mul_assoc _ _ _).symm
            _ = 1 * T⁻¹ := by rw [h3]
            _ = T⁻¹ := one_mul _
      · rintro (rfl | rfl)
        · simp
        · rw [inv_mul_cancel₀ hT, one_mul, add_self_eq_zero]
    have hrew : ∀ t : E, (if t * T + (t * T) ^ 2 = 0 then (1 : ℤ) else -1) =
        2 * (if t = 0 ∨ t = T⁻¹ then (1 : ℤ) else 0) - 1 := by
      intro t
      by_cases h : t = 0 ∨ t = T⁻¹
      · simp only [(hcond t).mpr h, h, ite_true]; norm_num
      · simp only [mt (hcond t).mp h, h, ite_false]; norm_num
    simp_rw [hrew]
    rw [Finset.sum_sub_distrib, ← Finset.mul_sum, Finset.sum_const, fourSet_card hω,
        nsmul_eq_mul]
    have hcnt : ∑ t ∈ fourSet ω, (if t = 0 ∨ t = T⁻¹ then (1 : ℤ) else 0) =
        ((fourSet ω).filter (fun t => t = 0 ∨ t = T⁻¹)).card := by
      rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, mul_one]
    rw [hcnt]
    have hT4 : T ^ 4 = T := by
      have hcard' : Fintype.card E = 4 ^ m := by rw [hcard, pow_mul]; norm_num
      exact traceF4_pow_four E hcard' b
    have hTinv4 : T⁻¹ ^ 4 = T⁻¹ := by
      rw [inv_pow, hT4]
    have hTinv_mem : T⁻¹ ∈ fourSet ω :=
      (pow_four_eq_self_iff_mem_fourSet hω T⁻¹).mp hTinv4
    have hTinv0 : T⁻¹ ≠ 0 := inv_ne_zero hT
    have hfilt : (fourSet ω).filter (fun t => t = 0 ∨ t = T⁻¹) = ({0, T⁻¹} : Finset E) := by
      ext t
      simp only [Finset.mem_filter, Finset.mem_insert, Finset.mem_singleton]
      constructor
      · rintro ⟨_, h | h⟩
        · left; exact h
        · right; exact h
      · rintro (h | h)
        · exact ⟨by rw [h]; simp [fourSet], Or.inl h⟩
        · exact ⟨by rw [h]; exact hTinv_mem, Or.inr h⟩
    rw [hfilt, Finset.card_pair hTinv0.symm]
    simp [hT]

/-- **Lemma C.2, polarization form**: `S₃(1,b)² = 4^m · 4 · [Tr_{E/𝔽₄}(b) = 0]`. -/
theorem cubicSum_cube_polar (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m)) (b : E) :
    cubicSum E 1 b ^ 2 = (4 : ℤ) ^ m * (if traceF4 E m b = 0 then 4 else 0) := by
  have hdvd3 : 3 ∣ Fintype.card E - 1 := by rw [hcard]; exact three_dvd_two_pow_even hm
  obtain ⟨ω, hω⟩ := exists_prim_cube_root_of_dvd_three E hdvd3
  have hpsi1 : psi E 1 = 1 := by
    simp [psi, trace_one_eq_zero_of_even E (finrank_eq_two_mul E hcard)]
  have hP : ∀ t : E, (1 : E) * t * (1 + 1 * t ^ 3) = 0 ↔ t ∈ fourSet ω := by
    intro t
    have h1 : (1 : E) * t * (1 + 1 * t ^ 3) = t * (1 + t ^ 3) := by ring
    rw [h1]
    constructor
    · intro h
      rcases mul_eq_zero.mp h with h0 | h2
      · simp [fourSet, h0]
      · have ht3 : t ^ 3 = 1 := eq_of_add_eq_zero_right h2
        have ht4 : t ^ 4 = t := by
          calc t ^ 4 = t ^ 3 * t := by ring
            _ = 1 * t := by rw [ht3]
            _ = t := one_mul t
        exact (pow_four_eq_self_iff_mem_fourSet hω t).mp ht4
    · intro h
      have ht4 : t ^ 4 = t := (pow_four_eq_self_iff_mem_fourSet hω t).mpr h
      have hfac : t * (t ^ 3 - 1) = 0 := by
        have : t * (t ^ 3 - 1) = t ^ 4 - t := by ring
        rw [this, ht4, sub_self]
      rcases mul_eq_zero.mp hfac with h0 | h2
      · rw [h0]; simp
      · have ht3 : t ^ 3 = 1 := sub_eq_zero.mp h2
        rw [ht3, add_self_eq_zero, mul_zero]
  have hsum : (∑ t : E, if (1 : E) * t * (1 + 1 * t ^ 3) = 0 then
        psi E (1 * t ^ 3 + b * t) else 0) = ∑ t ∈ fourSet ω, psi E (b * t) := by
    rw [← Finset.sum_filter]
    have hs : Finset.univ.filter (fun t : E => (1 : E) * t * (1 + 1 * t ^ 3) = 0) = fourSet ω := by
      ext t
      simp only [Finset.mem_filter, Finset.mem_univ, true_and]
      exact hP t
    rw [hs]
    refine Finset.sum_congr rfl fun t ht => ?_
    have ht4 : t ^ 4 = t := (pow_four_eq_self_iff_mem_fourSet hω t).mpr ht
    have hfac : t * (t ^ 3 - 1) = 0 := by
      have : t * (t ^ 3 - 1) = t ^ 4 - t := by ring
      rw [this, ht4, sub_self]
    rcases mul_eq_zero.mp hfac with h0 | h2
    · rw [h0]; simp [psi_zero]
    · have ht3 : t ^ 3 = 1 := sub_eq_zero.mp h2
      rw [ht3, one_mul, psi_add, hpsi1, one_mul]
  rw [cubic_sum_sq_polar E 1 b, hsum, sum_psi_fourSet E hcard hω b]
  have hcardz : (Fintype.card E : ℤ) = (4 : ℤ) ^ m := by
    rw [hcard]; push_cast; rw [pow_mul]; norm_num
  rw [hcardz]

/-- Scaling reduction: `S₃(c³, b) = S₃(1, b/c)` for `c ≠ 0`. -/
lemma cubicSum_cube_eq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    {c : E} (hc : c ≠ 0) (b : E) :
    cubicSum E (c ^ 3) b = cubicSum E 1 (b / c) := by
  unfold cubicSum
  let e : E ≃ E := ⟨fun y => c * y, fun z => c⁻¹ * z,
    fun y => by dsimp only; rw [← mul_assoc, inv_mul_cancel₀ hc, one_mul],
    fun z => by dsimp only; rw [← mul_assoc, mul_inv_cancel₀ hc, one_mul]⟩
  have hcomp : (∑ y : E, psi E (1 * y ^ 3 + b / c * y)) =
      ∑ y : E, psi E (1 * (c * y) ^ 3 + b / c * (c * y)) :=
    (e.sum_comp (fun z : E => psi E (1 * z ^ 3 + b / c * z))).symm
  rw [hcomp]
  refine Finset.sum_congr rfl fun y _ => ?_
  congr 1
  have h1 : 1 * (c * y) ^ 3 = c ^ 3 * y ^ 3 := by rw [one_mul, mul_pow]
  have h2 : b / c * (c * y) = b * y := by
    have h3 : b / c * (c * y) = b * (c⁻¹ * c) * y := by ring
    rw [h3, inv_mul_cancel₀ hc, mul_one]
  rw [h1, h2]

/-- **Lemma C.2 (`cubicSum_cube_support`)**: for `a = c³` with `c ≠ 0`, the cubic sum
    `S₃(c³, b)` vanishes exactly off the affine `𝔽₄`-hyperplane `Tr_{E/𝔽₄}(b/c) = 0`, and on that
    hyperplane it equals `±2^{m+1}`. -/
theorem cubicSum_cube_support (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m)) {c : E} (hc : c ≠ 0) (b : E) :
    (cubicSum E (c ^ 3) b = 0 ↔ traceF4 E m (b / c) ≠ 0) ∧
      (traceF4 E m (b / c) = 0 → cubicSum E (c ^ 3) b = 2 ^ (m + 1) ∨
        cubicSum E (c ^ 3) b = -(2 ^ (m + 1))) := by
  rw [cubicSum_cube_eq E hc b]
  have hp := cubicSum_cube_polar E hm hcard (b / c)
  by_cases hT : traceF4 E m (b / c) = 0
  · simp only [hT, ite_true] at hp
    have hsq : cubicSum E 1 (b / c) ^ 2 = ((2 : ℤ) ^ (m + 1)) ^ 2 := by
      rw [hp]
      have h4 : (4 : ℤ) ^ m * 4 = ((2 : ℤ) ^ (m + 1)) ^ 2 := by
        have h5 : (4 : ℤ) ^ m * 4 = (2 : ℤ) ^ (2 * m + 2) := by
          have h6 : (4 : ℤ) ^ m = (2 : ℤ) ^ (2 * m) := by
            rw [show (4 : ℤ) = (2 : ℤ) ^ 2 by norm_num, ← pow_mul]
          rw [h6, pow_add]; norm_num
        rw [h5, ← pow_mul, show 2 * m + 2 = (m + 1) * 2 by ring]
      exact h4
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp hsq with h | h
    · constructor
      · constructor
        · intro h0
          rw [h] at h0
          exact absurd h0 (pow_ne_zero (m + 1) (by norm_num))
        · intro h1
          exact absurd hT h1
      · intro _
        exact Or.inl h
    · constructor
      · constructor
        · intro h0
          rw [h] at h0
          exact absurd h0 (neg_ne_zero.mpr (pow_ne_zero (m + 1) (by norm_num)))
        · intro h1
          exact absurd hT h1
      · intro _
        exact Or.inr h
  · simp only [hT, ite_false] at hp
    have h0 : cubicSum E 1 (b / c) = 0 := sq_eq_zero_iff.mp (by rw [hp, mul_zero])
    constructor
    · constructor
      · intro _
        exact hT
      · intro _
        exact h0
    · intro h
      exact absurd h hT

end Cubic

/-! ## Part IV: Theorem E — the equianharmonic non-integrality closure route -/

section NonIntegral

lemma exists_not_two_pow_dvd (z : ℤ) (hz : z ≠ 0) : ∃ k : ℕ, ¬ ((2 : ℤ) ^ (k + 1) ∣ z) := by
  refine ⟨z.natAbs, fun hdvd => ?_⟩
  have hd : (2 : ℕ) ^ (z.natAbs + 1) ∣ z.natAbs := by
    have h1 : ((2 : ℤ) ^ (z.natAbs + 1)).natAbs ∣ z.natAbs := Int.natAbs_dvd_natAbs.mpr hdvd
    have h2 : ((2 : ℤ) ^ (z.natAbs + 1)).natAbs = 2 ^ (z.natAbs + 1) := by simp
    rwa [h2] at h1
  have hle : (2 : ℕ) ^ (z.natAbs + 1) ≤ z.natAbs :=
    Nat.le_of_dvd (Nat.pos_of_ne_zero (Int.natAbs_ne_zero.mpr hz)) hd
  have hlt : z.natAbs < (2 : ℕ) ^ (z.natAbs + 1) :=
    lt_of_lt_of_le (Nat.lt_pow_self (by norm_num : 1 < 2) : z.natAbs < 2 ^ z.natAbs)
      (Nat.pow_le_pow_right (by norm_num) (Nat.le_succ _))
  omega

/-- The `2`-adic valuation of an integer (with the placeholder value `0` at `z = 0`; the
    statements below always carry the explicit side condition `z ≠ 0`, i.e. `v₂(0) = ∞`). -/
noncomputable def v2 (z : ℤ) : ℕ :=
  if h : z = 0 then 0 else Nat.find (exists_not_two_pow_dvd z h)

lemma v2_spec (z : ℤ) (hz : z ≠ 0) : ¬ ((2 : ℤ) ^ (v2 z + 1) ∣ z) := by
  unfold v2
  simp only [hz, ↓reduceDIte]
  exact Nat.find_spec (exists_not_two_pow_dvd z hz)

lemma not_two_pow_dvd_of_v2_lt {z : ℤ} (hz : z ≠ 0) {n : ℕ} (h : v2 z < n) :
    ¬ ((2 : ℤ) ^ n ∣ z) := by
  intro hdvd
  have hle : v2 z + 1 ≤ n := h
  have hdvd' : (2 : ℤ) ^ (v2 z + 1) ∣ z := dvd_trans (pow_dvd_pow (2 : ℤ) hle) hdvd
  exact v2_spec z hz hdvd'

/-- **Theorem E (`equianharmonic_nonintegral_closure`)**: the pigeonhole / locus-counting closure
    route.  If the complement of the good locus has size at most `(D + 12)·|E|`, and the set of
    points with `v₂(W p) < 2m` has size at least `ε·|E|²`, and `|E| > (D + 12)/ε`, then some good
    point is non-integral, both as an integer divisibility statement and over `ℚ`. -/
theorem equianharmonic_nonintegral_closure
    {E : Type*} [Fintype E] [DecidableEq E] {m : ℕ}
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (Good : Finset (E × E)) (W : E × E → ℤ)
    (D : ℕ) (ε : ℚ) (hε : 0 < ε)
    (hbad : ((Finset.univ \ Good).card : ℚ) ≤ ((D + 12 : ℕ) : ℚ) * (Fintype.card E : ℚ))
    (hdens : ε * (Fintype.card E : ℚ) ^ 2 ≤
      ((Finset.univ.filter (fun p : E × E => W p ≠ 0 ∧ v2 (W p) < 2 * m)).card : ℚ))
    (hsize : ((D + 12 : ℕ) : ℚ) / ε < (Fintype.card E : ℚ)) :
    ∃ p ∈ Good, ¬ ((Fintype.card E : ℤ) ∣ W p) ∧
      ¬ ∃ n : ℤ, (W p : ℚ) / (Fintype.card E : ℚ) = (n : ℚ) := by
  set q : ℚ := (Fintype.card E : ℚ)
  set S : Finset (E × E) := Finset.univ.filter (fun p : E × E => W p ≠ 0 ∧ v2 (W p) < 2 * m)
  have hcardpos : 0 < Fintype.card E := by
    rw [hcard]; exact pow_pos (by norm_num) _
  have hqpos : 0 < q := by
    simp [q]; exact_mod_cast hcardpos
  have hD : ((D + 12 : ℕ) : ℚ) < ε * q := by
    have h1 : ((D + 12 : ℕ) : ℚ) < q * ε := by
      have h2 := (div_lt_iff₀ hε).mp hsize
      linarith
    linarith
  have hlt : ((Finset.univ \ Good).card : ℚ) < (S.card : ℚ) := by
    have h3 : ((D + 12 : ℕ) : ℚ) * q < ε * q ^ 2 := by
      have h4 : ((D + 12 : ℕ) : ℚ) * q < (ε * q) * q := mul_lt_mul_of_pos_right hD hqpos
      linarith [show (ε * q) * q = ε * q ^ 2 by ring]
    linarith
  have hlt' : (Finset.univ \ Good).card < S.card := by exact_mod_cast hlt
  obtain ⟨p, hpS, hpnot⟩ := Finset.exists_mem_notMem_of_card_lt_card hlt'
  have hpG : p ∈ Good := by
    have hpu : p ∈ (Finset.univ : Finset (E × E)) := Finset.mem_univ p
    by_contra h
    exact hpnot (Finset.mem_sdiff.mpr ⟨hpu, h⟩)
  have hpcond : W p ≠ 0 ∧ v2 (W p) < 2 * m := (Finset.mem_filter.mp hpS).2
  have hndvd : ¬ ((2 : ℤ) ^ (2 * m) ∣ W p) := not_two_pow_dvd_of_v2_lt hpcond.1 hpcond.2
  have hcardz : (Fintype.card E : ℤ) = (2 : ℤ) ^ (2 * m) := by
    rw [hcard]; push_cast; rfl
  refine ⟨p, hpG, ?_, ?_⟩
  · rw [hcardz]; exact hndvd
  · rintro ⟨n, hn⟩
    have hE0 : (Fintype.card E : ℚ) ≠ 0 := ne_of_gt hqpos
    have h1 : (W p : ℚ) = (n : ℚ) * (Fintype.card E : ℚ) := by
      have h2 := congrArg (fun x : ℚ => x * (Fintype.card E : ℚ)) hn
      rw [div_mul_cancel₀ _ hE0] at h2
      exact h2
    have h2 : W p = n * (Fintype.card E : ℤ) := by exact_mod_cast h1
    have h3 : (Fintype.card E : ℤ) ∣ W p := ⟨n, by rw [h2, mul_comm]⟩
    rw [hcardz] at h3
    exact hndvd h3

end NonIntegral

/-! ## Part V: the `2s = 6` base-`4` carry automaton and its exact path counts -/

section Automaton

/-- The number of base-`4` digit paths of length `m` with digits in `{0,…,8}` summing to `T`. -/
def pathCount : ℕ → ℕ → ℕ
  | 0, T => if T = 0 then 1 else 0
  | m + 1, T =>
    ∑ d ∈ Finset.range 9, if d ≤ T ∧ (T - d) % 4 = 0 then pathCount m ((T - d) / 4) else 0

/-- The recursion of the `3`-state carry automaton: a target `4S + r` with `1 ≤ r ≤ 3` allows
    exactly the two leading digits `r` and `r + 4`, giving carries `0` and `1`. -/
lemma pathCount_succ_of_r_pos {m S r : ℕ} (hr1 : 1 ≤ r) (hr4 : r < 4) (hS : 1 ≤ S) :
    pathCount (m + 1) (4 * S + r) = pathCount m S + pathCount m (S - 1) := by
  show (∑ d ∈ Finset.range 9, if d ≤ 4 * S + r ∧ (4 * S + r - d) % 4 = 0 then
      pathCount m ((4 * S + r - d) / 4) else 0) = pathCount m S + pathCount m (S - 1)
  have hcond : ∀ d : ℕ, d < 9 →
      ((d ≤ 4 * S + r ∧ (4 * S + r - d) % 4 = 0) ↔ (d = r ∨ d = r + 4)) := by
    intro d hd; omega
  have hsum : (∑ d ∈ Finset.range 9, if d ≤ 4 * S + r ∧ (4 * S + r - d) % 4 = 0 then
        pathCount m ((4 * S + r - d) / 4) else 0) =
      ∑ d ∈ Finset.range 9, if d = r ∨ d = r + 4 then
        pathCount m ((4 * S + r - d) / 4) else 0 := by
    refine Finset.sum_congr rfl fun d hd => ?_
    have hd9 : d < 9 := Finset.mem_range.mp hd
    by_cases h : d ≤ 4 * S + r ∧ (4 * S + r - d) % 4 = 0
    · simp only [h, (hcond d hd9).mp h, and_self, ite_true]
    · simp only [h, mt (hcond d hd9).mpr h, ite_false]
  rw [hsum]
  have hsplit : ∀ d : ℕ, (if d = r ∨ d = r + 4 then pathCount m ((4 * S + r - d) / 4) else 0) =
      (if d = r then pathCount m ((4 * S + r - d) / 4) else 0) +
        (if d = r + 4 then pathCount m ((4 * S + r - d) / 4) else 0) := by
    intro d
    by_cases h1 : d = r <;> by_cases h2 : d = r + 4 <;> simp [h1, h2]
  simp_rw [hsplit]
  rw [Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.sum_ite_eq']
  simp only [Finset.mem_range, show r < 9 by omega, show r + 4 < 9 by omega, ite_true]
  have h1 : (4 * S + r - r) / 4 = S := by omega
  have h2 : (4 * S + r - (r + 4)) / 4 = S - 1 := by omega
  rw [h1, h2]

/-- Splitting a base-`4` digit sum at the leading digit. -/
lemma sum_fin_cons {m : ℕ} (a : Fin 9) (d' : Fin m → Fin 9) :
    (∑ l : Fin (m + 1), ((@Fin.cons m (fun _ => Fin 9) a d' l : Fin 9) : ℕ) * 4 ^ (l : ℕ)) =
      (a : ℕ) + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) := by
  rw [Fin.sum_univ_succ]
  simp only [Fin.cons_zero, Fin.cons_succ, Fin.val_zero, pow_zero, mul_one, Fin.val_succ]
  rw [Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [pow_succ]
  ring

/-- The same splitting for `Fin.tail`. -/
lemma sum_fin_tail {m : ℕ} (d : Fin (m + 1) → Fin 9) :
    (∑ l : Fin (m + 1), (d l : ℕ) * 4 ^ (l : ℕ)) =
      (d 0 : ℕ) + 4 * ∑ l : Fin m, (Fin.tail d l : ℕ) * 4 ^ (l : ℕ) := by
  rw [Fin.sum_univ_succ]
  simp only [Fin.val_zero, pow_zero, mul_one, Fin.val_succ, Fin.tail]
  rw [Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [pow_succ]
  ring

/-- `pathCount m T` is exactly the number of digit sequences `d : Fin m → Fin 9` with
    `∑_l d_l 4^l = T`. -/
theorem pathCount_eq_card (m T : ℕ) :
    pathCount m T = (Finset.univ.filter (fun d : Fin m → Fin 9 =>
      ∑ l : Fin m, (d l : ℕ) * 4 ^ (l : ℕ) = T)).card := by
  induction m generalizing T with
  | zero =>
    have hsum0 : ∀ d : Fin 0 → Fin 9, (∑ l : Fin 0, (d l : ℕ) * 4 ^ (l : ℕ)) = 0 := by
      intro d
      simp
    by_cases hT : T = 0
    · have h1 : (Finset.univ.filter (fun d : Fin 0 → Fin 9 =>
          ∑ l : Fin 0, (d l : ℕ) * 4 ^ (l : ℕ) = T)) = Finset.univ := by
        ext d
        simp only [Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
        rw [hsum0 d, hT]
      rw [h1, Finset.card_univ, Fintype.card_fun, Fintype.card_fin, Fintype.card_fin,
          pow_zero]
      change (if T = 0 then 1 else 0) = 1
      simp only [hT, ite_true]
    · have h1 : (Finset.univ.filter (fun d : Fin 0 → Fin 9 =>
          ∑ l : Fin 0, (d l : ℕ) * 4 ^ (l : ℕ) = T)) = ∅ := by
        ext d
        simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty, iff_false]
        intro h2
        rw [hsum0 d] at h2
        exact hT h2.symm
      rw [h1, Finset.card_empty]
      change (if T = 0 then 1 else 0) = 0
      simp only [hT, ite_false]
  | succ m ih =>
    have hstep : ∀ d : ℕ, (Finset.univ.filter (fun d' : Fin m → Fin 9 =>
          d + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = T)).card =
        if d ≤ T ∧ (T - d) % 4 = 0 then pathCount m ((T - d) / 4) else 0 := by
      intro d
      by_cases h : d ≤ T ∧ (T - d) % 4 = 0
      · have h1 : (if d ≤ T ∧ (T - d) % 4 = 0 then pathCount m ((T - d) / 4) else 0) =
            pathCount m ((T - d) / 4) := by simp only [h, and_self, ite_true]
        rw [h1]
        have h2 : (Finset.univ.filter (fun d' : Fin m → Fin 9 =>
            d + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = T)) =
            (Finset.univ.filter (fun d' : Fin m → Fin 9 =>
              ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = (T - d) / 4)) := by
          ext d'
          simp only [Finset.mem_filter, Finset.mem_univ, true_and]
          omega
        rw [h2, ← ih]
      · have h1 : (if d ≤ T ∧ (T - d) % 4 = 0 then pathCount m ((T - d) / 4) else 0) = 0 := by
          simp only [h, ite_false]
        rw [h1]
        have h2 : (Finset.univ.filter (fun d' : Fin m → Fin 9 =>
            d + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = T)) = ∅ := by
          ext d'
          simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty, iff_false]
          omega
        rw [h2, Finset.card_empty]
    have hbij : (Finset.univ.filter (fun d : Fin (m + 1) → Fin 9 =>
          ∑ l : Fin (m + 1), (d l : ℕ) * 4 ^ (l : ℕ) = T)).card =
        (Finset.sigma (Finset.univ : Finset (Fin 9)) (fun a =>
          Finset.univ.filter (fun d' : Fin m → Fin 9 =>
            (a : ℕ) + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = T))).card := by
      refine Finset.card_bij (fun d _ => ⟨d 0, Fin.tail d⟩) ?_ ?_ ?_
      · intro d hd
        simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hd
        simp only [Finset.mem_sigma, Finset.mem_univ, Finset.mem_filter, true_and]
        rw [sum_fin_tail] at hd
        exact hd
      · intro d₁ _ d₂ _ h
        have h1 : d₁ 0 = d₂ 0 := congrArg Sigma.fst h
        have h2 : Fin.tail d₁ = Fin.tail d₂ := congrArg Sigma.snd h
        funext l
        cases l using Fin.cases with
        | zero => exact h1
        | succ i => exact congrFun h2 i
      · rintro ⟨a, d'⟩ hd
        simp only [Finset.mem_sigma, Finset.mem_univ, Finset.mem_filter, true_and] at hd
        refine ⟨Fin.cons a d', ?_, ?_⟩
        · simp only [Finset.mem_filter, Finset.mem_univ, true_and]
          rw [sum_fin_cons]
          exact hd
        · exact Sigma.ext (by simp) (by simp)
    calc pathCount (m + 1) T
        = ∑ d ∈ Finset.range 9, if d ≤ T ∧ (T - d) % 4 = 0 then
            pathCount m ((T - d) / 4) else 0 := rfl
      _ = ∑ d ∈ Finset.range 9, (Finset.univ.filter (fun d' : Fin m → Fin 9 =>
            d + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = T)).card := by
          refine Finset.sum_congr rfl fun d _ => (hstep d).symm
      _ = ∑ a ∈ (Finset.univ : Finset (Fin 9)), (Finset.univ.filter (fun d' : Fin m → Fin 9 =>
            (a : ℕ) + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = T)).card := by
          rw [← Fin.sum_univ_eq_sum_range]
      _ = (Finset.sigma (Finset.univ : Finset (Fin 9)) (fun a =>
            Finset.univ.filter (fun d' : Fin m → Fin 9 =>
              (a : ℕ) + 4 * ∑ l : Fin m, (d' l : ℕ) * 4 ^ (l : ℕ) = T))).card := by
          rw [Finset.card_sigma]
      _ = (Finset.univ.filter (fun d : Fin (m + 1) → Fin 9 =>
            ∑ l : Fin (m + 1), (d l : ℕ) * 4 ^ (l : ℕ) = T)).card := by
          rw [← hbij]

lemma two_pow_pred_add {m : ℕ} (hm : 1 ≤ m) : 2 ^ (m - 1) + 2 ^ (m - 1) = 2 ^ m := by
  have h1 : 2 ^ (m - 1) + 2 ^ (m - 1) = 2 * 2 ^ (m - 1) := by ring
  rw [h1, ← pow_succ', show m - 1 + 1 = m by omega]

lemma two_pow_pred_add2 {m : ℕ} (hm : 2 ≤ m) : 2 ^ (m - 2) + 2 ^ (m - 2) = 2 ^ (m - 1) := by
  have h1 : 2 ^ (m - 2) + 2 ^ (m - 2) = 2 * 2 ^ (m - 2) := by ring
  rw [h1, ← pow_succ', show m - 2 + 1 = m - 1 by omega]

lemma four_pow_eq_mul_pred {m : ℕ} (hm : 1 ≤ m) : 4 ^ m = 4 * 4 ^ (m - 1) := by
  rw [← pow_succ', show m - 1 + 1 = m by omega]

/-- The `S₀`/`S₁` digit-automaton families for `1 ≤ m`. -/
lemma pathCount_families_main {m : ℕ} (hm : 1 ≤ m) :
    pathCount m (4 ^ m - 1) = 2 ^ (m - 1) ∧
    pathCount m (4 ^ m - 2) = 2 ^ (m - 1) ∧
    pathCount m (2 * 4 ^ m - 2) = 2 ^ (m - 1) ∧
    pathCount m (2 * 4 ^ m - 1) = 2 ^ (m - 1) ∧
    pathCount m (2 * 4 ^ (m - 1) - 1) = 2 ^ (m - 1) ∧
    pathCount m (2 * 4 ^ (m - 1) - 2) = 2 ^ (m - 1) ∧
    pathCount m (6 * 4 ^ (m - 1) - 2) = 2 ^ (m - 1) ∧
    pathCount m (6 * 4 ^ (m - 1) - 1) = 2 ^ (m - 1) ∧
    pathCount m (6 * 4 ^ (m - 1) - 3) = 2 ^ (m - 1) := by
  induction m with
  | zero => omega
  | succ m ih =>
    rcases eq_or_lt_of_le (Nat.zero_le m) with rfl | hm'
    · refine ⟨by decide, by decide, by decide, by decide, by decide, by decide, by decide,
        by decide, by decide⟩
    · obtain ⟨hA, hB, hC, hD, hD', hC', hE, hF, hG⟩ := ih (by omega)
      have hX : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by norm_num)
      have h4m : 4 ^ m = 4 * 4 ^ (m - 1) := four_pow_eq_mul_pred (by omega)
      have hp4 : 2 ≤ 4 ^ m := by rw [h4m]; omega
      have hp4m1 : 1 ≤ 4 ^ m - 1 := by omega
      have h6 : 1 ≤ 6 * 4 ^ (m - 1) - 1 := by omega
      have h2 : 1 ≤ 2 * 4 ^ m - 1 := by omega
      have hsub1 : 4 ^ m - 1 - 1 = 4 ^ m - 2 := by omega
      have hsub2 : 2 * 4 ^ m - 1 - 1 = 2 * 4 ^ m - 2 := by omega
      have hsub3 : 6 * 4 ^ (m - 1) - 1 - 1 = 6 * 4 ^ (m - 1) - 2 := by omega
      have hsub4 : 2 * 4 ^ (m - 1) - 1 - 1 = 2 * 4 ^ (m - 1) - 2 := by omega
      have h2' : 1 ≤ 2 * 4 ^ (m - 1) - 1 := by omega
      have hD'' : pathCount (m + 1) (2 * 4 ^ m - 1) = 2 ^ m := by
        have heq : 2 * 4 ^ m - 1 = 4 * (2 * 4 ^ (m - 1) - 1) + 3 := by rw [h4m]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h2', hD', hsub4, hC']
        exact two_pow_pred_add (by omega)
      have hC'' : pathCount (m + 1) (2 * 4 ^ m - 2) = 2 ^ m := by
        have heq : 2 * 4 ^ m - 2 = 4 * (2 * 4 ^ (m - 1) - 1) + 2 := by rw [h4m]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h2', hD', hsub4, hC']
        exact two_pow_pred_add (by omega)
      have hA' : pathCount (m + 1) (4 ^ (m + 1) - 1) = 2 ^ m := by
        have heq : 4 ^ (m + 1) - 1 = 4 * (4 ^ m - 1) + 3 := by rw [pow_succ]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) hp4m1, hA, hsub1, hB]
        exact two_pow_pred_add (by omega)
      have hB' : pathCount (m + 1) (4 ^ (m + 1) - 2) = 2 ^ m := by
        have heq : 4 ^ (m + 1) - 2 = 4 * (4 ^ m - 1) + 2 := by rw [pow_succ]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) hp4m1, hA, hsub1, hB]
        exact two_pow_pred_add (by omega)
      have hC' : pathCount (m + 1) (2 * 4 ^ (m + 1) - 2) = 2 ^ m := by
        have heq : 2 * 4 ^ (m + 1) - 2 = 4 * (2 * 4 ^ m - 1) + 2 := by rw [pow_succ]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h2, hD, hsub2, hC]
        exact two_pow_pred_add (by omega)
      have hD' : pathCount (m + 1) (2 * 4 ^ (m + 1) - 1) = 2 ^ m := by
        have heq : 2 * 4 ^ (m + 1) - 1 = 4 * (2 * 4 ^ m - 1) + 3 := by rw [pow_succ]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h2, hD, hsub2, hC]
        exact two_pow_pred_add (by omega)
      have hE' : pathCount (m + 1) (6 * 4 ^ m - 2) = 2 ^ m := by
        have heq : 6 * 4 ^ m - 2 = 4 * (6 * 4 ^ (m - 1) - 1) + 2 := by rw [h4m]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h6, hF, hsub3, hE]
        exact two_pow_pred_add (by omega)
      have hF' : pathCount (m + 1) (6 * 4 ^ m - 1) = 2 ^ m := by
        have heq : 6 * 4 ^ m - 1 = 4 * (6 * 4 ^ (m - 1) - 1) + 3 := by rw [h4m]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h6, hF, hsub3, hE]
        exact two_pow_pred_add (by omega)
      have hG' : pathCount (m + 1) (6 * 4 ^ m - 3) = 2 ^ m := by
        have heq : 6 * 4 ^ m - 3 = 4 * (6 * 4 ^ (m - 1) - 1) + 1 := by rw [h4m]; omega
        rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h6, hF, hsub3, hE]
        exact two_pow_pred_add (by omega)
      exact ⟨hA', hB', hC', hD', hD'', hC'', hE', hF', hG'⟩

/-- The `S₁` third-target digit-automaton family for `2 ≤ m`. -/
lemma pathCount_families_ten {m : ℕ} (hm : 2 ≤ m) :
    pathCount m (10 * 4 ^ (m - 1) - 3) = 2 ^ (m - 2) ∧
    pathCount m (10 * 4 ^ (m - 1) - 1) = 2 ^ (m - 2) ∧
    pathCount m (10 * 4 ^ (m - 1) - 2) = 2 ^ (m - 2) := by
  induction m with
  | zero => omega
  | succ m ih =>
    rcases eq_or_lt_of_le (Nat.zero_le m) with rfl | hm'
    · omega
    · by_cases hm1 : m = 1
      · subst hm1
        refine ⟨by decide, by decide, by decide⟩
      · have hm2 : 2 ≤ m := by omega
        obtain ⟨hH, hI, hJ⟩ := ih hm2
        have hX : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by norm_num)
        have h4m : 4 ^ m = 4 * 4 ^ (m - 1) := four_pow_eq_mul_pred (by omega)
        have h10 : 1 ≤ 10 * 4 ^ (m - 1) - 1 := by omega
        have hsub : 10 * 4 ^ (m - 1) - 1 - 1 = 10 * 4 ^ (m - 1) - 2 := by omega
        have hH' : pathCount (m + 1) (10 * 4 ^ m - 3) = 2 ^ (m - 1) := by
          have heq : 10 * 4 ^ m - 3 = 4 * (10 * 4 ^ (m - 1) - 1) + 1 := by rw [h4m]; omega
          rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h10, hI, hsub, hJ]
          exact two_pow_pred_add2 hm2
        have hI' : pathCount (m + 1) (10 * 4 ^ m - 1) = 2 ^ (m - 1) := by
          have heq : 10 * 4 ^ m - 1 = 4 * (10 * 4 ^ (m - 1) - 1) + 3 := by rw [h4m]; omega
          rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h10, hI, hsub, hJ]
          exact two_pow_pred_add2 hm2
        have hJ' : pathCount (m + 1) (10 * 4 ^ m - 2) = 2 ^ (m - 1) := by
          have heq : 10 * 4 ^ m - 2 = 4 * (10 * 4 ^ (m - 1) - 1) + 2 := by rw [h4m]; omega
          rw [heq, pathCount_succ_of_r_pos (by norm_num) (by norm_num) h10, hI, hsub, hJ]
          exact two_pow_pred_add2 hm2
        exact ⟨hH', hI', hJ'⟩

/-- **The `2s = 6` carry automaton (`sixPoint_carry_path_counts`)**: the exact path counts for the
    two `S₀` targets `4^m - 1`, `2(4^m - 1)`, the three `S₁` targets `2·4^{m-1} - 1`,
    `6·4^{m-1} - 2`, `10·4^{m-1} - 3`, and the contract's variant `6·4^{m-1} - 3`. -/
theorem sixPoint_carry_path_counts {m : ℕ} (hm : 2 ≤ m) :
    pathCount m (4 ^ m - 1) = 2 ^ (m - 1) ∧
    pathCount m (2 * (4 ^ m - 1)) = 2 ^ (m - 1) ∧
    pathCount m (2 * 4 ^ (m - 1) - 1) = 2 ^ (m - 1) ∧
    pathCount m (6 * 4 ^ (m - 1) - 2) = 2 ^ (m - 1) ∧
    pathCount m (10 * 4 ^ (m - 1) - 3) = 2 ^ (m - 2) ∧
    pathCount m (6 * 4 ^ (m - 1) - 3) = 2 ^ (m - 1) := by
  obtain ⟨hA, _, hC, _, hD', _, hE, _, hG⟩ := pathCount_families_main (m := m) (by omega)
  obtain ⟨hH, _, _⟩ := pathCount_families_ten hm
  refine ⟨hA, ?_, hD', hE, hH, hG⟩
  have : 2 * (4 ^ m - 1) = 2 * 4 ^ m - 2 := by omega
  rw [this]; exact hC

end Automaton

/-! ## Part II: Lemma C.1 — the exact fibre decomposition of `W(u,w)` -/

section Walsh

/-- The pole-free locus `E \ {η_1, …, η_n}`. -/
noncomputable def poleFree {E : Type*} [Field E] [Fintype E] [DecidableEq E] {n : ℕ}
    (η : Fin n → E) : Finset E :=
  Finset.univ \ Finset.image η Finset.univ

/-- The non-pole, non-zero locus `U(E) = {x ∉ {η_j} : A(x) ≠ 0}`. -/
noncomputable def Uset {E : Type*} [Field E] [Fintype E] [DecidableEq E] {n : ℕ}
    (η : Fin n → E) (A : E → E) : Finset E :=
  (poleFree η).filter (fun x => A x ≠ 0)

/-- The non-pole zero locus `Z(A) = {x ∉ {η_j} : A(x) = 0}`. -/
noncomputable def Zset {E : Type*} [Field E] [Fintype E] [DecidableEq E] {n : ℕ}
    (η : Fin n → E) (A : E → E) : Finset E :=
  (poleFree η).filter (fun x => A x = 0)

/-- `A(x) = D^{-2} ∑_j (x + η_j)⁻¹`. -/
noncomputable def Aop (E : Type*) [Field E] {n : ℕ} (η : Fin n → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin n, (x + η j)⁻¹

/-- `B(x) = D^{-2} ∑_j β_j / (x + η_j)`. -/
noncomputable def Bop (E : Type*) [Field E] {n : ℕ} (β η : Fin n → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin n, β j * (x + η j)⁻¹

/-- `C(x) = D^{-2} ∑_j β_j² / (x + η_j)`. -/
noncomputable def C0op (E : Type*) [Field E] {n : ℕ} (β η : Fin n → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin n, (β j) ^ 2 * (x + η j)⁻¹

/-- `E₀(x) = D^{-2} ∑_j β_j³ / (x + η_j)`. -/
noncomputable def E00op (E : Type*) [Field E] {n : ℕ} (β η : Fin n → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin n, (β j) ^ 3 * (x + η j)⁻¹

/-- `L(x) = C(x) + B(x)² / A(x)`. -/
noncomputable def Lop (E : Type*) [Field E] {n : ℕ} (β η : Fin n → E) (D x : E) : E :=
  C0op E β η D x + (Bop E β η D x) ^ 2 / Aop E η D x

/-- `φ_x(w) = w σ D + E₀(x) + (C(x) + w) B(x) / A(x)`. -/
noncomputable def phiOp (E : Type*) [Field E] {n : ℕ} (β η : Fin n → E) (D σ x w : E) : E :=
  w * σ * D + E00op E β η D x + (C0op E β η D x + w) * Bop E β η D x / Aop E η D x

/-- The row phase `D^{-2} ∑_j (b + σ D + β_j)³ / (x + η_j)` of Theorem W0. -/
noncomputable def rowPhase (E : Type*) [Field E] {n : ℕ} (β η : Fin n → E) (D σ b x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin n, (b + σ * D + β j) ^ 3 * (x + η j)⁻¹

/-- The two-dimensional Walsh coefficient of the release paper in the coordinates
    `x = a + σ² b`, `y = b + σ D`, with the `x`-independent sign `ψ(w σ D)` kept. -/
noncomputable def walshRaw (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {n : ℕ} (β η : Fin n → E) (D σ u w : E) : ℤ :=
  ∑ x ∈ poleFree η, ∑ y : E,
    psi E (u * x + w * y + w * σ * D +
      (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹)

lemma sum_psi_const_mul {E : Type*} [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (s : Finset E) (c : E) (f : E → E) :
    ∑ y ∈ s, psi E (c + f y) = psi E c * ∑ y ∈ s, psi E (f y) := by
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun y _ => ?_
  rw [psi_add, mul_comm]

lemma sum_poleFree_eq {E : Type*} [Field E] [Fintype E] [DecidableEq E] {n : ℕ}
    (η : Fin n → E) (A : E → E) (f : E → ℤ) :
    ∑ x ∈ poleFree η, f x = ∑ x ∈ Uset η A, f x + ∑ x ∈ Zset η A, f x := by
  have hunion : poleFree η = Uset η A ∪ Zset η A := by
    ext x
    simp only [Uset, Zset, Finset.mem_filter, Finset.mem_union]
    by_cases h : A x = 0
    · simp [h]
    · simp [h]
  have hdisj : Disjoint (Uset η A) (Zset η A) := by
    rw [Finset.disjoint_left]
    intro x hx1 hx2
    have h1 : A x ≠ 0 := (Finset.mem_filter.mp hx1).2
    have h2 : A x = 0 := (Finset.mem_filter.mp hx2).2
    exact h1 h2
  rw [hunion, Finset.sum_union hdisj]

/-- The cubic fibre shift: translating `y` by `B(x)/A(x)` kills the quadratic term. -/
lemma fibre_cubic_shift {E : Type*} [Field E] [CharP E 2] {A B C w y : E} (hA : A ≠ 0) :
    A * (y + B / A) ^ 3 + B * (y + B / A) ^ 2 + (C + w) * (y + B / A) =
      A * y ^ 3 + (w + (C + B ^ 2 / A)) * y + (C + w) * B / A := by
  set c : E := B / A
  have hkey : A * (y + c) ^ 3 + B * (y + c) ^ 2 + (C + w) * (y + c) =
      A * y ^ 3 + (A * c + B) * y ^ 2 + (A * c ^ 2 + C + w) * y +
        (A * c ^ 3 + B * c ^ 2 + (C + w) * c) := by
    rw [cube_add, sq_add]; ring
  have h1 : A * c + B = 0 := by
    rw [show c = B / A from rfl, mul_div_cancel₀ B hA, add_self_eq_zero]
  have h2 : A * c ^ 2 = B ^ 2 / A := by
    rw [show c = B / A from rfl, div_pow]
    field_simp
  have h3 : A * c ^ 3 + B * c ^ 2 = 0 := by
    have : A * c ^ 3 + B * c ^ 2 = B ^ 3 / A ^ 2 + B ^ 3 / A ^ 2 := by
      rw [show c = B / A from rfl, div_pow, div_pow]
      field_simp
    rw [this, add_self_eq_zero]
  rw [hkey, h1, h2, h3, zero_mul, add_zero, zero_add]
  ring

/-- The degenerate fibre: when `A(x) = 0` the inner sum collapses to a single indicator. -/
lemma fibre_zero_case {E : Type*} [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {B C w : E} :
    ∑ y : E, psi E (B * y ^ 2 + (C + w) * y) =
      if sqrtE E B + C + w = 0 then (Fintype.card E : ℤ) else 0 := by
  have h1 : ∀ y : E, psi E (B * y ^ 2 + (C + w) * y) =
      psi E ((sqrtE E B + C + w) * y) := by
    intro y
    rw [psi_add, psi_mul_sq, ← psi_add]
    congr 1; ring
  simp_rw [h1]
  exact sum_psi_mul E (sqrtE E B + C + w)

/-- The expansion of the local exponent into the fibre coefficients. -/
lemma fibre_expansion {E : Type*} [Field E] [CharP E 2] {n : ℕ} (β η : Fin n → E)
    (D x y : E) :
    (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹ =
      Aop E η D x * y ^ 3 + Bop E β η D x * y ^ 2 + C0op E β η D x * y +
        E00op E β η D x := by
  simp_rw [cube_add]
  unfold Aop Bop C0op E00op
  simp only [Finset.mul_sum, Finset.sum_mul]
  rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun j _ => by ring

/-- The `U(E)` fibre: the inner sum is `ψ(u x + φ_x(w)) · S₃(A(x), w + L(x))`. -/
lemma walsh_inner_U (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {n : ℕ} (β η : Fin n → E) (D σ u w x : E)
    (hA : Aop E η D x ≠ 0) :
    (∑ y : E, psi E (u * x + w * y + w * σ * D +
      (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹)) =
    psi E (u * x + phiOp E β η D σ x w) *
      cubicSum E (Aop E η D x) (w + Lop E β η D x) := by
  set A := Aop E η D x
  set B := Bop E β η D x
  set C := C0op E β η D x
  set E0 := E00op E β η D x
  have hexp : ∀ y : E, u * x + w * y + w * σ * D +
      (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹ =
      (u * x + w * σ * D + E0) + (A * y ^ 3 + B * y ^ 2 + (C + w) * y) := by
    intro y
    rw [fibre_expansion β η D x y]
    simp only [A, B, C, E0]
    ring
  simp_rw [hexp]
  have hperm : (∑ y : E, psi E ((u * x + w * σ * D + E0) +
        (A * (y + B / A) ^ 3 + B * (y + B / A) ^ 2 + (C + w) * (y + B / A)))) =
      ∑ y : E, psi E ((u * x + w * σ * D + E0) +
        (A * y ^ 3 + B * y ^ 2 + (C + w) * y)) :=
    Equiv.sum_comp (Equiv.addRight (B / A))
      (fun y : E => psi E ((u * x + w * σ * D + E0) +
        (A * y ^ 3 + B * y ^ 2 + (C + w) * y)))
  rw [← hperm]
  simp_rw [fibre_cubic_shift hA]
  have hsplit : ∀ y : E, (u * x + w * σ * D + E0) +
      (A * y ^ 3 + (w + (C + B ^ 2 / A)) * y + (C + w) * B / A) =
      ((u * x + w * σ * D + E0) + (C + w) * B / A) +
        (A * y ^ 3 + (w + (C + B ^ 2 / A)) * y) := fun y => by ring
  simp_rw [hsplit]
  rw [sum_psi_const_mul Finset.univ]
  congr 1
  · congr 1
    unfold phiOp
    simp only [A, B, C, E0]
    ring

/-- The `Z(A)` fibre: the inner sum is `ψ(u x + w σ D + E₀(x)) · |E| · [B^{1/2} + C + w = 0]`. -/
lemma walsh_inner_Z (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {n : ℕ} (β η : Fin n → E) (D σ u w x : E)
    (hA : Aop E η D x = 0) :
    (∑ y : E, psi E (u * x + w * y + w * σ * D +
      (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹)) =
    psi E (u * x + w * σ * D + E00op E β η D x) *
      (if sqrtE E (Bop E β η D x) + C0op E β η D x + w = 0 then (Fintype.card E : ℤ) else 0) := by
  set A := Aop E η D x
  set B := Bop E β η D x
  set C := C0op E β η D x
  set E0 := E00op E β η D x
  have hexp : ∀ y : E, u * x + w * y + w * σ * D +
      (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹ =
      (u * x + w * σ * D + E0) + (A * y ^ 3 + B * y ^ 2 + (C + w) * y) := by
    intro y
    rw [fibre_expansion β η D x y]
    simp only [A, B, C, E0]
    ring
  simp_rw [hexp]
  have hsplit : ∀ y : E, (u * x + w * σ * D + E0) +
      (A * y ^ 3 + B * y ^ 2 + (C + w) * y) =
      (u * x + w * σ * D + E0) + (B * y ^ 2 + (C + w) * y) := by
    intro y
    rw [hA]
    ring
  simp_rw [hsplit]
  rw [sum_psi_const_mul Finset.univ, fibre_zero_case]

/-- **Lemma C.1 (`walsh_fibre_decomposition`)**: the exact fibre decomposition of the local Walsh
    coefficient into the `U(E)` cubic-sum part and the `Z(A)` indicator part. -/
theorem walsh_fibre_decomposition (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {n : ℕ} (β η : Fin n → E) (D σ u w : E) (hD : D ≠ 0) :
    walshRaw E β η D σ u w =
      ∑ x ∈ Uset η (Aop E η D), psi E (u * x + phiOp E β η D σ x w) *
          cubicSum E (Aop E η D x) (w + Lop E β η D x) +
        (Fintype.card E : ℤ) * ∑ x ∈ Zset η (Aop E η D),
          psi E (u * x + w * σ * D + E00op E β η D x) *
            (if sqrtE E (Bop E β η D x) + C0op E β η D x + w = 0 then 1 else 0) := by
  have _ := hD
  unfold walshRaw
  rw [sum_poleFree_eq η (Aop E η D)]
  congr 1
  · refine Finset.sum_congr rfl fun x hx => ?_
    exact walsh_inner_U E β η D σ u w x (Finset.mem_filter.mp hx).2
  · rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun x hx => ?_
    have hA : Aop E η D x = 0 := (Finset.mem_filter.mp hx).2
    rw [walsh_inner_Z E β η D σ u w x hA]
    by_cases h2 : sqrtE E (Bop E β η D x) + C0op E β η D x + w = 0
    · simp only [h2, ite_true, mul_one]; ring
    · simp only [h2, ite_false, mul_zero]

/-! ## Part III: Theorem W0 — the bit-packed integer formula for the row `u = 0` -/

/-- The cardinality of the pole-free locus for pairwise distinct poles. -/
lemma card_poleFree {E : Type*} [Field E] [Fintype E] [DecidableEq E] {n : ℕ}
    (η : Fin n → E) (hη : Function.Injective η) :
    (poleFree η).card = Fintype.card E - n := by
  unfold poleFree
  rw [Finset.card_sdiff, Finset.inter_univ, Finset.card_image_of_injective _ hη,
      Finset.card_univ, Finset.card_univ, Fintype.card_fin]

/-- The integer value of a `ψ`-sum over the pole-free locus. -/
lemma sum_psi_poleFree {E : Type*} [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {n : ℕ} (η : Fin n → E) (z : E → E) :
    ∑ x ∈ poleFree η, psi E (z x) =
      ((poleFree η).card : ℤ) -
        2 * ((poleFree η).filter (fun x => Algebra.trace (ZMod 2) E (z x) = 1)).card := by
  have h1 : ∀ x : E, psi E (z x) =
      1 - 2 * (if Algebra.trace (ZMod 2) E (z x) = 1 then (1 : ℤ) else 0) := by
    intro x
    rw [psi_eq_one_sub_two_val]
    rcases zmod2_cases (Algebra.trace (ZMod 2) E (z x)) with h | h
    · rw [h]
      have hv : ((0 : ZMod 2).val : ℤ) = 0 := by decide
      have hi : (if (0 : ZMod 2) = 1 then (1 : ℤ) else 0) = 0 := by decide
      rw [hv, hi]
    · rw [h]
      have hv : ((1 : ZMod 2).val : ℤ) = 1 := by decide
      have hi : (if (1 : ZMod 2) = 1 then (1 : ℤ) else 0) = 1 := by decide
      rw [hv, hi]
  simp_rw [h1]
  rw [Finset.sum_sub_distrib, Finset.sum_const, nsmul_eq_mul, mul_one, ← Finset.mul_sum,
      ← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, mul_one]

/-- **Theorem W0 (`walsh_row_zero_int_formula`)**: the exact integer formula for the row `u = 0` of
    the Walsh table in terms of the row weights
    `R(b) = (|E| - n) - 2 · #{x ∉ {η_j} : Tr_{E/𝔽₂}(D^{-2} ∑_j (b + σD + β_j)³/(x + η_j)) = 1}`. -/
theorem walsh_row_zero_int_formula (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {n : ℕ} (β η : Fin n → E) (D σ w : E)
    (hη : Function.Injective η) :
    walshRaw E β η D σ 0 w =
      ∑ b : E, ((Fintype.card E - n : ℕ) -
        2 * ((poleFree η).filter (fun x =>
          Algebra.trace (ZMod 2) E (rowPhase E β η D σ b x) = 1)).card : ℤ) * psi E (w * b) := by
  unfold walshRaw
  have hreindex : (∑ x ∈ poleFree η, ∑ y : E,
        psi E (0 * x + w * y + w * σ * D +
          (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹)) =
      ∑ x ∈ poleFree η, ∑ b : E,
        psi E (w * b + rowPhase E β η D σ b x) := by
    refine Finset.sum_congr rfl fun x _ => ?_
    have hperm : (∑ b : E, psi E (0 * x + w * (b + σ * D) + w * σ * D +
          (D ^ 2)⁻¹ * ∑ j : Fin n, (b + σ * D + β j) ^ 3 * (x + η j)⁻¹)) =
        ∑ y : E, psi E (0 * x + w * y + w * σ * D +
          (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹) :=
      Equiv.sum_comp (Equiv.addRight (σ * D))
        (fun y : E => psi E (0 * x + w * y + w * σ * D +
          (D ^ 2)⁻¹ * ∑ j : Fin n, (y + β j) ^ 3 * (x + η j)⁻¹))
    rw [← hperm]
    refine Finset.sum_congr rfl fun b _ => ?_
    congr 1
    unfold rowPhase
    have hz : 0 * x + w * (b + σ * D) + w * σ * D +
        (D ^ 2)⁻¹ * ∑ j : Fin n, (b + σ * D + β j) ^ 3 * (x + η j)⁻¹ =
        w * b + w * σ * D + w * σ * D +
          (D ^ 2)⁻¹ * ∑ j : Fin n, (b + σ * D + β j) ^ 3 * (x + η j)⁻¹ := by ring
    rw [hz, add_assoc (w * b), add_self_eq_zero, add_zero]
  rw [hreindex, Finset.sum_comm]
  have hsplit : (∑ b : E, ∑ x ∈ poleFree η, psi E (w * b + rowPhase E β η D σ b x)) =
      ∑ b : E, psi E (w * b) * ∑ x ∈ poleFree η, psi E (rowPhase E β η D σ b x) := by
    refine Finset.sum_congr rfl fun b _ => ?_
    exact sum_psi_const_mul (poleFree η) (w * b) (fun x => rowPhase E β η D σ b x)
  rw [hsplit]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [sum_psi_poleFree η (fun x => rowPhase E β η D σ b x), card_poleFree η hη]
  ring

end Walsh

/-! ## Part VI: the `6`-tuple invariant `J₆`, the `H̃` digit-`3` identity and the parity dictionary -/

section Parity

/-- The cubic character `χ₃(a) = a^{(|E|-1)/3}`. -/
noncomputable def chi3 (E : Type*) [Field E] [Fintype E] (a : E) : E :=
  a ^ ((Fintype.card E - 1) / 3)

/-- The non-cube count `N_nc = #{x ∈ U : A(x) ≠ 0, χ₃(A(x)) ≠ 1}`. -/
noncomputable def Nnc {E : Type*} [Field E] [Fintype E] [DecidableEq E] (U : Finset E)
    (A : E → E) : ℕ :=
  (U.filter (fun x => A x ≠ 0 ∧ chi3 E (A x) ≠ 1)).card

/-- The cubic-character sum `S₀ = ∑_{x ∈ U} χ₃(A₀(x))`. -/
noncomputable def S0 (E : Type*) [Field E] [Fintype E] (U : Finset E) (A0 : E → E) : E :=
  ∑ x ∈ U, chi3 E (A0 x)

/-- The weighted non-cube sum `X_nc = ∑_{x ∈ U} x · [A(x) ∉ (Eˣ)³]`. -/
noncomputable def Xnc {E : Type*} [Field E] [Fintype E] [DecidableEq E] (U : Finset E)
    (A : E → E) : E :=
  ∑ x ∈ U, if A x ≠ 0 ∧ chi3 E (A x) ≠ 1 then x else 0

/-- `S₁ = ∑_{x ∈ U} x · χ₃(A₀(x))`. -/
noncomputable def S1 (E : Type*) [Field E] [Fintype E] (U : Finset E) (A0 : E → E) : E :=
  ∑ x ∈ U, x * chi3 E (A0 x)

/-- `S₂ = ∑_{x ∈ U} x · A₀(x)^{2(|E|-1)/3}`. -/
noncomputable def S2 (E : Type*) [Field E] [Fintype E] (U : Finset E) (A0 : E → E) : E :=
  ∑ x ∈ U, x * (chi3 E (A0 x)) ^ 2

/-- The `𝔽₄/𝔽₂` trace `y ↦ y + y²`. -/
def trF4 {E : Type*} [Field E] (y : E) : E := y + y ^ 2

/-- The `6`-tuple invariant `J₆ = e₄² + e₃ e₅` (with `e 0 = e₁, …, e 5 = e₆`). -/
def J6 {R : Type*} [CommRing R] (e : Fin 6 → R) : R := (e 3) ^ 2 + e 2 * e 4

/-- `R̃(z) = e₁ z² + e₃ z + e₅`. -/
noncomputable def Rtilde {R : Type*} [CommRing R] (e : Fin 6 → R) : Polynomial R :=
  Polynomial.C (e 0) * Polynomial.X ^ 2 + Polynomial.C (e 2) * Polynomial.X +
    Polynomial.C (e 4)

/-- `Q̃(z) = z⁶ + e₁² z⁵ + e₂² z⁴ + e₃² z³ + e₄² z² + e₅² z + e₆²`. -/
noncomputable def Qtilde {R : Type*} [CommRing R] (e : Fin 6 → R) : Polynomial R :=
  Polynomial.X ^ 6 + Polynomial.C (e 0 ^ 2) * Polynomial.X ^ 5 +
    Polynomial.C (e 1 ^ 2) * Polynomial.X ^ 4 + Polynomial.C (e 2 ^ 2) * Polynomial.X ^ 3 +
    Polynomial.C (e 3 ^ 2) * Polynomial.X ^ 2 + Polynomial.C (e 4 ^ 2) * Polynomial.X +
    Polynomial.C (e 5 ^ 2)

/-- `H̃ = R̃ · Q̃`, whose digit-`3` coefficient is the `6`-tuple analogue of `J₄`. -/
noncomputable def Htilde {R : Type*} [CommRing R] (e : Fin 6 → R) : Polynomial R :=
  Rtilde e * Qtilde e

/-- **The `H̃` digit-`3` identity**: `h₃ = e₁ e₅² + e₃ J₆`. -/
theorem Htilde_coeff_three {R : Type*} [CommRing R] [CharP R 2] (e : Fin 6 → R) :
    (Htilde e).coeff 3 = e 0 * (e 4) ^ 2 + e 2 * J6 e := by
  unfold Htilde Rtilde Qtilde J6
  have hanti : antidiagonal 3 = ({(0, 3), (1, 2), (2, 1), (3, 0)} : Finset (ℕ × ℕ)) := by decide
  rw [Polynomial.coeff_mul, hanti]
  rw [Finset.sum_insert (by decide), Finset.sum_insert (by decide), Finset.sum_insert (by decide),
      Finset.sum_singleton]
  simp only [Polynomial.coeff_add, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow,
    Polynomial.coeff_X, Polynomial.coeff_C]
  simp
  ring

lemma chi3_mul (E : Type*) [Field E] [Fintype E] (a b : E) :
    chi3 E (a * b) = chi3 E a * chi3 E b := by
  unfold chi3
  exact mul_pow a b _

lemma chi3_inv_sq (E : Type*) [Field E] [Fintype E] (D : E) :
    chi3 E ((D ^ 2)⁻¹) = (chi3 E D)⁻¹ ^ 2 := by
  unfold chi3
  rw [inv_pow, ← pow_mul, mul_comm 2 _, pow_mul, inv_pow]

lemma chi3_cube_eq_one {E : Type*} [Field E] [Fintype E] [CharP E 2] {m : ℕ}
    (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m)) {a : E} (ha : a ≠ 0) :
    (chi3 E a) ^ 3 = 1 := by
  unfold chi3
  have hdvd : 3 ∣ Fintype.card E - 1 := by rw [hcard]; exact three_dvd_two_pow_even hm
  have h3 : ((Fintype.card E - 1) / 3) * 3 = Fintype.card E - 1 := by
    rw [mul_comm]; exact Nat.mul_div_cancel' hdvd
  rw [← pow_mul, h3]
  have h1 : a ^ (Fintype.card E - 1) * a = 1 * a := by
    rw [one_mul, ← pow_succ, Nat.sub_add_cancel Fintype.card_pos]
    exact FiniteField.pow_card a
  exact mul_right_cancel₀ ha h1

lemma two_sub_c_sub_sq {E : Type*} [Field E] [CharP E 2] {c : E} (hc : c ^ 2 + c = 1) :
    2 - c - c ^ 2 = 1 := by
  have hneg : ∀ x : E, -x = x := fun x => eq_of_add_eq_zero_right (add_neg_cancel x)
  have h1 : (2 : E) - c - c ^ 2 = c ^ 2 + c := by
    rw [two_eq_zero E, zero_sub, sub_eq_add_neg, hneg c, hneg (c ^ 2)]
    ring
  rw [h1, hc]

/-- **The cubic indicator identity**: for `a ≠ 0`, the non-cube indicator equals
    `2 - χ₃(a) - χ₃(a)²` in `E` (where `2 = 0` and `3 = 1`). -/
lemma ncInd_eq (E : Type*) [Field E] [Fintype E] [CharP E 2] [DecidableEq E] {m : ℕ}
    (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m)) {a : E} (ha : a ≠ 0) :
    (if chi3 E a ≠ 1 then (1 : E) else 0) = 2 - chi3 E a - (chi3 E a) ^ 2 := by
  set c := chi3 E a
  have h3 : c ^ 3 = 1 := chi3_cube_eq_one hm hcard ha
  have hc4 : c ^ 4 = c := by
    calc c ^ 4 = c ^ 3 * c := by ring
      _ = 1 * c := by rw [h3]
      _ = c := one_mul c
  have hc0 : c ≠ 0 := by
    intro h0
    rw [h0] at h3
    norm_num at h3
  obtain ⟨ω, hω⟩ := exists_prim_cube_root_of_dvd_three E
    (by rw [hcard]; exact three_dvd_two_pow_even hm)
  have hmem : c ∈ fourSet ω := (pow_four_eq_self_iff_mem_fourSet hω c).mp hc4
  simp only [fourSet, Finset.mem_insert, Finset.mem_singleton] at hmem
  rcases hmem with h | h | h | h
  · exact absurd h.symm (Ne.symm hc0)
  · rw [h]
    simp only [ne_eq, not_true_eq_false, ite_false]
    have hneg : ∀ x : E, -x = x := fun x => eq_of_add_eq_zero_right (add_neg_cancel x)
    have h1 : (2 : E) - 1 - 1 ^ 2 = 1 + 1 := by
      rw [one_pow, sub_eq_add_neg, sub_eq_add_neg, hneg 1, two_eq_zero E]
      ring
    rw [h1, add_self_eq_zero]
  · rw [h]
    have hω1 : ω ≠ 1 := by
      intro h1
      rw [h1] at hω
      have h2 : (1 : E) ^ 2 + 1 + 1 = (2 : E) + 1 := by ring
      rw [h2, two_eq_zero E, zero_add] at hω
      exact one_ne_zero hω
    have hite : (if ω ≠ 1 then (1 : E) else 0) = 1 := by
      simp only [hω1, ne_eq, not_false_eq_true, ite_true]
    rw [hite]
    exact (two_sub_c_sub_sq (c := ω) (eq_of_add_eq_zero hω)).symm
  · rw [h]
    have hω3 : ω ^ 3 = 1 := by
      have h2 : ω ^ 3 + (ω ^ 2 + ω) = 0 := by
        have hmul : ω * (ω ^ 2 + ω + 1) = 0 := by rw [hω, mul_zero]
        have hid : ω * (ω ^ 2 + ω + 1) = ω ^ 3 + (ω ^ 2 + ω) := by ring
        rw [hid] at hmul
        exact hmul
      rw [eq_of_add_eq_zero h2, eq_of_add_eq_zero hω]
    have hω4 : ω ^ 4 = ω := by
      calc ω ^ 4 = ω ^ 3 * ω := by ring
        _ = 1 * ω := by rw [hω3]
        _ = ω := one_mul ω
    have hω2 : ω ^ 2 ≠ 1 := by
      intro h1
      have h2 : ω ^ 3 = ω := by
        calc ω ^ 3 = ω ^ 2 * ω := by ring
          _ = 1 * ω := by rw [h1]
          _ = ω := one_mul ω
      rw [hω3] at h2
      have h3 : ω = 1 := h2.symm
      rw [h3] at hω
      have h4 : (1 : E) ^ 2 + 1 + 1 = (2 : E) + 1 := by ring
      rw [h4, two_eq_zero E, zero_add] at hω
      exact one_ne_zero hω
    have hite : (if ω ^ 2 ≠ 1 then (1 : E) else 0) = 1 := by
      simp only [hω2, ne_eq, not_false_eq_true, ite_true]
    rw [hite]
    have hsq : (ω ^ 2) ^ 2 + ω ^ 2 = 1 := by
      have hωs : ω ^ 2 + ω = 1 := eq_of_add_eq_zero hω
      rw [← pow_mul, show 2 * 2 = 4 by ring, hω4, add_comm]
      exact hωs
    exact (two_sub_c_sub_sq (c := ω ^ 2) hsq).symm

/-- **The parity dictionary (`sixPoint_parity_dictionary`)**: the `H̃` digit-`3` identity
    `h₃ = e₁ e₅² + e₃ J₆` over any commutative ring of characteristic `2`, together with the
    exact `N_nc mod 2` identity
    `N_nc(D) mod 2 = Tr_{𝔽₄/𝔽₂}(χ₃(D)^{-2} S₀)`. -/
theorem sixPoint_parity_dictionary
    {R : Type*} [CommRing R] [CharP R 2] (e : Fin 6 → R)
    (E : Type*) [Field E] [Fintype E] [CharP E 2] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (U : Finset E) (A0 : E → E) (D : E) (hD : D ≠ 0) (hA0 : ∀ x ∈ U, A0 x ≠ 0) :
    (Htilde e).coeff 3 = e 0 * (e 4) ^ 2 + e 2 * J6 e ∧
    (((Nnc U (fun x => (D ^ 2)⁻¹ * A0 x) % 2 : ℕ) : E)) =
      trF4 ((chi3 E D)⁻¹ ^ 2 * S0 E U A0) ∧
    Xnc U (fun x => (D ^ 2)⁻¹ * A0 x) =
      (chi3 E D)⁻¹ ^ 2 * S1 E U A0 + (chi3 E D)⁻¹ ^ 4 * S2 E U A0 := by
  refine ⟨Htilde_coeff_three e, ?_, ?_⟩
  · set A : E → E := fun x => (D ^ 2)⁻¹ * A0 x
    have hA : ∀ x ∈ U, A x ≠ 0 := fun x hx =>
      mul_ne_zero (inv_ne_zero (pow_ne_zero 2 hD)) (hA0 x hx)
    have hN : (Nnc U A : E) = ∑ x ∈ U, (if chi3 E (A x) ≠ 1 then (1 : E) else 0) := by
      unfold Nnc
      rw [Finset.card_filter]
      push_cast
      refine Finset.sum_congr rfl fun x hx => ?_
      simp only [hA x hx, ne_eq, not_false_eq_true, true_and]
    have hN2 : (Nnc U A : E) = ∑ x ∈ U, (2 - chi3 E (A x) - (chi3 E (A x)) ^ 2) := by
      rw [hN]
      refine Finset.sum_congr rfl fun x hx => ncInd_eq E hm hcard (hA x hx)
    have hN3 : (Nnc U A : E) = 2 * (U.card : E) - ∑ x ∈ U, chi3 E (A x) -
        ∑ x ∈ U, (chi3 E (A x)) ^ 2 := by
      rw [hN2, Finset.sum_sub_distrib, Finset.sum_sub_distrib, Finset.sum_const, nsmul_eq_mul]
      ring
    have hS2 : ∑ x ∈ U, (chi3 E (A x)) ^ 2 = (∑ x ∈ U, chi3 E (A x)) ^ 2 :=
      (sq_sum U (fun x => chi3 E (A x))).symm
    have hSA : ∑ x ∈ U, chi3 E (A x) = (chi3 E D)⁻¹ ^ 2 * S0 E U A0 := by
      unfold S0
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun x _ => ?_
      simp only [A, chi3_mul, chi3_inv_sq]
    have hN4 : (Nnc U A : E) = trF4 ((chi3 E D)⁻¹ ^ 2 * S0 E U A0) := by
      unfold trF4
      rw [hN3, hS2, hSA, two_eq_zero E, zero_mul, zero_sub, sub_eq_add_neg]
      have h1 : -((chi3 E D)⁻¹ ^ 2 * S0 E U A0) = (chi3 E D)⁻¹ ^ 2 * S0 E U A0 :=
        eq_of_add_eq_zero_right (add_neg_cancel _)
      have h2 : -(((chi3 E D)⁻¹ ^ 2 * S0 E U A0) ^ 2) = ((chi3 E D)⁻¹ ^ 2 * S0 E U A0) ^ 2 :=
        eq_of_add_eq_zero_right (add_neg_cancel _)
      rw [h1, h2]
    have hmod : (((Nnc U A % 2 : ℕ) : E)) = (Nnc U A : E) := by
      have h2 : (Nnc U A : E) = (2 : E) * ((Nnc U A / 2 : ℕ) : E) + ((Nnc U A % 2 : ℕ) : E) := by
        conv_lhs => rw [← Nat.div_add_mod (Nnc U A) 2]
        push_cast
        rfl
      have h3 : (2 : E) * ((Nnc U A / 2 : ℕ) : E) = 0 := by rw [two_eq_zero E, zero_mul]
      conv_rhs => rw [h2]
      rw [h3, zero_add]
    rw [hmod, hN4]
  · set A : E → E := fun x => (D ^ 2)⁻¹ * A0 x
    have hA : ∀ x ∈ U, A x ≠ 0 := fun x hx =>
      mul_ne_zero (inv_ne_zero (pow_ne_zero 2 hD)) (hA0 x hx)
    have hX : Xnc U A = ∑ x ∈ U, x * (if chi3 E (A x) ≠ 1 then (1 : E) else 0) := by
      unfold Xnc
      refine Finset.sum_congr rfl fun x hx => ?_
      simp only [hA x hx, ne_eq, not_false_eq_true, true_and]
      split_ifs <;> simp
    have hX2 : (∑ x ∈ U, x * (if chi3 E (A x) ≠ 1 then (1 : E) else 0)) =
        ∑ x ∈ U, (x * 2 - x * chi3 E (A x) - x * (chi3 E (A x)) ^ 2) := by
      refine Finset.sum_congr rfl fun x hx => ?_
      rw [ncInd_eq E hm hcard (hA x hx)]
      ring
    have hX3 : (∑ x ∈ U, (x * 2 - x * chi3 E (A x) - x * (chi3 E (A x)) ^ 2)) =
        2 * ∑ x ∈ U, x - ∑ x ∈ U, x * chi3 E (A x) -
          ∑ x ∈ U, x * (chi3 E (A x)) ^ 2 := by
      rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib]
      have h2 : ∑ x ∈ U, x * 2 = 2 * ∑ x ∈ U, x := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun x _ => by ring
      rw [h2]
    have hS1' : ∑ x ∈ U, x * chi3 E (A x) = (chi3 E D)⁻¹ ^ 2 * S1 E U A0 := by
      unfold S1
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun x _ => ?_
      simp only [A, chi3_mul, chi3_inv_sq]
      ring
    have hS2' : ∑ x ∈ U, x * (chi3 E (A x)) ^ 2 = (chi3 E D)⁻¹ ^ 4 * S2 E U A0 := by
      unfold S2
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun x _ => ?_
      simp only [A, chi3_mul, chi3_inv_sq]
      ring
    rw [hX, hX2, hX3, hS1', hS2', two_eq_zero E, zero_mul, zero_sub, sub_eq_add_neg]
    have hn1 : -((chi3 E D)⁻¹ ^ 2 * S1 E U A0) = (chi3 E D)⁻¹ ^ 2 * S1 E U A0 :=
      eq_of_add_eq_zero_right (add_neg_cancel _)
    have hn2 : -((chi3 E D)⁻¹ ^ 4 * S2 E U A0) = (chi3 E D)⁻¹ ^ 4 * S2 E U A0 :=
      eq_of_add_eq_zero_right (add_neg_cancel _)
    rw [hn1, hn2]

end Parity

end Char2Monodromy.Part8
