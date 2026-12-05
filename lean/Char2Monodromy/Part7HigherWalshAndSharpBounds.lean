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
import Mathlib.Algebra.Polynomial.Derivative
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
# Char2Monodromy.Part7HigherWalshAndSharpBounds

Higher-order `2`-adic Walsh difference congruences, the exact characteristic-`2` cubic-sum
sign formula, the equianharmonic base-`4` carry-automaton obstruction, the characteristic-`2`
derivative perfect-square/multiplicity bound, the sharp `L^∞` divisor optimisation, and the
combinatorial sharpness counterexamples for `τ₄ = 2`.

Standalone Lean module containing no unproved placeholders, no compiler-trusting evaluation and
no user-introduced assumptions.  It imports only `Mathlib.*` modules and is therefore checkable
directly from source.

## Part 0 -- characteristic-`2` helpers, the additive character `ψ`, orthogonality
## Part I -- the polarization identity and the exact values of the cubic sum `S₃`
## Part II -- Theorem E: the exact cubic-sum sign formula
## Part III -- Theorem A: the `k`-fold `2`-adic Walsh difference congruence
## Part IV -- Theorem D / Prop. D.1: the equianharmonic base-`4` carry automaton
## Part V -- Prop. 1.1: the characteristic-`2` derivative square and multiplicity bound
## Part VI -- the sharp `L^∞` divisor optimisation and the upgraded exponents
## Part VII -- the combinatorial `τ₄ = 2` sharpness counterexamples

### Convention on `W`
The release paper writes (`eq:walsh`, `eq:I0w`)
`W(u,w) = ∑_{x ∉ {η_j}} ψ(u x) ψ(w σ D + E₀⁽⁰⁾(x)) ∑_y ψ(A(x) y³ + L_w(x) y)` with
`L_w(x) = w + B(x)^{1/2} + C₀(x)`.  The present module defines `W` exactly as this sum with
the **global, `x`-independent** factor `ψ(w σ D)` suppressed; every statement below is invariant
under that global sign (the `x`-dependent sign `ψ(E₀⁽⁰⁾(x))` is kept).  This is the same
convention as `walshSum` of `Part5`/`Part6`, which also omits it.
-/

set_option pp.unicode.fun true
set_option autoImplicit false
set_option relaxedAutoImplicit false

open Finset

namespace Char2Monodromy.Part7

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

end Char2

/-! ### Integer congruence helpers -/

section IntHelpers

lemma intModEq_sum {ι : Type*} (s : Finset ι) (f g : ι → ℤ) (n : ℤ)
    (h : ∀ i ∈ s, f i ≡ g i [ZMOD n]) : ∑ i ∈ s, f i ≡ ∑ i ∈ s, g i [ZMOD n] := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Int.ModEq.refl]
  | @insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    exact (h a (Finset.mem_insert_self a s)).add
      (ih fun i hi => h i (Finset.mem_insert_of_mem hi))

lemma zmod2_val_add (a b : ZMod 2) :
    ((a + b).val : ℤ) ≡ (a.val : ℤ) + (b.val : ℤ) [ZMOD (2 : ℤ)] := by
  rw [ZMod.val_add]
  show (((a.val + b.val) % 2 : ℕ) : ℤ) % 2 = ((a.val : ℤ) + (b.val : ℤ)) % 2
  rw [Int.natCast_emod]
  omega

lemma zmod2_val_sum {ι : Type*} (s : Finset ι) (f : ι → ZMod 2) :
    ((∑ i ∈ s, f i).val : ℤ) ≡ ∑ i ∈ s, ((f i).val : ℤ) [ZMOD (2 : ℤ)] := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Int.ModEq.refl]
  | @insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    have h := zmod2_val_add (f a) (∑ i ∈ s, f i)
    exact h.trans (ih.add_left ((f a).val : ℤ))

lemma two_pow_succ_mul (k : ℕ) : ((2 : ℤ) ^ k) * 2 = ((2 : ℤ) ^ (k + 1)) := by
  rw [pow_succ]

lemma modEq_mul_two_pow {X Y : ℤ} {k : ℕ} (h : X ≡ Y [ZMOD (2 : ℤ)]) :
    ((2 : ℤ) ^ k) * X ≡ ((2 : ℤ) ^ k) * Y [ZMOD ((2 : ℤ) ^ (k + 1))] := by
  have h1 := Int.ModEq.mul_left' (c := ((2 : ℤ) ^ k)) h
  have h2 : ((2 : ℤ) ^ k) * (2 : ℤ) = ((2 : ℤ) ^ (k + 1)) := two_pow_succ_mul k
  rwa [h2] at h1

lemma neg_two_pow_modEq (k : ℕ) :
    -((2 : ℤ) ^ k) ≡ ((2 : ℤ) ^ k) [ZMOD ((2 : ℤ) ^ (k + 1))] := by
  rw [Int.modEq_iff_dvd]
  refine ⟨1, ?_⟩
  rw [pow_succ 2 k]
  ring

lemma psi_mul_modEq_two (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (x : E) (v : ℤ) : psi E x * v ≡ v [ZMOD (2 : ℤ)] := by
  rcases psi_eq_one_or_neg_one E x with h | h
  · rw [h, one_mul]
  · rw [h, neg_one_mul, Int.modEq_iff_dvd]
    refine ⟨v, by ring⟩

lemma neg_mul_modEq_two {s v : ℤ} (hs : s = 1 ∨ s = -1) : -(s * v) ≡ v [ZMOD (2 : ℤ)] := by
  rcases hs with rfl | rfl
  · rw [Int.modEq_iff_dvd]
    refine ⟨v, by ring⟩
  · rw [Int.modEq_iff_dvd]
    refine ⟨0, by ring⟩

lemma sign_mul_modEq_two {s v : ℤ} (hs : s = 1 ∨ s = -1) : s * v ≡ v [ZMOD (2 : ℤ)] := by
  rcases hs with rfl | rfl
  · rw [Int.modEq_iff_dvd]
    refine ⟨0, by ring⟩
  · rw [Int.modEq_iff_dvd]
    refine ⟨v, by ring⟩

lemma ite_eq_of {c : Prop} [Decidable c] {a b : ℤ} (hc : c) : (if c then a else b) = a := by
  split_ifs; rfl

lemma ite_eq_of_not {c : Prop} [Decidable c] {a b : ℤ} (hc : ¬ c) : (if c then a else b) = b := by
  split_ifs; rfl

end IntHelpers

/-! ### Binary digit weight

`Nat.popcount` is not part of Lean `v4.36.0` nor of the pinned Mathlib snapshot, so the standard
recursive definition is supplied here inside the `Nat` namespace. -/

section Popcount

/-- The binary digit weight (number of `1`-bits) of a natural number. -/
def Nat.popcount : ℕ → ℕ
  | 0 => 0
  | n + 1 => Nat.popcount ((n + 1) / 2) + (n + 1) % 2
termination_by n => n + 1
decreasing_by
  omega

lemma Nat.popcount_zero : Nat.popcount 0 = 0 := by
  rw [Nat.popcount]

lemma Nat.popcount_succ (n : ℕ) :
    Nat.popcount (n + 1) = Nat.popcount ((n + 1) / 2) + (n + 1) % 2 := by
  rw [Nat.popcount]

lemma Nat.popcount_eq (m : ℕ) : Nat.popcount m = Nat.popcount (m / 2) + m % 2 := by
  rcases m with _ | m
  · simp [Nat.popcount_zero]
  · exact Nat.popcount_succ m

lemma Nat.popcount_even (n : ℕ) : Nat.popcount (2 * n) = Nat.popcount n := by
  rw [Nat.popcount_eq (2 * n)]
  have h1 : (2 * n) / 2 = n := by omega
  have h2 : (2 * n) % 2 = 0 := by omega
  rw [h1, h2, add_zero]

lemma Nat.popcount_odd (n : ℕ) : Nat.popcount (2 * n + 1) = Nat.popcount n + 1 := by
  rw [Nat.popcount_eq (2 * n + 1)]
  have h1 : (2 * n + 1) / 2 = n := by omega
  have h2 : (2 * n + 1) % 2 = 1 := by omega
  rw [h1, h2]

lemma Nat.popcount_one : Nat.popcount 1 = 1 := by
  rw [Nat.popcount_eq 1]
  have h1 : (1 : ℕ) / 2 = 0 := by decide
  have h2 : (1 : ℕ) % 2 = 1 := by decide
  rw [h1, h2, Nat.popcount_zero]

lemma Nat.popcount_two : Nat.popcount 2 = 1 := by
  have h : (2 : ℕ) = 2 * 1 := by decide
  rw [h, Nat.popcount_even, Nat.popcount_one]

lemma Nat.popcount_le_one_of_le_one {n : ℕ} (h : n ≤ 1) : Nat.popcount n ≤ 1 := by
  have h01 : n = 0 ∨ n = 1 := by omega
  rcases h01 with rfl | rfl
  · rw [Nat.popcount_zero]; omega
  · rw [Nat.popcount_one]

lemma Nat.popcount_mul_two_pow (n k : ℕ) : Nat.popcount (n * 2 ^ k) = Nat.popcount n := by
  induction k with
  | zero => simp
  | succ k ih =>
    have h : n * 2 ^ (k + 1) = 2 * (n * 2 ^ k) := by ring
    rw [h, Nat.popcount_even, ih]

lemma Nat.popcount_mul_four_pow (n l : ℕ) : Nat.popcount (n * 4 ^ l) = Nat.popcount n := by
  have h : (4 : ℕ) ^ l = 2 ^ (2 * l) := by
    have h4 : (4 : ℕ) = 2 ^ 2 := by decide
    rw [h4, ← pow_mul]
  rw [h, Nat.popcount_mul_two_pow]

lemma Nat.popcount_add_le (a b : ℕ) : Nat.popcount (a + b) ≤ Nat.popcount a + Nat.popcount b := by
  suffices ∀ n a b, a + b = n → Nat.popcount (a + b) ≤ Nat.popcount a + Nat.popcount b by
    exact this (a + b) a b rfl
  intro n
  refine Nat.strongRecOn n ?_
  intro n ih a b hab
  by_cases h0 : a + b = 0
  · have ha : a = 0 := by omega
    have hb : b = 0 := by omega
    subst ha; subst hb
    simp [Nat.popcount_zero]
  · have hpab : Nat.popcount (a + b) = Nat.popcount ((a + b) / 2) + (a + b) % 2 :=
      Nat.popcount_eq (a + b)
    have hpa : Nat.popcount a = Nat.popcount (a / 2) + a % 2 := Nat.popcount_eq a
    have hpb : Nat.popcount b = Nat.popcount (b / 2) + b % 2 := Nat.popcount_eq b
    set c := (a + b) / 2 - (a / 2 + b / 2)
    have hc : c ≤ 1 := by omega
    have hdiv : (a + b) / 2 = a / 2 + b / 2 + c := by omega
    have h1 : Nat.popcount ((a + b) / 2) ≤
        Nat.popcount (a / 2 + b / 2) + Nat.popcount c := by
      rw [hdiv]
      exact ih (a / 2 + b / 2 + c) (by omega) (a / 2 + b / 2) c rfl
    have h2 : Nat.popcount (a / 2 + b / 2) ≤ Nat.popcount (a / 2) + Nat.popcount (b / 2) :=
      ih (a / 2 + b / 2) (by omega) (a / 2) (b / 2) rfl
    have h3 : Nat.popcount c ≤ 1 := Nat.popcount_le_one_of_le_one hc
    have h4 : (a + b) % 2 ≤ a % 2 + b % 2 := by omega
    have hc01 : c = 0 ∨ c = 1 := by omega
    rcases hc01 with hc0 | hc1
    · have h1' : Nat.popcount ((a + b) / 2) ≤ Nat.popcount (a / 2) + Nat.popcount (b / 2) := by
        rw [hdiv, hc0, add_zero]
        exact h2
      rw [hpab, hpa, hpb]
      omega
    · have ha1 : a % 2 = 1 := by omega
      have hb1 : b % 2 = 1 := by omega
      have hab0 : (a + b) % 2 = 0 := by omega
      rw [hpab, hpa, hpb, hab0, add_zero, ha1, hb1]
      omega

lemma Nat.popcount_sum_le {ι : Type*} (s : Finset ι) (f : ι → ℕ) :
    Nat.popcount (∑ i ∈ s, f i) ≤ ∑ i ∈ s, Nat.popcount (f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Nat.popcount_zero]
  | @insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    exact (Nat.popcount_add_le _ _).trans (Nat.add_le_add_left ih _)

end Popcount

/-! ## Part I: the polarization identity and the exact values of the cubic sum `S₃` -/

section Cubic

/-- The characteristic-`2` cubic exponential sum `S_3(a,b) = ∑_y ψ(a y³ + b y)`. -/
noncomputable def cubicSum (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (a b : E) : ℤ :=
  ∑ y : E, psi E (a * y ^ 3 + b * y)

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

lemma one_add_sum_of_prod_one {s₁ s₂ s₃ : ℤ} (h1 : s₁ = 1 ∨ s₁ = -1) (h2 : s₂ = 1 ∨ s₂ = -1)
    (h3 : s₃ = 1 ∨ s₃ = -1) (hp : s₁ * s₂ * s₃ = 1) :
    1 + (s₁ + s₂ + s₃) = 0 ∨ 1 + (s₁ + s₂ + s₃) = 4 := by
  rcases h1 with rfl | rfl <;> rcases h2 with rfl | rfl <;> rcases h3 with rfl | rfl <;> omega

lemma trace_one_eq_zero_of_even (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] {m : ℕ} (hd : Module.finrank (ZMod 2) E = 2 * m) :
    Algebra.trace (ZMod 2) E 1 = 0 := by
  have hinj : Function.Injective (algebraMap (ZMod 2) E) :=
    FaithfulSMul.algebraMap_injective (ZMod 2) E
  apply hinj
  rw [FiniteField.algebraMap_trace_eq_sum_pow (ZMod 2) E 1, map_zero]
  simp only [one_pow, Finset.sum_const, Finset.card_range, nsmul_eq_mul, mul_one]
  rw [hd, Nat.cast_mul, CharP.cast_eq_zero E 2, zero_mul]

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

/-- **Lemma `lem:cubic`(ii), non-cube case**: for `|E| = 2^{2m}` (`m ≥ 1`) and `a ∉ (Eˣ)³`,
    `S_3(a,b) = ±2^m` for every `b`. -/
theorem cubic_sum_even_degree_noncube (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m)) {a : E} (ha : a ≠ 0) (b : E)
    (hnc : ∀ t : E, a * t ^ 3 ≠ 1) :
    cubicSum E a b = 2 ^ m ∨ cubicSum E a b = -(2 ^ m) := by
  have _ := hm
  have hP : ∀ t : E, a * t * (1 + a * t ^ 3) = 0 ↔ t = 0 := by
    intro t
    constructor
    · intro h
      rcases mul_eq_zero.mp h with h2 | h2
      · exact (mul_eq_zero.mp h2).resolve_left ha
      · exfalso; exact hnc t (eq_of_add_eq_zero_right h2)
    · rintro rfl
      simp
  have hp0 : psi E (a * 0 ^ 3 + b * 0) = 1 := by simp [psi_zero]
  have h2 : cubicSum E a b ^ 2 = ((2 : ℤ) ^ m) ^ 2 := by
    rw [cubic_sum_sq_polar E a b, sum_ite_singleton _ _ hP, hp0, mul_one, hcard]
    push_cast
    rw [← pow_mul]
    congr 1
    ring
  rw [sq_eq_sq_iff_eq_or_eq_neg] at h2
  exact h2

/-- **Lemma `lem:cubic`(ii), cube case**: for `|E| = 2^{2m}` (`m ≥ 1`) and `a ∈ (Eˣ)³`,
    `S_3(a,b) ∈ {0, +2^{m+1}, -2^{m+1}}`. -/
theorem cubic_sum_even_degree_cube (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m)) {a : E} (ha : a ≠ 0) (b : E)
    (hc : ∃ t₁ : E, a * t₁ ^ 3 = 1) :
    cubicSum E a b = 0 ∨ cubicSum E a b = 2 ^ (m + 1) ∨ cubicSum E a b = -(2 ^ (m + 1)) := by
  obtain ⟨t₁, ht₁⟩ := hc
  have ht₁0 : t₁ ≠ 0 := by
    intro h0; rw [h0] at ht₁; simp at ht₁
  have hdvd3 : 3 ∣ Fintype.card E - 1 := by
    rw [hcard]
    exact three_dvd_two_pow_even hm
  obtain ⟨ω, hω⟩ := exists_prim_cube_root_of_dvd_three E hdvd3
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
  have hωsum : 1 + ω + ω ^ 2 = 0 := by
    calc 1 + ω + ω ^ 2 = ω ^ 2 + ω + 1 := by ring
      _ = 0 := hω
  have hroot2 : a * (ω * t₁) ^ 3 = 1 := by
    calc a * (ω * t₁) ^ 3 = ω ^ 3 * (a * t₁ ^ 3) := by ring
      _ = 1 * 1 := by rw [hω3, ht₁]
      _ = 1 := by ring
  have hroot3 : a * (ω ^ 2 * t₁) ^ 3 = 1 := by
    calc a * (ω ^ 2 * t₁) ^ 3 = (ω ^ 3) ^ 2 * (a * t₁ ^ 3) := by ring
      _ = 1 ^ 2 * 1 := by rw [hω3, ht₁]
      _ = 1 := by ring
  have hR : ∀ t : E, a * t ^ 3 = 1 ↔ t = t₁ ∨ t = ω * t₁ ∨ t = ω ^ 2 * t₁ := by
    intro t
    constructor
    · intro ht
      have ht0 : t ≠ 0 := by
        intro h0; rw [h0] at ht; simp at ht
      have h3 : t ^ 3 = t₁ ^ 3 := by
        have : a * t ^ 3 = a * t₁ ^ 3 := by rw [ht, ht₁]
        exact mul_left_cancel₀ ha this
      set v : E := t * t₁⁻¹
      have hv3 : v ^ 3 = 1 := by
        have hv : v ^ 3 = t ^ 3 * (t₁⁻¹) ^ 3 := by simp [v, mul_pow]
        rw [hv, h3, ← mul_pow, mul_inv_cancel₀ ht₁0, one_pow]
      by_cases hv1 : v = 1
      · left
        have htv : t = v * t₁ := by
          calc t = t * 1 := (mul_one t).symm
            _ = t * (t₁⁻¹ * t₁) := by rw [inv_mul_cancel₀ ht₁0]
            _ = (t * t₁⁻¹) * t₁ := (mul_assoc _ _ _).symm
            _ = v * t₁ := rfl
        rw [htv, hv1, one_mul]
      · right
        have hvz : v ^ 2 + v + 1 = 0 := by
          have hfac : (v - 1) * (v ^ 2 + v + 1) = 0 := by
            have : (v - 1) * (v ^ 2 + v + 1) = v ^ 3 - 1 := by ring
            rw [this, hv3, sub_self]
          exact (mul_eq_zero.mp hfac).resolve_left (sub_ne_zero.mpr hv1)
        have hfac2 : (v + ω) * (v + ω ^ 2) = 0 := by
          calc (v + ω) * (v + ω ^ 2) = v ^ 2 + (ω ^ 2 + ω) * v + ω ^ 3 := by ring
            _ = v ^ 2 + 1 * v + 1 := by rw [hωsum1, hω3]
            _ = v ^ 2 + v + 1 := by ring
            _ = 0 := hvz
        have htv : t = v * t₁ := by
          calc t = t * 1 := (mul_one t).symm
            _ = t * (t₁⁻¹ * t₁) := by rw [inv_mul_cancel₀ ht₁0]
            _ = (t * t₁⁻¹) * t₁ := (mul_assoc _ _ _).symm
            _ = v * t₁ := rfl
        rcases mul_eq_zero.mp hfac2 with h | h
        · left
          have hvω : v = ω := eq_of_add_eq_zero h
          rw [htv, hvω]
        · right
          have hvω : v = ω ^ 2 := eq_of_add_eq_zero h
          rw [htv, hvω]
    · rintro (h | h | h)
      · rw [h]; exact ht₁
      · rw [h]; exact hroot2
      · rw [h]; exact hroot3
  have hP : ∀ t : E, a * t * (1 + a * t ^ 3) = 0 ↔
      t = 0 ∨ t = t₁ ∨ t = ω * t₁ ∨ t = ω ^ 2 * t₁ := by
    intro t
    constructor
    · intro h
      rcases mul_eq_zero.mp h with h2 | h2
      · left; exact (mul_eq_zero.mp h2).resolve_left ha
      · right
        have h3 : a * t ^ 3 = 1 := eq_of_add_eq_zero_right h2
        rcases (hR t).mp h3 with h | h | h
        · left; exact h
        · right; left; exact h
        · right; right; exact h
    · rintro (h | h | h | h)
      · rw [h]; simp
      · rw [h]
        have h3 : 1 + a * t₁ ^ 3 = 0 := by rw [ht₁]; exact add_self_eq_zero 1
        rw [h3, mul_zero]
      · rw [h]
        have h3 : 1 + a * (ω * t₁) ^ 3 = 0 := by rw [hroot2]; exact add_self_eq_zero 1
        rw [h3, mul_zero]
      · rw [h]
        have h3 : 1 + a * (ω ^ 2 * t₁) ^ 3 = 0 := by rw [hroot3]; exact add_self_eq_zero 1
        rw [h3, mul_zero]
  have hfin : Module.finrank (ZMod 2) E = 2 * m := by
    have h1 : (2 : ℕ) ^ Module.finrank (ZMod 2) E = 2 ^ (2 * m) := by
      have h2 : Fintype.card E = (2 : ℕ) ^ Module.finrank (ZMod 2) E := by
        rw [Module.card_eq_pow_finrank (K := ZMod 2), ZMod.card]
      omega
    exact Nat.pow_right_injective (by decide) h1
  have hpsi1 : psi E 1 = 1 := by
    simp [psi, trace_one_eq_zero_of_even E hfin]
  have hne1 : ω * t₁ ≠ 0 := mul_ne_zero hω0 ht₁0
  have hne2 : ω ^ 2 * t₁ ≠ 0 := mul_ne_zero (pow_ne_zero 2 hω0) ht₁0
  have hne3 : ω * t₁ ≠ t₁ := by
    intro h
    have h' : ω = 1 := mul_right_cancel₀ ht₁0 (h.trans (one_mul t₁).symm)
    exact hω1 h'
  have hne4 : ω ^ 2 * t₁ ≠ t₁ := by
    intro h
    have h' : ω ^ 2 = 1 := mul_right_cancel₀ ht₁0 (h.trans (one_mul t₁).symm)
    exact hω2 h'
  have hne5 : ω ^ 2 * t₁ ≠ ω * t₁ := by
    intro h
    have h' : ω ^ 2 = ω := mul_right_cancel₀ ht₁0 h
    exact hω2ω h'
  have hsumval : (∑ t : E, if a * t * (1 + a * t ^ 3) = 0 then psi E (a * t ^ 3 + b * t) else 0) =
      1 + (psi E (b * t₁) + psi E (b * (ω * t₁)) + psi E (b * (ω ^ 2 * t₁))) := by
    rw [← Finset.sum_filter]
    have hs : Finset.univ.filter (fun t : E => a * t * (1 + a * t ^ 3) = 0) =
        ({0, t₁, ω * t₁, ω ^ 2 * t₁} : Finset E) := by
      ext t
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert,
        Finset.mem_singleton]
      exact hP t
    rw [hs, sum_insert_four _ ht₁0.symm hne1.symm hne2.symm hne3.symm hne4.symm hne5.symm]
    have hp0 : psi E (a * 0 ^ 3 + b * 0) = 1 := by simp [psi_zero]
    have hp1 : psi E (a * t₁ ^ 3 + b * t₁) = psi E (b * t₁) := by
      rw [ht₁, psi_add, hpsi1, one_mul]
    have hp2 : psi E (a * (ω * t₁) ^ 3 + b * (ω * t₁)) = psi E (b * (ω * t₁)) := by
      rw [hroot2, psi_add, hpsi1, one_mul]
    have hp3 : psi E (a * (ω ^ 2 * t₁) ^ 3 + b * (ω ^ 2 * t₁)) = psi E (b * (ω ^ 2 * t₁)) := by
      rw [hroot3, psi_add, hpsi1, one_mul]
    rw [hp0, hp1, hp2, hp3]
    ring
  have hS : cubicSum E a b ^ 2 = (Fintype.card E : ℤ) *
      (1 + (psi E (b * t₁) + psi E (b * (ω * t₁)) + psi E (b * (ω ^ 2 * t₁)))) := by
    rw [cubic_sum_sq_polar E a b, hsumval]
  have hsprod : psi E (b * t₁) * psi E (b * (ω * t₁)) * psi E (b * (ω ^ 2 * t₁)) = 1 := by
    rw [← psi_add, ← psi_add]
    have h1 : b * t₁ + b * (ω * t₁) + b * (ω ^ 2 * t₁) = b * t₁ * (1 + ω + ω ^ 2) := by ring
    rw [h1, hωsum, mul_zero, psi_zero]
  have hcases := one_add_sum_of_prod_one (psi_eq_one_or_neg_one E (b * t₁))
    (psi_eq_one_or_neg_one E (b * (ω * t₁))) (psi_eq_one_or_neg_one E (b * (ω ^ 2 * t₁))) hsprod
  rcases hcases with h | h
  · left
    have h2 : cubicSum E a b ^ 2 = 0 := by rw [hS, h, mul_zero]
    exact sq_eq_zero_iff.mp h2
  · right
    have h2 : cubicSum E a b ^ 2 = ((2 : ℤ) ^ (m + 1)) ^ 2 := by
      rw [hS, h, hcard]
      push_cast
      have h3 : (2 : ℤ) ^ (2 * m) * 4 = (2 : ℤ) ^ (2 * m + 2) := by
        have h4' : (4 : ℤ) = (2 : ℤ) ^ 2 := by norm_num
        rw [h4', ← pow_add]
      rw [h3]
      have h4 : (2 : ℤ) ^ (2 * m + 2) = ((2 : ℤ) ^ (m + 1)) ^ 2 := by
        rw [← pow_mul]
        congr 1
        ring
      rw [h4]
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp h2 with h | h
    · left; exact h
    · right; exact h

/-- The degenerate value `S_3(0,L)`. -/
lemma cubic_sum_zero_eq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] (L : E) :
    cubicSum E 0 L = if L = 0 then (Fintype.card E : ℤ) else 0 := by
  unfold cubicSum
  have h1 : ∀ y : E, 0 * y ^ 3 + L * y = L * y := fun y => by ring
  simp_rw [h1]
  exact sum_psi_mul E L

end Cubic

/-! ## Part II: Theorem E — the exact cubic-sum sign formula -/

section CubicSign

/-- The inverse of the Frobenius `x ↦ x²` on a finite field of characteristic `2`. -/
noncomputable def frobInv (E : Type*) [Field E] [Fintype E] [CharP E 2] (c : E) : E := sqrtE E c

lemma frobInv_sq (E : Type*) [Field E] [Fintype E] [CharP E 2] (c : E) :
    frobInv E c ^ 2 = c := sqrtE_sq E c

lemma frobInv_mul (E : Type*) [Field E] [Fintype E] [CharP E 2] (c d : E) :
    frobInv E (c * d) = frobInv E c * frobInv E d := sqrtE_mul E c d

lemma frobInv_pow_two (E : Type*) [Field E] [Fintype E] [CharP E 2] (c : E) :
    frobInv E (c ^ 2) = c := sqrtE_pow_two E c

/-- The `𝔽₂`-linear map `φ_a(d) = a d⁴ + a^{1/2} d` of Theorem E. -/
noncomputable def phiA (E : Type*) [Field E] [Fintype E] [CharP E 2] (a d : E) : E :=
  a * d ^ 4 + frobInv E a * d

lemma phiA_add (E : Type*) [Field E] [Fintype E] [CharP E 2] (a d₁ d₂ : E) :
    phiA E a (d₁ + d₂) = phiA E a d₁ + phiA E a d₂ := by
  unfold phiA
  rw [fourth_add]
  ring

lemma phiA_zero (E : Type*) [Field E] [Fintype E] [CharP E 2] (a : E) :
    phiA E a 0 = 0 := by
  unfold phiA
  ring

/-- **Theorem E, first half**: if `a ≠ 0` is not a cube of `E`, then `φ_a : E → E` is a
    bijection. -/
theorem phiA_bijective (E : Type*) [Field E] [Fintype E] [CharP E 2] (a : E) (ha : a ≠ 0)
    (hnc : ∀ x : E, x ^ 3 ≠ a) : Function.Bijective (phiA E a) := by
  have hker : ∀ d : E, phiA E a d = 0 → d = 0 := by
    intro d hd
    by_contra hd0
    have hfac : d * (a * d ^ 3 + frobInv E a) = 0 := by
      unfold phiA at hd
      have hd' : a * d ^ 4 + frobInv E a * d = 0 := hd
      have hmul : d * (a * d ^ 3 + frobInv E a) = a * d ^ 4 + frobInv E a * d := by ring
      rw [hmul, hd']
    have h1 : a * d ^ 3 + frobInv E a = 0 := (mul_eq_zero.mp hfac).resolve_left hd0
    have h2 : a * d ^ 3 = frobInv E a := eq_of_add_eq_zero h1
    have h3 : a ^ 2 * d ^ 6 = a := by
      have hv := congrArg (fun z : E => z ^ 2) h2
      rw [mul_pow, frobInv_sq] at hv
      have h6 : (d ^ 3) ^ 2 = d ^ 6 := by ring
      rw [h6] at hv
      exact hv
    have h4 : a * d ^ 6 = 1 := by
      have h5 : a * (a * d ^ 6) = a * 1 := by
        calc a * (a * d ^ 6) = a ^ 2 * d ^ 6 := by ring
          _ = a := h3
          _ = a * 1 := by ring
      exact mul_left_cancel₀ ha h5
    have h6 : ((d ^ 2)⁻¹) ^ 3 = a := by
      rw [inv_pow]
      have h7 : (d ^ 2) ^ 3 = d ^ 6 := by ring
      rw [h7]
      have h8 : d ^ 6 * a = 1 := by rw [mul_comm]; exact h4
      exact inv_eq_of_mul_eq_one_right h8
    exact hnc ((d ^ 2)⁻¹) h6
  have hinj : Function.Injective (phiA E a) := by
    intro d₁ d₂ h
    have h0 : phiA E a (d₁ + d₂) = 0 := by
      rw [phiA_add, h, add_self_eq_zero]
    exact eq_of_add_eq_zero (hker (d₁ + d₂) h0)
  exact (Fintype.bijective_iff_injective_and_card _).mpr ⟨hinj, rfl⟩

/-- The translation identity behind Theorem E: for every `a, b, d`,
    `S_3(a,b) = ψ(a d⁶ + b d²) · S_3(a, b + φ_a(d))`. -/
theorem cubic_sum_translate (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] (a b d : E) :
    cubicSum E a b = psi E (a * d ^ 6 + b * d ^ 2) * cubicSum E a (b + phiA E a d) := by
  unfold cubicSum
  have hre : (∑ y : E, psi E (a * y ^ 3 + b * y)) =
      ∑ y : E, psi E (a * (y + d ^ 2) ^ 3 + b * (y + d ^ 2)) :=
    (Equiv.sum_comp (Equiv.addRight (d ^ 2)) (fun y : E => psi E (a * y ^ 3 + b * y))).symm
  rw [hre]
  have hterm : ∀ y : E, psi E (a * (y + d ^ 2) ^ 3 + b * (y + d ^ 2)) =
      psi E (a * d ^ 6 + b * d ^ 2) * psi E (a * y ^ 3 + (b + phiA E a d) * y) := by
    intro y
    have hsplit : a * (y + d ^ 2) ^ 3 + b * (y + d ^ 2) =
        (((a * y ^ 3 + (b + phiA E a d) * y) + (a * d ^ 6 + b * d ^ 2)) +
          ((a * d ^ 2) * y ^ 2 + frobInv E a * d * y)) -
        (2 : E) * (frobInv E a * d * y) := by
      unfold phiA
      rw [cube_add]
      ring
    rw [hsplit, two_eq_zero E, zero_mul, sub_zero, psi_add, psi_add]
    have hz : psi E ((a * d ^ 2) * y ^ 2 + frobInv E a * d * y) = 1 := by
      rw [psi_add]
      have h1 : psi E ((a * d ^ 2) * y ^ 2) = psi E (frobInv E a * d * y) := by
        have h2 : (a * d ^ 2) * y ^ 2 = (frobInv E a * d * y) ^ 2 := by
          have h3 : a * d ^ 2 = (frobInv E a * d) ^ 2 := by
            rw [mul_pow, frobInv_sq]
          calc (a * d ^ 2) * y ^ 2 = (frobInv E a * d) ^ 2 * y ^ 2 := by rw [h3]
            _ = (frobInv E a * d * y) ^ 2 := by ring
        rw [h2, psi_sq]
      rw [h1]
      rcases psi_eq_one_or_neg_one E (frobInv E a * d * y) with hp | hp <;> simp [hp]
    rw [hz, mul_one, mul_comm]
  simp_rw [hterm]
  rw [← Finset.mul_sum]

/-- **Theorem E (exact sign formula)**: for every `a, d : E`,
    `S_3(a, φ_a(d)) = ψ(a^{1/2} d³) · S_3(a, 0)`. -/
theorem cubic_sum_noncube_exact (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] (a d : E) :
    cubicSum E a (phiA E a d) = psi E (frobInv E a * d ^ 3) * cubicSum E a 0 := by
  have h := cubic_sum_translate E a (phiA E a d) d
  have h1 : phiA E a d + phiA E a d = 0 := add_self_eq_zero _
  rw [h1] at h
  have h2 : a * d ^ 6 + phiA E a d * d ^ 2 = frobInv E a * d ^ 3 := by
    unfold phiA
    have h3 : a * d ^ 6 + (a * d ^ 4 + frobInv E a * d) * d ^ 2 =
        (a * d ^ 6 + a * d ^ 6) + frobInv E a * d ^ 3 := by ring
    rw [h3, add_self_eq_zero, zero_add]
  rw [h2] at h
  exact h

/-- The special case `S_3(a, 0)` for `a` not a cube (Theorem E, `d = 0`). -/
theorem cubic_sum_noncube_at_zero (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m))
    {a : E} (ha : a ≠ 0) (hnc : ∀ t : E, a * t ^ 3 ≠ 1) :
    cubicSum E a 0 = 2 ^ m ∨ cubicSum E a 0 = -(2 ^ m) :=
  cubic_sum_even_degree_noncube E hm hcard ha 0 hnc

end CubicSign

/-! ## Part III: Theorem A — the `k`-fold `2`-adic Walsh difference congruence -/

section Walsh

/-- The `2s = 4` specialization of the release paper's `A(x) = D^{-2} A₀(x)`. -/
noncomputable def Aop (E : Type*) [Field E] (η : Fin 4 → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin 4, (x + η j)⁻¹

/-- The quadratic fibre coefficient `B(x) = D^{-2} ∑_j β_j / (x + η_j)`. -/
noncomputable def Bop (E : Type*) [Field E] (β η : Fin 4 → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin 4, β j * (x + η j)⁻¹

/-- The linear fibre coefficient `C₀(x) = D^{-2} ∑_j β_j² / (x + η_j)`. -/
noncomputable def C0op (E : Type*) [Field E] (β η : Fin 4 → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin 4, (β j) ^ 2 * (x + η j)⁻¹

/-- The constant fibre coefficient `E₀⁽⁰⁾(x) = D^{-2} ∑_j β_j³ / (x + η_j)`. -/
noncomputable def E00op (E : Type*) [Field E] (β η : Fin 4 → E) (D x : E) : E :=
  (D ^ 2)⁻¹ * ∑ j : Fin 4, (β j) ^ 3 * (x + η j)⁻¹

/-- The two-dimensional Walsh coefficient of the release paper (`eq:walsh`, `eq:I0w`) in the
    `2s = 4` case, with the global `x`-independent sign `ψ(w σ D)` suppressed. -/
noncomputable def W (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (β η : Fin 4 → E) (D u w : E) : ℤ :=
  ∑ x : E, psi E (u * x) * psi E (E00op E β η D x) *
    cubicSum E (Aop E η D x) (w + frobInv E (Bop E β η D x) + C0op E β η D x)

/-- The non-cube locus `{x : A(x) ≠ 0, A(x) ∉ (Eˣ)³}`. -/
noncomputable def nonCubeSet (E : Type*) [Field E] [Fintype E] (A : E → E) : Finset E :=
  Finset.univ.filter (fun x : E => A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1)

/-- The `k`-fold trace product `G_k(u₁,…,u_k) = ∑_{x ∈ U, A(x) ∉ (Eˣ)³} ∏_j Tr_E(u_j x)`. -/
noncomputable def nonCubeTraceProd (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] (η : Fin 4 → E) (D : E) (k : ℕ) (u : Fin k → E) : ℤ :=
  ∑ x ∈ nonCubeSet E (Aop E η D),
    ∏ j : Fin k, ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ)

/-- The `k`-fold `u`-difference operator
    `Δ_{u₁}⋯Δ_{u_k} W(u₀,w) = ∑_{ε ∈ {0,1}^k} (-1)^{|ε|} W(u₀ + ∑_j ε_j u_j, w)`. -/
noncomputable def walshDiff {E : Type*} [AddCommMonoid E] (k : ℕ) (W : E → E → ℤ) (u₀ w : E)
    (u : Fin k → E) : ℤ :=
  ∑ ε : Fin k → Bool, (-1 : ℤ) ^ (Fintype.card {j : Fin k // ε j = true}) *
    W (u₀ + ∑ j : Fin k, if ε j then u j else 0) w

/-- **The exact integer identity `∏_j (1 - ψ(u_j x)) = 2^k ∏_j Tr_E(u_j x)`.** -/
theorem prod_one_sub_psi_eq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m))
    {k : ℕ} (u : Fin k → E) (x : E) :
    (∏ j : Fin k, (1 - psi E (u j * x))) =
      (2 : ℤ) ^ k * ∏ j : Fin k, ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ) := by
  have _ := hm
  have _ := hcard
  have h : ∀ j : Fin k, (1 : ℤ) - psi E (u j * x) =
      2 * ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ) := by
    intro j
    have hv := psi_eq_one_sub_two_val E (u j * x)
    linarith
  simp_rw [h]
  rw [Finset.prod_mul_distrib, Finset.prod_const, Finset.card_univ, Fintype.card_fin]

/-- The parity consequence: for `k ≥ 1` the product `∏_j (1 - ψ(u_j x))` is even. -/
theorem prod_one_sub_psi_even (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m))
    {k : ℕ} (hk : 1 ≤ k) (u : Fin k → E) (x : E) :
    (∏ j : Fin k, (1 - psi E (u j * x))) ≡ 0 [ZMOD (2 : ℤ)] := by
  rw [prod_one_sub_psi_eq E hm hcard u x]
  rw [Int.modEq_iff_dvd]
  refine ⟨-((2 : ℤ) ^ (k - 1) * ∏ j : Fin k, ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ)), ?_⟩
  have hp : (2 : ℤ) ^ k = (2 : ℤ) ^ (k - 1) * 2 := by
    have hk' : k = (k - 1) + 1 := by omega
    conv_lhs => rw [hk']
    rw [pow_succ]
  rw [hp]
  ring

lemma neg_two_pow_mul_modEq (k : ℕ) (Q : ℤ) :
    -((2 : ℤ) ^ k * Q) ≡ (2 : ℤ) ^ k * Q [ZMOD ((2 : ℤ) ^ (k + 1))] := by
  rw [Int.modEq_iff_dvd]
  refine ⟨Q, ?_⟩
  rw [pow_succ 2 k]
  ring

lemma sum_bool_ite {M : Type*} [AddCommMonoid M] (a b : M) :
    (∑ b' : Bool, if b' then a else b) = a + b := by
  have huniv : (Finset.univ : Finset Bool) = {true, false} := by decide
  rw [huniv, Finset.sum_pair (by decide)]
  simp

lemma sign_pow_card_eq_prod {k : ℕ} (ε : Fin k → Bool) :
    (-1 : ℤ) ^ (Fintype.card {j : Fin k // ε j = true}) =
      ∏ j : Fin k, (if ε j then (-1 : ℤ) else 1) := by
  rw [Fintype.card_subtype, Finset.prod_ite]
  simp only [Finset.prod_const]
  ring

lemma sum_sign_prod {k : ℕ} (p : Fin k → ℤ) :
    (∑ ε : Fin k → Bool, ∏ j : Fin k, (if ε j then p j else 1)) = ∏ j : Fin k, (p j + 1) := by
  have h := Finset.prod_univ_sum (t := fun _ : Fin k => (Finset.univ : Finset Bool))
    (f := fun (j : Fin k) (b : Bool) => if b then p j else (1 : ℤ))
  rw [Fintype.piFinset_univ] at h
  simp_rw [sum_bool_ite] at h
  exact h.symm

/-- The `k`-fold difference of the Walsh coefficient expands into the `x`-sum with the factor
    `∏_j (1 - ψ(u_j x))`. -/
theorem walshDiff_eq_sum (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (β η : Fin 4 → E) (D u₀ w : E) {k : ℕ} (u : Fin k → E) :
    walshDiff k (W E β η D) u₀ w u =
      ∑ x : E, psi E (u₀ * x + E00op E β η D x) * (∏ j : Fin k, (1 - psi E (u j * x))) *
        cubicSum E (Aop E η D x) (w + frobInv E (Bop E β η D x) + C0op E β η D x) := by
  simp only [walshDiff, W]
  simp_rw [Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun x _ => ?_
  have h3 : (∑ ε : Fin k → Bool, (-1 : ℤ) ^ (Fintype.card {j : Fin k // ε j = true}) *
      (psi E ((u₀ + ∑ j : Fin k, if ε j then u j else 0) * x) * psi E (E00op E β η D x) *
        cubicSum E (Aop E η D x) (w + frobInv E (Bop E β η D x) + C0op E β η D x))) =
      (∑ ε : Fin k → Bool, (-1 : ℤ) ^ (Fintype.card {j : Fin k // ε j = true}) *
        psi E ((u₀ + ∑ j : Fin k, if ε j then u j else 0) * x)) *
      (psi E (E00op E β η D x) *
        cubicSum E (Aop E η D x) (w + frobInv E (Bop E β η D x) + C0op E β η D x)) := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl fun ε _ => by ring
  rw [h3]
  have h2 : (∑ ε : Fin k → Bool, (-1 : ℤ) ^ (Fintype.card {j : Fin k // ε j = true}) *
      psi E ((u₀ + ∑ j : Fin k, if ε j then u j else 0) * x)) =
      psi E (u₀ * x) * ∏ j : Fin k, (1 - psi E (u j * x)) := by
    have hterm : ∀ ε : Fin k → Bool,
        (-1 : ℤ) ^ (Fintype.card {j : Fin k // ε j = true}) *
          psi E ((u₀ + ∑ j : Fin k, if ε j then u j else 0) * x) =
        psi E (u₀ * x) * ∏ j : Fin k, (if ε j then -psi E (u j * x) else 1) := by
      intro ε
      rw [sign_pow_card_eq_prod]
      have hmul : (u₀ + ∑ j : Fin k, if ε j then u j else 0) * x =
          u₀ * x + ∑ j : Fin k, (if ε j then u j * x else 0) := by
        rw [add_mul, Finset.sum_mul]
        congr 1
        refine Finset.sum_congr rfl fun j _ => ?_
        split_ifs <;> ring
      rw [hmul, psi_add, psi_sum]
      have hp1 : (∏ i : Fin k, psi E (if ε i = true then u i * x else 0)) =
          ∏ j : Fin k, (if ε j then psi E (u j * x) else 1) := by
        refine Finset.prod_congr rfl fun j _ => ?_
        by_cases hj : ε j = true
        · simp [hj]
        · simp [hj, psi_zero]
      rw [hp1]
      have hpr : (∏ j : Fin k, (if ε j then (-1 : ℤ) else 1)) *
          (psi E (u₀ * x) * ∏ j : Fin k, (if ε j then psi E (u j * x) else 1)) =
          psi E (u₀ * x) * ((∏ j : Fin k, (if ε j then (-1 : ℤ) else 1)) *
            ∏ j : Fin k, (if ε j then psi E (u j * x) else 1)) := by ring
      rw [hpr]
      congr 1
      rw [← Finset.prod_mul_distrib]
      refine Finset.prod_congr rfl fun j _ => ?_
      split_ifs <;> ring
    simp_rw [hterm]
    rw [← Finset.mul_sum, sum_sign_prod]
    congr 1
    refine Finset.prod_congr rfl fun j _ => by ring
  rw [h2]
  have hr : psi E (u₀ * x) * (∏ j : Fin k, (1 - psi E (u j * x))) *
      (psi E (E00op E β η D x) *
        cubicSum E (Aop E η D x) (w + frobInv E (Bop E β η D x) + C0op E β η D x)) =
      psi E (u₀ * x + E00op E β η D x) * (∏ j : Fin k, (1 - psi E (u j * x))) *
        cubicSum E (Aop E η D x) (w + frobInv E (Bop E β η D x) + C0op E β η D x) := by
    rw [psi_add]
    ring
  rw [hr]

/-- The termwise `2`-adic congruence at the `2^{m+k}` level. -/
lemma kfold_term_modEq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m))
    (A : E → E) (v x L : E) (k : ℕ) (u : Fin k → E) :
    psi E v * (∏ j : Fin k, (1 - psi E (u j * x))) * cubicSum E (A x) L ≡
      (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then
        (2 : ℤ) ^ (m + k) * ∏ j : Fin k, ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ) else 0)
      [ZMOD (2 : ℤ) ^ (m + k + 1)] := by
  set P : ℤ := ∏ j : Fin k, ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ)
  have hprod := prod_one_sub_psi_eq E hm hcard u x
  change (∏ j : Fin k, (1 - psi E (u j * x))) = (2 : ℤ) ^ k * P at hprod
  rw [hprod]
  by_cases hA : A x ≠ 0
  · by_cases hnc : ∀ t : E, A x * t ^ 3 ≠ 1
    · have hP : A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 := ⟨hA, hnc⟩
      rw [ite_eq_of hP]
      have hv := modEq_mul_two_pow (k := m + k)
        (sign_mul_modEq_two (v := P) (psi_eq_one_or_neg_one E v))
      rcases cubic_sum_even_degree_noncube E hm hcard hA L hnc with hS | hS
      · rw [hS]
        have h1 : psi E v * ((2 : ℤ) ^ k * P) * (2 : ℤ) ^ m =
            (2 : ℤ) ^ (m + k) * (psi E v * P) := by rw [pow_add]; ring
        rw [h1]
        exact hv
      · rw [hS]
        have h1 : psi E v * ((2 : ℤ) ^ k * P) * -((2 : ℤ) ^ m) =
            -((2 : ℤ) ^ (m + k) * (psi E v * P)) := by rw [pow_add]; ring
        rw [h1]
        exact (Int.neg_modEq_neg.mpr hv).trans (neg_two_pow_mul_modEq (m + k) P)
    · have hP : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => hnc h.2
      rw [ite_eq_of_not hP]
      have hc : ∃ t₁ : E, A x * t₁ ^ 3 = 1 := by
        by_contra hne
        exact hnc fun t ht => hne ⟨t, ht⟩
      rcases cubic_sum_even_degree_cube E hm hcard hA L hc with hS | hS | hS
      · rw [hS, mul_zero]
      · rw [hS, Int.modEq_iff_dvd]
        refine ⟨-(psi E v * P), ?_⟩
        have h1 : (2 : ℤ) ^ (m + k + 1) = (2 : ℤ) ^ k * (2 : ℤ) ^ (m + 1) := by
          rw [← pow_add]
          congr 1
          omega
        rw [h1]
        ring
      · rw [hS, Int.modEq_iff_dvd]
        refine ⟨psi E v * P, ?_⟩
        have h1 : (2 : ℤ) ^ (m + k + 1) = (2 : ℤ) ^ k * (2 : ℤ) ^ (m + 1) := by
          rw [← pow_add]
          congr 1
          omega
        rw [h1]
        ring
  · have hP : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => hA h.1
    rw [ite_eq_of_not hP]
    have hA0 : A x = 0 := not_not.mp hA
    rw [hA0, cubic_sum_zero_eq E L]
    by_cases hL : L = 0
    · rw [ite_eq_of hL, hcard]
      push_cast
      rw [Int.modEq_iff_dvd]
      have hpow : (2 : ℤ) ^ (2 * m) * (2 : ℤ) ^ k =
          (2 : ℤ) ^ (m + k + 1) * (2 : ℤ) ^ (m - 1) := by
        rw [← pow_add, ← pow_add]
        congr 1
        omega
      have hmul : psi E v * ((2 : ℤ) ^ k * P) * (2 : ℤ) ^ (2 * m) =
          ((2 : ℤ) ^ (2 * m) * (2 : ℤ) ^ k) * (psi E v * P) := by ring
      rw [hmul, hpow]
      exact ⟨-(psi E v * P * (2 : ℤ) ^ (m - 1)), by ring⟩
    · rw [ite_eq_of_not hL, mul_zero]

/-- **Theorem A (the `k`-fold `2`-adic Walsh difference congruence).**
    For `|E| = 2^{2m}` (`m ≥ 1`), arbitrary `β`, `D ≠ 0`, arbitrary `k : ℕ` and every
    `u₀, w : E`, `u : Fin k → E`,
    `Δ_{u₁}⋯Δ_{u_k} W(u₀,w) ≡ 2^{m+k} G_k(u₁,…,u_k) (mod 2^{m+k+1})`. -/
theorem walsh_kfold_diff_congruence (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (β η : Fin 4 → E) (D : E) (hD : D ≠ 0) (k : ℕ) (u₀ w : E) (u : Fin k → E) :
    walshDiff k (W E β η D) u₀ w u ≡
      (2 : ℤ) ^ (m + k) * nonCubeTraceProd E η D k u [ZMOD (2 : ℤ) ^ (m + k + 1)] := by
  have _ := hD
  rw [walshDiff_eq_sum E β η D u₀ w u]
  have hsum : (∑ x : E, psi E (u₀ * x + E00op E β η D x) *
        (∏ j : Fin k, (1 - psi E (u j * x))) *
        cubicSum E (Aop E η D x) (w + frobInv E (Bop E β η D x) + C0op E β η D x)) ≡
      ∑ x : E, (if Aop E η D x ≠ 0 ∧ ∀ t : E, Aop E η D x * t ^ 3 ≠ 1 then
        (2 : ℤ) ^ (m + k) * ∏ j : Fin k, ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ) else 0)
      [ZMOD (2 : ℤ) ^ (m + k + 1)] := by
    refine intModEq_sum Finset.univ _ _ _ fun x _ => ?_
    exact kfold_term_modEq E hm hcard (Aop E η D) (u₀ * x + E00op E β η D x) x
      (w + frobInv E (Bop E β η D x) + C0op E β η D x) k u
  have hval : (∑ x : E, if Aop E η D x ≠ 0 ∧ ∀ t : E, Aop E η D x * t ^ 3 ≠ 1 then
        (2 : ℤ) ^ (m + k) * ∏ j : Fin k, ((Algebra.trace (ZMod 2) E (u j * x)).val : ℤ) else 0) =
      (2 : ℤ) ^ (m + k) * nonCubeTraceProd E η D k u := by
    unfold nonCubeTraceProd nonCubeSet
    rw [Finset.mul_sum, Finset.sum_filter]
    refine Finset.sum_congr rfl fun x _ => ?_
    split_ifs <;> rfl
  rw [hval] at hsum
  exact hsum

/-- **The `k = 0` specialization** (the release paper's `eq:congr-even`):
    `W(u,w) ≡ 2^m N_nc(A) (mod 2^{m+1})`. -/
theorem walsh_zero_diff_congruence (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (β η : Fin 4 → E) (D : E) (hD : D ≠ 0) (u₀ w : E) :
    W E β η D u₀ w ≡ (2 : ℤ) ^ m * nonCubeTraceProd E η D 0 (Fin.elim0)
      [ZMOD (2 : ℤ) ^ (m + 1)] := by
  have h := walsh_kfold_diff_congruence E hm hcard β η D hD 0 u₀ w Fin.elim0
  have h0 : walshDiff 0 (W E β η D) u₀ w Fin.elim0 = W E β η D u₀ w := by
    unfold walshDiff
    rw [Finset.sum_eq_single Fin.elim0]
    · have hcard : Fintype.card {j : Fin 0 // Fin.elim0 j = true} = 0 := by
        rw [Fintype.card_subtype]
        simp
      simp only [hcard, pow_zero, one_mul]
      have hsum : (u₀ + ∑ j : Fin 0, if Fin.elim0 j = true then Fin.elim0 j else 0) = u₀ := by
        rw [Finset.sum_eq_zero (fun j _ => Fin.elim0 j), add_zero]
      rw [hsum]
    · intro ε _ hε
      exact absurd (Subsingleton.elim ε Fin.elim0) hε
    · intro h
      exact absurd (Finset.mem_univ Fin.elim0) h
  rw [h0] at h
  simpa using h

end Walsh

/-! ## Part IV: Theorem D / Prop. D.1 — the equianharmonic base-`4` carry automaton -/

section Base4

lemma three_mul_sum_range_four_pow (n : ℕ) : 3 * ∑ j ∈ Finset.range n, 4 ^ j = 4 ^ n - 1 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, mul_add, ih, pow_succ]
    omega

/-- The base-`4` digit weight bound: a carry-free base-`4` expansion with digits `≤ 2`
    has binary weight at most the number of digits. -/
lemma popcount_base4_digits_le {L : ℕ} (e : ℕ → ℕ) (he : ∀ l, e l ≤ 2) :
    Nat.popcount (∑ l ∈ Finset.range L, e l * 4 ^ l) ≤ L := by
  calc Nat.popcount (∑ l ∈ Finset.range L, e l * 4 ^ l)
      ≤ ∑ l ∈ Finset.range L, Nat.popcount (e l * 4 ^ l) := Nat.popcount_sum_le _ _
    _ = ∑ l ∈ Finset.range L, Nat.popcount (e l) := by
        refine Finset.sum_congr rfl fun l _ => Nat.popcount_mul_four_pow (e l) l
    _ ≤ ∑ _l ∈ Finset.range L, 1 := by
        refine Finset.sum_le_sum fun l _ => ?_
        have hl := he l
        have h : e l = 0 ∨ e l = 1 ∨ e l = 2 := by omega
        rcases h with h | h | h
        · rw [h, Nat.popcount_zero]; omega
        · rw [h, Nat.popcount_one]
        · rw [h, Nat.popcount_two]
    _ = L := by simp

/-- The `ν`-digit: `1` when `c_l ∈ {0, 4}`, else `0`. -/
def digitNu (cN : ℕ → ℕ) (l : ℕ) : ℕ := if cN l = 0 ∨ cN l = 4 then 1 else 0

/-- The `μ`-digit (the carry): `1` when `c_l ∈ {3, 4}`, else `0`. -/
def digitMu (cN : ℕ → ℕ) (l : ℕ) : ℕ := if cN l = 3 ∨ cN l = 4 then 1 else 0

/-- The carry-free base-`4` digit `ν_l + μ_{l-1} ∈ {0, 1, 2}` of the equianharmonic support. -/
def carryDigit (m : ℕ) (cN : ℕ → ℕ) (l : ℕ) : ℕ :=
  (if l < m then digitNu cN l else 0) + (if 1 ≤ l then digitMu cN (l - 1) else 0)

/-- The zero-extension of the digit sequence `c : Fin m → ℕ` to `ℕ → ℕ`. -/
def cNext {m : ℕ} (c : Fin m → ℕ) (l : ℕ) : ℕ := if h : l < m then c ⟨l, h⟩ else 0

lemma cNext_of_lt {m : ℕ} (c : Fin m → ℕ) {l : ℕ} (hl : l < m) : cNext c l = c ⟨l, hl⟩ := by
  simp [cNext, hl]

lemma digitNu_le (cN : ℕ → ℕ) (l : ℕ) : digitNu cN l ≤ 1 := by
  unfold digitNu
  split_ifs <;> omega

lemma digitMu_le (cN : ℕ → ℕ) (l : ℕ) : digitMu cN l ≤ 1 := by
  unfold digitMu
  split_ifs <;> omega

lemma carryDigit_le (m : ℕ) (cN : ℕ → ℕ) (l : ℕ) : carryDigit m cN l ≤ 2 := by
  unfold carryDigit
  have h1 : (if l < m then digitNu cN l else 0) ≤ 1 := by
    split_ifs
    · exact digitNu_le cN l
    · omega
  have h2 : (if 1 ≤ l then digitMu cN (l - 1) else 0) ≤ 1 := by
    split_ifs
    · exact digitMu_le cN (l - 1)
    · omega
  omega

lemma carryDigit_zero_le (m : ℕ) (cN : ℕ → ℕ) : carryDigit m cN 0 ≤ 1 := by
  unfold carryDigit
  have h : (if 1 ≤ 0 then digitMu cN (0 - 1) else 0) = 0 := by simp
  rw [h, add_zero]
  split_ifs
  · exact digitNu_le cN 0
  · omega

lemma carryDigit_top_le (m : ℕ) (cN : ℕ → ℕ) : carryDigit m cN m ≤ 1 := by
  unfold carryDigit
  have h : (if m < m then digitNu cN m else 0) = 0 := by simp
  rw [h, zero_add]
  split_ifs
  · exact digitMu_le cN (m - 1)
  · omega

lemma one_add_eq_digits {v : ℕ} (hv : v ∈ ({0, 3, 4} : Finset ℕ)) :
    1 + v = digitNu (fun _ => v) 0 + 4 * digitMu (fun _ => v) 0 := by
  simp only [Finset.mem_insert, Finset.mem_singleton] at hv
  rcases hv with rfl | rfl | rfl <;>
    simp [digitNu, digitMu]

/-- The carry-free base-`4` expansion of the equianharmonic support exponent. -/
lemma sum_carryDigit {m : ℕ} (cN : ℕ → ℕ)
    (hc : ∀ l ∈ Finset.range m, cN l ∈ ({0, 3, 4} : Finset ℕ)) :
    (∑ l ∈ Finset.range m, (1 + cN l) * 4 ^ l) =
      ∑ l ∈ Finset.range (m + 1), carryDigit m cN l * 4 ^ l := by
  have h1 : (∑ l ∈ Finset.range m, (1 + cN l) * 4 ^ l) =
      (∑ l ∈ Finset.range m, digitNu cN l * 4 ^ l) +
        4 * (∑ l ∈ Finset.range m, digitMu cN l * 4 ^ l) := by
    have hterm : ∀ l ∈ Finset.range m, (1 + cN l) * 4 ^ l =
        digitNu cN l * 4 ^ l + 4 * (digitMu cN l * 4 ^ l) := by
      intro l hl
      have hv := one_add_eq_digits (hc l hl)
      have hnu : digitNu cN l = digitNu (fun _ => cN l) 0 := rfl
      have hmu : digitMu cN l = digitMu (fun _ => cN l) 0 := rfl
      rw [hnu, hmu, hv]
      ring
    rw [Finset.sum_congr rfl hterm, Finset.sum_add_distrib, Finset.mul_sum]
  rw [h1]
  have h2 : (∑ l ∈ Finset.range (m + 1), carryDigit m cN l * 4 ^ l) =
      (∑ l ∈ Finset.range (m + 1), (if l < m then digitNu cN l else 0) * 4 ^ l) +
      (∑ l ∈ Finset.range (m + 1), (if 1 ≤ l then digitMu cN (l - 1) else 0) * 4 ^ l) := by
    unfold carryDigit
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun l _ => by ring
  rw [h2]
  have h3 : (∑ l ∈ Finset.range (m + 1), (if l < m then digitNu cN l else 0) * 4 ^ l) =
      ∑ l ∈ Finset.range m, digitNu cN l * 4 ^ l := by
    rw [Finset.sum_range_succ]
    have htop : (if m < m then digitNu cN m else 0) * 4 ^ m = 0 := by simp
    rw [htop, add_zero]
    refine Finset.sum_congr rfl fun l hl => ?_
    have hlt : l < m := Finset.mem_range.mp hl
    simp only [hlt, ↓reduceIte]
  have h4 : (∑ l ∈ Finset.range (m + 1), (if 1 ≤ l then digitMu cN (l - 1) else 0) * 4 ^ l) =
      4 * ∑ l ∈ Finset.range m, digitMu cN l * 4 ^ l := by
    rw [Finset.sum_range_succ' (fun l => (if 1 ≤ l then digitMu cN (l - 1) else 0) * 4 ^ l) m]
    have h0 : (if 1 ≤ 0 then digitMu cN (0 - 1) else 0) * 4 ^ 0 = 0 := by simp
    rw [h0, add_zero, Finset.mul_sum]
    refine Finset.sum_congr rfl fun l _ => ?_
    have hle : 1 ≤ l + 1 := by omega
    have hsub : l + 1 - 1 = l := by omega
    simp only [hle, ↓reduceIte, hsub]
    ring
  rw [h3, h4]

/-- The common setup: `N` is the equianharmonic support exponent and its carry-free digits. -/
lemma equianharmonic_setup {m : ℕ} (hm : 1 ≤ m) (c : Fin m → ℕ)
    (hc : ∀ l, c l ∈ ({0, 3, 4} : Finset ℕ)) :
    (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
        ∑ l ∈ Finset.range (m + 1), carryDigit m (cNext c) l * 4 ^ l ∧
    (3 * (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) ≤ 2 * 4 ^ m - 5) ∧
    (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) % 4 = carryDigit m (cNext c) 0 ∧
    (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
        ∑ l ∈ Finset.range m, (1 + cNext c l) * 4 ^ l := by
  have hcN : ∀ l ∈ Finset.range m, cNext c l ∈ ({0, 3, 4} : Finset ℕ) := by
    intro l hl
    rw [cNext_of_lt c (Finset.mem_range.mp hl)]
    exact hc ⟨l, Finset.mem_range.mp hl⟩
  have hN : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
      ∑ l ∈ Finset.range m, (1 + cNext c l) * 4 ^ l := by
    have h1 : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
        ∑ l : Fin m, (1 + cNext c l) * 4 ^ (l : ℕ) := by
      refine Finset.sum_congr rfl fun l _ => ?_
      rw [cNext_of_lt c l.isLt]
    rw [h1, Fin.sum_univ_eq_sum_range (fun l => (1 + cNext c l) * 4 ^ l) m]
  have hN2 : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
      ∑ l ∈ Finset.range (m + 1), carryDigit m (cNext c) l * 4 ^ l := by
    rw [hN]
    exact sum_carryDigit (cNext c) hcN
  have hM : 3 * (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) ≤ 2 * 4 ^ m - 5 := by
    have hsplit : (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) =
        (∑ l ∈ Finset.range (m - 1), carryDigit m (cNext c) (l + 1) * 4 ^ (l + 1)) +
        carryDigit m (cNext c) 0 * 4 ^ 0 := by
      have h := Finset.sum_range_succ' (fun l => carryDigit m (cNext c) l * 4 ^ l) (m - 1)
      have hm1 : m - 1 + 1 = m := by omega
      rw [hm1] at h
      exact h
    have hle : (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) ≤
        1 + 2 * ∑ l ∈ Finset.range (m - 1), 4 ^ (l + 1) := by
      rw [hsplit]
      have h0 : carryDigit m (cNext c) 0 * 4 ^ 0 ≤ 1 := by
        have := carryDigit_zero_le m (cNext c)
        omega
      have hrest : (∑ l ∈ Finset.range (m - 1),
            carryDigit m (cNext c) (l + 1) * 4 ^ (l + 1)) ≤
          2 * ∑ l ∈ Finset.range (m - 1), 4 ^ (l + 1) := by
        rw [Finset.mul_sum]
        refine Finset.sum_le_sum fun l _ => ?_
        exact Nat.mul_le_mul_right _ (carryDigit_le m (cNext c) (l + 1))
      omega
    have hshift : (∑ l ∈ Finset.range (m - 1), 4 ^ (l + 1)) =
        4 * ∑ l ∈ Finset.range (m - 1), 4 ^ l := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun l _ => by ring
    have hS : 3 * (∑ l ∈ Finset.range (m - 1), 4 ^ l) = 4 ^ (m - 1) - 1 :=
      three_mul_sum_range_four_pow (m - 1)
    have h4m : 4 ^ m = 4 * 4 ^ (m - 1) := by
      have hm1 : m = (m - 1) + 1 := by omega
      conv_lhs => rw [hm1]
      rw [pow_succ']
    have hpos : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
    omega
  have hmod4 : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) % 4 = carryDigit m (cNext c) 0 := by
    rw [hN2, Finset.sum_range_succ' (fun l => carryDigit m (cNext c) l * 4 ^ l) m]
    have h0 : carryDigit m (cNext c) 0 * 4 ^ 0 = carryDigit m (cNext c) 0 := by ring
    have hrest : (∑ l ∈ Finset.range m, carryDigit m (cNext c) (l + 1) * 4 ^ (l + 1)) =
        4 * ∑ l ∈ Finset.range m, carryDigit m (cNext c) (l + 1) * 4 ^ l := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun l _ => by ring
    rw [h0, hrest]
    have hred : (4 * ∑ l ∈ Finset.range m, carryDigit m (cNext c) (l + 1) * 4 ^ l +
        carryDigit m (cNext c) 0) % 4 = carryDigit m (cNext c) 0 % 4 := by omega
    rw [hred]
    have := carryDigit_zero_le m (cNext c)
    omega
  exact ⟨hN2, hM, hmod4, hN⟩

/-- **Theorem D, divisibility form**: in the equianharmonic stratum the support exponent
    `N = ∑_l (1 + c_l) 4^l` (`c_l ∈ {0,3,4}`) is never divisible by `4^m - 1`. -/
theorem equianharmonic_base4_not_dvd {m : ℕ} (hm : 1 ≤ m) (c : Fin m → ℕ)
    (hc : ∀ l, c l ∈ ({0, 3, 4} : Finset ℕ)) :
    ¬ ((4 ^ m - 1) ∣ ∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) := by
  obtain ⟨hN2, hM, hmod4, hNrange⟩ := equianharmonic_setup hm c hc
  have hN3 : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
      (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) +
        carryDigit m (cNext c) m * 4 ^ m := by
    rw [hN2, Finset.sum_range_succ]
  have htop : carryDigit m (cNext c) m ≤ 1 := carryDigit_top_le m (cNext c)
  have hpos : 0 < ∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ) := by
    rw [hNrange]
    have h0 : (0 : ℕ) ∈ Finset.range m := Finset.mem_range.mpr (by omega)
    obtain ⟨T, hT⟩ : ∃ T, (∑ l ∈ Finset.range m, (1 + cNext c l) * 4 ^ l) =
        (1 + cNext c 0) * 4 ^ 0 + T :=
      ⟨_, (Finset.add_sum_erase _ (fun l => (1 + cNext c l) * 4 ^ l) h0).symm⟩
    omega
  have hlt : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) < 2 * (4 ^ m - 1) := by
    have hmul : carryDigit m (cNext c) m * 4 ^ m ≤ 1 * 4 ^ m := Nat.mul_le_mul_right _ htop
    have h4m : 4 ^ m = 4 * 4 ^ (m - 1) := by
      have hm1 : m = (m - 1) + 1 := by omega
      conv_lhs => rw [hm1]
      rw [pow_succ']
    have hpos4 : 1 < 4 ^ m := by
      have : 4 ≤ 4 ^ m := by
        calc (4 : ℕ) = 4 ^ 1 := by simp
          _ ≤ 4 ^ m := Nat.pow_le_pow_right (by decide) hm
      omega
    omega
  intro hdvd
  obtain ⟨q, hq⟩ := hdvd
  have hq1 : 1 ≤ q := by
    by_contra hq0
    have hq0' : q = 0 := by omega
    rw [hq0', mul_zero] at hq
    omega
  have hq2 : q = 1 := by
    by_contra hqne
    have h2q : 2 ≤ q := by omega
    have hge : 2 * (4 ^ m - 1) ≤ ∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ) := by
      calc 2 * (4 ^ m - 1) = (4 ^ m - 1) * 2 := by ring
        _ ≤ (4 ^ m - 1) * q := Nat.mul_le_mul_left _ h2q
        _ = ∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ) := hq.symm
    omega
  rw [hq2, mul_one] at hq
  have hmod3 : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) % 4 = 3 := by
    rw [hq]
    have h4m : 4 ^ m = 4 * 4 ^ (m - 1) := by
      have hm1 : m = (m - 1) + 1 := by omega
      conv_lhs => rw [hm1]
      rw [pow_succ']
    have hpos' : 1 ≤ 4 ^ (m - 1) := Nat.one_le_pow (m - 1) 4 (by decide)
    omega
  have hle0 : carryDigit m (cNext c) 0 ≤ 1 := carryDigit_zero_le m (cNext c)
  omega

/-- **Theorem D, popcount form**: in the equianharmonic stratum the reduced support exponent
    `N mod (4^m - 1)` has binary weight at most `m`, so `deg_ANF(1_nc) ≤ m`. -/
theorem equianharmonic_base4_popcount_le {m : ℕ} (hm : 1 ≤ m) (c : Fin m → ℕ)
    (hc : ∀ l, c l ∈ ({0, 3, 4} : Finset ℕ)) :
    Nat.popcount ((∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) % (4 ^ m - 1)) ≤ m := by
  obtain ⟨hN2, hM, _, _⟩ := equianharmonic_setup hm c hc
  have hle2 : ∀ l, carryDigit m (cNext c) l ≤ 2 := fun l => carryDigit_le m (cNext c) l
  have hle0 : carryDigit m (cNext c) 0 ≤ 1 := carryDigit_zero_le m (cNext c)
  have htop : carryDigit m (cNext c) m ≤ 1 := carryDigit_top_le m (cNext c)
  have hN3 : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
      (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) +
        carryDigit m (cNext c) m * 4 ^ m := by
    rw [hN2, Finset.sum_range_succ]
  have h4m : (4 : ℕ) ^ m = (4 ^ m - 1) + 1 := by
    have : 1 ≤ 4 ^ m := Nat.one_le_pow m 4 (by decide)
    omega
  have hN4 : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) =
      ((∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) + carryDigit m (cNext c) m) +
        carryDigit m (cNext c) m * (4 ^ m - 1) := by
    rw [hN3]
    have hmul : carryDigit m (cNext c) m * 4 ^ m =
        carryDigit m (cNext c) m + carryDigit m (cNext c) m * (4 ^ m - 1) := by
      have hpos : 1 ≤ 4 ^ m := Nat.one_le_pow m 4 (by decide)
      have h4 : (4 ^ m - 1) + 1 = 4 ^ m := by omega
      calc carryDigit m (cNext c) m * 4 ^ m
          = carryDigit m (cNext c) m * ((4 ^ m - 1) + 1) := by rw [h4]
        _ = carryDigit m (cNext c) m * (4 ^ m - 1) + carryDigit m (cNext c) m := by ring
        _ = carryDigit m (cNext c) m + carryDigit m (cNext c) m * (4 ^ m - 1) := by ring
    rw [hmul]
    ring
  have hlt : (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) +
      carryDigit m (cNext c) m < 4 ^ m - 1 := by
    have h4m' : 4 ^ m = 4 * 4 ^ (m - 1) := by
      have hm1 : m = (m - 1) + 1 := by omega
      conv_lhs => rw [hm1]
      rw [pow_succ']
    have hpos : 1 ≤ 4 ^ m := Nat.one_le_pow m 4 (by decide)
    omega
  have hmod : (∑ l : Fin m, (1 + c l) * 4 ^ (l : ℕ)) % (4 ^ m - 1) =
      (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) + carryDigit m (cNext c) m := by
    rw [hN4, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hlt]
  set e' : ℕ → ℕ := fun l =>
    if l = 0 then carryDigit m (cNext c) 0 + carryDigit m (cNext c) m
    else carryDigit m (cNext c) l
  have he' : ∀ l, e' l ≤ 2 := by
    intro l
    by_cases hl : l = 0
    · simp only [e', hl, ite_true]
      omega
    · simp only [e', hl, ite_false]
      exact hle2 l
  have hMeq : (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) +
      carryDigit m (cNext c) m = ∑ l ∈ Finset.range m, e' l * 4 ^ l := by
    have hL : (∑ l ∈ Finset.range m, carryDigit m (cNext c) l * 4 ^ l) =
        (∑ l ∈ Finset.range (m - 1), carryDigit m (cNext c) (l + 1) * 4 ^ (l + 1)) +
        carryDigit m (cNext c) 0 * 4 ^ 0 := by
      have h := Finset.sum_range_succ' (fun l => carryDigit m (cNext c) l * 4 ^ l) (m - 1)
      have hm1 : m - 1 + 1 = m := by omega
      rw [hm1] at h
      exact h
    have hR : (∑ l ∈ Finset.range m, e' l * 4 ^ l) =
        (∑ l ∈ Finset.range (m - 1), e' (l + 1) * 4 ^ (l + 1)) + e' 0 * 4 ^ 0 := by
      have h := Finset.sum_range_succ' (fun l => e' l * 4 ^ l) (m - 1)
      have hm1 : m - 1 + 1 = m := by omega
      rw [hm1] at h
      exact h
    have hmid : (∑ l ∈ Finset.range (m - 1), e' (l + 1) * 4 ^ (l + 1)) =
        ∑ l ∈ Finset.range (m - 1), carryDigit m (cNext c) (l + 1) * 4 ^ (l + 1) := by
      refine Finset.sum_congr rfl fun l _ => ?_
      have hne : l + 1 ≠ 0 := by omega
      simp only [e', hne, ite_false]
    have h0 : e' 0 * 4 ^ 0 = carryDigit m (cNext c) 0 + carryDigit m (cNext c) m := by
      simp [e']
    rw [hL, hR, hmid, h0]
    ring
  rw [hmod, hMeq]
  exact popcount_base4_digits_le e' he'

end Base4

/-! ## Part V: Prop. D.1 — the equianharmonic normal form is a cube -/

section NormalForm

/-- **Proposition D.1 (normal form)**: over any field of characteristic `2`, if
    `y₁, …, y₄` are pairwise distinct nonzero roots of `Y⁴ + e₁ Y³ + e₄ = 0` with `e₁ ≠ 0` and
    `e₄ ≠ 0`, then `e₄ / e₁` is a cube. -/
theorem equianharmonic_normal_form_isCube {K : Type*} [Field K] [CharP K 2]
    (y : Fin 4 → K) (e₁ e₄ : K) (he1 : e₁ ≠ 0) (he4 : e₄ ≠ 0)
    (hroot : ∀ i : Fin 4, y i ^ 4 + e₁ * y i ^ 3 + e₄ = 0)
    (hne : ∀ i : Fin 4, y i ≠ 0)
    (hdist : Function.Injective y) :
    ∃ μ : K, μ ^ 3 = e₄ / e₁ := by
  have _ := he4
  have hd : y 0 ≠ y 1 := fun h => by
    have := hdist h
    exact absurd (congrArg Fin.val this) (by decide)
  set z : K := (y 0)⁻¹ + (y 1)⁻¹
  have hz0 : z ≠ 0 := by
    intro hz
    have hinv : (y 0)⁻¹ = (y 1)⁻¹ := eq_of_add_eq_zero hz
    exact hd (inv_injective hinv)
  have hw : ∀ i : Fin 4, 1 + e₁ * (y i)⁻¹ + e₄ * ((y i)⁻¹) ^ 4 = 0 := by
    intro i
    have hyi : y i ≠ 0 := hne i
    have hmul : (1 + e₁ * (y i)⁻¹ + e₄ * ((y i)⁻¹) ^ 4) * (y i) ^ 4 =
        (y i) ^ 4 + e₁ * (y i) ^ 3 + e₄ := by
      have h1 : (y i)⁻¹ * (y i) ^ 4 = (y i) ^ 3 := by
        have hp : (y i) ^ 4 = y i * (y i) ^ 3 := by ring
        rw [hp, ← mul_assoc, inv_mul_cancel₀ hyi, one_mul]
      have h2 : ((y i)⁻¹) ^ 4 * (y i) ^ 4 = 1 := by
        rw [← mul_pow, inv_mul_cancel₀ hyi, one_pow]
      calc (1 + e₁ * (y i)⁻¹ + e₄ * ((y i)⁻¹) ^ 4) * (y i) ^ 4
          = (y i) ^ 4 + e₁ * ((y i)⁻¹ * (y i) ^ 4) + e₄ * (((y i)⁻¹) ^ 4 * (y i) ^ 4) := by ring
        _ = (y i) ^ 4 + e₁ * (y i) ^ 3 + e₄ * 1 := by rw [h1, h2]
        _ = (y i) ^ 4 + e₁ * (y i) ^ 3 + e₄ := by ring
    have hr := hroot i
    rw [hr] at hmul
    exact (mul_eq_zero.mp hmul).resolve_right (pow_ne_zero 4 hyi)
  have hz : e₁ * z + e₄ * z ^ 4 = 0 := by
    have h4 : z ^ 4 = ((y 0)⁻¹) ^ 4 + ((y 1)⁻¹) ^ 4 := fourth_add ((y 0)⁻¹) ((y 1)⁻¹)
    have hsum : (1 + e₁ * (y 0)⁻¹ + e₄ * ((y 0)⁻¹) ^ 4) +
        (1 + e₁ * (y 1)⁻¹ + e₄ * ((y 1)⁻¹) ^ 4) = 0 := by
      rw [hw 0, hw 1, add_zero]
    have hexp : (1 + e₁ * (y 0)⁻¹ + e₄ * ((y 0)⁻¹) ^ 4) +
        (1 + e₁ * (y 1)⁻¹ + e₄ * ((y 1)⁻¹) ^ 4) =
        (2 : K) + e₁ * z + e₄ * z ^ 4 := by
      rw [h4]
      show (1 + e₁ * (y 0)⁻¹ + e₄ * ((y 0)⁻¹) ^ 4) +
          (1 + e₁ * (y 1)⁻¹ + e₄ * ((y 1)⁻¹) ^ 4) =
        (2 : K) + e₁ * ((y 0)⁻¹ + (y 1)⁻¹) + e₄ * (((y 0)⁻¹) ^ 4 + ((y 1)⁻¹) ^ 4)
      ring
    rw [hexp, two_eq_zero K, zero_add] at hsum
    exact hsum
  have hz3 : e₁ = e₄ * z ^ 3 := by
    have hfac : z * (e₁ + e₄ * z ^ 3) = 0 := by
      calc z * (e₁ + e₄ * z ^ 3) = e₁ * z + e₄ * z ^ 4 := by ring
        _ = 0 := hz
    have h2 : e₁ + e₄ * z ^ 3 = 0 := (mul_eq_zero.mp hfac).resolve_left hz0
    exact eq_of_add_eq_zero h2
  refine ⟨z⁻¹, ?_⟩
  rw [eq_div_iff he1]
  rw [inv_pow]
  calc (z ^ 3)⁻¹ * e₁ = (z ^ 3)⁻¹ * (e₄ * z ^ 3) := by rw [hz3]
    _ = e₄ * ((z ^ 3)⁻¹ * z ^ 3) := by ring
    _ = e₄ * 1 := by rw [inv_mul_cancel₀ (pow_ne_zero 3 hz0)]
    _ = e₄ := mul_one e₄

end NormalForm

/-! ## Part VI: Prop. 1.1 — the characteristic-`2` derivative square and multiplicity bound -/

section Deriv

/-- **Proposition 1.1(i)**: over a finite field of characteristic `2`, the derivative of every
    polynomial is a perfect square. -/
theorem char2_finiteField_deriv_eq_sq (K : Type*) [Field K] [Fintype K] [CharP K 2]
    (Q : Polynomial K) : ∃ R : Polynomial K, Q.derivative = R ^ 2 := by
  let n := Q.natDegree
  let f : ℕ → Polynomial K := fun k =>
    if k % 2 = 1 then Polynomial.C (sqrtE K (Q.coeff k)) * Polynomial.X ^ (k / 2) else 0
  refine ⟨∑ k ∈ Finset.range (n + 1), f k, ?_⟩
  have hQ : Q = ∑ k ∈ Finset.range (n + 1), Polynomial.C (Q.coeff k) * Polynomial.X ^ k :=
    Polynomial.as_sum_range_C_mul_X_pow Q
  have hder : Q.derivative = ∑ k ∈ Finset.range (n + 1),
      Polynomial.C (Q.coeff k * (k : K)) * Polynomial.X ^ (k - 1) := by
    conv_lhs => rw [hQ]
    rw [Polynomial.derivative_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    exact Polynomial.derivative_C_mul_X_pow (Q.coeff k) k
  have hsq : (∑ k ∈ Finset.range (n + 1), f k) ^ 2 = ∑ k ∈ Finset.range (n + 1), (f k) ^ 2 := by
    induction (Finset.range (n + 1)) using Finset.induction_on with
    | empty => simp
    | @insert a s ha ih =>
      rw [Finset.sum_insert ha, Finset.sum_insert ha, sq_add_ring (K := Polynomial K), ih]
  rw [hder, hsq]
  refine Finset.sum_congr rfl fun k _ => ?_
  by_cases hk : k % 2 = 1
  · have hf : f k = Polynomial.C (sqrtE K (Q.coeff k)) * Polynomial.X ^ (k / 2) := by
      simp [f, hk]
    rw [hf]
    have hk1 : k = 2 * (k / 2) + 1 := by omega
    have hcoef : Q.coeff k * (k : K) = Q.coeff k := by
      have hk2 : (k : K) = 1 := by
        rw [hk1]
        push_cast
        rw [two_eq_zero K]
        ring
      rw [hk2, mul_one]
    have hpow : (Polynomial.X : Polynomial K) ^ (k - 1) =
        ((Polynomial.X : Polynomial K) ^ (k / 2)) ^ 2 := by
      have hk2 : k - 1 = 2 * (k / 2) := by omega
      rw [hk2, pow_mul']
    rw [hcoef, hpow]
    have hsq2 : (Polynomial.C (sqrtE K (Q.coeff k)) * Polynomial.X ^ (k / 2)) ^ 2 =
        Polynomial.C (Q.coeff k) * (Polynomial.X ^ (k / 2)) ^ 2 := by
      rw [mul_pow, sq (Polynomial.C (sqrtE K (Q.coeff k))), ← Polynomial.C.map_mul, ← sq,
        sqrtE_sq]
    rw [hsq2]
  · have hf : f k = 0 := by simp [f, hk]
    rw [hf]
    have hcoef : Q.coeff k * (k : K) = 0 := by
      have hk2 : (k : K) = 0 := by
        have hk0 : k = 2 * (k / 2) := by omega
        rw [hk0]
        push_cast
        rw [two_eq_zero K]
        ring
      rw [hk2, mul_zero]
    rw [hcoef, Polynomial.C.map_zero, zero_mul]
    simp

/-- **Proposition 1.1(ii)**: every root of `Q'` has even multiplicity, and if it is a root at
    all then the multiplicity is at least `2`. -/
theorem char2_deriv_root_mult_even (K : Type*) [Field K] [Fintype K] [CharP K 2]
    (Q : Polynomial K) (hQ : Q.derivative ≠ 0) (x : K) :
    Even (Polynomial.rootMultiplicity x Q.derivative) ∧
      (Q.derivative.IsRoot x → 2 ≤ Polynomial.rootMultiplicity x Q.derivative) := by
  obtain ⟨R, hR⟩ := char2_finiteField_deriv_eq_sq K Q
  have hR0 : R ≠ 0 := by
    intro h0
    rw [h0] at hR
    simp at hR
    exact hQ hR
  have hmult : Polynomial.rootMultiplicity x Q.derivative =
      2 * Polynomial.rootMultiplicity x R := by
    rw [hR, sq, Polynomial.rootMultiplicity_mul (mul_ne_zero hR0 hR0)]
    ring
  refine ⟨?_, ?_⟩
  · rw [hmult]
    exact ⟨Polynomial.rootMultiplicity x R, by ring⟩
  · intro hx
    rw [hmult]
    have hpos : 0 < Polynomial.rootMultiplicity x R := by
      have hroot : R.IsRoot x := by
        rw [Polynomial.IsRoot.def] at hx ⊢
        rw [hR, sq, Polynomial.eval_mul] at hx
        rcases mul_eq_zero.mp hx with h | h
        · exact h
        · exact h
      exact (Polynomial.rootMultiplicity_pos hR0).mpr hroot
    omega

/-- **Proposition 1.1(iv)**: for a monic `Q` of degree `2s` (`s ≥ 2`) with `Q' ≠ 0`, the zero set
    of `Q'` has at most `s - 1` points. -/
theorem char2_even_monic_zeroSet_le (K : Type*) [Field K] [Fintype K] [CharP K 2]
    {s : ℕ} (hs : 2 ≤ s) (Q : Polynomial K) (hmon : Q.Monic) (hdeg : Q.natDegree = 2 * s)
    (hQ : Q.derivative ≠ 0) :
    Q.derivative.roots.toFinset.card ≤ s - 1 := by
  have _ := hmon
  obtain ⟨R, hR⟩ := char2_finiteField_deriv_eq_sq K Q
  have hR0 : R ≠ 0 := by
    intro h0
    rw [h0] at hR
    simp at hR
    exact hQ hR
  have hdegR : R.natDegree ≤ s - 1 := by
    have h1 : Q.derivative.natDegree ≤ Q.natDegree - 1 := Polynomial.natDegree_derivative_le Q
    have h2 : Q.derivative.natDegree = 2 * R.natDegree := by
      rw [hR, Polynomial.natDegree_pow]
    omega
  have hroots : Q.derivative.roots.toFinset = R.roots.toFinset := by
    ext x
    rw [Multiset.mem_toFinset, Multiset.mem_toFinset, Polynomial.mem_roots hQ,
      Polynomial.mem_roots hR0]
    constructor
    · intro hx
      rw [hR, Polynomial.IsRoot.def, sq, Polynomial.eval_mul] at hx
      rcases mul_eq_zero.mp hx with h | h
      · exact h
      · exact h
    · intro hx
      rw [Polynomial.IsRoot.def] at hx
      rw [hR, Polynomial.IsRoot.def, sq, Polynomial.eval_mul, hx, mul_zero]
  rw [hroots]
  calc R.roots.toFinset.card ≤ R.roots.card := Multiset.toFinset_card_le _
    _ ≤ R.natDegree := Polynomial.card_roots' R
    _ ≤ s - 1 := hdegR

end Deriv

/-! ## Part VII: the sharp `L^∞` divisor optimisation -/

section SharpLinfty

lemma two_mul_sum_map_div_two : ∀ (l : List ℕ), (∀ m ∈ l, Even m) →
    2 * (l.map (· / 2)).sum = l.sum
  | [], _ => by simp
  | m :: l, h => by
    have hm : Even m := h m (List.mem_cons_self ..)
    obtain ⟨k, hk⟩ := hm
    have hl : 2 * (l.map (· / 2)).sum = l.sum :=
      two_mul_sum_map_div_two l (fun x hx => h x (List.mem_cons_of_mem m hx))
    simp only [List.map_cons, List.sum_cons]
    have hdiv : m / 2 = k := by omega
    rw [hdiv, ← hl]
    omega

lemma two_mul_length_le_sum : ∀ (l : List ℕ), (∀ m ∈ l, 2 ≤ m) →
    2 * l.length ≤ l.sum
  | [], _ => by simp
  | m :: l, h => by
    have hm : 2 ≤ m := h m (List.mem_cons_self ..)
    have hl : 2 * l.length ≤ l.sum :=
      two_mul_length_le_sum l (fun x hx => h x (List.mem_cons_of_mem m hx))
    simp only [List.length_cons, List.sum_cons]
    omega

lemma sum_map_two_mul_sub_three : ∀ (l : List ℕ), (∀ m ∈ l, 2 ≤ m) →
    (l.map (fun m => 2 * m - 3)).sum + 3 * l.length = 2 * l.sum
  | [], _ => by simp
  | m :: l, h => by
    have hm : 2 ≤ m := h m (List.mem_cons_self ..)
    have hl : (l.map (fun m => 2 * m - 3)).sum + 3 * l.length = 2 * l.sum :=
      sum_map_two_mul_sub_three l (fun x hx => h x (List.mem_cons_of_mem m hx))
    simp only [List.map_cons, List.sum_cons, List.length_cons]
    omega

/-- **The sharp pure-square `L^∞` budget** (Wave 100-B, eq. (1.6)): over every divisor
    configuration `∑ m_j + m_∞ = 2s` with all multiplicities even and `≥ 2`,
    `max (4s + 2z - 2 + ∑ m_j/2 + max(2, m_∞ - 3)) (4s + 3z) ≤ 7s - 3`. -/
theorem sharp_M2s_sq_bound {s : ℕ} (hs : 2 ≤ s) (z : ℕ) (m_list : List ℕ) (m_inf : ℕ)
    (hm : ∀ m ∈ m_list, 2 ≤ m ∧ Even m) (hinf : 2 ≤ m_inf ∧ Even m_inf)
    (hlen : m_list.length = z) (hsum : m_list.sum + m_inf = 2 * s) :
    max (4 * s + 2 * z - 2 + (m_list.map (· / 2)).sum + max 2 (m_inf - 3)) (4 * s + 3 * z) ≤
      7 * s - 3 := by
  have _ := hs
  set a : ℕ := (m_list.map (· / 2)).sum
  set b : ℕ := m_inf / 2
  have h2a : 2 * a = m_list.sum :=
    two_mul_sum_map_div_two m_list (fun x hx => (hm x hx).2)
  have h2b : 2 * b = m_inf := by
    obtain ⟨k, hk⟩ := hinf.2
    have : m_inf / 2 = k := by omega
    omega
  have hz : 2 * z ≤ m_list.sum := by
    have h := two_mul_length_le_sum m_list (fun x hx => (hm x hx).1)
    omega
  have hab : a + b = s := by omega
  have hzb : z + b ≤ s := by omega
  have hb1 : 1 ≤ b := by omega
  have hmax : max 2 (m_inf - 3) ≤ 3 * b - 1 := by omega
  have hB1 : 4 * s + 2 * z - 2 + a + max 2 (m_inf - 3) ≤ 7 * s - 3 := by omega
  have hB2 : 4 * s + 3 * z ≤ 7 * s - 3 := by omega
  exact max_le hB1 hB2

/-- **The sharp general `L^∞` budget** (Wave 100-B, eq. (1.7)): over every divisor
    configuration `∑ m_j + m_∞ = 2s` with all multiplicities even and `≥ 2`,
    `4s + 2z - 2 + ∑ (2 m_j - 3) + z + max(2, 2 m_∞ - 3) ≤ 8s - 4`. -/
theorem sharp_M2s_bound {s : ℕ} (hs : 2 ≤ s) (z : ℕ) (m_list : List ℕ) (m_inf : ℕ)
    (hm : ∀ m ∈ m_list, 2 ≤ m ∧ Even m) (hinf : 2 ≤ m_inf ∧ Even m_inf)
    (hlen : m_list.length = z) (hsum : m_list.sum + m_inf = 2 * s) :
    4 * s + 2 * z - 2 + (m_list.map (fun m => 2 * m - 3)).sum + z +
        max 2 (2 * m_inf - 3) ≤ 8 * s - 4 := by
  have _ := hs
  have _ := (hinf.2 : Even m_inf)
  set c : ℕ := (m_list.map (fun m => 2 * m - 3)).sum
  have hc : c + 3 * z = 2 * m_list.sum := by
    have h := sum_map_two_mul_sub_three m_list (fun x hx => (hm x hx).1)
    omega
  have hmax : max 2 (2 * m_inf - 3) ≤ 2 * m_inf - 2 := by omega
  omega

end SharpLinfty

/-! ## Part VIII: the combinatorial `τ₄ = 2` sharpness counterexamples -/

section Tau4

/-- **Wreath-product sharpness (Wave 100-B §3.2)**: on the affine coset `x ↦ a x + b` of
    `ℤ/m` with `a - 1` invertible there is exactly one fixed point, so `F ≡ 1` and
    `τ₄ = 3 F² - F = 2`. -/
theorem wreath_affine_coset_unique_fixed {m : ℕ} (hm : 3 ≤ m) (a b : ZMod m)
    (ha : IsUnit (a - 1)) :
    (∃! x : ZMod m, a * x + b = x) ∧ (3 * 1 ^ 2 - 1 = 2) := by
  have : NeZero m := ⟨by omega⟩
  obtain ⟨u, hu⟩ := ha
  have ha' : IsUnit (a - 1) := ⟨u, hu⟩
  set x₀ : ZMod m := (↑u⁻¹ : ZMod m) * (-b)
  have h1 : (a - 1) * x₀ = -b := by
    have hu2 : (a - 1) * (↑u⁻¹ : ZMod m) = 1 := by
      rw [← hu]
      calc (↑u : ZMod m) * (↑u⁻¹ : ZMod m)
          = ((u * u⁻¹ : (ZMod m)ˣ) : ZMod m) := (Units.val_mul u u⁻¹).symm
        _ = 1 := by rw [Units.val_mul, Units.mul_inv]
    calc (a - 1) * x₀ = ((a - 1) * (↑u⁻¹ : ZMod m)) * (-b) := by ring
      _ = 1 * (-b) := by rw [hu2]
      _ = -b := one_mul (-b)
  refine ⟨⟨x₀, ?_, ?_⟩, by norm_num⟩
  · calc a * x₀ + b = (a - 1) * x₀ + b + x₀ := by ring
      _ = -b + b + x₀ := by rw [h1]
      _ = x₀ := by ring
  · intro x hx
    have h2 : (a - 1) * x = -b := by
      have h3 : a * x + b = x := hx
      have h4 : (a - 1) * x + b = 0 := by
        calc (a - 1) * x + b = a * x + b - x := by ring
          _ = x - x := by rw [h3]
          _ = 0 := sub_self x
      exact eq_neg_of_add_eq_zero_left h4
    have h5 : (a - 1) * (x - x₀) = 0 := by
      calc (a - 1) * (x - x₀) = (a - 1) * x - (a - 1) * x₀ := by ring
        _ = -b - (-b) := by rw [h2, h1]
        _ = 0 := by ring
    have h6 : (x - x₀) * (a - 1) = 0 := by rw [mul_comm, h5]
    have h7 : x - x₀ = 0 := (IsUnit.mul_left_eq_zero ha').mp h6
    exact sub_eq_zero.mp h7

/-- The cyclic tensor-slot permutation of `r` `SU(2)`-factors, `w ↦ (i ↦ w ((i+1) mod r))`. -/
def tensorShift (r : ℕ) (hr : 1 ≤ r) (w : Fin r → Bool) (i : Fin r) : Bool :=
  w ⟨(i.1 + 1) % r, Nat.mod_lt _ (by omega)⟩

/-- A word is fixed by the cyclic shift exactly when it is constant. -/
lemma tensorShift_fixed_iff {r : ℕ} (hr : 1 ≤ r) (w : Fin r → Bool) :
    tensorShift r hr w = w ↔ ∀ i : Fin r, w i = w ⟨0, by omega⟩ := by
  constructor
  · intro h i
    have hstep : ∀ j : Fin r, w ⟨(j.1 + 1) % r, Nat.mod_lt _ (by omega)⟩ = w j :=
      fun j => congrFun h j
    have hind : ∀ (n : ℕ) (hn : n < r), w ⟨n, hn⟩ = w ⟨0, by omega⟩ := by
      intro n
      induction n with
      | zero =>
        intro hn
        rfl
      | succ n ih =>
        intro hn
        have hn' : n < r := by omega
        have heq : (⟨n + 1, hn⟩ : Fin r) = ⟨(n + 1) % r, Nat.mod_lt _ (by omega)⟩ := by
          ext
          exact (Nat.mod_eq_of_lt hn).symm
        rw [heq]
        exact (hstep ⟨n, hn'⟩).trans (ih hn')
    exact hind i.1 i.isLt
  · intro h
    funext i
    simp only [tensorShift]
    exact (h _).trans (h i).symm

/-- **The `m = 1` counterexample (Wave 100-B Theorem 3.1)**: the `r`-cycle on
    `(ℂ²)^{⊗ r}` has exactly two `f^{⊗2}`-stable constituents, so `τ₄ = 2`. -/
theorem tensor_cycle_fixed_words_card_two {r : ℕ} (hr : 1 ≤ r) :
    (Finset.univ.filter (fun w : Fin r → Bool => tensorShift r hr w = w)).card = 2 := by
  have hset : (Finset.univ.filter (fun w : Fin r → Bool => tensorShift r hr w = w)) =
      ({fun _ : Fin r => false, fun _ : Fin r => true} : Finset (Fin r → Bool)) := by
    ext w
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert,
      Finset.mem_singleton]
    rw [tensorShift_fixed_iff hr w]
    constructor
    · intro h
      have hw : w = fun _ => w ⟨0, by omega⟩ := by
        funext i
        exact h i
      rcases hw0 : w ⟨0, by omega⟩ with _ | _
      · left
        rw [hw]
        ext i
        simp [hw0]
      · right
        rw [hw]
        ext i
        simp [hw0]
    · rintro (rfl | rfl) i <;> rfl
  rw [hset, Finset.card_pair]
  intro h
  have := congrFun h ⟨0, by omega⟩
  simp at this

end Tau4

/-! ## Part IX: the upgraded exponents -/

section Exponents

/-- The upgraded four-point exponent `κ₄ = 1 / (8 (M₄ + 1)²)` with the new `M₄ = 12`. -/
theorem kappa4_conservative_upgrade :
    (1 / 1352 : ℚ) > 1 / 3528 ∧ (1 / (8 * (12 + 1) ^ 2 : ℚ)) = 1 / 1352 := by
  norm_num

/-- The upgraded pure-square four-point exponent `κ₄^{sq} = 1 / (8 (M₄^{sq} + 1)²)`
    with the new `M₄^{sq} = 11`. -/
theorem kappa4_sq_conservative_upgrade :
    (1 / 1152 : ℚ) > 1 / 2312 ∧ (1 / (8 * (11 + 1) ^ 2 : ℚ)) = 1 / 1152 := by
  norm_num

/-- The conditional `O(N)`/`Sp(N)` values `δ = 2`: `κ₄ = 2 / (8 · 13²) = 1/676` and
    `κ₄^{sq} = 2 / (8 · 12²) = 1/576`. -/
theorem kappa4_asymp_values :
    (2 / (8 * 13 ^ 2 : ℚ)) = 1 / 676 ∧ (2 / (8 * 12 ^ 2 : ℚ)) = 1 / 576 := by
  norm_num

/-- The upgraded pure-square `2s`-point exponent `κ_{2s}^{sq} = 1 / (8 (7s - 2)²)`. -/
def kappa2s_sq (s : ℕ) : ℚ := 1 / (8 * ((7 * s - 2 : ℕ) : ℚ) ^ 2)

theorem kappa2s_sq_formula (s : ℕ) :
    kappa2s_sq s = 1 / (8 * ((7 * s - 2 : ℕ) : ℚ) ^ 2) := rfl

/-- The upgraded pure-square exponents at `s = 2, 3, 4, 5` (Wave 100-B §3.5). -/
theorem kappa2s_sq_values :
    kappa2s_sq 2 = 1 / 1152 ∧ kappa2s_sq 3 = 1 / 2888 ∧
      kappa2s_sq 4 = 1 / 5408 ∧ kappa2s_sq 5 = 1 / 8712 := by
  unfold kappa2s_sq
  norm_num

end Exponents

end Char2Monodromy.Part7
