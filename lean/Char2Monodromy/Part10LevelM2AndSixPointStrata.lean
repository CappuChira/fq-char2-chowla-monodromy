import Mathlib.FieldTheory.Finite.Trace
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.FieldTheory.Perfect
import Mathlib.RingTheory.IntegralDomain
import Mathlib.RingTheory.Finiteness.Basic
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.LinearAlgebra.Dual.Lemmas
import Mathlib.Data.Int.ModEq
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.CharP.Lemmas
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Card
import Mathlib.Algebra.Polynomial.Basic
import Mathlib.Algebra.Polynomial.Coeff
import Mathlib.Algebra.Polynomial.Div
import Mathlib.Algebra.Polynomial.FieldDivision
import Mathlib.Algebra.Polynomial.RingDivision
import Mathlib.RingTheory.Coprime.Basic
import Mathlib.RingTheory.PrincipalIdealDomain
import Mathlib.Algebra.Polynomial.Eval.Defs
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Data.ZMod.Basic

/-!
# Char2Monodromy.Part10LevelM2AndSixPointStrata

The level-`(m+2)` Walsh bit calculus (with the quadratic correction `Q(u)`), its polar form,
the exact `|E|/2` non-integrality density bound, the `J₆ = 0` shift identities and the
parallelogram/shift-coprimality criterion, and the `2s = 6` power-sum substitution formulas.

Standalone Lean module: it imports only `Mathlib.*` modules and contains no unproved placeholders,
no compiler-trusting evaluation and no user-introduced assumptions.

## Part 0 -- characteristic-`2` and `ℤ/2` helpers
## Part I -- the base-`2` bit calculus `bitAt`
## Part II -- Theorem B: the non-cube indicator as a cubic-character sum
## Part III -- the level-`(m+2)` bit identity and its affine congruence
## Part IV -- the polar form of `Q`, linearity criterion and the `G₂` bridge
## Part V -- the `|E|/2` non-integrality density bound
## Part VI -- Theorem E: the `J₆ = 0` shift identities
## Part VII -- Theorem E: parallelogram-free ⟺ shift coprimality
## Part VIII -- Theorem F: the six-point power-sum substitution formulas
## Part IX -- Corollary F.1: the `𝔽₄ˣ`-symmetry vanishing of `S₀`
-/

set_option pp.unicode.fun true
set_option autoImplicit false
set_option relaxedAutoImplicit false

open Finset

namespace Char2Monodromy.Part10

open Classical

/-! ## Part 0: characteristic-`2` and `ℤ/2` helpers -/

section Char2

lemma two_eq_zero (K : Type*) [Field K] [CharP K 2] : (2 : K) = 0 := CharP.cast_eq_zero K 2

lemma add_self_eq_zero {K : Type*} [Field K] [CharP K 2] (a : K) : a + a = 0 := by
  have h : a + a = (2 : K) * a := by ring
  rw [h, two_eq_zero K, zero_mul]

lemma neg_eq_self {K : Type*} [Field K] [CharP K 2] (a : K) : -a = a := by
  have h : -a + a = 0 := neg_add_cancel a
  have h2 : a + a = 0 := add_self_eq_zero a
  calc -a = -a + 0 := (add_zero _).symm
    _ = -a + (a + a) := by rw [h2]
    _ = (-a + a) + a := (add_assoc _ _ _).symm
    _ = 0 + a := by rw [h]
    _ = a := zero_add a

lemma eq_of_add_eq_zero {K : Type*} [Field K] [CharP K 2] {a b : K} (h : a + b = 0) : a = b := by
  calc a = a + 0 := (add_zero a).symm
    _ = a + (b + b) := by rw [add_self_eq_zero b]
    _ = (a + b) + b := (add_assoc a b b).symm
    _ = 0 + b := by rw [h]
    _ = b := zero_add b

lemma zmod2_cases (z : ZMod 2) : z = 0 ∨ z = 1 := by
  have h : z.val = 0 ∨ z.val = 1 := by
    have := ZMod.val_lt z
    omega
  rcases h with h | h
  · left; rw [← ZMod.natCast_zmod_val z, h]; simp
  · right; rw [← ZMod.natCast_zmod_val z, h]; simp

lemma zmod2_neg (z : ZMod 2) : -z = z := by
  rcases zmod2_cases z with h | h <;> simp [h]

lemma zmod2_add_self (z : ZMod 2) : z + z = 0 := by
  rcases zmod2_cases z with h | h
  · simp [h]
  · simp [h]; decide

lemma zmod2_ite_eq (z : ZMod 2) : (if z = 1 then (1 : ZMod 2) else 0) = z := by
  rcases zmod2_cases z with h | h
  · simp [h]
  · simp [h]

/-- The `𝔽₂`-valued trace `Tr_{E/𝔽₂}`. -/
noncomputable def trE (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (a : E) : ZMod 2 :=
  Algebra.trace (ZMod 2) E a

lemma trE_add (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] (a b : E) :
    trE E (a + b) = trE E a + trE E b :=
  map_add _ a b

lemma trE_zero (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] :
    trE E 0 = 0 :=
  map_zero _

lemma trE_smul (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] (c : ZMod 2)
    (a : E) : trE E (c • a) = c * trE E a :=
  map_smul _ c a

lemma trE_sum {ι : Type*} (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (s : Finset ι) (f : ι → E) :
    trE E (∑ i ∈ s, f i) = ∑ i ∈ s, trE E (f i) :=
  map_sum _ f s

/-- The trace pairing `u ↦ Tr_{E/𝔽₂}(u · L)` is `𝔽₂`-linear. -/
lemma trE_mul_add (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (u a b : E) : trE E (u * (a + b)) = trE E (u * a) + trE E (u * b) := by
  rw [mul_add, trE_add]

end Char2

/-! ## Part I: the base-`2` bit calculus `bitAt` -/

section BitAt

/-- The base-`2` bit of weight `2 ^ k` of an integer, valued in `ℤ/2`. -/
def bitAt (k : ℕ) (n : ℤ) : ZMod 2 := ((n / (2 : ℤ) ^ k : ℤ) : ZMod 2)

lemma bitAt_zero (n : ℤ) : bitAt 0 n = (n : ZMod 2) := by
  unfold bitAt
  simp

lemma bitAt_zero_right (k : ℕ) : bitAt k 0 = 0 := by
  unfold bitAt
  simp

lemma bitAt_add_two_pow_mul (k : ℕ) (a b : ℤ) :
    bitAt k (a + (2 : ℤ) ^ k * b) = bitAt k a + bitAt 0 b := by
  unfold bitAt
  have hdvd : (2 : ℤ) ^ k ∣ (2 : ℤ) ^ k * b := dvd_mul_right _ _
  rw [Int.add_ediv_of_dvd_right hdvd,
    Int.mul_ediv_cancel_left b (pow_ne_zero k (by norm_num))]
  rw [Int.cast_add]
  simp

/-- `2 ^ k · z / 2 ^ (k + 1) = z / 2`. -/
lemma ediv_two_pow_mul (k : ℕ) (z : ℤ) : (2 : ℤ) ^ k * z / (2 : ℤ) ^ (k + 1) = z / 2 := by
  have h2k : (2 : ℤ) ^ (k + 1) = (2 : ℤ) ^ k * 2 := by ring
  have hpos : 0 < (2 : ℤ) ^ k := by positivity
  rw [h2k]
  have hdecomp : (2 : ℤ) ^ k * z = ((2 : ℤ) ^ k * 2) * (z / 2) + (2 : ℤ) ^ k * (z % 2) := by
    calc (2 : ℤ) ^ k * z = (2 : ℤ) ^ k * (z / 2 * 2 + z % 2) := by
          rw [Int.ediv_mul_add_emod z 2]
      _ = ((2 : ℤ) ^ k * 2) * (z / 2) + (2 : ℤ) ^ k * (z % 2) := by ring
  rw [hdecomp, Int.add_ediv_of_dvd_left (dvd_mul_right _ _),
    Int.mul_ediv_cancel_left (z / 2) (by positivity)]
  have hrem : (2 : ℤ) ^ k * (z % 2) / ((2 : ℤ) ^ k * 2) = 0 := by
    apply Int.ediv_eq_zero_of_lt
    · have h0 : 0 ≤ z % 2 := Int.emod_nonneg z (by norm_num)
      positivity
    · have h1 : z % 2 < 2 := Int.emod_lt_of_pos z (by norm_num)
      exact mul_lt_mul_of_pos_left h1 hpos
  rw [hrem, add_zero]

lemma bitAt_succ_mul_two_pow (k : ℕ) (z : ℤ) : bitAt (k + 1) ((2 : ℤ) ^ k * z) = bitAt 1 z := by
  unfold bitAt
  rw [ediv_two_pow_mul]
  have h : (2 : ℤ) ^ 1 = 2 := by norm_num
  rw [h]

lemma bitAt_one_two_mul (n : ℤ) : bitAt 1 (2 * n) = bitAt 0 n := by
  unfold bitAt
  have h : (2 : ℤ) ^ 1 = 2 := by norm_num
  rw [h, Int.mul_ediv_cancel_left n (by norm_num)]
  simp

lemma bitAt_zero_add (a b : ℤ) : bitAt 0 (a + b) = bitAt 0 a + bitAt 0 b := by
  rw [bitAt_zero, bitAt_zero, bitAt_zero, Int.cast_add]

lemma bitAt_zero_neg (a : ℤ) : bitAt 0 (-a) = bitAt 0 a := by
  rw [bitAt_zero, bitAt_zero, Int.cast_neg, zmod2_neg]

lemma bitAt_zero_two_mul (a : ℤ) : bitAt 0 (2 * a) = 0 := by
  rw [bitAt_zero, Int.cast_mul]
  have h2 : ((2 : ℤ) : ZMod 2) = 0 := by decide
  rw [h2, zero_mul]

lemma bitAt_of_dvd_two_pow {k : ℕ} {n : ℤ} (h : (2 : ℤ) ^ (k + 1) ∣ n) : bitAt k n = 0 := by
  obtain ⟨j, hj⟩ := h
  have h1 : n = 0 + (2 : ℤ) ^ k * (2 * j) := by rw [hj]; ring
  rw [h1, bitAt_add_two_pow_mul, bitAt_zero_right, bitAt_zero_two_mul, add_zero]

end BitAt

/-! ## Part II: Theorem B -- the non-cube indicator as a cubic-character sum -/

section NonCube

/-- `x` is a cube in the monoid `E`. -/
def IsCube {E : Type*} [Monoid E] (x : E) : Prop := ∃ y : E, y ^ 3 = x

lemma three_mul_sum_range_four_pow (n : ℕ) : 3 * ∑ j ∈ Finset.range n, 4 ^ j = 4 ^ n - 1 := by
  induction n with
  | zero => simp
  | succ n ih => rw [Finset.sum_range_succ, mul_add, ih, pow_succ]; omega

lemma three_dvd_four_pow_sub_one (m : ℕ) : 3 ∣ 4 ^ m - 1 :=
  ⟨∑ j ∈ Finset.range m, 4 ^ j, (three_mul_sum_range_four_pow m).symm⟩

/-- For `x ≠ 0` in a field of order `4 ^ m`, `x` is a cube iff `x ^ ((4 ^ m - 1) / 3) = 1`. -/
lemma isCube_iff_pow_eq_one {E : Type*} [Field E] [Fintype E] [DecidableEq E] {m : ℕ}
    (hm : 1 ≤ m) (hcard : Fintype.card E = 4 ^ m) {x : E} (hx : x ≠ 0) :
    IsCube x ↔ x ^ ((4 ^ m - 1) / 3) = 1 := by
  set e3 := (4 ^ m - 1) / 3
  have hdvd : 3 ∣ 4 ^ m - 1 := three_dvd_four_pow_sub_one m
  have h3 : 3 * e3 = 4 ^ m - 1 := Nat.mul_div_cancel' hdvd
  have h4 : 4 ≤ 4 ^ m := Nat.pow_le_pow_right (n := 4) (by norm_num) hm
  have he3 : 0 < e3 := by omega
  constructor
  · rintro ⟨y, rfl⟩
    have hy : y ≠ 0 := by
      intro h0
      rw [h0] at hx
      simp at hx
    rw [← pow_mul, h3, ← hcard]
    exact FiniteField.pow_card_sub_one_eq_one y hy
  · intro h1
    obtain ⟨g, hg⟩ := IsCyclic.exists_monoid_generator (α := Eˣ)
    have hg' : ∀ z : Eˣ, z ∈ Subgroup.zpowers g := by
      intro z
      obtain ⟨k, hk⟩ := hg z
      dsimp only at hk
      exact ⟨(k : ℤ), by dsimp only; rw [zpow_natCast]; exact hk⟩
    let u : Eˣ := Units.mk0 x hx
    obtain ⟨n, hn⟩ := hg u
    dsimp only at hn
    have hxn : x = (g : E) ^ n := by
      have hval : ((g ^ n : Eˣ) : E) = (u : E) := congrArg Units.val hn
      rw [Units.val_pow_eq_pow_val] at hval
      exact hval.symm
    have hord : orderOf g = Fintype.card Eˣ := by
      rw [orderOf_eq_card_of_forall_mem_zpowers hg', Nat.card_eq_fintype_card]
    have hcardu : Fintype.card Eˣ = 4 ^ m - 1 := by rw [Fintype.card_units, hcard]
    have hpow : g ^ (n * e3) = 1 := by
      have h2 : (g ^ (n * e3) : Eˣ) = u ^ e3 := by rw [pow_mul, hn]
      have h3' : u ^ e3 = 1 := by
        ext
        simp [u, h1]
      rw [h2, h3']
    have hdvd' : 3 * e3 ∣ n * e3 := by
      have h0 : orderOf g ∣ n * e3 := orderOf_dvd_of_pow_eq_one hpow
      rw [hord, hcardu, ← h3] at h0
      exact h0
    have h3n : 3 ∣ n := Nat.dvd_of_mul_dvd_mul_right he3 hdvd'
    obtain ⟨k, hk⟩ := h3n
    refine ⟨(g : E) ^ k, ?_⟩
    rw [hxn, ← pow_mul]
    congr 1
    rw [mul_comm]
    exact hk.symm

/-- **Theorem B (`noncube_indicator_eq_chi_sum`)**: over a field `E` of characteristic `2` and
    order `q = 4 ^ m` (`m ≥ 1`), with `E3 = (q - 1) / 3`, the non-cube indicator of `x` equals
    `x ^ E3 + x ^ (2 · E3)`. -/
theorem noncube_indicator_eq_chi_sum
    {E : Type*} [Field E] [Fintype E] [CharP E 2] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 4 ^ m) (x : E) :
    (if x ≠ 0 ∧ ¬ IsCube x then (1 : E) else 0) =
      x ^ ((4 ^ m - 1) / 3) + x ^ (2 * ((4 ^ m - 1) / 3)) := by
  set e3 := (4 ^ m - 1) / 3
  have hdvd : 3 ∣ 4 ^ m - 1 := three_dvd_four_pow_sub_one m
  have h3 : 3 * e3 = 4 ^ m - 1 := Nat.mul_div_cancel' hdvd
  have h4 : 4 ≤ 4 ^ m := Nat.pow_le_pow_right (n := 4) (by norm_num) hm
  have he3 : 0 < e3 := by omega
  by_cases hx : x = 0
  · subst hx
    simp
    rw [zero_pow (by omega : e3 ≠ 0), zero_pow (by omega : 2 * e3 ≠ 0), add_zero]
  · set c := x ^ e3
    have hc3 : c ^ 3 = 1 := by
      dsimp only [c]
      rw [← pow_mul, mul_comm e3 3, h3, ← hcard]
      exact FiniteField.pow_card_sub_one_eq_one x hx
    have hc0 : c ≠ 0 := by
      intro h0
      rw [h0] at hc3
      norm_num at hc3
    have hx2 : x ^ (2 * e3) = c ^ 2 := by
      dsimp only [c]
      rw [← pow_mul, mul_comm]
    have hcube : IsCube x ↔ c = 1 := isCube_iff_pow_eq_one hm hcard hx
    rw [hx2]
    by_cases hc1 : c = 1
    · have hcb : IsCube x := hcube.mpr hc1
      have hite : (if x ≠ 0 ∧ ¬ IsCube x then (1 : E) else 0) = 0 := by simp [hx, hcb]
      rw [hite, hc1]
      have h11 : (1 : E) + 1 ^ 2 = 0 := by rw [one_pow, add_self_eq_zero]
      exact h11.symm
    · have hcb : ¬ IsCube x := fun h => hc1 (hcube.mp h)
      have hite : (if x ≠ 0 ∧ ¬ IsCube x then (1 : E) else 0) = 1 := by simp [hx, hcb]
      rw [hite]
      have hfac : (c - 1) * (c ^ 2 + c + 1) = 0 := by
        calc (c - 1) * (c ^ 2 + c + 1) = c ^ 3 - 1 := by ring
          _ = 0 := by rw [hc3]; ring
      have hq : c ^ 2 + c + 1 = 0 := by
        rcases mul_eq_zero.mp hfac with h | h
        · exact absurd (sub_eq_zero.mp h) hc1
        · exact h
      have h1 : c + c ^ 2 = 1 := by
        have h2 : c ^ 2 + c = -1 := by linear_combination hq
        rw [add_comm, h2, neg_eq_self]
      exact h1.symm

end NonCube


/-! ## Part III: the level-`(m+2)` bit identity and its affine congruence -/

section LevelM2

variable {E : Type*} [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]

/-- `N_int(u) = #{x ∈ U : Tr_{E/𝔽₂}(u x) = 1}`. -/
noncomputable def Nint (U : Finset E) (u : E) : ℕ :=
  (U.filter (fun x => trE E (u * x) = 1)).card

/-- The quadratic form `Q(u) = bit_1(N_int(u))`. -/
noncomputable def Qform (U : Finset E) (u : E) : ZMod 2 := bitAt 1 (Nint U u : ℤ)

/-- `M_w(u) = #{x ∈ U_nc : Tr(u x) = 1 ∧ G_w(x) = -1}`. -/
noncomputable def Mnc (U : Finset E) (G : E → ℤ) (u : E) : ℕ :=
  (U.filter (fun x => trE E (u * x) = 1 ∧ G x = -1)).card

/-- `K''_w(u) = ∑_{x ∈ U_cube, Tr(u x) = 1, active} G_w(x) / 2`. -/
noncomputable def Kcube (Uc : Finset E) (G : E → ℤ) (act : E → Prop) [DecidablePred act]
    (u : E) : ℤ :=
  ∑ x ∈ Uc, if trE E (u * x) = 1 ∧ act x then G x / 2 else 0

/-- The truncated weight `T_w(u) = ∑_{x ∈ U ⊔ U_c, Tr(u x) = 1} G_w(x)`. -/
noncomputable def Tw (U Uc : Finset E) (G : E → ℤ) (u : E) : ℤ :=
  (∑ x ∈ U, if trE E (u * x) = 1 then G x else 0) +
    (∑ x ∈ Uc, if trE E (u * x) = 1 then G x else 0)

/-- The vector `L_w = ∑_{x ∈ U_nc} s_x(w) x + ∑_{x ∈ U_cube, active} x`. -/
noncomputable def Lw (U Uc : Finset E) (G : E → ℤ) (act : E → Prop) [DecidablePred act] : E :=
  (∑ x ∈ U, if G x = -1 then x else 0) + (∑ x ∈ Uc, if act x then x else 0)

/-- The `ℤ`-valued lift of a `ℤ/2` element. -/
def zval (z : ZMod 2) : ℤ := (z.val : ℤ)

lemma natCast_card_filter {ι : Type*} (s : Finset ι) (P : ι → Prop) [DecidablePred P] :
    (((s.filter P).card : ℕ) : ZMod 2) = ∑ x ∈ s, if P x then (1 : ZMod 2) else 0 := by
  have h1 : (((s.filter P).card : ℕ) : ZMod 2) = ∑ _x ∈ s.filter P, (1 : ZMod 2) := by
    rw [Finset.card_eq_sum_ones, Nat.cast_sum]
    simp
  rw [h1, Finset.sum_filter]

lemma sum_ite_card {ι : Type*} (s : Finset ι) (P : ι → Prop) [DecidablePred P] :
    (∑ x ∈ s, if P x then (1 : ℤ) else 0) = ((s.filter P).card : ℤ) := by
  rw [← Finset.sum_filter, Finset.card_eq_sum_ones, Nat.cast_sum]
  simp

lemma natCast_nint (U : Finset E) (u : E) :
    ((Nint U u : ℕ) : ZMod 2) = trE E (u * ∑ x ∈ U, x) := by
  unfold Nint
  rw [natCast_card_filter]
  have h1 : (∑ x ∈ U, if trE E (u * x) = 1 then (1 : ZMod 2) else 0) =
      ∑ x ∈ U, trE E (u * x) :=
    Finset.sum_congr rfl fun x _ => zmod2_ite_eq (trE E (u * x))
  rw [h1, Finset.mul_sum, trE_sum]

lemma natCast_mnc (U : Finset E) (G : E → ℤ) (u : E) :
    ((Mnc U G u : ℕ) : ZMod 2) = trE E (u * ∑ x ∈ U, if G x = -1 then x else 0) := by
  unfold Mnc
  rw [natCast_card_filter]
  have h1 : (∑ x ∈ U, if trE E (u * x) = 1 ∧ G x = -1 then (1 : ZMod 2) else 0) =
      ∑ x ∈ U, (if G x = -1 then trE E (u * x) else 0) := by
    refine Finset.sum_congr rfl fun x _ => ?_
    by_cases hg : G x = -1
    · simp only [hg, and_true, ite_true]
      exact zmod2_ite_eq (trE E (u * x))
    · simp only [hg, and_false, ite_false, ite_false]
  rw [h1, Finset.mul_sum, trE_sum]
  refine Finset.sum_congr rfl fun x _ => ?_
  by_cases hg : G x = -1 <;> simp [hg, trE_zero]

lemma bitAt_zero_sum {ι : Type*} (s : Finset ι) (f : ι → ℤ) :
    bitAt 0 (∑ i ∈ s, f i) = ∑ i ∈ s, bitAt 0 (f i) := by
  rw [bitAt_zero, Int.cast_sum]
  exact Finset.sum_congr rfl fun i _ => (bitAt_zero (f i)).symm

lemma bitAt_zero_kcube (Uc : Finset E) (G : E → ℤ) (act : E → Prop) [DecidablePred act]
    (hGc : ∀ x ∈ Uc, (G x = 0 ∧ ¬ act x) ∨ (act x ∧ (G x = 2 ∨ G x = -2))) (u : E) :
    bitAt 0 (Kcube Uc G act u) = trE E (u * ∑ x ∈ Uc, if act x then x else 0) := by
  unfold Kcube
  rw [bitAt_zero_sum]
  have h1 : (∑ x ∈ Uc, bitAt 0 (if trE E (u * x) = 1 ∧ act x then G x / 2 else 0)) =
      ∑ x ∈ Uc, (if act x then trE E (u * x) else 0) := by
    refine Finset.sum_congr rfl fun x hx => ?_
    rw [apply_ite (bitAt 0)]
    have hG : bitAt 0 (G x / 2) = if act x then (1 : ZMod 2) else 0 := by
      rcases hGc x hx with ⟨h0, hna⟩ | ⟨ha, h2⟩
      · simp [h0, hna, bitAt_zero_right]
      · rcases h2 with h2 | h2
        · rw [h2, bitAt_zero]; simp [ha]
        · rw [h2, bitAt_zero]; simp [ha]
    rw [hG]
    by_cases ha : act x
    · simp only [ha, ite_true, and_true, bitAt_zero_right]
      exact zmod2_ite_eq (trE E (u * x))
    · simp only [ha, ite_false, and_false, ite_false, bitAt_zero_right]
  rw [h1, Finset.mul_sum, trE_sum]
  refine Finset.sum_congr rfl fun x _ => ?_
  by_cases ha : act x <;> simp [ha, trE_zero]

/-- The decomposition `T_w(u) = N_int(u) - 2 M_w(u) + 2 K''_w(u)`. -/
lemma tw_eq (U Uc : Finset E) (G : E → ℤ) (act : E → Prop) [DecidablePred act]
    (hG : ∀ x ∈ U, G x = 1 ∨ G x = -1)
    (hGc : ∀ x ∈ Uc, (G x = 0 ∧ ¬ act x) ∨ (act x ∧ (G x = 2 ∨ G x = -2))) (u : E) :
    Tw U Uc G u = (Nint U u : ℤ) - 2 * (Mnc U G u : ℤ) + 2 * Kcube Uc G act u := by
  unfold Tw
  have hU : (∑ x ∈ U, if trE E (u * x) = 1 then G x else 0) =
      (Nint U u : ℤ) - 2 * (Mnc U G u : ℤ) := by
    have h1 : (∑ x ∈ U, if trE E (u * x) = 1 then G x else 0) =
        ∑ x ∈ U, ((if trE E (u * x) = 1 then (1 : ℤ) else 0) -
          2 * (if trE E (u * x) = 1 ∧ G x = -1 then (1 : ℤ) else 0)) := by
      refine Finset.sum_congr rfl fun x hx => ?_
      by_cases ht : trE E (u * x) = 1
      · simp only [ht, ite_true]
        rcases hG x hx with h | h <;> simp [h]
      · simp [ht]
    rw [h1, Finset.sum_sub_distrib, ← Finset.mul_sum, sum_ite_card, sum_ite_card]
    rfl
  have hC : (∑ x ∈ Uc, if trE E (u * x) = 1 then G x else 0) = 2 * Kcube Uc G act u := by
    unfold Kcube
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun x hx => ?_
    by_cases ht : trE E (u * x) = 1
    · simp only [ht, ite_true]
      rcases hGc x hx with ⟨h0, hna⟩ | ⟨ha, h2⟩
      · simp [h0, hna]
      · rcases h2 with h2 | h2 <;> simp [ha, h2]
    · simp [ht]
  rw [hU, hC]

lemma bitAt_zero_level (U Uc : Finset E) (G : E → ℤ) (act : E → Prop) [DecidablePred act]
    (hGc : ∀ x ∈ Uc, (G x = 0 ∧ ¬ act x) ∨ (act x ∧ (G x = 2 ∨ G x = -2))) (u : E) :
    bitAt 0 ((Nint U u : ℤ) / 2 - (Mnc U G u : ℤ) + Kcube Uc G act u) =
      Qform U u + trE E (u * Lw U Uc G act) := by
  rw [sub_eq_add_neg, bitAt_zero_add, bitAt_zero_add, bitAt_zero_neg]
  have hq : bitAt 0 ((Nint U u : ℤ) / 2) = Qform U u := by
    unfold Qform bitAt
    have h : (2 : ℤ) ^ 1 = 2 := by norm_num
    rw [h, pow_zero, Int.ediv_one]
  have hm : bitAt 0 (Mnc U G u : ℤ) = trE E (u * ∑ x ∈ U, if G x = -1 then x else 0) := by
    rw [bitAt_zero]
    exact natCast_mnc U G u
  have hk : bitAt 0 (Kcube Uc G act u) =
      trE E (u * ∑ x ∈ Uc, if act x then x else 0) := bitAt_zero_kcube Uc G act hGc u
  rw [hq, hm, hk]
  unfold Lw
  rw [trE_mul_add, add_assoc]

/-- **Theorem A (`walsh_level_m2_bit`)**: the exact level-`(m+2)` bit identity
    `bit_{m+2} W(u,w) = c_2(w) + Q(u) + Tr_{E/𝔽₂}(u L_w)`. -/
theorem walsh_level_m2_bit
    (U Uc : Finset E) (G : E → ℤ) (act : E → Prop) [DecidablePred act]
    (hG : ∀ x ∈ U, G x = 1 ∨ G x = -1)
    (hGc : ∀ x ∈ Uc, (G x = 0 ∧ ¬ act x) ∨ (act x ∧ (G x = 2 ∨ G x = -2)))
    (W0 : ℤ) (W : E → ℤ) (m : ℕ)
    (hW : ∀ u : E, W u = W0 - (2 : ℤ) ^ (m + 1) * Tw U Uc G u)
    (hNeven : ∀ u : E, 2 ∣ (Nint U u : ℤ)) (u : E) :
    bitAt (m + 2) (W u) = bitAt (m + 2) W0 + Qform U u + trE E (u * Lw U Uc G act) := by
  set z := (Nint U u : ℤ) / 2 - (Mnc U G u : ℤ) + Kcube Uc G act u
  have hN : (Nint U u : ℤ) = 2 * ((Nint U u : ℤ) / 2) := by
    obtain ⟨j, hj⟩ := hNeven u
    rw [hj, Int.mul_ediv_cancel_left j (by norm_num)]
  have htw : Tw U Uc G u = 2 * z := by
    rw [tw_eq U Uc G act hG hGc u, hN]
    dsimp only [z]
    ring
  have hW' : W u = W0 + (2 : ℤ) ^ (m + 2) * (-z) := by
    rw [hW u, htw]
    ring
  rw [hW', bitAt_add_two_pow_mul, bitAt_zero_neg]
  dsimp only [z]
  rw [bitAt_zero_level U Uc G act hGc u, add_assoc]

lemma zval_bitAt_zero (n : ℤ) : zval (bitAt 0 n) = n % 2 := by
  rw [bitAt_zero]
  unfold zval
  rw [ZMod.val_intCast n]
  norm_num

lemma modEq_zval_bitAt_zero (n : ℤ) : n ≡ zval (bitAt 0 n) [ZMOD 2] := by
  rw [zval_bitAt_zero]
  refine Int.modEq_iff_dvd.mpr ⟨-(n / 2), ?_⟩
  linear_combination Int.ediv_mul_add_emod n 2

/-- **Corollary A.1 (`walsh_level_m2_affine`)**: the equivalent congruence
    `W(u,w) ≡ W(0,w) + 2^(m+2) · (Q(u) + Tr_{E/𝔽₂}(u L_w)) [ZMOD 2^(m+3)]`, in which the
    level-`(m+2)` bit `c_2(w) = bit_{m+2} W(0,w)` of the `u = 0` row is separated from the
    `u`-dependent part. -/
theorem walsh_level_m2_affine
    (U Uc : Finset E) (G : E → ℤ) (act : E → Prop) [DecidablePred act]
    (hG : ∀ x ∈ U, G x = 1 ∨ G x = -1)
    (hGc : ∀ x ∈ Uc, (G x = 0 ∧ ¬ act x) ∨ (act x ∧ (G x = 2 ∨ G x = -2)))
    (W0 : ℤ) (W : E → ℤ) (m : ℕ)
    (hW : ∀ u : E, W u = W0 - (2 : ℤ) ^ (m + 1) * Tw U Uc G u)
    (hNeven : ∀ u : E, 2 ∣ (Nint U u : ℤ)) (u : E) :
    W u ≡ W0 + (2 : ℤ) ^ (m + 2) * zval (Qform U u + trE E (u * Lw U Uc G act))
      [ZMOD (2 : ℤ) ^ (m + 3)] := by
  set z := (Nint U u : ℤ) / 2 - (Mnc U G u : ℤ) + Kcube Uc G act u
  have hN : (Nint U u : ℤ) = 2 * ((Nint U u : ℤ) / 2) := by
    obtain ⟨j, hj⟩ := hNeven u
    rw [hj, Int.mul_ediv_cancel_left j (by norm_num)]
  have htw : Tw U Uc G u = 2 * z := by
    rw [tw_eq U Uc G act hG hGc u, hN]
    dsimp only [z]
    ring
  have hW' : W u = W0 - (2 : ℤ) ^ (m + 2) * z := by
    rw [hW u, htw]
    ring
  have hz0 : bitAt 0 z = Qform U u + trE E (u * Lw U Uc G act) :=
    bitAt_zero_level U Uc G act hGc u
  have hmod : z ≡ zval (Qform U u + trE E (u * Lw U Uc G act)) [ZMOD 2] := by
    rw [← hz0]
    exact modEq_zval_bitAt_zero z
  refine Int.modEq_iff_dvd.mpr ?_
  obtain ⟨j, hj⟩ := Int.modEq_iff_dvd.mp hmod
  rw [← hz0] at hj
  refine ⟨z + j, ?_⟩
  have hpow : (2 : ℤ) ^ (m + 3) = (2 : ℤ) ^ (m + 2) * 2 := by ring
  rw [hW', hpow, ← hz0]
  have hsub : W0 + (2 : ℤ) ^ (m + 2) * zval (bitAt 0 z) - (W0 - (2 : ℤ) ^ (m + 2) * z) =
      (2 : ℤ) ^ (m + 2) * (zval (bitAt 0 z) + z) := by ring
  rw [hsub]
  have hz2 : zval (bitAt 0 z) + z = 2 * (z + j) := by linear_combination hj
  rw [hz2]
  ring

end LevelM2

/-! ## Part IV: the polar form of `Q`, the linearity criterion and the `G₂` bridge -/

section PolarForm

variable {E : Type*} [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]

/-- The trace pairing `u ↦ Tr_{E/𝔽₂}(u L)` is nondegenerate: for `L ≠ 0` there is `b` with
    `Tr_{E/𝔽₂}(L b) ≠ 0`. -/
lemma trace_nondegenerate (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    {a : E} (ha : a ≠ 0) : ∃ b : E, trE E (a * b) ≠ 0 := by
  have h := (traceForm_nondegenerate (ZMod 2) E).1 a
  simp_rw [Algebra.traceForm_apply] at h
  by_contra! hf
  exact ha (h hf)

lemma ite_add_ite (b b' : ZMod 2) :
    (if b = 1 then (1 : ℤ) else 0) + (if b' = 1 then (1 : ℤ) else 0) =
      (if b + b' = 1 then (1 : ℤ) else 0) + 2 * (if b = 1 ∧ b' = 1 then (1 : ℤ) else 0) := by
  rcases zmod2_cases b with hb | hb <;> rcases zmod2_cases b' with hb' | hb' <;> simp [hb, hb']

omit [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] in
lemma card_filter_int (U : Finset E) (P : E → Prop) [DecidablePred P] :
    ((U.filter P).card : ℤ) = ∑ x ∈ U, if P x then (1 : ℤ) else 0 := by
  rw [← Finset.sum_filter]
  have h1 : (∑ _x ∈ U.filter P, (1 : ℤ)) = ((U.filter P).card : ℤ) := by
    rw [Finset.sum_const, nsmul_eq_mul, mul_one]
  exact h1.symm

/-- The exact counting identity `N_int(u) + N_int(v) = N_int(u+v) + 2 · #{x : b_x = b'_x = 1}`. -/
lemma nint_add (U : Finset E) (u v : E) :
    (Nint U u : ℤ) + (Nint U v : ℤ) =
      (Nint U (u + v) : ℤ) +
        2 * ((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ) := by
  unfold Nint
  have hL : ((U.filter (fun x => trE E (u * x) = 1)).card : ℤ) +
      ((U.filter (fun x => trE E (v * x) = 1)).card : ℤ) =
      ∑ x ∈ U, ((if trE E (u * x) = 1 then (1 : ℤ) else 0) +
        (if trE E (v * x) = 1 then (1 : ℤ) else 0)) := by
    rw [card_filter_int, card_filter_int, ← Finset.sum_add_distrib]
  have hR : ((U.filter (fun x => trE E ((u + v) * x) = 1)).card : ℤ) +
      2 * ((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ) =
      ∑ x ∈ U, ((if trE E ((u + v) * x) = 1 then (1 : ℤ) else 0) +
        2 * (if trE E (u * x) = 1 ∧ trE E (v * x) = 1 then (1 : ℤ) else 0)) := by
    rw [card_filter_int, card_filter_int, Finset.mul_sum, ← Finset.sum_add_distrib]
  rw [hL, hR]
  refine Finset.sum_congr rfl fun x _ => ?_
  have htr : trE E ((u + v) * x) = trE E (u * x) + trE E (v * x) := by
    rw [add_mul, trE_add]
  rw [htr]
  exact ite_add_ite (trE E (u * x)) (trE E (v * x))

lemma zmod2_eq_of_add_eq_zero {a b : ZMod 2} (h : a + b = 0) : a = b := by
  calc a = a + 0 := (add_zero a).symm
    _ = a + (b + b) := by rw [zmod2_add_self b]
    _ = (a + b) + b := (add_assoc a b b).symm
    _ = 0 + b := by rw [h]
    _ = b := zero_add b

lemma zmod2_eq_zero_of_ne_one {z : ZMod 2} (h : z ≠ 1) : z = 0 := by
  rcases zmod2_cases z with h0 | h1
  · exact h0
  · exact absurd h1 h

lemma natCast_filter_ite (U : Finset E) (u v : E) :
    (((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ) : ZMod 2) =
      ∑ x ∈ U, trE E (u * x) * trE E (v * x) := by
  rw [Int.cast_natCast, natCast_card_filter]
  refine Finset.sum_congr rfl fun x _ => ?_
  by_cases hb1 : trE E (u * x) = 1
  · by_cases hb2 : trE E (v * x) = 1
    · simp [hb1, hb2]
    · have hb2' : trE E (v * x) = 0 := zmod2_eq_zero_of_ne_one hb2
      simp [hb1, hb2']
  · have hb1' : trE E (u * x) = 0 := zmod2_eq_zero_of_ne_one hb1
    simp [hb1']

/-- **Theorem C.2 (`polar_form_of_Q`)**: the polar form of `Q` is
    `Q(u+v) + Q(u) + Q(v) = ∑_{x ∈ U_nc} Tr(u x) Tr(v x)` in `ℤ/2`. -/
theorem polar_form_of_Q (U : Finset E) (hNeven : ∀ u : E, 2 ∣ (Nint U u : ℤ)) (u v : E) :
    Qform U (u + v) + Qform U u + Qform U v =
      ∑ x ∈ U, trE E (u * x) * trE E (v * x) := by
  set nu := (Nint U u : ℤ)
  set nv := (Nint U v : ℤ)
  set nw := (Nint U (u + v) : ℤ)
  set A := ((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ)
  obtain ⟨a, ha⟩ := hNeven u
  obtain ⟨b, hb⟩ := hNeven v
  obtain ⟨c, hc⟩ := hNeven (u + v)
  have hA : A = a + b - c := by
    have h1 : nu + nv = nw + 2 * A := nint_add U u v
    have h2 : nu = 2 * a := ha
    have h3 : nv = 2 * b := hb
    have h4 : nw = 2 * c := hc
    omega
  have hqu : Qform U u = bitAt 0 a := by
    unfold Qform
    have h2 : (Nint U u : ℤ) = 2 * a := ha
    rw [h2, bitAt_one_two_mul]
  have hqv : Qform U v = bitAt 0 b := by
    unfold Qform
    have h3 : (Nint U v : ℤ) = 2 * b := hb
    rw [h3, bitAt_one_two_mul]
  have hqw : Qform U (u + v) = bitAt 0 c := by
    unfold Qform
    have h4 : (Nint U (u + v) : ℤ) = 2 * c := hc
    rw [h4, bitAt_one_two_mul]
  rw [hqu, hqv, hqw]
  have hsum : bitAt 0 c + bitAt 0 a + bitAt 0 b = bitAt 0 A := by
    have h1 : bitAt 0 c + bitAt 0 a + bitAt 0 b = bitAt 0 (c + a + b) := by
      rw [bitAt_zero_add, bitAt_zero_add]
    have h2 : c + a + b = A + 2 * c := by omega
    rw [h1, h2, bitAt_zero_add, bitAt_zero_two_mul, add_zero]
  rw [hsum, bitAt_zero]
  exact natCast_filter_ite U u v

lemma Qform_zero (U : Finset E) : Qform U 0 = 0 := by
  unfold Qform
  have h : Nint U 0 = 0 := by
    unfold Nint
    have h1 : (U.filter (fun x => trE E (0 * x) = 1)) = ∅ := by
      rw [Finset.filter_eq_empty_iff]
      intro x _
      rw [zero_mul, trE_zero]
      decide
    rw [h1, Finset.card_empty]
  rw [h, Nat.cast_zero, bitAt_zero_right]

/-- The `𝔽₂`-linear map `L ↦ (u ↦ Tr_{E/𝔽₂}(u L))` into the dual space. -/
noncomputable def trDual (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] :
    E →ₗ[ZMod 2] Module.Dual (ZMod 2) E where
  toFun L :=
    { toFun := fun u => trE E (u * L)
      map_add' := fun u v => by rw [add_mul, trE_add]
      map_smul' := fun c u => by rw [RingHom.id_apply, smul_mul_assoc, trE_smul, smul_eq_mul] }
  map_add' L1 L2 := by
    ext u
    simp only [LinearMap.add_apply, LinearMap.coe_mk, AddHom.coe_mk, mul_add, trE_add]
  map_smul' c L := by
    ext u
    simp only [LinearMap.smul_apply, LinearMap.coe_mk, AddHom.coe_mk, mul_smul_comm, trE_smul,
      smul_eq_mul, RingHom.id_apply]

lemma trDual_injective (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] :
    Function.Injective (trDual E) := by
  intro L1 L2 h
  have h0 : trDual E (L1 - L2) = 0 := by
    rw [map_sub, h, sub_self]
  have hall : ∀ u : E, trE E (u * (L1 - L2)) = 0 := by
    intro u
    have hu := congrArg (fun f : Module.Dual (ZMod 2) E => f u) h0
    rw [LinearMap.zero_apply] at hu
    exact hu
  by_contra hne
  have hne' : L1 - L2 ≠ 0 := sub_ne_zero.mpr hne
  obtain ⟨b, hb⟩ := trace_nondegenerate E hne'
  have hmul : (L1 - L2) * b = b * (L1 - L2) := mul_comm _ _
  rw [hmul] at hb
  exact hb (hall b)

lemma trDual_surjective (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] :
    Function.Surjective (trDual E) := by
  have hfin : FiniteDimensional (ZMod 2) E := inferInstance
  have hfinD : FiniteDimensional (ZMod 2) (Module.Dual (ZMod 2) E) := inferInstance
  have hfr : Module.finrank (ZMod 2) E =
      Module.finrank (ZMod 2) (Module.Dual (ZMod 2) E) :=
    (Subspace.dual_finrank_eq (K := ZMod 2) (V := E)).symm
  exact (LinearMap.injective_iff_surjective_of_finrank_eq_finrank hfr).mp (trDual_injective E)

/-- **Theorem C.4 (`polar_form_vanishes_iff_linear`)**: the polar form of `Q` vanishes identically
    iff `Q` is linear, i.e. iff `Q(u) = Tr_{E/𝔽₂}(u L₀)` for some `L₀ ∈ E`. -/
theorem polar_form_vanishes_iff_linear (U : Finset E) :
    (∀ u v : E, Qform U (u + v) + Qform U u + Qform U v = 0) ↔
      (∃ L0 : E, ∀ u : E, Qform U u = trE E (u * L0)) := by
  constructor
  · intro hB
    have hadd : ∀ u v : E, Qform U (u + v) = Qform U u + Qform U v := by
      intro u v
      have h : Qform U (u + v) + (Qform U u + Qform U v) = 0 := by
        rw [← add_assoc]
        exact hB u v
      exact zmod2_eq_of_add_eq_zero h
    let φ : E →ₗ[ZMod 2] ZMod 2 :=
      { toFun := Qform U
        map_add' := hadd
        map_smul' := fun c u => by
          rw [RingHom.id_apply]
          rcases zmod2_cases c with hc | hc
          · simp [hc, Qform_zero]
          · simp [hc] }
    obtain ⟨L0, hL0⟩ := trDual_surjective E φ
    refine ⟨L0, fun u => ?_⟩
    have hu := congrArg (fun f : Module.Dual (ZMod 2) E => f u) hL0
    exact hu.symm
  · rintro ⟨L0, hL0⟩ u v
    rw [hL0 (u + v), hL0 u, hL0 v, add_mul, trE_add]
    have h1 : trE E (u * L0) + trE E (v * L0) + trE E (u * L0) + trE E (v * L0) =
        (trE E (u * L0) + trE E (u * L0)) + (trE E (v * L0) + trE E (v * L0)) := by
      simp only [add_assoc, add_comm, add_left_comm]
    rw [h1, zmod2_add_self, zmod2_add_self, add_zero]

/-- The additive character sum `f̂(u) = ∑_{x ∈ U} (-1)^{Tr(u x)}`. -/
noncomputable def hfw (U : Finset E) (u : E) : ℤ :=
  ∑ x ∈ U, if trE E (u * x) = 1 then -1 else 1

/-- The second-order Walsh difference `G₂(u,v) = f̂(0) - f̂(u) - f̂(v) + f̂(u+v)`. -/
noncomputable def G2 (U : Finset E) (u v : E) : ℤ :=
  hfw U 0 - hfw U u - hfw U v + hfw U (u + v)

lemma hfw_eq (U : Finset E) (u : E) :
    hfw U u = (U.card : ℤ) - 2 * (Nint U u : ℤ) := by
  unfold hfw Nint
  rw [card_filter_int, Finset.mul_sum]
  have h1 : (U.card : ℤ) = ∑ _x ∈ U, (1 : ℤ) := by
    rw [Finset.sum_const, nsmul_eq_mul, mul_one]
  rw [h1, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun x _ => ?_
  by_cases hb : trE E (u * x) = 1 <;> simp [hb]

lemma G2_eq (U : Finset E) (u v : E) :
    G2 U u v = 4 * ((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ) := by
  unfold G2
  rw [hfw_eq, hfw_eq, hfw_eq, hfw_eq]
  have h0 : Nint U 0 = 0 := by
    unfold Nint
    have h1 : (U.filter (fun x => trE E (0 * x) = 1)) = ∅ := by
      rw [Finset.filter_eq_empty_iff]
      intro x _
      rw [zero_mul, trE_zero]
      decide
    rw [h1, Finset.card_empty]
  rw [h0]
  have h1 : (Nint U u : ℤ) + (Nint U v : ℤ) =
      (Nint U (u + v) : ℤ) +
        2 * ((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ) :=
    nint_add U u v
  push_cast
  linarith

/-- **Theorem C.3 (`polar_form_eq_G2_vanishes_of_deg_lt`)**: the polar form is the `2`-fold Walsh
    difference modulo `8`, `B(u,v) = G₂(u,v)/4 mod 2`, and it vanishes whenever the higher-order
    cancellation hypothesis `8 ∣ G₂(u,v)` holds (the `k_min > 2` regime of Wave 103-B §2.3). -/
theorem polar_form_eq_G2_vanishes_of_deg_lt (U : Finset E)
    (hNeven : ∀ u : E, 2 ∣ (Nint U u : ℤ))
    (hG2 : ∀ u v : E, 8 ∣ G2 U u v) :
    (∀ u v : E, Qform U (u + v) + Qform U u + Qform U v = bitAt 0 (G2 U u v / 4)) ∧
    (∀ u v : E, Qform U (u + v) + Qform U u + Qform U v = 0) := by
  have h1 : ∀ u v : E, Qform U (u + v) + Qform U u + Qform U v = bitAt 0 (G2 U u v / 4) := by
    intro u v
    rw [polar_form_of_Q U hNeven u v]
    rw [G2_eq U u v]
    have hd : 4 * ((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ) / 4 =
        ((U.filter (fun x => trE E (u * x) = 1 ∧ trE E (v * x) = 1)).card : ℤ) :=
      Int.mul_ediv_cancel_left _ (by norm_num)
    rw [hd, bitAt_zero]
    exact (natCast_filter_ite U u v).symm
  refine ⟨h1, fun u v => ?_⟩
  rw [h1 u v]
  obtain ⟨k, hk⟩ := hG2 u v
  have hd : G2 U u v / 4 = 2 * k := by
    rw [hk]
    have h : (8 : ℤ) * k = 4 * (2 * k) := by ring
    rw [h, Int.mul_ediv_cancel_left (2 * k) (by norm_num)]
  rw [hd, bitAt_zero_two_mul]

end PolarForm

/-! ## Part V: the `|E|/2` non-integrality density bound -/

section Density

variable {E : Type*} [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]

lemma zmod2_eq_one_of_ne_zero {z : ZMod 2} (h : z ≠ 0) : z = 1 := by
  rcases zmod2_cases z with h0 | h1
  · exact absurd h0 h
  · exact h1

lemma zmod2_eq_of_add_eq_one {a b : ZMod 2} (h : a + b = 1) : b = 1 + a := by
  have h2 : b + (1 + a) = 0 := by
    calc b + (1 + a) = a + b + 1 := by ring
      _ = 1 + 1 := by rw [h]
      _ = 0 := zmod2_add_self 1
  exact zmod2_eq_of_add_eq_zero h2

omit [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] in
lemma two_dvd_of_natCast_zmod2_eq_zero {n : ℕ} (h : (n : ZMod 2) = 0) : 2 ∣ n := by
  by_contra hnd
  have h1 : n % 2 = 1 := by omega
  have h2 : (n : ZMod 2) = ((n % 2 : ℕ) : ZMod 2) := (ZMod.natCast_mod n 2).symm
  rw [h1] at h2
  rw [h2] at h
  revert h
  decide

lemma two_dvd_nint_of_sum_eq_zero (U : Finset E) (hX : ∑ x ∈ U, x = 0) (u : E) :
    2 ∣ (Nint U u : ℤ) := by
  have h : ((Nint U u : ℕ) : ZMod 2) = 0 := by
    rw [natCast_nint, hX, mul_zero, trE_zero]
  obtain ⟨k, hk⟩ := two_dvd_of_natCast_zmod2_eq_zero h
  refine ⟨(k : ℤ), ?_⟩
  rw [hk]
  push_cast
  ring

omit [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E] in
lemma nonintegral_of_bit {m : ℕ} (hm : 3 ≤ m) {W : ℤ} (hdvd : (2 : ℤ) ^ (m + 1) ∣ W)
    (hbit : bitAt (m + 2) W = 1) : ¬ ((2 : ℤ) ^ (2 * m) ∣ W) := by
  intro h2
  obtain ⟨k, hk⟩ := hdvd
  have hb : bitAt (m + 2) W = bitAt 1 k := by
    rw [hk, bitAt_succ_mul_two_pow]
  rw [hb] at hbit
  have h2' : (2 : ℤ) ^ (m + 1) * (2 : ℤ) ^ (m - 1) ∣ (2 : ℤ) ^ (m + 1) * k := by
    have hpow : (2 : ℤ) ^ (2 * m) = (2 : ℤ) ^ (m + 1) * (2 : ℤ) ^ (m - 1) := by
      have h : 2 * m = (m + 1) + (m - 1) := by omega
      rw [h, pow_add]
    rw [hpow] at h2
    rw [hk] at h2
    exact h2
  have hd : (2 : ℤ) ^ (m - 1) ∣ k :=
    (mul_dvd_mul_iff_left (pow_ne_zero (m + 1) (by norm_num))).mp h2'
  have hle : 2 ≤ m - 1 := by omega
  have h4 : (2 : ℤ) ^ 2 ∣ k := dvd_trans (pow_dvd_pow 2 hle) hd
  have hb0 : bitAt 1 k = 0 := bitAt_of_dvd_two_pow h4
  rw [hb0] at hbit
  revert hbit
  decide

/-- For `L ≠ 0`, each fibre of `u ↦ Tr_{E/𝔽₂}(u L)` has exactly `|E| / 2` elements. -/
lemma card_trace_fiber {L : E} (hL : L ≠ 0) (ε : ZMod 2) :
    (Finset.univ.filter (fun u : E => trE E (u * L) = ε)).card = Fintype.card E / 2 := by
  set f : E → ZMod 2 := fun u => trE E (u * L)
  have hfadd : ∀ a b : E, f (a + b) = f a + f b := fun a b => by
    dsimp only [f]
    rw [add_mul, trE_add]
  obtain ⟨b, hb⟩ := trace_nondegenerate E hL
  have hb1 : f b = 1 := by
    have h : f b = trE E (L * b) := by dsimp only [f]; rw [mul_comm]
    rw [h]
    exact zmod2_eq_one_of_ne_zero hb
  have h01 : (Finset.univ.filter (fun u : E => f u = 0)).card =
      (Finset.univ.filter (fun u : E => f u = 1)).card := by
    refine Finset.card_bij (fun u _ => u + b) ?_ ?_ ?_
    · intro u hu
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hu ⊢
      rw [hfadd, hu, hb1, zero_add]
    · intro u1 _ u2 _ h
      exact add_right_cancel h
    · intro v hv
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hv ⊢
      refine ⟨v + b, ?_, ?_⟩
      · rw [hfadd, hv, hb1]
        decide
      · rw [add_assoc, add_self_eq_zero, add_zero]
  have hpart : (Finset.univ.filter (fun u : E => f u = 0)).card +
      (Finset.univ.filter (fun u : E => f u = 1)).card = Fintype.card E := by
    have h := Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset E))
      (p := fun u : E => f u = 0)
    have h2 : (Finset.univ.filter (fun u : E => ¬ f u = 0)) =
        (Finset.univ.filter (fun u : E => f u = 1)) := by
      refine Finset.filter_congr ?_
      intro u _
      constructor
      · intro h
        exact zmod2_eq_one_of_ne_zero h
      · intro h
        rw [h]
        decide
    rw [h2] at h
    simpa using h
  have h2c : 2 * (Finset.univ.filter (fun u : E => f u = 0)).card = Fintype.card E := by omega
  have h2c1 : 2 * (Finset.univ.filter (fun u : E => f u = 1)).card = Fintype.card E := by omega
  rcases zmod2_cases ε with hε | hε
  · rw [hε]
    have h3 : Fintype.card E / 2 = (Finset.univ.filter (fun u : E => f u = 0)).card := by
      rw [← h2c, Nat.mul_div_cancel_left _ (by norm_num)]
    exact h3.symm
  · rw [hε]
    have h3 : Fintype.card E / 2 = (Finset.univ.filter (fun u : E => f u = 1)).card := by
      rw [← h2c1, Nat.mul_div_cancel_left _ (by norm_num)]
    exact h3.symm

/-- **Theorem D (`nonintegral_density_lower_bound`)**: for `m ≥ 3`, with `L'_w = L₀ + L_w` and
    `c₂(w) = bit_{m+2} W(0,w)`,
    `#{(u,w) : w ≠ w_*, |E| ∤ W(u,w)} ≥ (|E|/2) · #{w ≠ w_* : L'_w ≠ 0} + |E| · #{w ≠ w_* :
    L'_w = 0 ∧ c₂(w) = 1}`. -/
theorem nonintegral_density_lower_bound
    {m : ℕ} (hm : 3 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m))
    (U Uc : Finset E) (G : E → E → ℤ) (act : E → E → Prop)
    (hG : ∀ w x, x ∈ U → G w x = 1 ∨ G w x = -1)
    (hGc : ∀ w x, x ∈ Uc → (G w x = 0 ∧ ¬ act w x) ∨ (act w x ∧ (G w x = 2 ∨ G w x = -2)))
    (hX : ∑ x ∈ U, x = 0)
    (L0 : E) (hQ : ∀ u : E, Qform U u = trE E (u * L0))
    (W0 : E → ℤ) (W : E → E → ℤ)
    (hW : ∀ u w : E, W u w = W0 w - (2 : ℤ) ^ (m + 1) * Tw U Uc (G w) u)
    (hdvdW : ∀ u w : E, (2 : ℤ) ^ (m + 1) ∣ W u w)
    (wstar : E) :
    (Fintype.card E / 2) *
        (Finset.univ.filter (fun w : E => w ≠ wstar ∧ L0 + Lw U Uc (G w) (act w) ≠ 0)).card
      + Fintype.card E *
        (Finset.univ.filter (fun w : E => w ≠ wstar ∧ L0 + Lw U Uc (G w) (act w) = 0 ∧
          bitAt (m + 2) (W0 w) = 1)).card
      ≤ (Finset.univ.filter (fun p : E × E =>
          p.2 ≠ wstar ∧ ¬ ((2 : ℤ) ^ (2 * m) ∣ W p.1 p.2))).card := by
  have _ := hcard
  have hNeven : ∀ u : E, 2 ∣ (Nint U u : ℤ) := two_dvd_nint_of_sum_eq_zero U hX
  set Lp : E → E := fun w => L0 + Lw U Uc (G w) (act w)
  have hbit : ∀ u w : E, bitAt (m + 2) (W u w) = bitAt (m + 2) (W0 w) + trE E (u * Lp w) := by
    intro u w
    have h1 := walsh_level_m2_bit U Uc (G w) (act w) (hG w) (hGc w) (W0 w) (fun u' => W u' w) m
      (fun u' => hW u' w) hNeven u
    rw [h1, hQ u]
    dsimp only [Lp]
    rw [mul_add, trE_add, add_assoc]
  set B1 : Finset E := Finset.univ.filter (fun w : E => w ≠ wstar ∧ Lp w ≠ 0)
  set B2 : Finset E := Finset.univ.filter (fun w : E =>
    w ≠ wstar ∧ Lp w = 0 ∧ bitAt (m + 2) (W0 w) = 1)
  set A : Finset (E × E) := Finset.univ.filter (fun p : E × E =>
    p.2 ≠ wstar ∧ ¬ ((2 : ℤ) ^ (2 * m) ∣ W p.1 p.2))
  set Uw : E → Finset E := fun w => Finset.univ.filter (fun u : E => bitAt (m + 2) (W u w) = 1)
  have hsub : (B1 ∪ B2).biUnion (fun w => Uw w ×ˢ ({w} : Finset E)) ⊆ A := by
    intro p hp
    rw [Finset.mem_biUnion] at hp
    obtain ⟨w, hw, hpw⟩ := hp
    rw [Finset.mem_product, Finset.mem_singleton] at hpw
    obtain ⟨hu, hp2⟩ := hpw
    rw [Finset.mem_union] at hw
    have hwn : w ≠ wstar := by
      rcases hw with hw | hw
      · exact (Finset.mem_filter.mp hw).2.1
      · exact (Finset.mem_filter.mp hw).2.1
    have hbu : bitAt (m + 2) (W p.1 w) = 1 := (Finset.mem_filter.mp hu).2
    show p ∈ Finset.univ.filter (fun q : E × E =>
      q.2 ≠ wstar ∧ ¬ ((2 : ℤ) ^ (2 * m) ∣ W q.1 q.2))
    rw [Finset.mem_filter, hp2]
    refine ⟨Finset.mem_univ _, hwn, ?_⟩
    exact nonintegral_of_bit hm (hdvdW p.1 w) hbu
  have hdisj : ∀ w1 ∈ B1 ∪ B2, ∀ w2 ∈ B1 ∪ B2, w1 ≠ w2 →
      Disjoint (Uw w1 ×ˢ ({w1} : Finset E)) (Uw w2 ×ˢ ({w2} : Finset E)) := by
    intro w1 _ w2 _ hne
    rw [Finset.disjoint_left]
    intro p hp1 hp2
    rw [Finset.mem_product, Finset.mem_singleton] at hp1 hp2
    exact hne (hp1.2.symm.trans hp2.2)
  have hcardU : ((B1 ∪ B2).biUnion (fun w => Uw w ×ˢ ({w} : Finset E))).card =
      ∑ w ∈ B1 ∪ B2, (Uw w).card := by
    rw [Finset.card_biUnion hdisj]
    refine Finset.sum_congr rfl fun w _ => ?_
    rw [Finset.card_product, Finset.card_singleton, mul_one]
  have hle : ∑ w ∈ B1 ∪ B2, (Uw w).card ≤ A.card := by
    rw [← hcardU]
    exact Finset.card_le_card hsub
  have hdisj12 : Disjoint B1 B2 := by
    rw [Finset.disjoint_left]
    intro w hw1 hw2
    have h1 := (Finset.mem_filter.mp hw1).2.2
    have h2 := (Finset.mem_filter.mp hw2).2.2.1
    exact h1 h2
  have hsum : ∑ w ∈ B1 ∪ B2, (Uw w).card = ∑ w ∈ B1, (Uw w).card + ∑ w ∈ B2, (Uw w).card :=
    Finset.sum_union hdisj12
  have hB1 : ∑ w ∈ B1, (Uw w).card = (Fintype.card E / 2) * B1.card := by
    have h : ∀ w ∈ B1, (Uw w).card = Fintype.card E / 2 := by
      intro w hw
      have hw' := (Finset.mem_filter.mp hw).2
      have hLne : Lp w ≠ 0 := hw'.2
      have heq : Uw w = Finset.univ.filter (fun u : E => trE E (u * Lp w) =
          1 + bitAt (m + 2) (W0 w)) := by
        refine Finset.filter_congr ?_
        intro u _
        constructor
        · intro h
          rw [hbit u w] at h
          exact zmod2_eq_of_add_eq_one h
        · intro h
          rw [hbit u w]
          have h3 : trE E (u * Lp w) = 1 + bitAt (m + 2) (W0 w) := h
          rw [h3]
          have h4 : bitAt (m + 2) (W0 w) + (1 + bitAt (m + 2) (W0 w)) =
              1 + (bitAt (m + 2) (W0 w) + bitAt (m + 2) (W0 w)) := by ring
          rw [h4, zmod2_add_self, add_zero]
      rw [heq]
      exact card_trace_fiber hLne _
    rw [Finset.sum_congr rfl h, Finset.sum_const, nsmul_eq_mul]
    simp [mul_comm]
  have hB2 : ∑ w ∈ B2, (Uw w).card = Fintype.card E * B2.card := by
    have h : ∀ w ∈ B2, (Uw w).card = Fintype.card E := by
      intro w hw
      have hw' := (Finset.mem_filter.mp hw).2
      have hL0 : Lp w = 0 := hw'.2.1
      have hc2 : bitAt (m + 2) (W0 w) = 1 := hw'.2.2
      have heq : Uw w = Finset.univ := by
        show Finset.univ.filter (fun u : E => bitAt (m + 2) (W u w) = 1) = Finset.univ
        rw [Finset.filter_eq_self]
        intro u _
        rw [hbit u w, hL0, mul_zero, trE_zero, hc2, add_zero]
      rw [heq, Finset.card_univ]
    rw [Finset.sum_congr rfl h, Finset.sum_const, nsmul_eq_mul]
    simp [mul_comm]
  rw [hsum, hB1, hB2] at hle
  exact hle

end Density

/-! ## Part VI: Theorem E -- the `J₆ = 0` shift identities -/

section J6Shift

lemma two_eq_zero_ring (R : Type*) [CommRing R] [CharP R 2] : (2 : R) = 0 := CharP.cast_eq_zero R 2

lemma sq_add_ring {R : Type*} [CommRing R] [CharP R 2] (a b : R) :
    (a + b) ^ 2 = a ^ 2 + b ^ 2 := by
  have h : (a + b) ^ 2 = a ^ 2 + b ^ 2 + (2 : R) * (a * b) := by ring
  rw [h, two_eq_zero_ring R, zero_mul, add_zero]

lemma cube_add_ring {R : Type*} [CommRing R] [CharP R 2] (a b : R) :
    (a + b) ^ 3 = a ^ 3 + b * a ^ 2 + b ^ 2 * a + b ^ 3 := by
  have h : (a + b) ^ 3 = a ^ 3 + (3 : R) * a ^ 2 * b + (3 : R) * a * b ^ 2 + b ^ 3 := by ring
  have h3 : (3 : R) = 1 := by
    have : (3 : R) = 2 + 1 := by norm_num
    rw [this, two_eq_zero_ring R, zero_add]
  rw [h, h3, one_mul, one_mul]
  ring

lemma pow_four_char2 {R : Type*} [CommRing R] [CharP R 2] (a b : R) :
    (a + b) ^ 4 = a ^ 4 + b ^ 4 := by
  have h : (a + b) ^ 4 = ((a + b) ^ 2) ^ 2 := by ring
  rw [h, sq_add_ring, sq_add_ring]
  ring

lemma pow_five_char2 {R : Type*} [CommRing R] [CharP R 2] (a b : R) :
    (a + b) ^ 5 = a ^ 5 + b * a ^ 4 + b ^ 4 * a + b ^ 5 := by
  have h : (a + b) ^ 5 = (a + b) ^ 4 * (a + b) := by ring
  rw [h, pow_four_char2]
  ring

lemma pow_six_char2 {R : Type*} [CommRing R] [CharP R 2] (a b : R) :
    (a + b) ^ 6 = a ^ 6 + b ^ 2 * a ^ 4 + b ^ 4 * a ^ 2 + b ^ 6 := by
  have h : (a + b) ^ 6 = ((a + b) ^ 3) ^ 2 := by ring
  rw [h, cube_add_ring]
  have h2 : (a ^ 3 + b * a ^ 2 + b ^ 2 * a + b ^ 3) ^ 2 =
      (a ^ 3) ^ 2 + (b * a ^ 2) ^ 2 + (b ^ 2 * a) ^ 2 + (b ^ 3) ^ 2 := by
    rw [sq_add_ring, sq_add_ring, sq_add_ring]
  rw [h2]
  ring

/-- **Theorem E.2 (`j6_shift_identity_e3`)**: on the `e₃ = e₄ = 0` stratum,
    `Q(X + c) + Q(X) = c⁴ X² + c⁵ X + e₂ c⁴ + e₅ c` over any commutative ring of
    characteristic `2`. -/
theorem j6_shift_identity_e3 {R : Type*} [CommRing R] [CharP R 2] (c e2 e5 e6 : R) :
    (Polynomial.X ^ 6 + Polynomial.C c * Polynomial.X ^ 5 + Polynomial.C e2 * Polynomial.X ^ 4 +
      Polynomial.C e5 * Polynomial.X + Polynomial.C e6).comp (Polynomial.X + Polynomial.C c) +
    (Polynomial.X ^ 6 + Polynomial.C c * Polynomial.X ^ 5 + Polynomial.C e2 * Polynomial.X ^ 4 +
      Polynomial.C e5 * Polynomial.X + Polynomial.C e6) =
    Polynomial.C (c ^ 4) * Polynomial.X ^ 2 + Polynomial.C (c ^ 5) * Polynomial.X +
      Polynomial.C (e2 * c ^ 4 + e5 * c) := by
  simp only [Polynomial.add_comp, Polynomial.mul_comp, Polynomial.pow_comp, Polynomial.X_comp,
    Polynomial.C_comp]
  rw [pow_six_char2, pow_five_char2, pow_four_char2]
  simp only [map_pow, map_mul, map_add]
  ring_nf
  have h2 : (2 : Polynomial R) = 0 := CharP.cast_eq_zero (Polynomial R) 2
  simp [h2]

/-- **Theorem E.3 (`j6_shift_identity_e5`)**: on the `e₄ = e₅ = 0` stratum,
    `Q(X + c) + Q(X) = (c⁴ + e₃ c) X² + (c⁵ + e₃ c²) X + (e₂ c⁴ + e₃ c³)`. -/
theorem j6_shift_identity_e5 {R : Type*} [CommRing R] [CharP R 2] (c e2 e3 e6 : R) :
    (Polynomial.X ^ 6 + Polynomial.C c * Polynomial.X ^ 5 + Polynomial.C e2 * Polynomial.X ^ 4 +
      Polynomial.C e3 * Polynomial.X ^ 3 + Polynomial.C e6).comp (Polynomial.X + Polynomial.C c) +
    (Polynomial.X ^ 6 + Polynomial.C c * Polynomial.X ^ 5 + Polynomial.C e2 * Polynomial.X ^ 4 +
      Polynomial.C e3 * Polynomial.X ^ 3 + Polynomial.C e6) =
    Polynomial.C (c ^ 4 + e3 * c) * Polynomial.X ^ 2 +
      Polynomial.C (c ^ 5 + e3 * c ^ 2) * Polynomial.X +
      Polynomial.C (e2 * c ^ 4 + e3 * c ^ 3) := by
  simp only [Polynomial.add_comp, Polynomial.mul_comp, Polynomial.pow_comp, Polynomial.X_comp,
    Polynomial.C_comp]
  rw [pow_six_char2, pow_five_char2, pow_four_char2, cube_add_ring]
  simp only [map_pow, map_mul, map_add]
  ring_nf
  have h2 : (2 : Polynomial R) = 0 := CharP.cast_eq_zero (Polynomial R) 2
  simp [h2]

end J6Shift

/-! ## Part VII: Theorem E -- parallelogram-free ⟺ shift coprimality -/

section Parallelogram

/-- The monic polynomial `Q(X) = ∏_{i} (X + a_i)`. -/
noncomputable def Qpoly {K : Type*} [CommRing K] (a : Fin 6 → K) : Polynomial K :=
  ∏ i : Fin 6, (Polynomial.X + Polynomial.C (a i))

/-- The gcd of two polynomials over a field. -/
noncomputable def pgcd {K : Type*} [Field K] (p q : Polynomial K) : Polynomial K :=
  GCDMonoid.gcd p q

/-- The shift set `{i : a_i + c ∈ {a_0, …, a_5}}`. -/
noncomputable def shiftSet {K : Type*} [CommRing K] (a : Fin 6 → K) (c : K) : Finset (Fin 6) :=
  Finset.univ.filter (fun i => ∃ j, a i + c = a j)

lemma add_add_add_self {K : Type*} [Field K] [CharP K 2] (x y : K) : x + y + x = y := by
  rw [add_right_comm, add_self_eq_zero, zero_add]

lemma X_add_C_eq_X_sub_C {K : Type*} [Field K] [CharP K 2] (t : K) :
    Polynomial.X + Polynomial.C t = Polynomial.X - Polynomial.C t := by
  rw [sub_eq_add_neg, ← Polynomial.C_neg, neg_eq_self]

lemma natDegree_prod_X_add_C {K : Type*} [Field K] {ι : Type*} [DecidableEq ι]
    (s : Finset ι) (f : ι → K) :
    (∏ i ∈ s, (Polynomial.X + Polynomial.C (f i))).natDegree = s.card := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    rw [Finset.prod_insert ha, Finset.card_insert_of_notMem ha]
    have h1 : (Polynomial.X + Polynomial.C (f a)) ≠ 0 := Polynomial.X_add_C_ne_zero (f a)
    have h2 : (∏ i ∈ s, (Polynomial.X + Polynomial.C (f i))) ≠ 0 :=
      Finset.prod_ne_zero_iff.mpr fun i _ => Polynomial.X_add_C_ne_zero (f i)
    rw [Polynomial.natDegree_mul h1 h2, ih, Polynomial.natDegree_X_add_C, add_comm]

lemma Qpoly_ne_zero {K : Type*} [Field K] (a : Fin 6 → K) : Qpoly a ≠ 0 := by
  unfold Qpoly
  exact Finset.prod_ne_zero_iff.mpr fun i _ => Polynomial.X_add_C_ne_zero (a i)

lemma dvd_Qpoly_of_mem {K : Type*} [Field K] (a : Fin 6 → K) (i : Fin 6) :
    Polynomial.X + Polynomial.C (a i) ∣ Qpoly a :=
  Finset.dvd_prod_of_mem (fun j => Polynomial.X + Polynomial.C (a j)) (Finset.mem_univ i)

lemma isRoot_comp_of_mem_shiftSet {K : Type*} [Field K] [CharP K 2] (a : Fin 6 → K) (c : K)
    {i : Fin 6} (hi : i ∈ shiftSet a c) :
    ((Qpoly a).comp (Polynomial.X + Polynomial.C c)).IsRoot (a i) := by
  obtain ⟨j, hj⟩ := (Finset.mem_filter.mp hi).2
  rw [Polynomial.IsRoot, Polynomial.eval_comp, Polynomial.eval_add, Polynomial.eval_X,
    Polynomial.eval_C]
  unfold Qpoly
  rw [Polynomial.eval_prod]
  refine Finset.prod_eq_zero (Finset.mem_univ j) ?_
  rw [Polynomial.eval_add, Polynomial.eval_X, Polynomial.eval_C, hj, add_self_eq_zero]

lemma dvd_comp_of_mem_shiftSet {K : Type*} [Field K] [CharP K 2] (a : Fin 6 → K) (c : K)
    {i : Fin 6} (hi : i ∈ shiftSet a c) :
    Polynomial.X + Polynomial.C (a i) ∣ (Qpoly a).comp (Polynomial.X + Polynomial.C c) := by
  rw [X_add_C_eq_X_sub_C, Polynomial.dvd_iff_isRoot]
  exact isRoot_comp_of_mem_shiftSet a c hi

lemma pgcd_dvd_left {K : Type*} [Field K] (p q : Polynomial K) : pgcd p q ∣ p :=
  GCDMonoid.gcd_dvd_left p q

lemma pgcd_dvd_right {K : Type*} [Field K] (p q : Polynomial K) : pgcd p q ∣ q :=
  GCDMonoid.gcd_dvd_right p q

/-- The degree of the shift gcd equals the size of the shift set. -/
lemma natDegree_pgcd_shift {K : Type*} [Field K] [CharP K 2] (a : Fin 6 → K)
    (hinj : Function.Injective a) (c : K) :
    (pgcd (Qpoly a) ((Qpoly a).comp (Polynomial.X + Polynomial.C c))).natDegree =
      (shiftSet a c).card := by
  set g := pgcd (Qpoly a) ((Qpoly a).comp (Polynomial.X + Polynomial.C c))
  have hg0 : g ≠ 0 := by
    intro h0
    have hd : g ∣ Qpoly a := pgcd_dvd_left _ _
    rw [h0, zero_dvd_iff] at hd
    exact Qpoly_ne_zero a hd
  set J := Finset.univ \ shiftSet a c
  have hlow : ∏ i ∈ shiftSet a c, (Polynomial.X + Polynomial.C (a i)) ∣ g := by
    refine Finset.prod_dvd_of_coprime (s := fun i : Fin 6 => Polynomial.X + Polynomial.C (a i))
      (t := shiftSet a c) (z := g) ?_ ?_
    · intro i _ j _ hij
      simp only [Function.onFun]
      rw [X_add_C_eq_X_sub_C, X_add_C_eq_X_sub_C]
      refine Polynomial.isCoprime_X_sub_C_of_isUnit_sub ?_
      have hne : a i - a j ≠ 0 := by
        intro h0
        exact hij (hinj (sub_eq_zero.mp h0))
      exact isUnit_iff_ne_zero.mpr hne
    · intro i hi
      have hd1 : Polynomial.X + Polynomial.C (a i) ∣ Qpoly a := dvd_Qpoly_of_mem a i
      have hd2 : Polynomial.X + Polynomial.C (a i) ∣
          (Qpoly a).comp (Polynomial.X + Polynomial.C c) := dvd_comp_of_mem_shiftSet a c hi
      have h3 : Polynomial.X + Polynomial.C (a i) ∣
          GCDMonoid.gcd (Qpoly a) ((Qpoly a).comp (Polynomial.X + Polynomial.C c)) :=
        GCDMonoid.dvd_gcd hd1 hd2
      exact h3
  have hlowdeg : (shiftSet a c).card ≤ g.natDegree := by
    rw [← natDegree_prod_X_add_C (shiftSet a c) a]
    exact Polynomial.natDegree_le_of_dvd hlow hg0
  have hcop : IsCoprime g (∏ i ∈ J, (Polynomial.X + Polynomial.C (a i))) := by
    refine IsCoprime.prod_right ?_
    intro i hi
    rw [Finset.mem_sdiff] at hi
    have hnot : ¬ ∃ j, a i + c = a j := by
      intro h
      exact hi.2 (Finset.mem_filter.mpr ⟨Finset.mem_univ i, h⟩)
    refine isCoprime_of_dvd g (Polynomial.X + Polynomial.C (a i)) ?_ ?_
    · intro h0
      exact Polynomial.X_add_C_ne_zero (a i) h0.2
    · intro z hz _hzz hzd hzy
      rw [X_add_C_eq_X_sub_C] at hzy
      obtain ⟨e, he⟩ := hzy
      rcases (Polynomial.irreducible_X_sub_C (a i)).isUnit_or_isUnit he with hu | hu
      · exact hz hu
      · exfalso
        obtain ⟨u, hu'⟩ := hu
        have h1 : Polynomial.X - Polynomial.C (a i) ∣ z := ⟨↑u⁻¹, by
          calc z = z * 1 := (mul_one z).symm
            _ = z * (↑u * ↑u⁻¹) := by rw [Units.mul_inv]
            _ = (z * ↑u) * ↑u⁻¹ := (mul_assoc z ↑u ↑u⁻¹).symm
            _ = (Polynomial.X - Polynomial.C (a i)) * ↑u⁻¹ := by rw [he, ← hu']⟩
        have hd1' : Polynomial.X - Polynomial.C (a i) ∣ g := dvd_trans h1 hzd
        have hd3 : Polynomial.X - Polynomial.C (a i) ∣
            (Qpoly a).comp (Polynomial.X + Polynomial.C c) :=
          dvd_trans hd1' (pgcd_dvd_right _ _)
        rw [Polynomial.dvd_iff_isRoot] at hd3
        rw [Polynomial.IsRoot, Polynomial.eval_comp, Polynomial.eval_add, Polynomial.eval_X,
          Polynomial.eval_C] at hd3
        unfold Qpoly at hd3
        rw [Polynomial.eval_prod] at hd3
        obtain ⟨j, _, hj⟩ := Finset.prod_eq_zero_iff.mp hd3
        rw [Polynomial.eval_add, Polynomial.eval_X, Polynomial.eval_C] at hj
        exact hnot ⟨j, eq_of_add_eq_zero hj⟩
  have hfac : Qpoly a = (∏ i ∈ J, (Polynomial.X + Polynomial.C (a i))) *
      (∏ i ∈ shiftSet a c, (Polynomial.X + Polynomial.C (a i))) := by
    unfold Qpoly
    have h1 : (Finset.univ : Finset (Fin 6)) = J ∪ shiftSet a c := by
      ext i
      simp only [Finset.mem_univ, Finset.mem_union, Finset.mem_sdiff, true_and, true_iff, J]
      exact (Classical.em (i ∈ shiftSet a c)).symm
    conv_lhs => rw [h1]
    exact Finset.prod_union (Finset.disjoint_sdiff.symm)
  have hupp : g ∣ ∏ i ∈ shiftSet a c, (Polynomial.X + Polynomial.C (a i)) := by
    refine hcop.dvd_of_dvd_mul_left ?_
    rw [← hfac]
    exact pgcd_dvd_left _ _
  have huppdeg : g.natDegree ≤ (shiftSet a c).card := by
    rw [← natDegree_prod_X_add_C (shiftSet a c) a]
    exact Polynomial.natDegree_le_of_dvd hupp (Finset.prod_ne_zero_iff.mpr fun i _ =>
      Polynomial.X_add_C_ne_zero (a i))
  exact le_antisymm huppdeg hlowdeg

/-- The four-element witness produced from a large shift set. -/
lemma shift_parallelogram {K : Type*} [Field K] [CharP K 2] (a : Fin 6 → K)
    (hinj : Function.Injective a) {c : K} (hc : c ≠ 0) (hgt : 2 < (shiftSet a c).card) :
    ∃ S : Finset (Fin 6), S.card = 4 ∧ ∑ i ∈ S, a i = 0 := by
  set I := shiftSet a c
  obtain ⟨i1, hi1⟩ : ∃ i, i ∈ I := Finset.card_pos.mp (by omega)
  obtain ⟨j1, hj1⟩ := (Finset.mem_filter.mp hi1).2
  have hji1 : j1 ≠ i1 := by
    intro h
    rw [h] at hj1
    have h0 : c = 0 := by
      calc c = a i1 + c + a i1 := (add_add_add_self (a i1) c).symm
        _ = a i1 + a i1 := by rw [hj1]
        _ = 0 := add_self_eq_zero _
    exact hc h0
  have hj1I : j1 ∈ I := by
    show j1 ∈ Finset.univ.filter (fun i : Fin 6 => ∃ j, a i + c = a j)
    rw [Finset.mem_filter]
    refine ⟨Finset.mem_univ _, i1, ?_⟩
    rw [← hj1, add_assoc, add_self_eq_zero, add_zero]
  have h2le : ({i1, j1} : Finset (Fin 6)) ⊆ I := by
    intro x hx
    simp only [Finset.mem_insert, Finset.mem_singleton] at hx
    rcases hx with rfl | rfl
    · exact hi1
    · exact hj1I
  have hcard2 : ({i1, j1} : Finset (Fin 6)).card = 2 := Finset.card_pair hji1.symm
  have hself : ∀ x : K, x = x + c + c := fun x => by
    rw [add_assoc, add_self_eq_zero, add_zero]
  have hss : ({i1, j1} : Finset (Fin 6)) ⊂ I := by
    rw [Finset.ssubset_iff_subset_ne]
    refine ⟨h2le, fun heq => ?_⟩
    have hcard : ({i1, j1} : Finset (Fin 6)).card = I.card := by rw [heq]
    omega
  obtain ⟨i2, hi2, hi2not⟩ := Finset.exists_of_ssubset hss
  obtain ⟨j2, hj2⟩ := (Finset.mem_filter.mp hi2).2
  have hji2 : j2 ≠ i2 := by
    intro h
    rw [h] at hj2
    have h0 : c = 0 := by
      calc c = a i2 + c + a i2 := (add_add_add_self (a i2) c).symm
        _ = a i2 + a i2 := by rw [hj2]
        _ = 0 := add_self_eq_zero _
    exact hc h0
  have hi2i1 : i2 ≠ i1 := fun h => hi2not (by simp [h])
  have hi2j1 : i2 ≠ j1 := fun h => hi2not (by simp [h])
  have hj2i1 : j2 ≠ i1 := by
    intro h
    rw [h] at hj2
    have h3 : a i2 = a j1 := by
      calc a i2 = a i2 + c + c := hself (a i2)
        _ = a i1 + c := by rw [hj2]
        _ = a j1 := hj1
    exact hi2j1 (hinj h3)
  have hj2j1 : j2 ≠ j1 := by
    intro h
    rw [h] at hj2
    have h3 : a i2 = a i1 := by
      calc a i2 = a i2 + c + c := hself (a i2)
        _ = a j1 + c := by rw [hj2]
        _ = a i1 := by rw [← hj1, add_assoc, add_self_eq_zero, add_zero]
    exact hi2i1 (hinj h3)
  have c1 : i1 ∉ ({j1, i2, j2} : Finset (Fin 6)) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨hji1.symm, hi2i1.symm, hj2i1.symm⟩
  have c2 : j1 ∉ ({i2, j2} : Finset (Fin 6)) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨hi2j1.symm, hj2j1.symm⟩
  have c3 : i2 ∉ ({j2} : Finset (Fin 6)) := by
    simp only [Finset.mem_singleton]
    exact hji2.symm
  have hS4 : ({i1, j1, i2, j2} : Finset (Fin 6)).card = 4 := by
    rw [Finset.card_insert_of_notMem c1, Finset.card_insert_of_notMem c2,
      Finset.card_insert_of_notMem c3, Finset.card_singleton]
  have hsum : ∑ i ∈ ({i1, j1, i2, j2} : Finset (Fin 6)), a i = 0 := by
    rw [Finset.sum_insert c1, Finset.sum_insert c2, Finset.sum_insert c3, Finset.sum_singleton]
    have e1 : a i1 + a j1 = c := by rw [← hj1, ← add_assoc, add_self_eq_zero, zero_add]
    have e2 : a i2 + a j2 = c := by rw [← hj2, ← add_assoc, add_self_eq_zero, zero_add]
    calc a i1 + (a j1 + (a i2 + a j2)) = (a i1 + a j1) + (a i2 + a j2) := by ring
      _ = c + c := by rw [e1, e2]
      _ = 0 := add_self_eq_zero c
  exact ⟨{i1, j1, i2, j2}, hS4, hsum⟩

/-- **Theorem E.4 (`parallelogram_free_iff_shift_coprime`)**: a `6`-element subset of a field of
    characteristic `2` is parallelogram-free iff for every `c ≠ 0` at most two `a_i` satisfy
    `a_i + c ∈ {a_0, …, a_5}`, equivalently iff `gcd(Q(X), Q(X + c))` has degree `≤ 2`. -/
theorem parallelogram_free_iff_shift_coprime {K : Type*} [Field K] [CharP K 2]
    (a : Fin 6 → K) (hinj : Function.Injective a) :
    (∀ S : Finset (Fin 6), S.card = 4 → ∑ i ∈ S, a i ≠ 0) ↔
      ∀ c : K, c ≠ 0 →
        (shiftSet a c).card ≤ 2 ∧
        (pgcd (Qpoly a) ((Qpoly a).comp (Polynomial.X + Polynomial.C c))).natDegree ≤ 2 := by
  constructor
  · intro hfree c hc
    refine ⟨?_, ?_⟩
    · by_contra hgt
      obtain ⟨S, hS4, hsum⟩ := shift_parallelogram a hinj hc (by omega)
      exact hfree S hS4 hsum
    · rw [natDegree_pgcd_shift a hinj c]
      by_contra hgt
      obtain ⟨S, hS4, hsum⟩ := shift_parallelogram a hinj hc (by omega)
      exact hfree S hS4 hsum
  · intro hS S hS4 hsum
    obtain ⟨i1, i2, i3, i4, h12, h13, h14, h23, h24, h34, rfl⟩ := Finset.card_eq_four.mp hS4
    set c := a i1 + a i2
    have hn1 : i1 ∉ ({i2, i3, i4} : Finset (Fin 6)) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨h12, h13, h14⟩
    have hn2 : i2 ∉ ({i3, i4} : Finset (Fin 6)) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨h23, h24⟩
    have hn3 : i3 ∉ ({i4} : Finset (Fin 6)) := by
      simp only [Finset.mem_singleton]
      exact h34
    have hsum' : a i1 + (a i2 + (a i3 + a i4)) = 0 := by
      rw [Finset.sum_insert hn1, Finset.sum_insert hn2, Finset.sum_insert hn3,
        Finset.sum_singleton] at hsum
      exact hsum
    have heq : a i3 + a i4 = c := by
      have h0 : c + (a i3 + a i4) = 0 := by
        dsimp only [c]
        rw [add_assoc]
        exact hsum'
      exact (eq_of_add_eq_zero h0).symm
    have hc : c ≠ 0 := by
      intro h0
      exact h12 (hinj (eq_of_add_eq_zero h0))
    have hm1 : i1 ∈ shiftSet a c := by
      show i1 ∈ Finset.univ.filter (fun i : Fin 6 => ∃ j, a i + c = a j)
      rw [Finset.mem_filter]
      refine ⟨Finset.mem_univ _, i2, ?_⟩
      dsimp only [c]
      rw [← add_assoc, add_self_eq_zero, zero_add]
    have hm2 : i2 ∈ shiftSet a c := by
      show i2 ∈ Finset.univ.filter (fun i : Fin 6 => ∃ j, a i + c = a j)
      rw [Finset.mem_filter]
      refine ⟨Finset.mem_univ _, i1, ?_⟩
      dsimp only [c]
      rw [← add_assoc, add_right_comm, add_self_eq_zero, zero_add]
    have hm3 : i3 ∈ shiftSet a c := by
      show i3 ∈ Finset.univ.filter (fun i : Fin 6 => ∃ j, a i + c = a j)
      rw [Finset.mem_filter]
      refine ⟨Finset.mem_univ _, i4, ?_⟩
      rw [← heq, ← add_assoc, add_self_eq_zero, zero_add]
    have hm4 : i4 ∈ shiftSet a c := by
      show i4 ∈ Finset.univ.filter (fun i : Fin 6 => ∃ j, a i + c = a j)
      rw [Finset.mem_filter]
      refine ⟨Finset.mem_univ _, i3, ?_⟩
      rw [← heq, ← add_assoc, add_right_comm, add_self_eq_zero, zero_add]
    have hsub : ({i1, i2, i3, i4} : Finset (Fin 6)) ⊆ shiftSet a c := by
      intro x hx
      simp only [Finset.mem_insert, Finset.mem_singleton] at hx
      rcases hx with rfl | rfl | rfl | rfl
      · exact hm1
      · exact hm2
      · exact hm3
      · exact hm4
    have h4 : ({i1, i2, i3, i4} : Finset (Fin 6)).card = 4 := by
      rw [Finset.card_insert_of_notMem hn1, Finset.card_insert_of_notMem hn2,
        Finset.card_insert_of_notMem hn3, Finset.card_singleton]
    have hle : 4 ≤ (shiftSet a c).card := by
      rw [← h4]
      exact Finset.card_le_card hsub
    have h2 : (shiftSet a c).card ≤ 2 := (hS c hc).1
    omega

end Parallelogram

/-! ## Part VIII: Theorem F -- the six-point power-sum substitution formulas -/

section SixPoint

lemma sq_injective (E : Type*) [Field E] [CharP E 2] : Function.Injective (fun y : E => y ^ 2) := by
  intro a b h
  dsimp only at h
  have h1 : (a + b) ^ 2 = 0 := by rw [sq_add_ring, h, add_self_eq_zero]
  exact eq_of_add_eq_zero (sq_eq_zero_iff.mp h1)

lemma sum_sq_aux (E : Type*) [Field E] [Fintype E] [CharP E 2] {M : Type*} [AddCommMonoid M]
    (F : E → M) : (∑ y : E, F (y ^ 2)) = ∑ z : E, F z := by
  have hinj : Function.Injective (fun y : E => y ^ 2) := sq_injective E
  have hsurj : Function.Surjective (fun y : E => y ^ 2) := by
    intro z
    have h1 : Finset.image (fun y : E => y ^ 2) Finset.univ = Finset.univ := by
      refine Finset.eq_of_subset_of_card_le (Finset.subset_univ _) ?_
      have hc := Finset.card_image_of_injective (s := (Finset.univ : Finset E)) hinj
      rw [Finset.card_univ] at hc
      rw [hc, Finset.card_univ]
    have h2 : z ∈ Finset.image (fun y : E => y ^ 2) Finset.univ := h1.symm ▸ Finset.mem_univ z
    obtain ⟨y, _, hy⟩ := Finset.mem_image.mp h2
    exact ⟨y, hy⟩
  refine Finset.sum_bij (fun y _ => y ^ 2) (fun y _ => Finset.mem_univ _) ?_ ?_ ?_
  · intro a _ b _ h
    exact hinj h
  · intro z _
    obtain ⟨y, hy⟩ := hsurj z
    exact ⟨y, Finset.mem_univ _, hy⟩
  · intro y _
    rfl

lemma sum_sq (E : Type*) [Field E] [Fintype E] [CharP E 2] {M : Type*} [AddCommMonoid M]
    (F : E → M) : (∑ z : E, F z) = ∑ y : E, F (y ^ 2) :=
  (sum_sq_aux E F).symm

lemma sq_pow_two_pow (E : Type*) [Field E] [Fintype E] [CharP E 2] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 4 ^ m) (y : E) :
    (y ^ 2) ^ (2 ^ (2 * m - 1)) = y := by
  rw [← pow_mul]
  have h1 : 2 * 2 ^ (2 * m - 1) = 2 ^ (2 * m) := by
    have h2 : 2 * m = 1 + (2 * m - 1) := by omega
    conv_rhs => rw [h2]
    rw [pow_add, pow_one]
  rw [h1]
  have h3 : (2 : ℕ) ^ (2 * m) = Fintype.card E := by
    rw [hcard, pow_mul]
    norm_num
  rw [h3]
  exact FiniteField.pow_card y

/-- **Theorem F (`sixPoint_power_sum_formulas`)**: with `H̃(y²) = H(y)²` and `E3 = (4^m - 1)/3`,
    the carry-automaton expressions for `S₀, S₁, S₂` become, after the Frobenius substitution
    `z = y²`, `S₀ = ∑_y H(y)^{2 E3}`, `S₁ = ∑_y y H(y)^{2 E3}` and `S₂ = ∑_y y H(y)^{4 E3}`. -/
theorem sixPoint_power_sum_formulas
    {E : Type*} [Field E] [Fintype E] [CharP E 2] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 4 ^ m)
    (H : E → E) (Htilde : Polynomial E)
    (hH : ∀ y : E, Htilde.eval (y ^ 2) = (H y) ^ 2)
    (e3 : ℕ) (S0 S1 S2 : E)
    (hS0 : S0 = ∑ z : E, (Htilde.eval z) ^ e3)
    (hS1 : S1 = ∑ z : E, z ^ (2 ^ (2 * m - 1)) * (Htilde.eval z) ^ e3)
    (hS2 : S2 = ∑ z : E, z ^ (2 ^ (2 * m - 1)) * (Htilde.eval z) ^ (2 * e3)) :
    S0 = ∑ y : E, (H y) ^ (2 * e3) ∧
    S1 = ∑ y : E, y * (H y) ^ (2 * e3) ∧
    S2 = ∑ y : E, y * (H y) ^ (4 * e3) := by
  have hH2 : ∀ y : E, (Htilde.eval (y ^ 2)) ^ e3 = (H y) ^ (2 * e3) := by
    intro y
    rw [hH y, ← pow_mul]
  have hH4 : ∀ y : E, (Htilde.eval (y ^ 2)) ^ (2 * e3) = (H y) ^ (4 * e3) := by
    intro y
    rw [hH y, ← pow_mul]
    congr 1
    ring
  have hzpow : ∀ y : E, (y ^ 2) ^ (2 ^ (2 * m - 1)) = y := sq_pow_two_pow E hm hcard
  refine ⟨?_, ?_, ?_⟩
  · rw [hS0, sum_sq E (fun z => (Htilde.eval z) ^ e3)]
    refine Finset.sum_congr rfl fun y _ => hH2 y
  · rw [hS1, sum_sq E (fun z => z ^ (2 ^ (2 * m - 1)) * (Htilde.eval z) ^ e3)]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [hzpow y, hH2 y]
  · rw [hS2, sum_sq E (fun z => z ^ (2 ^ (2 * m - 1)) * (Htilde.eval z) ^ (2 * e3))]
    refine Finset.sum_congr rfl fun y _ => ?_
    rw [hzpow y, hH4 y]

end SixPoint

/-! ## Part IX: Corollary F.1 -- the `𝔽₄ˣ`-symmetry vanishing of `S₀` -/

section F4xSymmetry

/-- The cubic character `χ₃(a) = a^{(|E|-1)/3}`. -/
noncomputable def chi3 (E : Type*) [Field E] [Fintype E] (a : E) : E :=
  a ^ ((Fintype.card E - 1) / 3)

/-- The cubic-character sum `S₀ = ∑_{x ∈ U} χ₃(A₀(x))`. -/
noncomputable def S0six (E : Type*) [Field E] [Fintype E] (U : Finset E) (A0 : E → E) : E :=
  ∑ x ∈ U, chi3 E (A0 x)

lemma four_pow_mod_three (j : ℕ) : 4 ^ j % 3 = 1 := by
  induction j with
  | zero => simp
  | succ j ih => rw [pow_succ, Nat.mul_mod, ih]

lemma sum_four_pow_mod_three (m : ℕ) : (∑ j ∈ Finset.range m, 4 ^ j) % 3 = m % 3 := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Finset.sum_range_succ, Nat.add_mod, ih, four_pow_mod_three m]
    omega

/-- **Corollary F.1 (`sixPoint_S0_vanish_of_not_dvd_three`)**: if `U` is invariant under
    `x ↦ ω x` and `A₀(ω x) = ω² A₀(x)`, then `S₀ = 0` whenever `3 ∤ m`. -/
theorem sixPoint_S0_vanish_of_not_dvd_three
    {E : Type*} [Field E] [Fintype E] [CharP E 2] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (U : Finset E) (A0 : E → E) (ω : E) (hω : ω ^ 2 + ω + 1 = 0)
    (hinv : ∀ x ∈ U, ω * x ∈ U) (hA : ∀ x ∈ U, A0 (ω * x) = ω ^ 2 * A0 x)
    (h3 : ¬ (3 ∣ m)) :
    S0six E U A0 = 0 := by
  have _ := hm
  have hω0 : ω ≠ 0 := by
    intro h0
    rw [h0] at hω
    norm_num at hω
  have hωsum : ω ^ 2 + ω = 1 := eq_of_add_eq_zero hω
  have hω3 : ω ^ 3 = 1 := by
    have h2 : ω ^ 3 + (ω ^ 2 + ω) = 0 := by
      have hmul : ω * (ω ^ 2 + ω + 1) = 0 := by rw [hω, mul_zero]
      have hid : ω * (ω ^ 2 + ω + 1) = ω ^ 3 + (ω ^ 2 + ω) := by ring
      rw [hid] at hmul
      exact hmul
    rw [eq_of_add_eq_zero h2, hωsum]
  have hpow : ∀ k : ℕ, ω ^ k = ω ^ (k % 3) := by
    intro k
    have hk : k = 3 * (k / 3) + k % 3 := (Nat.div_add_mod k 3).symm
    conv_lhs => rw [hk]
    rw [pow_add, pow_mul, hω3, one_pow, one_mul]
  set e3 := (Fintype.card E - 1) / 3
  have he3 : e3 = ∑ j ∈ Finset.range m, 4 ^ j := by
    have hdvd : 3 ∣ Fintype.card E - 1 := by
      rw [hcard]
      have h : 2 ^ (2 * m) = 4 ^ m := by rw [pow_mul]; norm_num
      rw [h]
      exact three_dvd_four_pow_sub_one m
    have h1 : 3 * e3 = Fintype.card E - 1 := Nat.mul_div_cancel' hdvd
    have h2 : 3 * ∑ j ∈ Finset.range m, 4 ^ j = 4 ^ m - 1 := three_mul_sum_range_four_pow m
    have hcard4 : Fintype.card E = 4 ^ m := by
      rw [hcard, pow_mul]
      norm_num
    omega
  have he3mod : e3 % 3 = m % 3 := by
    rw [he3]
    exact sum_four_pow_mod_three m
  have h2e3 : ω ^ (2 * e3) = ω ^ (2 * m) := by
    rw [hpow (2 * e3), hpow (2 * m)]
    congr 1
    omega
  have hS0eq : S0six E U A0 = ω ^ (2 * e3) * S0six E U A0 := by
    have hbij : (∑ x ∈ U, chi3 E (A0 (ω * x))) = ∑ x ∈ U, chi3 E (A0 x) := by
      refine Finset.sum_bij (fun x _ => ω * x) (fun x hx => hinv x hx) ?_ ?_ ?_
      · intro x1 _ x2 _ h
        exact mul_left_cancel₀ hω0 h
      · intro y hy
        refine ⟨ω ^ 2 * y, ?_, ?_⟩
        · have h1 : ω ^ 2 * y = ω * (ω * y) := by ring
          rw [h1]
          exact hinv (ω * y) (hinv y hy)
        · have h1 : ω * (ω ^ 2 * y) = ω ^ 3 * y := by ring
          rw [h1, hω3, one_mul]
      · intro x _
        rfl
    have hval : (∑ x ∈ U, chi3 E (A0 (ω * x))) = ω ^ (2 * e3) * ∑ x ∈ U, chi3 E (A0 x) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun x hx => ?_
      rw [hA x hx]
      unfold chi3
      rw [mul_pow, ← pow_mul]
    rw [hbij] at hval
    exact hval
  have hfac : (1 + ω ^ (2 * m)) * S0six E U A0 = 0 := by
    rw [add_mul, one_mul, ← h2e3, ← hS0eq]
    exact add_self_eq_zero _
  have hne1 : ω ^ (2 * m) ≠ 1 := by
    intro h1
    rw [hpow (2 * m)] at h1
    have hω1 : ω ≠ 1 := by
      intro h
      rw [h] at hω
      have h2 : (1 : E) ^ 2 + 1 + 1 = (2 : E) + 1 := by ring
      rw [h2, two_eq_zero E, zero_add] at hω
      exact one_ne_zero hω
    have hω2 : ω ^ 2 ≠ 1 := by
      intro h
      have h2 : ω ^ 3 = ω := by
        calc ω ^ 3 = ω ^ 2 * ω := by ring
          _ = 1 * ω := by rw [h]
          _ = ω := one_mul ω
      rw [hω3] at h2
      exact hω1 h2.symm
    have hmod : (2 * m) % 3 = 0 := by
      have hlt := Nat.mod_lt (2 * m) (by norm_num : 0 < 3)
      have hcases : (2 * m) % 3 = 0 ∨ (2 * m) % 3 = 1 ∨ (2 * m) % 3 = 2 := by omega
      rcases hcases with h0 | h1' | h2'
      · exact h0
      · rw [h1'] at h1
        rw [pow_one] at h1
        exact absurd h1 hω1
      · rw [h2'] at h1
        exact absurd h1 hω2
    have hdvd : 3 ∣ 2 * m := Nat.dvd_of_mod_eq_zero hmod
    rcases Nat.prime_three.dvd_mul.mp hdvd with h | h
    · revert h
      decide
    · exact h3 h
  have hne0 : 1 + ω ^ (2 * m) ≠ 0 := by
    intro h0
    exact hne1 (eq_of_add_eq_zero (by rw [add_comm]; exact h0))
  exact (mul_eq_zero.mp hfac).resolve_left hne0

end F4xSymmetry

end Char2Monodromy.Part10
