import Mathlib.Algebra.Polynomial.Derivative
import Mathlib.Algebra.Polynomial.Div
import Mathlib.Algebra.Polynomial.Coeff
import Mathlib.Algebra.Polynomial.Degree.Lemmas
import Mathlib.Algebra.Polynomial.Degree.Domain
import Mathlib.Algebra.Polynomial.Monic
import Mathlib.FieldTheory.Separable
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Algebra.Order.Archimedean.Basic

/-!
# Char2Monodromy.Part4PolySieveAndWitnesses

Upgrades of the Fruit 2 formalization (`fq-char2-chowla-monodromy`) from purely
abstract arithmetic inequalities to explicit finite-set / polynomial theorems,
together with all three core R2/R3 polynomial counterexamples.

Standalone zero-`sorry`, zero-custom-axiom Lean 4.36 module.  It imports only
`Mathlib.*` and is therefore checkable directly from source with

    lake -d <mathlib-project> env lean Char2Monodromy/Part4PolySieveAndWitnesses.lean

Contents:

1. **Proposition 6.1, unweighted per-class Selberg sieve and class-constant
   weight factoring.**
   * `selberg_quadratic_expansion`: the exact finite-set quadratic expansion
     `sum_x (sum_{d | x} lam_d)^2 = sum_{d,e} lam_d lam_e * count_div[d,e]`.
   * `selberg_quadratic_majorant_finset`: with `lam d₀ = 1` and `d₀` the only
     sieve divisor dividing a rough element, `|S| ≤ sum_{d,e} lam_d lam_e count_div[d,e]`.
   * `selberg_crt_per_class_bound`: with the exact CRT count
     `count_div[d,e] = M * gl d e / (N d * N e)` and Selberg-optimal weights,
     `|S| ≤ M / G`.
   * `class_constant_weight_factoring`: non-negative class-constant weights factor
     outside the per-class bound.
2. **Corollary 1.5, local-admissibility CRT density cutoff `z = floor(log_q(n/4))`.**
   * `sum_Icc_pow_le_two_mul`, `crt_cutoff_degree_bound`: `2 * sum_{d<=z} d pi_q(d) <= n`.
   * `geom_tail_bound`, `admissible_density_tail_bound`: the geometric tail
     `sum_{d>z} q^{-d} <= 1/((q-1) q^z)`.
   * `crt_admissible_defect_tail_bound`: the `O_{q,L}(n^{-1})` defect bound.
3. **The `F₂` non-admissible four-tuple `h = (0, 1, T, T+1+T²)`**:
   `f2_non_admissible_tuple_mod_T2`.
4. **The `F₄` parallelogram `(0, 1, ω, ω²)` with `J₄ = 0`**:
   `f4_j4_parallelogram_vanishes`.
5. **The degree-`14` `F₄` Kummer self-twist counterexample**:
   `f4_deg14_kummer_self_twist` and its five component theorems
   `kQ_natDegree`, `kQ_monic`, `kQ_derivative`, `kQ_isCoprime`, `kQ_squarefree`,
   `kQ_comp_X_add_one`, `kQ_kummer_self_twist`, `kQ_shift_omega`,
   `kQ_translation_coeff_twelve`.
-/

set_option linter.unusedVariables false

open Finset Polynomial

universe u v

namespace Char2Monodromy.Part4

/-! ## Part I: The unweighted per-class Selberg sieve and class-constant weight factoring -/

section SelbergQuadraticMajorant

/-- **Exact finite-set Selberg quadratic expansion.**
    For a finite set `S` of elements, a finite set `C` of sieve divisors, a
    divisibility relation `D d x` and real weights `lam`, the square of the
    Selberg majorant expands exactly as a double sum weighted by the number of
    `x ∈ S` divisible by both `d` and `e`. -/
theorem selberg_quadratic_expansion {α : Type u} {β : Type v} [DecidableEq β]
    (S : Finset α) (C : Finset β) (D : β → α → Prop) [DecidableRel D] (lam : β → ℝ) :
    ∑ x ∈ S, (∑ d ∈ C.filter (fun d => D d x), lam d) ^ 2 =
      ∑ d ∈ C, ∑ e ∈ C, lam d * lam e *
        ((S.filter (fun x => D d x ∧ D e x)).card : ℝ) := by
  have hpoint : ∀ d e : β, ∑ x ∈ S,
      (if D d x then lam d else 0) * (if D e x then lam e else 0) =
      lam d * lam e * ((S.filter (fun x => D d x ∧ D e x)).card : ℝ) := by
    intro d e
    have hstep : ∀ x ∈ S, (if D d x then lam d else 0) * (if D e x then lam e else 0) =
        if D d x ∧ D e x then lam d * lam e else 0 := by
      intro x _
      by_cases h1 : D d x <;> by_cases h2 : D e x <;> simp [h1, h2]
    rw [Finset.sum_congr rfl hstep, ← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
    ring
  have hsum : ∑ x ∈ S, (∑ d ∈ C.filter (fun d => D d x), lam d) ^ 2 =
      ∑ x ∈ S, ∑ d ∈ C, ∑ e ∈ C,
        (if D d x then lam d else 0) * (if D e x then lam e else 0) := by
    refine Finset.sum_congr rfl (fun x _ => ?_)
    rw [Finset.sum_filter, sq, Finset.sum_mul]
    refine Finset.sum_congr rfl (fun d _ => ?_)
    rw [Finset.mul_sum]
  rw [hsum]
  calc ∑ x ∈ S, ∑ d ∈ C, ∑ e ∈ C,
        (if D d x then lam d else 0) * (if D e x then lam e else 0)
      = ∑ d ∈ C, ∑ x ∈ S, ∑ e ∈ C,
        (if D d x then lam d else 0) * (if D e x then lam e else 0) := by
          rw [Finset.sum_comm]
    _ = ∑ d ∈ C, ∑ e ∈ C, ∑ x ∈ S,
        (if D d x then lam d else 0) * (if D e x then lam e else 0) := by
          refine Finset.sum_congr rfl (fun d _ => ?_)
          rw [Finset.sum_comm]
    _ = ∑ d ∈ C, ∑ e ∈ C, lam d * lam e *
        ((S.filter (fun x => D d x ∧ D e x)).card : ℝ) := by
          refine Finset.sum_congr rfl (fun d _ => Finset.sum_congr rfl (fun e _ => hpoint d e))

/-- **Unweighted per-class Selberg majorant.**
    Let `d₀ ∈ C` be the trivial sieve divisor with `lam d₀ = 1`, and suppose that
    every element of `S` is divisible only by `d₀` among the sieve divisors in
    `C` (this is exactly the `y`-roughness condition after the sieve support has
    been restricted to divisors of `P_y`).  Then the roughness indicator
    `1_S` is bounded pointwise by `(∑_{d | x} lam_d)²`, and consequently
    `|S| ≤ ∑_{d,e} lam_d lam_e · #{x ∈ S : d | x ∧ e | x}`. -/
theorem selberg_quadratic_majorant_finset {α : Type u} {β : Type v} [DecidableEq β]
    (S : Finset α) (C : Finset β) (D : β → α → Prop) [DecidableRel D]
    (d₀ : β) (hd₀ : d₀ ∈ C) (lam : β → ℝ) (hlam : lam d₀ = 1)
    (hone : ∀ x ∈ S, D d₀ x)
    (hrough : ∀ x ∈ S, ∀ d ∈ C, D d x → d = d₀) :
    (S.card : ℝ) ≤ ∑ d ∈ C, ∑ e ∈ C, lam d * lam e *
      ((S.filter (fun x => D d x ∧ D e x)).card : ℝ) := by
  rw [← selberg_quadratic_expansion S C D lam]
  have hcard : (S.card : ℝ) = ∑ _x ∈ S, (1 : ℝ) := by
    rw [Finset.sum_const, nsmul_eq_mul, mul_one]
  rw [hcard]
  refine Finset.sum_le_sum (fun x hx => ?_)
  have hfilt : C.filter (fun d => D d x) = {d₀} := by
    ext d
    simp only [Finset.mem_filter, Finset.mem_singleton]
    constructor
    · rintro ⟨hd, hdx⟩
      exact hrough x hx d hd hdx
    · rintro rfl
      exact ⟨hd₀, hone x hx⟩
  rw [hfilt, Finset.sum_singleton, hlam]
  norm_num

/-- **Exact CRT per-class Selberg bound.**
    When the Chinese remainder theorem gives the exact count
    `count_div[d,e] = M · gl(d,e) / (N(d) N(e))` (with `gl` the `gcd`-norm and `N`
    the multiplicative norm) and the weights `lam` attain the Selberg value
    `∑_{d,e} lam_d lam_e · gl(d,e)/(N(d)N(e)) = 1/G`, the rough count in the
    class is at most `M / G`. -/
theorem selberg_crt_per_class_bound {α : Type u} {β : Type v} [DecidableEq β]
    (S : Finset α) (C : Finset β) (D : β → α → Prop) [DecidableRel D]
    (d₀ : β) (hd₀ : d₀ ∈ C) (lam : β → ℝ) (hlam : lam d₀ = 1)
    (hone : ∀ x ∈ S, D d₀ x)
    (hrough : ∀ x ∈ S, ∀ d ∈ C, D d x → d = d₀)
    (M G : ℝ) (hG : 0 < G) (N : β → ℝ) (gl : β → β → ℝ)
    (hcount : ∀ d ∈ C, ∀ e ∈ C,
      ((S.filter (fun x => D d x ∧ D e x)).card : ℝ) = M * gl d e / (N d * N e))
    (hselberg : ∑ d ∈ C, ∑ e ∈ C, lam d * lam e * (gl d e / (N d * N e)) = 1 / G) :
    (S.card : ℝ) ≤ M / G := by
  have h1 := selberg_quadratic_majorant_finset S C D d₀ hd₀ lam hlam hone hrough
  have h2 : ∑ d ∈ C, ∑ e ∈ C, lam d * lam e *
      ((S.filter (fun x => D d x ∧ D e x)).card : ℝ) =
      M * ∑ d ∈ C, ∑ e ∈ C, lam d * lam e * (gl d e / (N d * N e)) := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl (fun d hd => ?_)
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl (fun e he => ?_)
    rw [hcount d hd e he]
    ring
  rw [h2, hselberg] at h1
  have h3 : M * (1 / G) = M / G := by ring
  rwa [h3] at h1

/-- **Class-constant weight factoring.**
    If every unit class `c ∈ I` satisfies the per-class bound `S c ≤ B` and the
    weights `W c` are non-negative, then the weighted total is bounded by
    `B · ∑_c W(c)`, i.e. the class-constant weight factors outside the
    per-class Selberg bound. -/
theorem class_constant_weight_factoring {U : Type u} (I : Finset U)
    (W S : U → ℝ) (B : ℝ)
    (hW : ∀ c ∈ I, 0 ≤ W c) (hS : ∀ c ∈ I, S c ≤ B) :
    ∑ c ∈ I, W c * S c ≤ B * ∑ c ∈ I, W c := by
  calc ∑ c ∈ I, W c * S c ≤ ∑ c ∈ I, W c * B := by
        refine Finset.sum_le_sum (fun c hc => ?_)
        exact mul_le_mul_of_nonneg_left (hS c hc) (hW c hc)
    _ = (∑ c ∈ I, W c) * B := by rw [Finset.sum_mul]
    _ = B * ∑ c ∈ I, W c := mul_comm _ _

end SelbergQuadraticMajorant

/-! ## Part II: The local-admissibility CRT density cutoff -/

section CRTCutoff

/-- **Geometric degree sum bound**: for `q ≥ 2`,
    `∑_{d=1}^{z} q^d ≤ 2 q^z`. -/
theorem sum_Icc_pow_le_two_mul {q : ℕ} (hq : 2 ≤ q) (z : ℕ) :
    ∑ d ∈ Finset.Icc 1 z, q ^ d ≤ 2 * q ^ z := by
  induction z with
  | zero => simp
  | succ z ih =>
    rw [Finset.sum_Icc_succ_top (f := fun d => q ^ d) (by omega)]
    have hq' : 2 + q ≤ 2 * q := by omega
    calc ∑ d ∈ Finset.Icc 1 z, q ^ d + q ^ (z + 1)
        ≤ 2 * q ^ z + q ^ (z + 1) := Nat.add_le_add_right ih _
      _ = q ^ z * (2 + q) := by rw [Nat.pow_succ]; ring
      _ ≤ q ^ z * (2 * q) := Nat.mul_le_mul_left _ hq'
      _ = 2 * q ^ (z + 1) := by rw [Nat.pow_succ]; ring

/-- **Corollary 1.5 CRT cutoff degree bound.**
    With `z = ⌊log_q(n/4)⌋`, the cutoff satisfies `4 q^z ≤ n`.  If the
    prime-count inequality gives `∑_{d=1}^{z} d · pi_q(d) ≤ ∑_{d=1}^{z} q^d`,
    then `2 · deg P_{≤ z} = 2 ∑_{d=1}^{z} d · pi_q(d) ≤ n`, which is exactly the
    range in which the CRT count `q^{n-2deg P}` has no remainder. -/
theorem crt_cutoff_degree_bound {q : ℕ} (hq : 2 ≤ q) {z : ℕ} (_hz : 1 ≤ z) {n : ℕ}
    (hn : 4 * q ^ z ≤ n) (piq : ℕ → ℕ)
    (hpi : ∑ d ∈ Finset.Icc 1 z, d * piq d ≤ ∑ d ∈ Finset.Icc 1 z, q ^ d) :
    2 * (∑ d ∈ Finset.Icc 1 z, d * piq d) ≤ n := by
  calc 2 * (∑ d ∈ Finset.Icc 1 z, d * piq d)
      ≤ 2 * (∑ d ∈ Finset.Icc 1 z, q ^ d) := Nat.mul_le_mul_left 2 hpi
    _ ≤ 2 * (2 * q ^ z) := Nat.mul_le_mul_left 2 (sum_Icc_pow_le_two_mul hq z)
    _ = 4 * q ^ z := by ring
    _ ≤ n := hn

/-- **Finite geometric sum bound**: for `0 < x < 1`,
    `∑_{i < n} x^i ≤ (1 - x)⁻¹`. -/
lemma geom_sum_range_le {x : ℝ} (hx0 : 0 < x) (hx1 : x < 1) (n : ℕ) :
    ∑ i ∈ Finset.range n, x ^ i ≤ (1 - x)⁻¹ := by
  have hsub : 0 < 1 - x := by linarith
  have hmul : (∑ i ∈ Finset.range n, x ^ i) * (1 - x) = 1 - x ^ n :=
    geom_sum_mul_neg x n
  have hpow : 0 ≤ x ^ n := pow_nonneg (le_of_lt hx0) n
  have hle : (∑ i ∈ Finset.range n, x ^ i) * (1 - x) ≤ 1 := by linarith
  have h2 : ∑ i ∈ Finset.range n, x ^ i ≤ 1 / (1 - x) := (le_div_iff₀ hsub).mpr hle
  rwa [one_div] at h2

/-- **Geometric tail bound**: for `q ≥ 2`,
    `∑_{d = z+1}^{N} q^{-d} ≤ 1 / ((q-1) q^z)`. -/
theorem geom_tail_bound {q : ℕ} (hq : 2 ≤ q) (z N : ℕ) (hz : z ≤ N) :
    ∑ d ∈ Finset.Ico (z + 1) (N + 1), ((q : ℝ) ^ (-(d : ℤ))) ≤
      1 / (((q : ℝ) - 1) * (q : ℝ) ^ z) := by
  have hq0 : (0 : ℝ) < (q : ℝ) := by exact_mod_cast (by omega : 0 < q)
  have hqne : (q : ℝ) ≠ 0 := ne_of_gt hq0
  have hq1 : (1 : ℝ) < (q : ℝ) := by exact_mod_cast (by omega : 1 < q)
  have hinv_pos : (0 : ℝ) < (q : ℝ)⁻¹ := inv_pos.mpr hq0
  have hinv_lt : (q : ℝ)⁻¹ < 1 := inv_lt_one_of_one_lt₀ hq1
  have hrew : ∑ d ∈ Finset.Ico (z + 1) (N + 1), ((q : ℝ) ^ (-(d : ℤ))) =
      ((q : ℝ) ^ (-((z : ℤ) + 1))) * ∑ i ∈ Finset.range (N - z), ((q : ℝ)⁻¹) ^ i := by
    rw [Finset.sum_Ico_eq_sum_range]
    have hsub : N + 1 - (z + 1) = N - z := by omega
    rw [hsub, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    have h1 : ((q : ℝ) ^ (-(((z + 1 + i : ℕ) : ℤ)))) =
        (q : ℝ) ^ (-((z : ℤ) + 1)) * ((q : ℝ)⁻¹) ^ i := by
      have h2 : ((q : ℝ) ^ (-(((z + 1 + i : ℕ) : ℤ)))) =
          (q : ℝ) ^ (-((z : ℤ) + 1)) * ((q : ℝ) ^ (-(i : ℤ))) := by
        rw [← zpow_add₀ hqne]
        congr 1
        omega
      rw [h2]
      simp only [zpow_neg, zpow_natCast, inv_pow]
    rw [h1]
  rw [hrew]
  have hgeom : ∑ i ∈ Finset.range (N - z), ((q : ℝ)⁻¹) ^ i ≤ (1 - (q : ℝ)⁻¹)⁻¹ :=
    geom_sum_range_le hinv_pos hinv_lt (N - z)
  have hzpow_nn : (0 : ℝ) ≤ (q : ℝ) ^ (-((z : ℤ) + 1)) := zpow_nonneg (le_of_lt hq0) _
  have hmul : ((q : ℝ) ^ (-((z : ℤ) + 1))) * ∑ i ∈ Finset.range (N - z), ((q : ℝ)⁻¹) ^ i
      ≤ ((q : ℝ) ^ (-((z : ℤ) + 1))) * (1 - (q : ℝ)⁻¹)⁻¹ :=
    mul_le_mul_of_nonneg_left hgeom hzpow_nn
  refine le_trans hmul (le_of_eq ?_)
  have hsub : 1 - (q : ℝ)⁻¹ = ((q : ℝ) - 1) / (q : ℝ) := by field_simp
  have hzp : ((q : ℝ) ^ (-((z : ℤ) + 1))) = ((q : ℝ) ^ z * (q : ℝ))⁻¹ := by
    rw [zpow_neg, zpow_add₀ hqne, zpow_natCast, zpow_one]
  rw [hsub, hzp]
  have hq1' : (q : ℝ) - 1 ≠ 0 := by linarith
  have hpow : (q : ℝ) ^ z ≠ 0 := pow_ne_zero z hqne
  field_simp

/-- **Corollary 1.5 admissible-density tail bound** (Section 6.4 of the paper).
    For `q ≥ 2` and `z ≤ n/2`, the geometric tail satisfies
    `∑_{d=z+1}^{⌊n/2⌋} q^{-d} ≤ 1/((q-1) q^z)`. -/
theorem admissible_density_tail_bound {q : ℕ} (hq : 2 ≤ q) (n z : ℕ) (hz : z ≤ n / 2) :
    ∑ d ∈ Finset.Ico (z + 1) (n / 2 + 1), ((q : ℝ) ^ (-(d : ℤ))) ≤
      1 / (((q : ℝ) - 1) * (q : ℝ) ^ z) :=
  geom_tail_bound hq z (n / 2) hz

/-- **The `O_{q,L}(n^{-1})` CRT defect bound.**
    Let `A_z` be the CRT-admissible set and `Adm ⊆ A_z` the fully admissible
    set.  If the CRT count gives
    `|A_z \ Adm| ≤ L · ∑_{d=z+1}^{⌊n/2⌋} pi_q(d) q^{n-2d}` and the prime-count
    inequality `pi_q(d) ≤ q^d / d` holds, then
    `|A_z \ Adm| ≤ L · q^n / ((q-1) q^z)`, which is `O_{q,L}(n^{-1})` since
    `q^z ≍ n`. -/
theorem crt_admissible_defect_tail_bound {α : Type u} [DecidableEq α]
    (A Adm : Finset α) (L : ℝ) (hL : 0 ≤ L)
    {q : ℕ} (hq : 2 ≤ q) (n z : ℕ) (hz : z ≤ n / 2) (piq : ℕ → ℝ)
    (hpi : ∀ d, 1 ≤ d → piq d ≤ ((q : ℝ) ^ d) / (d : ℝ))
    (hdefect : ((A \ Adm).card : ℝ) ≤
      L * ∑ d ∈ Finset.Ico (z + 1) (n / 2 + 1), piq d * (q : ℝ) ^ (n - 2 * d)) :
    ((A \ Adm).card : ℝ) ≤ L * ((q : ℝ) ^ n / (((q : ℝ) - 1) * (q : ℝ) ^ z)) := by
  have hq0 : (0 : ℝ) < (q : ℝ) := by exact_mod_cast (by omega : 0 < q)
  have hqne : (q : ℝ) ≠ 0 := ne_of_gt hq0
  have hqge1 : (1 : ℝ) ≤ (q : ℝ) := by exact_mod_cast (by omega : 1 ≤ q)
  have hpt : ∀ d ∈ Finset.Ico (z + 1) (n / 2 + 1),
      piq d * (q : ℝ) ^ (n - 2 * d) ≤ (q : ℝ) ^ n * ((q : ℝ) ^ (-(d : ℤ))) := by
    intro d hd
    have hd1 : 1 ≤ d := by
      simp only [Finset.mem_Ico] at hd
      omega
    have hd2 : 2 * d ≤ n := by
      simp only [Finset.mem_Ico] at hd
      omega
    have hpi_d : piq d ≤ ((q : ℝ) ^ d) / (d : ℝ) := hpi d hd1
    have hpow_nn : (0 : ℝ) ≤ (q : ℝ) ^ (n - 2 * d) := pow_nonneg (le_of_lt hq0) _
    have hstep1 : piq d * (q : ℝ) ^ (n - 2 * d) ≤
        ((q : ℝ) ^ d / (d : ℝ)) * (q : ℝ) ^ (n - 2 * d) :=
      mul_le_mul_of_nonneg_right hpi_d hpow_nn
    have hstep2 : ((q : ℝ) ^ d / (d : ℝ)) * (q : ℝ) ^ (n - 2 * d) =
        ((q : ℝ) ^ (n - d)) / (d : ℝ) := by
      have hdn : d + (n - 2 * d) = n - d := by omega
      rw [div_mul_eq_mul_div, ← pow_add, hdn]
    have hstep3 : ((q : ℝ) ^ (n - d)) / (d : ℝ) ≤ (q : ℝ) ^ (n - d) := by
      have hp : (0 : ℝ) ≤ (q : ℝ) ^ (n - d) := pow_nonneg (le_of_lt hq0) _
      have hdpos : (0 : ℝ) < (d : ℝ) := by exact_mod_cast (by omega : 0 < d)
      exact div_le_self hp (by exact_mod_cast (by omega : 1 ≤ d))
    have hstep4 : (q : ℝ) ^ (n - d) = (q : ℝ) ^ n * ((q : ℝ) ^ (-(d : ℤ))) := by
      rw [zpow_neg, zpow_natCast]
      have hnd : n - d + d = n := by omega
      have hpow : (q : ℝ) ^ n = (q : ℝ) ^ (n - d) * (q : ℝ) ^ d := by
        rw [← pow_add, hnd]
      rw [hpow, mul_assoc, mul_inv_cancel₀ (pow_ne_zero d hqne), mul_one]
    calc piq d * (q : ℝ) ^ (n - 2 * d)
        ≤ ((q : ℝ) ^ d / (d : ℝ)) * (q : ℝ) ^ (n - 2 * d) := hstep1
      _ = ((q : ℝ) ^ (n - d)) / (d : ℝ) := hstep2
      _ ≤ (q : ℝ) ^ (n - d) := hstep3
      _ = (q : ℝ) ^ n * ((q : ℝ) ^ (-(d : ℤ))) := hstep4
  have hsum : ∑ d ∈ Finset.Ico (z + 1) (n / 2 + 1), piq d * (q : ℝ) ^ (n - 2 * d) ≤
      (q : ℝ) ^ n * ∑ d ∈ Finset.Ico (z + 1) (n / 2 + 1), ((q : ℝ) ^ (-(d : ℤ))) := by
    rw [Finset.mul_sum]
    exact Finset.sum_le_sum hpt
  have htail := admissible_density_tail_bound hq n z hz
  have hsum2 : ∑ d ∈ Finset.Ico (z + 1) (n / 2 + 1), piq d * (q : ℝ) ^ (n - 2 * d) ≤
      (q : ℝ) ^ n * (1 / (((q : ℝ) - 1) * (q : ℝ) ^ z)) :=
    le_trans hsum (mul_le_mul_of_nonneg_left htail (pow_nonneg (le_of_lt hq0) n))
  have hmul : L * ∑ d ∈ Finset.Ico (z + 1) (n / 2 + 1), piq d * (q : ℝ) ^ (n - 2 * d) ≤
      L * ((q : ℝ) ^ n * (1 / (((q : ℝ) - 1) * (q : ℝ) ^ z))) :=
    mul_le_mul_of_nonneg_left hsum2 hL
  refine le_trans hdefect (le_trans hmul (le_of_eq ?_))
  ring

end CRTCutoff

/-! ## Part III: The `F₂` non-admissible four-tuple -/

section F2NonAdmissible

/-- The four shifts `h = (0, 1, T, T + 1 + T²)` over `𝔽₂[T]`. -/
noncomputable def h0 : (ZMod 2)[X] := 0
noncomputable def h1 : (ZMod 2)[X] := 1
noncomputable def h2 : (ZMod 2)[X] := X
noncomputable def h3 : (ZMod 2)[X] := X + 1 + X ^ 2

lemma zmod2_eq_zero_or_one (a : ZMod 2) : a = 0 ∨ a = 1 := by
  revert a; decide

lemma X_sq_dvd_iff_coeff (G : (ZMod 2)[X]) :
    X ^ 2 ∣ G ↔ G.coeff 0 = 0 ∧ G.coeff 1 = 0 := by
  rw [X_pow_dvd_iff]
  constructor
  · intro h
    exact ⟨h 0 (by omega), h 1 (by omega)⟩
  · rintro ⟨h0, h1⟩ d hd
    rcases d with _ | _ | d
    · exact h0
    · exact h1
    · omega

lemma h3_coeff0 : (X + 1 + X ^ 2 : (ZMod 2)[X]).coeff 0 = 1 := by
  simp only [coeff_add, coeff_X, coeff_one, coeff_X_pow]
  norm_num

lemma h3_coeff1 : (X + 1 + X ^ 2 : (ZMod 2)[X]).coeff 1 = 1 := by
  simp only [coeff_add, coeff_X, coeff_one, coeff_X_pow]
  norm_num

lemma h3_coeff2 : (X + 1 + X ^ 2 : (ZMod 2)[X]).coeff 2 = 1 := by
  simp only [coeff_add, coeff_X, coeff_one, coeff_X_pow]
  norm_num

lemma h0_ne_h1 : h0 ≠ h1 := by
  intro h
  have hc := congr_arg (fun p : (ZMod 2)[X] => p.coeff 0) h
  rw [h0, h1, coeff_zero, coeff_one] at hc
  norm_num at hc

lemma h0_ne_h2 : h0 ≠ h2 := by
  intro h
  have hc := congr_arg (fun p : (ZMod 2)[X] => p.coeff 1) h
  rw [h0, h2, coeff_zero, coeff_X] at hc
  norm_num at hc

lemma h0_ne_h3 : h0 ≠ h3 := by
  intro h
  have hc := congr_arg (fun p : (ZMod 2)[X] => p.coeff 0) h
  rw [h0, h3, coeff_zero, h3_coeff0] at hc
  norm_num at hc

lemma h1_ne_h2 : h1 ≠ h2 := by
  intro h
  have hc := congr_arg (fun p : (ZMod 2)[X] => p.coeff 1) h
  rw [h1, h2, coeff_one, coeff_X] at hc
  norm_num at hc

lemma h1_ne_h3 : h1 ≠ h3 := by
  intro h
  have hc := congr_arg (fun p : (ZMod 2)[X] => p.coeff 2) h
  rw [h1, h3, coeff_one, h3_coeff2] at hc
  norm_num at hc

lemma h2_ne_h3 : h2 ≠ h3 := by
  intro h
  have hc := congr_arg (fun p : (ZMod 2)[X] => p.coeff 2) h
  rw [h2, h3, coeff_X, h3_coeff2] at hc
  norm_num at hc

/-- **The `𝔽₂` non-admissible four-tuple.**
    The tuple `h = (0, 1, T, T+1+T²)` is pairwise distinct, and for **every**
    `F ∈ 𝔽₂[T]` one of `F, F+1, F+T, F+(T+1+T²)` is divisible by `T²`.  Since
    `T²` is the square of the prime `T`, this forces
    `μ²(F + h_j) = 0` for some `j`, i.e. `M_n^{adm} = ∅` for every `n`. -/
theorem f2_non_admissible_tuple_mod_T2 :
    (h0 ≠ h1 ∧ h0 ≠ h2 ∧ h0 ≠ h3 ∧ h1 ≠ h2 ∧ h1 ≠ h3 ∧ h2 ≠ h3) ∧
    ∀ F : (ZMod 2)[X],
      X ^ 2 ∣ F ∨ X ^ 2 ∣ (F + 1) ∨ X ^ 2 ∣ (F + X) ∨ X ^ 2 ∣ (F + (X + 1 + X ^ 2)) := by
  refine ⟨⟨h0_ne_h1, h0_ne_h2, h0_ne_h3, h1_ne_h2, h1_ne_h3, h2_ne_h3⟩, fun F => ?_⟩
  rcases zmod2_eq_zero_or_one (F.coeff 0) with h0' | h0' <;>
    rcases zmod2_eq_zero_or_one (F.coeff 1) with h1' | h1'
  · left; rw [X_sq_dvd_iff_coeff]; exact ⟨h0', h1'⟩
  · right; right; left; rw [X_sq_dvd_iff_coeff]
    refine ⟨?_, ?_⟩
    · simp only [coeff_add, coeff_X, h0']; decide
    · simp only [coeff_add, coeff_X, h1']; decide
  · right; left; rw [X_sq_dvd_iff_coeff]
    refine ⟨?_, ?_⟩
    · simp only [coeff_add, coeff_one, h0']; decide
    · simp only [coeff_add, coeff_one, h1']; decide
  · right; right; right; rw [X_sq_dvd_iff_coeff]
    refine ⟨?_, ?_⟩
    · rw [coeff_add, h3_coeff0, h0']; decide
    · rw [coeff_add, h3_coeff1, h1']; decide

end F2NonAdmissible

/-! ## Part IV: The explicit field `F₄` and the parallelogram `(0, 1, ω, ω²)` -/

/-- The field `F₄ = 𝔽₂[ω]/(ω² + ω + 1)` as an explicit four-element type. -/
inductive F4 : Type
  | zero : F4
  | one : F4
  | w : F4
  | w2 : F4
  deriving DecidableEq, Repr

namespace F4

/-- Addition on `F₄` (the `𝔽₂`-vector-space XOR on the basis `1, ω`). -/
def add : F4 → F4 → F4
  | .zero, a => a
  | .one, .zero => .one
  | .one, .one => .zero
  | .one, .w => .w2
  | .one, .w2 => .w
  | .w, .zero => .w
  | .w, .one => .w2
  | .w, .w => .zero
  | .w, .w2 => .one
  | .w2, .zero => .w2
  | .w2, .one => .w
  | .w2, .w => .one
  | .w2, .w2 => .zero

/-- Multiplication on `F₄` (`ω² = ω + 1`, `ω³ = 1`). -/
def mul : F4 → F4 → F4
  | .zero, _ => .zero
  | _, .zero => .zero
  | .one, a => a
  | a, .one => a
  | .w, .w => .w2
  | .w, .w2 => .one
  | .w2, .w => .one
  | .w2, .w2 => .w

/-- Multiplicative inverse on `F₄`. -/
def inv : F4 → F4
  | .zero => .zero
  | .one => .one
  | .w => .w2
  | .w2 => .w

instance : Zero F4 := ⟨.zero⟩
instance : One F4 := ⟨.one⟩
instance : Add F4 := ⟨add⟩
instance : Mul F4 := ⟨mul⟩
instance : Neg F4 := ⟨id⟩
instance : Sub F4 := ⟨add⟩
instance : Inv F4 := ⟨inv⟩
instance : Div F4 := ⟨fun a b => mul a (inv b)⟩
instance : NatCast F4 := ⟨fun n => if n % 2 = 0 then .zero else .one⟩
instance : IntCast F4 := ⟨fun n => if n.natAbs % 2 = 0 then .zero else .one⟩

instance : Fintype F4 where
  elems := {.zero, .one, .w, .w2}
  complete := by rintro (_ | _ | _ | _) <;> simp

instance : CommRing F4 where
  add := add
  add_assoc := by decide
  zero := .zero
  zero_add := by decide
  add_zero := by decide
  nsmul := nsmulRec
  nsmul_zero := by intros; rfl
  nsmul_succ := by intros; rfl
  neg := id
  sub := add
  sub_eq_add_neg := by decide
  zsmul := zsmulRec
  zsmul_zero' := by intros; rfl
  zsmul_succ' := by intros; rfl
  zsmul_neg' := by intros; rfl
  neg_add_cancel := by decide
  add_comm := by decide
  mul := mul
  left_distrib := by decide
  right_distrib := by decide
  zero_mul := by decide
  mul_zero := by decide
  mul_assoc := by decide
  one := .one
  one_mul := by decide
  mul_one := by decide
  npow := npowRec
  npow_zero := by intros; rfl
  npow_succ := by intros; rfl
  natCast := fun n => if n % 2 = 0 then .zero else .one
  natCast_zero := by decide
  natCast_succ := by
    intro n
    change (if (n + 1) % 2 = 0 then F4.zero else F4.one) =
      (if n % 2 = 0 then F4.zero else F4.one) + F4.one
    rcases Nat.mod_two_eq_zero_or_one n with h | h
    · have h1 : (n + 1) % 2 = 1 := by omega
      simp [h, h1]; rfl
    · have h1 : (n + 1) % 2 = 0 := by omega
      simp [h, h1]; rfl
  intCast := fun n => if n.natAbs % 2 = 0 then .zero else .one
  intCast_ofNat := by
    intro n
    change (if (n : ℤ).natAbs % 2 = 0 then F4.zero else F4.one) =
      (if n % 2 = 0 then F4.zero else F4.one)
    simp [Int.natAbs_natCast]
  intCast_negSucc := by
    intro n
    change (if (Int.negSucc n).natAbs % 2 = 0 then F4.zero else F4.one) =
      -(if (n + 1) % 2 = 0 then F4.zero else F4.one)
    have hn : (Int.negSucc n).natAbs = n + 1 := by
      rw [Int.negSucc_eq, Int.natAbs_neg]
      have h2 : ((n : ℤ) + 1) = ((n + 1 : ℕ) : ℤ) := by push_cast; rfl
      rw [h2, Int.natAbs_natCast]
    rw [hn]
    rfl
  mul_comm := by decide

instance : IsDomain F4 where
  mul_left_cancel_of_ne_zero := by
    intro a ha
    show ∀ b c, a * b = a * c → b = c
    revert a
    decide
  mul_right_cancel_of_ne_zero := by
    intro a ha
    show ∀ b c, b * a = c * a → b = c
    revert a
    decide
  exists_pair_ne := ⟨.zero, .one, by decide⟩

instance : CharP F4 2 where
  cast_eq_zero_iff := by
    intro x
    change (if x % 2 = 0 then F4.zero else F4.one) = F4.zero ↔ 2 ∣ x
    rw [Nat.dvd_iff_mod_eq_zero]
    by_cases h : x % 2 = 0
    · simp [h]
    · simp [h, show (F4.one : F4) ≠ F4.zero by decide]

lemma isField : IsField F4 where
  exists_pair_ne := ⟨.zero, .one, by decide⟩
  mul_comm := by decide
  mul_inv_cancel := by decide

end F4

/-- The primitive cube root of unity `ω ∈ F₄`. -/
def ω : F4 := F4.w

lemma ω_sq : ω ^ 2 + ω + 1 = 0 := by decide
lemma ω_ne_zero : (ω : F4) ≠ 0 := by decide
lemma ω_ne_one : (ω : F4) ≠ 1 := by decide
lemma ω_sq_ne_one : (ω : F4) ^ 2 ≠ 1 := by decide
lemma ω_sq_ne_zero : (ω : F4) ^ 2 ≠ 0 := by decide
lemma ω_sq_ne_ω : (ω : F4) ^ 2 ≠ ω := by decide
lemma ω_cube : (ω : F4) ^ 3 = 1 := by decide

/-- The first elementary symmetric function. -/
def e1 (a b c d : F4) : F4 := a + b + c + d

/-- The second elementary symmetric function. -/
def e2 (a b c d : F4) : F4 := a * b + a * c + a * d + b * c + b * d + c * d

/-- The third elementary symmetric function. -/
def e3 (a b c d : F4) : F4 := a * b * c + a * b * d + a * c * d + b * c * d

/-- The quartic invariant `J₄(a,b,c,d) = e₂² + e₁ e₃`. -/
def J4 (a b c d : F4) : F4 := e2 a b c d ^ 2 + e1 a b c d * e3 a b c d

/-- **The `F₄` parallelogram counterexample to the `e₁ = 0` non-vanishing claim.**
    Over `F₄` the tuple `(0, 1, ω, ω²)` is pairwise distinct, has `e₁ = 0` and
    `e₂ = 0`, and therefore `J₄(0, 1, ω, ω²) = 0`.  Thus Proposition `prop:J4`
    needs `r` odd. -/
theorem f4_j4_parallelogram_vanishes :
    ((0 : F4) ≠ 1 ∧ (0 : F4) ≠ ω ∧ (0 : F4) ≠ ω ^ 2 ∧ (1 : F4) ≠ ω ∧ (1 : F4) ≠ ω ^ 2 ∧
      ω ≠ ω ^ 2) ∧
    e1 0 1 ω (ω ^ 2) = 0 ∧ e2 0 1 ω (ω ^ 2) = 0 ∧ J4 0 1 ω (ω ^ 2) = 0 := by
  decide

/-! ## Part V: The degree-`14` `F₄` Kummer self-twist counterexample -/

section F4Kummer

noncomputable instance : Field F4 := F4.isField.toField

/-- `p(X) = ω X⁴ + X³ + ω` over `F₄[X]`. -/
noncomputable def kp : F4[X] := C ω * X ^ 4 + X ^ 3 + C ω

/-- `b(X) = p(X + 1)`. -/
noncomputable def kb : F4[X] := kp.comp (X + 1)

/-- `Q(X) = p(X) · (p(X)³ + b(X)³)`, of degree `14`. -/
noncomputable def kQ : F4[X] := kp * (kp ^ 3 + kb ^ 3)

/-- The part of the expansion of `Q` of degree at most `11`. -/
noncomputable def Qlow : F4[X] :=
  C ω * X + X ^ 3 + C ω * X ^ 5 + X ^ 6 + C ω * X ^ 6 + C ω * X ^ 7 + X ^ 8 + C ω * X ^ 8 +
  X ^ 9 + X ^ 10 + X ^ 11

/-- The part of the expansion of `Q` of degree at most `13`. -/
noncomputable def Qrest : F4[X] := C ω * X ^ 13 + X ^ 12 + Qlow

/-- The full expansion of `Q`. -/
noncomputable def Qe : F4[X] := X ^ 14 + Qrest

/-- The full expansion of `Q'`. -/
noncomputable def Qe' : F4[X] :=
  C ω + X ^ 2 + C ω * X ^ 4 + C ω * X ^ 6 + X ^ 8 + X ^ 10 + C ω * X ^ 12

/-- The Bézout coefficient `u` with `u Q + v Q' = 1`. -/
noncomputable def kU : F4[X] :=
  C ω * X ^ 2 + X ^ 4 + C ω * X ^ 4 + C ω * X ^ 6 + X ^ 8 + C ω * X ^ 8 + C ω * X ^ 10

/-- The Bézout coefficient `v` with `u Q + v Q' = 1`. -/
noncomputable def kV : F4[X] :=
  1 + C ω + C ω * X ^ 2 + C ω * X ^ 3 + C ω * X ^ 4 + X ^ 5 + C ω * X ^ 5 + C ω * X ^ 7 +
  X ^ 8 + X ^ 9 + C ω * X ^ 9 + C ω * X ^ 11 + X ^ 12

lemma two_eq_zero : (2 : F4[X]) = 0 := CharP.cast_eq_zero F4[X] 2
lemma three_eq_one : (3 : F4[X]) = 1 := by
  rw [show (3 : F4[X]) = 1 + 2 by norm_num, two_eq_zero, add_zero]
lemma four_eq_zero : (4 : F4[X]) = 0 := by
  rw [show (4 : F4[X]) = 2 * 2 by norm_num, two_eq_zero, zero_mul]

lemma Cω_sq : (C ω : F4[X]) ^ 2 = C ω + 1 := by
  rw [sq, ← map_mul, show ω * ω = ω + 1 by decide, map_add, map_one]

lemma kb_eq : kb = C ω * X ^ 4 + X ^ 3 + X ^ 2 + X + 1 := by
  have h4 : (X + 1 : F4[X]) ^ 4 = X ^ 4 + 1 := by
    calc (X + 1 : F4[X]) ^ 4 = ((X + 1) ^ 2) ^ 2 := by ring
      _ = (X ^ 2 + 1) ^ 2 := by rw [add_pow_char, one_pow]
      _ = X ^ 4 + 1 := by rw [add_pow_char, one_pow]; ring
  have h3 : (X + 1 : F4[X]) ^ 3 = X ^ 3 + X ^ 2 + X + 1 := by
    calc (X + 1 : F4[X]) ^ 3 = (X + 1) ^ 2 * (X + 1) := by ring
      _ = (X ^ 2 + 1) * (X + 1) := by rw [add_pow_char, one_pow]
      _ = X ^ 3 + X ^ 2 + X + 1 := by ring
  unfold kb
  simp only [kp, add_comp, mul_comp, pow_comp, C_comp, X_comp]
  rw [h4, h3]
  linear_combination C ω * two_eq_zero

lemma kQ_eq : kQ = Qe := by
  rw [show kQ = kp * (kp ^ 3 + kb ^ 3) from rfl, kb_eq]
  simp only [kp, Qe, Qrest, Qlow]
  linear_combination
    (2 + 1 * C ω + 1 * C ω ^ 2 + 4 * X ^ 3 + 4 * C ω * X ^ 3 + 11 * X ^ 4 + 4 * C ω * X ^ 4 + 4 * C ω ^ 2 * X ^ 4 + 6 * X ^ 5 + 15 * X ^ 6 + 24 * X ^ 7 + 12 * C ω * X ^ 7 + 27 * X ^ 8 + 9 * C ω * X ^ 8 + 6 * C ω ^ 2 * X ^ 8 + 15 * X ^ 9 + 3 * C ω * X ^ 9 + 27 * X ^ 10 + 3 * C ω * X ^ 10 + 30 * X ^ 11 + 15 * C ω * X ^ 11 + 25 * X ^ 12 + 8 * C ω * X ^ 12 + 5 * C ω ^ 2 * X ^ 12 + 12 * X ^ 13 + 3 * C ω * X ^ 13 + 15 * X ^ 14 + 3 * C ω * X ^ 14 + 8 * X ^ 15 + 8 * C ω * X ^ 15 + 4 * X ^ 16 + 2 * C ω * X ^ 16 + 2 * C ω ^ 2 * X ^ 16) * Cω_sq + (1 + 2 * C ω + 1 * C ω * X + 3 * C ω * X ^ 2 + 2 * X ^ 3 + 9 * C ω * X ^ 3 + 7 * X ^ 4 + 14 * C ω * X ^ 4 + 6 * X ^ 5 + 10 * C ω * X ^ 5 + 12 * X ^ 6 + 15 * C ω * X ^ 6 + 18 * X ^ 7 + 27 * C ω * X ^ 7 + 19 * X ^ 8 + 28 * C ω * X ^ 8 + 12 * X ^ 9 + 22 * C ω * X ^ 9 + 16 * X ^ 10 + 26 * C ω * X ^ 10 + 16 * X ^ 11 + 30 * C ω * X ^ 11 + 13 * X ^ 12 + 21 * C ω * X ^ 12 + 6 * X ^ 13 + 11 * C ω * X ^ 13 + 7 * X ^ 14 + 9 * C ω * X ^ 14 + 4 * X ^ 15 + 8 * C ω * X ^ 15 + 2 * X ^ 16 + 3 * C ω * X ^ 16) * two_eq_zero

lemma kp_derivative : kp.derivative = X ^ 2 := by
  simp only [kp, derivative_add, derivative_mul, derivative_C, derivative_X_pow]
  rw [show ((4 : ℕ) : F4) = 0 by decide, show ((3 : ℕ) : F4) = 1 by decide]
  simp

lemma kb_derivative : kb.derivative = X ^ 2 + 1 := by
  rw [kb_eq]
  simp only [derivative_add, derivative_mul, derivative_C, derivative_X_pow, derivative_X,
    derivative_one]
  rw [show ((4 : ℕ) : F4) = 0 by decide, show ((3 : ℕ) : F4) = 1 by decide,
    show ((2 : ℕ) : F4) = 0 by decide]
  simp

lemma b2S_eq : kb ^ 2 * (kp.derivative * kb + kp * kb.derivative) = Qe' := by
  rw [kp_derivative, kb_derivative, kb_eq]
  simp only [kp, Qe']
  linear_combination
    (2 * X ^ 4 + 2 * X ^ 5 + 4 * X ^ 6 + 4 * X ^ 7 + 5 * X ^ 8 + 1 * C ω * X ^ 8 + 4 * X ^ 9 + 8 * X ^ 10 + 1 * C ω * X ^ 10 + 8 * X ^ 11 + 6 * X ^ 12 + 1 * C ω * X ^ 12 + 6 * X ^ 13 + 2 * X ^ 14 + 2 * C ω * X ^ 14) * Cω_sq + (1 * C ω * X + 2 * C ω * X ^ 2 + 2 * X ^ 3 + 3 * C ω * X ^ 3 + 5 * X ^ 4 + 4 * C ω * X ^ 4 + 8 * X ^ 5 + 5 * C ω * X ^ 5 + 11 * X ^ 6 + 7 * C ω * X ^ 6 + 11 * X ^ 7 + 10 * C ω * X ^ 7 + 10 * X ^ 8 + 12 * C ω * X ^ 8 + 7 * X ^ 9 + 13 * C ω * X ^ 9 + 6 * X ^ 10 + 13 * C ω * X ^ 10 + 5 * X ^ 11 + 9 * C ω * X ^ 11 + 3 * X ^ 12 + 6 * C ω * X ^ 12 + 3 * X ^ 13 + 3 * C ω * X ^ 13 + 1 * X ^ 14 + 2 * C ω * X ^ 14) * two_eq_zero

lemma kQ_derivative : kQ.derivative = kb ^ 2 * (kp.derivative * kb + kp * kb.derivative) := by
  unfold kQ
  simp only [derivative_mul, derivative_add, derivative_pow]
  rw [show ((3 : ℕ) : F4) = 1 by decide, map_one, one_mul, one_mul,
    show (3 : ℕ) - 1 = 2 by decide]
  linear_combination (kp ^ 3 * kp.derivative) * two_eq_zero

lemma bezout : kU * Qe + kV * Qe' = 1 := by
  simp only [Qe, Qrest, Qlow, Qe', kU, kV]
  linear_combination
    (1 + 1 * X ^ 2 + 2 * X ^ 3 + 2 * X ^ 4 + 2 * X ^ 5 + 2 * X ^ 6 + 4 * X ^ 7 + 3 * X ^ 8 + 6 * X ^ 9 + 3 * X ^ 10 + 6 * X ^ 11 + 3 * X ^ 12 + 4 * X ^ 13 + 3 * X ^ 14 + 6 * X ^ 15 + 3 * X ^ 16 + 4 * X ^ 17 + 1 * X ^ 18 + 2 * X ^ 19 + 2 * X ^ 21 + 2 * X ^ 23) * Cω_sq + (1 * C ω + 1 * X ^ 2 + 1 * C ω * X ^ 2 + 1 * X ^ 3 + 1 * C ω * X ^ 3 + 1 * X ^ 4 + 2 * C ω * X ^ 4 + 1 * X ^ 5 + 3 * C ω * X ^ 5 + 1 * X ^ 6 + 2 * C ω * X ^ 6 + 3 * X ^ 7 + 3 * C ω * X ^ 7 + 2 * X ^ 8 + 3 * C ω * X ^ 8 + 3 * X ^ 9 + 6 * C ω * X ^ 9 + 3 * X ^ 10 + 4 * C ω * X ^ 10 + 4 * X ^ 11 + 6 * C ω * X ^ 11 + 2 * X ^ 12 + 6 * C ω * X ^ 12 + 3 * X ^ 13 + 6 * C ω * X ^ 13 + 3 * X ^ 14 + 5 * C ω * X ^ 14 + 4 * X ^ 15 + 6 * C ω * X ^ 15 + 3 * X ^ 16 + 5 * C ω * X ^ 16 + 3 * X ^ 17 + 5 * C ω * X ^ 17 + 2 * X ^ 18 + 3 * C ω * X ^ 18 + 2 * X ^ 19 + 3 * C ω * X ^ 19 + 1 * X ^ 20 + 2 * C ω * X ^ 20 + 1 * X ^ 21 + 3 * C ω * X ^ 21 + 1 * X ^ 22 + 1 * C ω * X ^ 22 + 1 * X ^ 23 + 1 * C ω * X ^ 23 + 1 * C ω * X ^ 24) * two_eq_zero

lemma isCoprime_of_bezout {R : Type*} [CommRing R] {x y a b : R} (h : a * x + b * y = 1) :
    IsCoprime x y := ⟨a, b, h⟩

/-- **`Q` is coprime to `Q'`.** -/
theorem kQ_isCoprime : IsCoprime kQ kQ.derivative := by
  refine ⟨kU, kV, ?_⟩
  rw [kQ_derivative, b2S_eq, kQ_eq]
  exact bezout

/-- **`Q` is squarefree.** -/
theorem kQ_squarefree : Squarefree kQ :=
  Polynomial.Separable.squarefree (p := kQ) kQ_isCoprime

lemma Qlow_natDegree : Qlow.natDegree ≤ 11 := by
  rw [natDegree_le_iff_coeff_eq_zero]
  intro n hn
  simp only [Qlow, coeff_add, coeff_C_mul, coeff_X, coeff_X_pow]
  simp only [ite_eq_right (by omega : 1 ≠ n), ite_eq_right (by omega : n ≠ 3),
    ite_eq_right (by omega : n ≠ 5), ite_eq_right (by omega : n ≠ 6),
    ite_eq_right (by omega : n ≠ 7), ite_eq_right (by omega : n ≠ 8),
    ite_eq_right (by omega : n ≠ 9), ite_eq_right (by omega : n ≠ 10),
    ite_eq_right (by omega : n ≠ 11), mul_zero, add_zero]

lemma Qrest_natDegree : Qrest.natDegree ≤ 13 := by
  rw [natDegree_le_iff_coeff_eq_zero]
  intro n hn
  simp only [Qrest, Qlow, coeff_add, coeff_C_mul, coeff_X, coeff_X_pow]
  simp only [ite_eq_right (by omega : 1 ≠ n), ite_eq_right (by omega : n ≠ 3),
    ite_eq_right (by omega : n ≠ 5), ite_eq_right (by omega : n ≠ 6),
    ite_eq_right (by omega : n ≠ 7), ite_eq_right (by omega : n ≠ 8),
    ite_eq_right (by omega : n ≠ 9), ite_eq_right (by omega : n ≠ 10),
    ite_eq_right (by omega : n ≠ 11), ite_eq_right (by omega : n ≠ 12),
    ite_eq_right (by omega : n ≠ 13), mul_zero, add_zero]

lemma Qe_natDegree : Qe.natDegree = 14 := by
  unfold Qe
  rw [natDegree_add_eq_left_of_natDegree_lt]
  · rw [natDegree_X_pow]
  · rw [natDegree_X_pow]
    have := Qrest_natDegree
    omega

/-- **`deg Q = 14`.** -/
theorem kQ_natDegree : kQ.natDegree = 14 := by rw [kQ_eq, Qe_natDegree]

lemma Qe_monic : Qe.Monic := by
  rw [Monic, leadingCoeff, Qe_natDegree]
  simp only [Qe, Qrest, Qlow, coeff_add, coeff_C_mul, coeff_X, coeff_X_pow]
  norm_num

/-- **`Q` is monic.** -/
theorem kQ_monic : kQ.Monic := by rw [kQ_eq]; exact Qe_monic

/-- **`b(X + 1) = p(X)`**, the order-two translation relation. -/
lemma kb_comp_X_add_one : kb.comp (X + 1) = kp := by
  unfold kb
  rw [comp_assoc]
  have h2 : (X + 1 : F4[X]).comp (X + 1) = X := by
    simp only [add_comp, X_comp, one_comp]
    linear_combination two_eq_zero
  rw [h2, comp_X]

/-- **`Q(X+1) · p(X) = Q(X) · b(X)`.** -/
theorem kQ_comp_X_add_one : kQ.comp (X + 1) * kp = kQ * kb := by
  have hQ : kQ.comp (X + 1) = kb * (kb ^ 3 + kp ^ 3) := by
    unfold kQ
    rw [mul_comp, add_comp, pow_comp, pow_comp]
    have hp : kp.comp (X + 1) = kb := rfl
    rw [hp, kb_comp_X_add_one]
  rw [hQ]
  unfold kQ
  ring

lemma kp_derivative_comp : kp.derivative.comp (X + 1) = kb.derivative := by
  have hq : (X + 1 : F4[X]).derivative = 1 := by
    rw [derivative_add, derivative_X, derivative_one, add_zero]
  have h := derivative_comp kp (X + 1)
  rw [hq, one_mul] at h
  have h2 : kp.comp (X + 1) = kb := rfl
  rw [h2] at h
  exact h.symm

lemma kb_derivative_comp : kb.derivative.comp (X + 1) = kp.derivative := by
  have hq : (X + 1 : F4[X]).derivative = 1 := by
    rw [derivative_add, derivative_X, derivative_one, add_zero]
  have h := derivative_comp kb (X + 1)
  rw [hq, one_mul] at h
  rw [kb_comp_X_add_one] at h
  exact h.symm

/-- **The mod-`3` Kummer translation stabilizer.**
    `Q'(X+1) · Q(X) · b(X)³ = Q'(X) · Q(X+1) · p(X)³`, i.e.
    `(Q'/Q)(X+1) / (Q'/Q)(X) = (p/b)³`.  The mod-`3` Kummer class is therefore
    stabilized by the nontrivial translation `X ↦ X + 1` even though the root set
    of `Q` is translation-free. -/
theorem kQ_kummer_self_twist :
    kQ.derivative.comp (X + 1) * kQ * kb ^ 3 = kQ.derivative * kQ.comp (X + 1) * kp ^ 3 := by
  have hQ' : kQ.derivative.comp (X + 1) =
      kp ^ 2 * (kp.derivative * kb + kp * kb.derivative) := by
    rw [kQ_derivative]
    simp only [mul_comp, add_comp, pow_comp]
    rw [kb_comp_X_add_one, kp_derivative_comp, kb_derivative_comp]
    have hp : kp.comp (X + 1) = kb := rfl
    rw [hp]
    ring
  have h1 : kQ.comp (X + 1) * kp ^ 3 = kQ * kb * kp ^ 2 := by
    calc kQ.comp (X + 1) * kp ^ 3 = (kQ.comp (X + 1) * kp) * kp ^ 2 := by ring
      _ = (kQ * kb) * kp ^ 2 := by rw [kQ_comp_X_add_one]
  rw [hQ', kQ_derivative]
  calc kp ^ 2 * (kp.derivative * kb + kp * kb.derivative) * kQ * kb ^ 3
      = kb ^ 2 * (kp.derivative * kb + kp * kb.derivative) * (kQ * kb * kp ^ 2) := by ring
    _ = kb ^ 2 * (kp.derivative * kb + kp * kb.derivative) * (kQ.comp (X + 1) * kp ^ 3) := by
          rw [h1]
    _ = kb ^ 2 * (kp.derivative * kb + kp * kb.derivative) * kQ.comp (X + 1) * kp ^ 3 := by
          ring

/-- **`Q(X + ω) + Q(X) = ω X⁸ + X² + X ≠ 0`.**
    This excludes the only remaining nonzero translation period `δ = ω`. -/
theorem kQ_shift_omega :
    kQ.comp (X + C ω) + kQ = C ω * X ^ 8 + X ^ 2 + X := by
  rw [kQ_eq]
  simp only [Qe, Qrest, Qlow, add_comp, mul_comp, pow_comp, C_comp, X_comp]
  linear_combination
    (732 + 452 * C ω + 279 * C ω ^ 2 + 172 * C ω ^ 3 + 107 * C ω ^ 4 + 65 * C ω ^ 5 + 40 * C ω ^ 6 + 24 * C ω ^ 7 + 14 * C ω ^ 8 + 8 * C ω ^ 9 + 5 * C ω ^ 10 + 2 * C ω ^ 11 + 2 * C ω ^ 12 + 5539 * X + 3423 * C ω * X + 2113 * C ω ^ 2 * X + 1310 * C ω ^ 3 * X + 803 * C ω ^ 4 * X + 496 * C ω ^ 5 * X + 301 * C ω ^ 6 * X + 180 * C ω ^ 7 * X + 104 * C ω ^ 8 * X + 66 * C ω ^ 9 * X + 27 * C ω ^ 10 * X + 27 * C ω ^ 11 * X + 19877 * X ^ 2 + 12278 * C ω * X ^ 2 + 7599 * C ω ^ 2 * X ^ 2 + 4679 * C ω ^ 3 * X ^ 2 + 2895 * C ω ^ 4 * X ^ 2 + 1769 * C ω ^ 5 * X ^ 2 + 1077 * C ω ^ 6 * X ^ 2 + 628 * C ω ^ 7 * X ^ 2 + 404 * C ω ^ 8 * X ^ 2 + 169 * C ω ^ 9 * X ^ 2 + 169 * C ω ^ 10 * X ^ 2 + 44518 * X ^ 3 + 27532 * C ω * X ^ 3 + 16986 * C ω ^ 2 * X ^ 3 + 10516 * C ω ^ 3 * X ^ 3 + 6450 * C ω ^ 4 * X ^ 3 + 3975 * C ω ^ 5 * X ^ 3 + 2335 * C ω ^ 6 * X ^ 3 + 1520 * C ω ^ 7 * X ^ 3 + 650 * C ω ^ 8 * X ^ 3 + 650 * C ω ^ 9 * X ^ 3 + 69302 * X ^ 4 + 42788 * C ω * X ^ 4 + 26494 * C ω ^ 2 * X ^ 4 + 16279 * C ω ^ 3 * X ^ 4 + 10110 * C ω ^ 4 * X ^ 4 + 5973 * C ω ^ 5 * X ^ 4 + 3927 * C ω ^ 6 * X ^ 4 + 1716 * C ω ^ 7 * X ^ 4 + 1716 * C ω ^ 8 * X ^ 4 + 78918 * X ^ 5 + 48866 * C ω * X ^ 5 + 30046 * C ω ^ 2 * X ^ 5 + 18743 * C ω ^ 3 * X ^ 5 + 11121 * C ω ^ 4 * X ^ 5 + 7370 * C ω ^ 5 * X ^ 5 + 3289 * C ω ^ 6 * X ^ 5 + 3289 * C ω ^ 7 * X ^ 5 + 67920 * X ^ 6 + 41770 * C ω * X ^ 6 + 26115 * C ω ^ 2 * X ^ 6 + 15543 * C ω ^ 3 * X ^ 6 + 10362 * C ω ^ 4 * X ^ 6 + 4719 * C ω ^ 5 * X ^ 6 + 4719 * C ω ^ 6 * X ^ 6 + 44384 * X ^ 7 + 27774 * C ω * X ^ 7 + 16566 * C ω ^ 2 * X ^ 7 + 11088 * C ω ^ 3 * X ^ 7 + 5148 * C ω ^ 4 * X ^ 7 + 5148 * C ω ^ 5 * X ^ 7 + 22650 * X ^ 8 + 13530 * C ω * X ^ 8 + 9075 * C ω ^ 2 * X ^ 8 + 4290 * C ω ^ 3 * X ^ 8 + 4290 * C ω ^ 4 * X ^ 8 + 8426 * X ^ 9 + 5654 * C ω * X ^ 9 + 2717 * C ω ^ 2 * X ^ 9 + 2717 * C ω ^ 3 * X ^ 9 + 2640 * X ^ 10 + 1287 * C ω * X ^ 10 + 1287 * C ω ^ 2 * X ^ 10 + 442 * X ^ 11 + 442 * C ω * X ^ 11 + 104 * X ^ 12) * Cω_sq + (366 + 592 * C ω + 2769 * X + 4482 * C ω * X + 9938 * X ^ 2 + 16079 * C ω * X ^ 2 + 22260 * X ^ 3 + 36025 * C ω * X ^ 3 + 34651 * X ^ 4 + 56045 * C ω * X ^ 4 + 39459 * X ^ 5 + 63896 * C ω * X ^ 5 + 33961 * X ^ 6 + 54846 * C ω * X ^ 6 + 22192 * X ^ 7 + 36084 * C ω * X ^ 7 + 11326 * X ^ 8 + 18095 * C ω * X ^ 8 + 4214 * X ^ 9 + 7045 * C ω * X ^ 9 + 1321 * X ^ 10 + 1969 * C ω * X ^ 10 + 222 * X ^ 11 + 448 * C ω * X ^ 11 + 53 * X ^ 12 + 52 * C ω * X ^ 12 + 8 * C ω * X ^ 13 + 1 * X ^ 14) * two_eq_zero

/-- Every `F₄`-algebra has characteristic `2`. -/
lemma two_eq_zero_of_algebra {K : Type*} [CommRing K] [Algebra F4 K] : (2 : K) = 0 := by
  have h : (2 : K) = algebraMap F4 K (2 : F4) := (map_ofNat (algebraMap F4 K) 2).symm
  rw [h, show (2 : F4) = 0 by decide, map_zero]

/-- The `x^{12}`-coefficient of the translated difference. -/
theorem kQ_translation_coeff_twelve {K : Type*} [Field K] [Algebra F4 K] (δ : K) :
    ((kQ.map (algebraMap F4 K)).comp (X + C δ) + kQ.map (algebraMap F4 K)).coeff 12 =
      δ ^ 2 + algebraMap F4 K ω * δ := by
  have h2K : (2 : K) = 0 := two_eq_zero_of_algebra
  have h13 : (13 : K) = 1 := by
    rw [show (13 : K) = 1 + 2 * 6 by norm_num, h2K, zero_mul, add_zero]
  have h91 : (91 : K) = 1 := by
    rw [show (91 : K) = 1 + 2 * 45 by norm_num, h2K, zero_mul, add_zero]
  rw [kQ_eq]
  have hmap : Qe.map (algebraMap F4 K) =
      X ^ 14 + C (algebraMap F4 K ω) * X ^ 13 + X ^ 12 + Qlow.map (algebraMap F4 K) := by
    simp only [Qe, Qrest, Polynomial.map_add, Polynomial.map_mul, Polynomial.map_pow,
      Polynomial.map_X, Polynomial.map_C]
    ring
  rw [hmap]
  simp only [add_comp, mul_comp, pow_comp, C_comp, X_comp]
  have hlowdeg : (Qlow.map (algebraMap F4 K)).natDegree ≤ 11 := by
    rw [natDegree_le_iff_coeff_eq_zero]
    intro n hn
    simp only [Qlow, Polynomial.map_add, Polynomial.map_mul, Polynomial.map_pow,
      Polynomial.map_X, Polynomial.map_C, coeff_add, coeff_C_mul, coeff_X, coeff_X_pow]
    simp only [ite_eq_right (by omega : 1 ≠ n),
      ite_eq_right (by omega : n ≠ 3), ite_eq_right (by omega : n ≠ 5),
      ite_eq_right (by omega : n ≠ 6), ite_eq_right (by omega : n ≠ 7),
      ite_eq_right (by omega : n ≠ 8), ite_eq_right (by omega : n ≠ 9),
      ite_eq_right (by omega : n ≠ 10), ite_eq_right (by omega : n ≠ 11),
      mul_zero, add_zero]
  have hlowcoeff0 : (Qlow.map (algebraMap F4 K)).coeff 12 = 0 :=
    coeff_eq_zero_of_natDegree_lt (by omega)
  have hlowcoeff : ((Qlow.map (algebraMap F4 K)).comp (X + C δ)).coeff 12 = 0 := by
    refine coeff_eq_zero_of_natDegree_lt ?_
    have hle := natDegree_comp_le (p := Qlow.map (algebraMap F4 K)) (q := X + C δ)
    rw [natDegree_X_add_C] at hle
    have : (Qlow.map (algebraMap F4 K)).natDegree * 1 ≤ 11 := by
      rw [mul_one]; exact hlowdeg
    omega
  have c14 : ((X + C δ) ^ 14).coeff 12 = δ ^ 2 := by
    rw [coeff_X_add_C_pow, show 14 - 12 = 2 by decide, show (14 : ℕ).choose 12 = 91 by decide]
    push_cast
    rw [h91, mul_one]
  have c13 : ((X + C δ) ^ 13).coeff 12 = δ := by
    rw [coeff_X_add_C_pow, show 13 - 12 = 1 by decide, show (13 : ℕ).choose 12 = 13 by decide]
    push_cast
    rw [h13, pow_one, mul_one]
  have c12 : ((X + C δ) ^ 12).coeff 12 = 1 := by
    rw [coeff_X_add_C_pow, show 12 - 12 = 0 by decide, show (12 : ℕ).choose 12 = 1 by decide]
    push_cast
    rw [pow_zero, one_mul]
  simp only [coeff_add, coeff_C_mul, coeff_X_pow, hlowcoeff, hlowcoeff0]
  rw [c14, c13, c12]
  norm_num
  linear_combination h2K

/-- **Translation-freeness of the root set of `Q` over every field extension.**
    If `δ` is a nonzero translation period of the root set of `Q` over a field
    extension `K ⊇ F₄`, then comparing `x^{12}`-coefficients forces
    `δ² + ω δ = 0`, i.e. `δ = ω` (the case `δ = 0` being trivial); and `δ = ω` is
    excluded by `kQ_shift_omega`. -/
theorem kQ_root_set_translation_free {K : Type*} [Field K] [Algebra F4 K] (δ : K)
    (hper : (kQ.map (algebraMap F4 K)).comp (X + C δ) = kQ.map (algebraMap F4 K)) :
    δ = 0 ∨ δ = algebraMap F4 K ω := by
  have h2K : (2 : K) = 0 := two_eq_zero_of_algebra
  have hc := kQ_translation_coeff_twelve δ
  rw [hper] at hc
  have hcc : ((kQ.map (algebraMap F4 K)) + kQ.map (algebraMap F4 K)).coeff 12 = 0 := by
    have htwo : kQ.map (algebraMap F4 K) + kQ.map (algebraMap F4 K) =
        (2 : K) • kQ.map (algebraMap F4 K) := by
      rw [two_smul]
    rw [htwo, h2K, zero_smul, coeff_zero]
  rw [hcc] at hc
  have hfac : δ * (δ + algebraMap F4 K ω) = 0 := by
    have hring : δ ^ 2 + algebraMap F4 K ω * δ = δ * (δ + algebraMap F4 K ω) := by ring
    rw [← hring]
    exact hc.symm
  rcases mul_eq_zero.mp hfac with h | h
  · left; exact h
  · right
    calc δ = δ + 2 * algebraMap F4 K ω := by rw [h2K, zero_mul, add_zero]
      _ = (δ + algebraMap F4 K ω) + algebraMap F4 K ω := by ring
      _ = 0 + algebraMap F4 K ω := by rw [h]
      _ = algebraMap F4 K ω := by ring

/-- `Q(X + ω) + Q(X) ≠ 0`, so `δ = ω` is not a translation period of the root set. -/
theorem kQ_shift_omega_ne_zero : kQ.comp (X + C ω) + kQ ≠ 0 := by
  rw [kQ_shift_omega]
  intro h
  have hc := congr_arg (fun p : F4[X] => p.coeff 1) h
  simp only [coeff_add, coeff_C_mul, coeff_X, coeff_X_pow, coeff_zero] at hc
  norm_num at hc

/-- The `F₄`-instance of `kQ_translation_coeff_twelve`. -/
theorem kQ_translation_coeff_twelve_f4 (δ : F4) :
    (kQ.comp (X + C δ) + kQ).coeff 12 = δ ^ 2 + ω * δ := by
  have h := kQ_translation_coeff_twelve (K := F4) δ
  have hid : algebraMap F4 F4 = RingHom.id F4 := rfl
  rw [hid] at h
  simp only [Polynomial.map_id, RingHom.id_apply] at h
  exact h

/-- **The degree-`14` `F₄` Kummer self-twist counterexample (bundled).**
    With `p = ω X⁴ + X³ + ω`, `b = p(X+1)` and `Q = p(p³ + b³)`:
    `deg Q = 14`, `Q` is monic, `Q' = b²(p'b + pb')`, `Q` is coprime to `Q'`
    (hence squarefree), `Q(X+1)·p = Q·b`, the mod-`3` Kummer class is stabilized
    by `X ↦ X+1`, `Q(X+ω) + Q(X) = ω X⁸ + X² + X ≠ 0`, and for every `δ ∈ F₄`
    the `x^{12}`-coefficient of `Q(X+δ) + Q(X)` is `δ² + ω δ`. -/
theorem f4_deg14_kummer_self_twist :
    kQ.natDegree = 14 ∧ kQ.Monic ∧
      kQ.derivative = kb ^ 2 * (kp.derivative * kb + kp * kb.derivative) ∧
      IsCoprime kQ kQ.derivative ∧ Squarefree kQ ∧
      kQ.comp (X + 1) * kp = kQ * kb ∧
      kQ.derivative.comp (X + 1) * kQ * kb ^ 3 =
        kQ.derivative * kQ.comp (X + 1) * kp ^ 3 ∧
      kQ.comp (X + C ω) + kQ = C ω * X ^ 8 + X ^ 2 + X ∧
      kQ.comp (X + C ω) + kQ ≠ 0 ∧
      (∀ δ : F4, (kQ.comp (X + C δ) + kQ).coeff 12 = δ ^ 2 + ω * δ) :=
  ⟨kQ_natDegree, kQ_monic, kQ_derivative, kQ_isCoprime, kQ_squarefree,
    kQ_comp_X_add_one, kQ_kummer_self_twist, kQ_shift_omega, kQ_shift_omega_ne_zero,
    kQ_translation_coeff_twelve_f4⟩

end F4Kummer

end Char2Monodromy.Part4
