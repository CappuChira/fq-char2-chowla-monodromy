import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Rat.Defs
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.NormNum

/-!
# Char2Monodromy.Part3UpgradesAndSieve

R1 Upgrades for the 4-Point Full-Space Characteristic-2 Chowla Theorem:
Universal Cartan Coset Fourth-Moment Lower Bound `tau_4 >= 2`, Upgraded
Exponents `kappa_4 = 1/3528` and `kappa_4^{sq} = 1/2312`, Selberg Sieve Markov
Truncation, Riemann--Hurwitz Break-`<= 1` Arithmetic Rigidity, 4-Point
Pure-Square Imprimitivity Obstruction, Parseval Half-Space `L^1 <= 1/sqrt(2)`,
and the `e_1 = 0` Non-Vanishing of the Quartic Invariant `J_4`.

Standalone zero-`sorry`, zero-custom-axiom Lean 4.36 module.  It imports only
`Mathlib.*` and is therefore checkable directly from source with

    lake -d <mathlib-project> env lean Char2Monodromy/Part3UpgradesAndSieve.lean

Contents:

1. **Universal Cartan Coset Fourth-Moment Lower Bound `tau_4 >= 2`**:
   - `finset_cauchy_schwarz`: discrete Cauchy--Schwarz over any linear ordered field.
   - `cartan_block_cauchy_schwarz`: indicator-weighted block form
     `(sum_i a_i)^2 <= (sum_i fix_i) (sum_i a_i^2)`.
   - `weighted_block_average_cs`: coset-averaged form
     `(sum_q x_q)^2 <= (sum_q F_q) (sum_q S_q)` from `x_q^2 <= F_q S_q`.
   - `tau4_universal_ge_two`: `tau_4 >= 2` on EVERY arithmetic coset, with the
     `E|Fix| = 1`, `E sum a_i = 1`, `E sigma_2 = 1` Schur-orthogonality normalization.
   - `tau4_eq_two_single_block`: equality is attained at `m = 1` (the `SU(2)` case).
2. **Upgraded 4-Point Full-Space Exponents**:
   - `kappa4_upgrade_exact`: `kappa_4 = 1/3528` from `(rho, delta, M_4) = (1, 1, 20)`.
   - `kappa4_sq_upgrade_exact`: `kappa_4^{sq} = 1/2312` from `(rho, delta, M_4^{sq}) = (1, 1, 16)`.
   - `kappa4_old_and_upgrade_relation`: `18 * (1/63504) = 1/3528`.
3. **Selberg Sieve Markov Truncation Inequality**:
   - `selberg_markov_truncation`: with `sum w = 1`, `sum w deg <= y` and `B >= 2y`,
     the retained weight `{deg <= B}` is at least `1/2`.
   - `coset_averaged_weight_ge_third`: `cbar_P = (2 c_P + 1)/3 >= 1/3` for `c_P >= 0`.
4. **Riemann--Hurwitz Break-`<= 1` Arithmetic Inequality**:
   - `riemann_hurwitz_break_le_one`: `2g - 2 <= -(n/e)(1 + t)` forces `g = 0`, `n = e`, `t = 1`.
   - `riemann_hurwitz_break_le_one_dvd`: the same statement phrased with `e | n`.
5. **4-Point Pure-Square Imprimitivity Obstruction**:
   - `pure_square_block_divides_five`: `2^k | 5` forces `k = 0`.
   - `pure_square_block_system_trivial`: any power-of-2 block system dividing `r_A^{mid} = 5` is trivial.
6. **Parseval Half-Space `L^1 <= 1/sqrt(2)` and `e_1 = 0` Non-Vanishing of `J_4`**:
   - `half_space_support_card`: a Walsh support inside a proper half-space has size `<= N/2`.
   - `support_cauchy_schwarz`, `half_space_parseval_l1_cleared`.
   - `half_space_parseval_l1_sq_le_half`: `L_1^2 <= 1/2` (squared form).
   - `half_space_parseval_l1_le_inv_sqrt_two`: `L_1 <= 1 / sqrt 2` over `R`.
   - `j4_tuple_zero_a_b_a_plus_b`: `J_4(0, a, b, a + b) = (a^2 + a b + b^2)^2`.
   - `char2_quad_zero_iff_cube_root`: `a^2 + a b + b^2 = 0  <->  (a/b)^2 + (a/b) + 1 = 0`.
   - `char2_j4_e1_zero_nonvanishing`: non-vanishing whenever the field has no primitive cube root.
   - `char2_j4_e1_zero_nonvanishing_zmod2`: the `ZMod 2` instance.
7. **R2/R3 Precision Fixes**:
   - `selberg_per_class_markov_bound`: the corrected per-class Selberg direction
     `C <= q^{N-a}/G_B` and `G_B >= G_y/2 > 0` imply `C <= 2 q^{N-a}/G_y`.
   - `selberg_per_class_bound_exact_48`: the suite's own `48 <= 48` instance.
   - `sixth_moment_pinch_cross`: the raw cross-multiplied sixth-moment pinch.
   - `sixth_moment_pinch_normalized`: `eq:sixth` with `E_g2_le_one : mu_2 <= 1` restored.
   - `pinch_divided_of_cross`, `sixth_moment_pinch_normalized_divided`: the divided form
     under a positive denominator.
   - `sixth_moment_pinch_normalized_boundary`: the `E[g^2] = 1` boundary.
   - `sixth_moment_pinch_zero_denominator`: a vanishing denominator forces `g^2 = 1`.
   - `sixth_moment_pinch_g_two_loophole_closed`: the `g = 2` counterexample without the
     normalization hypothesis.
-/

set_option linter.unusedVariables false

open Finset

universe u v

namespace Char2Monodromy.Part3

/-! ## Part I: Universal Cartan Coset Fourth-Moment Lower Bound `tau_4 >= 2` -/

section CartanBlockCauchySchwarz

/-- **Discrete Cauchy--Schwarz** over an arbitrary linear ordered field:
    `(sum_i f_i g_i)^2 <= (sum_i f_i^2) (sum_i g_i^2)`. -/
theorem finset_cauchy_schwarz {ι : Type u} {K : Type v} [Fintype ι] [Field K] [LinearOrder K] [IsStrictOrderedRing K]
    (f g : ι → K) :
    (∑ i : ι, f i * g i) ^ 2 ≤ (∑ i : ι, f i ^ 2) * (∑ i : ι, g i ^ 2) := by
  have hnn : 0 ≤ ∑ i : ι, ∑ j : ι, (f i * g j - f j * g i) ^ 2 :=
    Finset.sum_nonneg (fun _ _ => Finset.sum_nonneg (fun _ _ => sq_nonneg _))
  have hexp : ∑ i : ι, ∑ j : ι, (f i * g j - f j * g i) ^ 2 =
      2 * ((∑ i : ι, f i ^ 2) * (∑ i : ι, g i ^ 2) - (∑ i : ι, f i * g i) ^ 2) := by
    have h1 : ∀ i j : ι, (f i * g j - f j * g i) ^ 2 =
        f i ^ 2 * g j ^ 2 - 2 * ((f i * g i) * (f j * g j)) + f j ^ 2 * g i ^ 2 :=
      fun _ _ => by ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      ← Finset.sum_mul]
    rw [← Finset.mul_sum]
    ring
  linarith

/-- **Indicator-Weighted Block Cauchy--Schwarz**:
    For block weights `a i >= 0` supported on the `g`-stabilized isotypic blocks
    (`fix i = 1`) and vanishing on the non-stabilized ones (`fix i = 0`),
    `(sum_i a_i)^2 <= (sum_i fix_i) (sum_i a_i^2)`. -/
theorem cartan_block_cauchy_schwarz {ι : Type u} {K : Type v} [Fintype ι] [Field K] [LinearOrder K] [IsStrictOrderedRing K]
    (a fix : ι → K)
    (hfix : ∀ i, fix i = 0 ∨ fix i = 1)
    (hsupp : ∀ i, fix i = 0 → a i = 0) :
    (∑ i : ι, a i) ^ 2 ≤ (∑ i : ι, fix i) * (∑ i : ι, a i ^ 2) := by
  have hsum : ∑ i : ι, a i = ∑ i : ι, fix i * a i := by
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rcases hfix i with h | h
    · rw [h, zero_mul, hsupp i h]
    · rw [h, one_mul]
  have hsq : ∑ i : ι, fix i ^ 2 = ∑ i : ι, fix i := by
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rcases hfix i with h | h <;> simp [h]
  have hcs := finset_cauchy_schwarz fix a
  rw [hsq] at hcs
  rw [hsum]
  exact hcs

/-- **Coset-Averaged Weighted Block Cauchy--Schwarz**:
    Given `x_q^2 <= F_q * S_q` for every coset `q` with `F_q, S_q >= 0`,
    averaging yields `(sum_q x_q)^2 <= (sum_q F_q) (sum_q S_q)`.
    Applied with `x_q = sum_i a_i(q)`, `F_q = |Fix(q)|` and `S_q = sum_i a_i(q)^2`
    this is exactly the R1 upgrade step `E sum a_i^2 >= (E sum a_i)^2 / E|Fix|`. -/
theorem weighted_block_average_cs {Q : Type u} {K : Type v} [Fintype Q] [Field K] [LinearOrder K] [IsStrictOrderedRing K]
    (x F S : Q → K)
    (hF : ∀ q, 0 ≤ F q) (hS : ∀ q, 0 ≤ S q)
    (h : ∀ q, x q ^ 2 ≤ F q * S q) :
    (∑ q : Q, x q) ^ 2 ≤ (∑ q : Q, F q) * (∑ q : Q, S q) := by
  by_cases hFsum : (∑ q : Q, F q) = 0
  · have hF0 : ∀ q : Q, F q = 0 := by
      intro q
      have hle : F q ≤ ∑ q' : Q, F q' :=
        Finset.single_le_sum (fun q' _ => hF q') (Finset.mem_univ q)
      linarith [hF q]
    have hx0 : ∀ q : Q, x q = 0 := by
      intro q
      have hq := h q
      rw [hF0 q, zero_mul] at hq
      have hsq : 0 ≤ x q ^ 2 := sq_nonneg (x q)
      have hzero : x q ^ 2 = 0 := le_antisymm hq hsq
      exact sq_eq_zero_iff.mp hzero
    have hxsum : ∑ q : Q, x q = 0 := Finset.sum_eq_zero (fun q _ => hx0 q)
    rw [hxsum, hFsum]
    simp
  · have hFpos : (0 : K) < ∑ q : Q, F q :=
      lt_of_le_of_ne (Finset.sum_nonneg (fun q _ => hF q)) (Ne.symm hFsum)
    set t : K := (∑ q : Q, x q) / (∑ q : Q, F q) with ht_def
    have hY : ∀ q : Q, 0 ≤ S q + t ^ 2 * F q - 2 * t * x q := by
      intro q
      have hmul : F q * (S q + t ^ 2 * F q - 2 * t * x q) =
          (F q * S q - x q ^ 2) + (t * F q - x q) ^ 2 := by ring
      have hnn : 0 ≤ F q * (S q + t ^ 2 * F q - 2 * t * x q) := by
        rw [hmul]
        have hq := h q
        have hsq : 0 ≤ (t * F q - x q) ^ 2 := sq_nonneg (t * F q - x q)
        linarith
      by_cases hFq : F q = 0
      · have hq := h q
        rw [hFq, zero_mul] at hq
        have hsq : 0 ≤ x q ^ 2 := sq_nonneg (x q)
        have hx0 : x q = 0 := sq_eq_zero_iff.mp (le_antisymm hq hsq)
        rw [hFq, hx0]
        linarith [hS q]
      · have hFpos' : (0 : K) < F q := lt_of_le_of_ne (hF q) (Ne.symm hFq)
        by_contra hlt
        have hlt' : S q + t ^ 2 * F q - 2 * t * x q < 0 := lt_of_not_ge hlt
        have hneg : F q * (S q + t ^ 2 * F q - 2 * t * x q) < 0 :=
          mul_neg_of_pos_of_neg hFpos' hlt'
        linarith
    have hsumY : 0 ≤ ∑ q : Q, (S q + t ^ 2 * F q - 2 * t * x q) :=
      Finset.sum_nonneg (fun q _ => hY q)
    have hexp : ∑ q : Q, (S q + t ^ 2 * F q - 2 * t * x q) =
        (∑ q : Q, S q) + t ^ 2 * (∑ q : Q, F q) - 2 * t * (∑ q : Q, x q) := by
      simp_rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum]
    rw [hexp] at hsumY
    have hFt : t * (∑ q : Q, F q) = ∑ q : Q, x q := by
      rw [ht_def]
      exact div_mul_cancel₀ (∑ q : Q, x q) (ne_of_gt hFpos)
    have ht2 : t ^ 2 * (∑ q : Q, F q) = t * (∑ q : Q, x q) := by
      calc t ^ 2 * (∑ q : Q, F q) = t * (t * (∑ q : Q, F q)) := by ring
        _ = t * (∑ q : Q, x q) := by rw [hFt]
    have hSx : t * (∑ q : Q, x q) ≤ ∑ q : Q, S q := by linarith
    have hkey : (∑ q : Q, x q) ^ 2 / (∑ q : Q, F q) ≤ ∑ q : Q, S q := by
      have h1 : (∑ q : Q, x q) ^ 2 / (∑ q : Q, F q) = t * (∑ q : Q, x q) := by
        rw [ht_def, div_mul_eq_mul_div, sq]
      linarith
    have hcleared : (∑ q : Q, x q) ^ 2 ≤ (∑ q : Q, S q) * (∑ q : Q, F q) :=
      (div_le_iff₀ hFpos).mp hkey
    rw [mul_comm (∑ q : Q, S q) (∑ q : Q, F q)] at hcleared
    exact hcleared

/-- **Universal Cartan Coset Fourth-Moment Lower Bound `tau_4 >= 2`** (R1 upgrade):
    Let `Q` index the arithmetic cosets of the connected component quotient `K / K^o`.
    Write `a_i(q) = |c_i(q)|^2` for the stabilized isotypic blocks, `fix_i(q) in {0, 1}`
    for the block indicator, and `sigma_2(q)` for the constant projection coefficient.
    If Schur orthogonality gives `E_q sum_i a_i(q) = 1`, transitivity of `K` on the
    isotypic blocks gives `E_q |Fix(q)| = 1`, and `E_q sigma_2(q) = 1`, then
    `tau_4 = E_q [ sum_i a_i(q)^2 + sigma_2(q)^2 ] >= 2` on EVERY arithmetic coset. -/
theorem tau4_universal_ge_two {Q : Type*} [Fintype Q] [Nonempty Q] {m : ℕ}
    (a fix : Q → Fin m → ℝ) (σ₂ τ₄ : Q → ℝ)
    (hfix : ∀ q i, fix q i = 0 ∨ fix q i = 1)
    (hsupp : ∀ q i, fix q i = 0 → a q i = 0)
    (ha_mean : (∑ q : Q, ∑ i : Fin m, a q i) / (Fintype.card Q : ℝ) = 1)
    (hfix_mean : (∑ q : Q, ∑ i : Fin m, fix q i) / (Fintype.card Q : ℝ) = 1)
    (hσ₂_mean : (∑ q : Q, σ₂ q) / (Fintype.card Q : ℝ) = 1)
    (htau : ∀ q, τ₄ q = (∑ i : Fin m, a q i ^ 2) + (σ₂ q) ^ 2) :
    2 ≤ (∑ q : Q, τ₄ q) / (Fintype.card Q : ℝ) := by
  have hNpos : (0 : ℝ) < (Fintype.card Q : ℝ) := by exact_mod_cast Fintype.card_pos (α := Q)
  have hNne : (Fintype.card Q : ℝ) ≠ 0 := ne_of_gt hNpos
  let x : Q → ℝ := fun q => ∑ i : Fin m, a q i
  let F : Q → ℝ := fun q => ∑ i : Fin m, fix q i
  let S : Q → ℝ := fun q => ∑ i : Fin m, a q i ^ 2
  have hx_mean : ∑ q : Q, x q = (Fintype.card Q : ℝ) := by
    have h := (div_eq_iff hNne).mp ha_mean; linarith
  have hF_mean : ∑ q : Q, F q = (Fintype.card Q : ℝ) := by
    have h := (div_eq_iff hNne).mp hfix_mean; linarith
  have hσ_mean : ∑ q : Q, σ₂ q = (Fintype.card Q : ℝ) := by
    have h := (div_eq_iff hNne).mp hσ₂_mean; linarith
  have hF_nn : ∀ q : Q, 0 ≤ F q := fun q =>
    Finset.sum_nonneg (fun i _ => by rcases hfix q i with h | h <;> simp [h])
  have hS_nn : ∀ q : Q, 0 ≤ S q := fun q => Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  have hpt : ∀ q : Q, x q ^ 2 ≤ F q * S q := fun q =>
    cartan_block_cauchy_schwarz (a q) (fix q) (hfix q) (hsupp q)
  have hcs := weighted_block_average_cs x F S hF_nn hS_nn hpt
  have hN_le_S : (Fintype.card Q : ℝ) ≤ ∑ q : Q, S q := by
    rw [hx_mean, hF_mean] at hcs
    have hsq : (Fintype.card Q : ℝ) ^ 2 = (Fintype.card Q : ℝ) * (Fintype.card Q : ℝ) := sq _
    have h1 : (Fintype.card Q : ℝ) * (Fintype.card Q : ℝ) ≤
        (Fintype.card Q : ℝ) * ∑ q : Q, S q := by linarith
    exact le_of_mul_le_mul_left h1 hNpos
  have hjensen : (Fintype.card Q : ℝ) ≤ ∑ q : Q, (σ₂ q) ^ 2 := by
    have hnn : 0 ≤ ∑ q : Q, (σ₂ q - 1) ^ 2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
    have hexp : ∑ q : Q, (σ₂ q - 1) ^ 2 =
        (∑ q : Q, (σ₂ q) ^ 2) - 2 * (∑ q : Q, σ₂ q) + (Fintype.card Q : ℝ) := by
      have h1 : ∀ q : Q, (σ₂ q - 1) ^ 2 = (σ₂ q) ^ 2 - 2 * σ₂ q + 1 := fun _ => by ring
      simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
        Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
    linarith
  have htau_sum : ∑ q : Q, τ₄ q = (∑ q : Q, S q) + (∑ q : Q, (σ₂ q) ^ 2) := by
    have h1 : ∀ q : Q, τ₄ q = S q + (σ₂ q) ^ 2 := fun q => htau q
    simp_rw [h1]
    exact Finset.sum_add_distrib
  have h2N : 2 * (Fintype.card Q : ℝ) ≤ ∑ q : Q, τ₄ q := by linarith
  rw [le_div_iff₀ hNpos]
  linarith

/-- **Equality Attainment at `m = 1` (`SU(2)`)**:
    When there is a single stabilized block with `a = 1` and `sigma_2 = 1`,
    the coset average is exactly `tau_4 = 2`, so the bound `tau_4 >= 2` is sharp. -/
theorem tau4_eq_two_single_block {Q : Type*} [Fintype Q] [Nonempty Q]
    (a σ₂ τ₄ : Q → ℝ)
    (ha : ∀ q, a q = 1) (hσ : ∀ q, σ₂ q = 1)
    (htau : ∀ q, τ₄ q = a q ^ 2 + (σ₂ q) ^ 2) :
    (∑ q : Q, τ₄ q) / (Fintype.card Q : ℝ) = 2 := by
  have hNpos : (0 : ℝ) < (Fintype.card Q : ℝ) := by exact_mod_cast Fintype.card_pos (α := Q)
  have hNne : (Fintype.card Q : ℝ) ≠ 0 := ne_of_gt hNpos
  have h : ∀ q : Q, τ₄ q = 2 := by
    intro q
    rw [htau q, ha q, hσ q]
    ring
  simp_rw [h]
  rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  field_simp [hNne]

end CartanBlockCauchySchwarz

/-! ## Part II: Upgraded 4-Point Full-Space Exponents -/

section UpgradedExponents

/-- **Positive Smooth-Factor Decay Exponent**:
    `kappa = rho * delta / (8 (M + 1)^2) > 0` for `rho, delta > 0` and `M >= 0`. -/
theorem kappa_formula_pos (ρ δ M : ℚ) (hρ : 0 < ρ) (hδ : 0 < δ) (hM : 0 ≤ M) :
    0 < ρ * δ / (8 * (M + 1) ^ 2) := by positivity

/-- **Upgraded 4-Point Full-Space Exponent `kappa_4 = 1/3528`**:
    With the R1 witnesses `rho = 1`, `delta = 1` (even absolute-degree extension) and the
    conservative `M_4 = 20`, the mechanism `rho delta / (8 (M + 1)^2)` gives exactly `1/3528`. -/
theorem kappa4_upgrade_exact :
    ((1 : ℚ) * 1 / (8 * (20 + 1) ^ 2) = 1 / 3528) ∧ (0 < (1 : ℚ) / 3528) := by
  norm_num

/-- **Upgraded Pure-Square 4-Point Exponent `kappa_4^{sq} = 1/2312`**:
    With `(rho, delta, M_4^{sq}) = (1, 1, 16)`. -/
theorem kappa4_sq_upgrade_exact :
    ((1 : ℚ) * 1 / (8 * (16 + 1) ^ 2) = 1 / 2312) ∧ (0 < (1 : ℚ) / 2312) := by
  norm_num

/-- **Upgrade Factor 18**: the original `(rho, delta, M_4) = (1/2, 1/9, 20)` exponent
    `1/63504` becomes `1/3528 = 18 * (1/63504)` after the R1 density upgrade. -/
theorem kappa4_old_and_upgrade_relation :
    ((1 : ℚ) / 2 * (1 / 9) / (8 * (20 + 1) ^ 2) = 1 / 63504) ∧
    (18 * ((1 : ℚ) / 63504) = 1 / 3528) := by
  norm_num

end UpgradedExponents

/-! ## Part III: Selberg Sieve Markov Truncation Inequality (`C3` fix) -/

section SelbergMarkov

/-- **Selberg Sieve Markov Truncation**:
    Let `w` be a finite probability weight (`sum_d w(d) = 1`, `w(d) >= 0`) with expected
    degree `sum_d w(d) deg(d) <= y`.  If the sieve support cutoff satisfies `B >= 2y`,
    then the retained weight `sum_{deg(d) <= B} w(d)` is at least `1/2`.
    This is exactly the Markov step guaranteeing that the truncated Selberg denominator is
    at least half of the complete Euler product. -/
theorem selberg_markov_truncation {ι : Type*} [Fintype ι] [DecidableEq ι]
    (w deg : ι → ℚ) (y B : ℚ)
    (hw : ∀ d, 0 ≤ w d) (hdeg : ∀ d, 0 ≤ deg d)
    (hsum : ∑ d : ι, w d = 1)
    (hexp : ∑ d : ι, w d * deg d ≤ y)
    (hB : 2 * y ≤ B) :
    (1 : ℚ) / 2 ≤ ∑ d ∈ Finset.univ.filter (fun d : ι => deg d ≤ B), w d := by
  let S : Finset ι := Finset.univ.filter (fun d : ι => deg d ≤ B)
  let T : Finset ι := Finset.univ.filter (fun d : ι => ¬ deg d ≤ B)
  have hST : S ∪ T = Finset.univ := by
    ext d
    simp only [S, T, Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and, iff_true]
    exact em (deg d ≤ B)
  have hdisj : Disjoint S T := by
    rw [Finset.disjoint_left]
    intro d hd1 hd2
    simp only [S, T, Finset.mem_filter, Finset.mem_univ, true_and] at hd1 hd2
    exact hd2 hd1
  have hpart : ∑ d ∈ S, w d + ∑ d ∈ T, w d = 1 := by
    rw [← Finset.sum_union hdisj, hST, hsum]
  have hy_nn : 0 ≤ y :=
    le_trans (Finset.sum_nonneg (fun d _ => mul_nonneg (hw d) (hdeg d))) hexp
  have hBnn : 0 ≤ B := by linarith
  have hT_bound : B * (∑ d ∈ T, w d) ≤ y := by
    have h1 : B * (∑ d ∈ T, w d) = ∑ d ∈ T, B * w d := by rw [Finset.mul_sum]
    have h2 : ∑ d ∈ T, B * w d ≤ ∑ d ∈ T, w d * deg d := by
      refine Finset.sum_le_sum (fun d hd => ?_)
      simp only [T, Finset.mem_filter, Finset.mem_univ, true_and, not_le] at hd
      have hmul : B * w d ≤ deg d * w d := mul_le_mul_of_nonneg_right (le_of_lt hd) (hw d)
      linarith
    have h3 : ∑ d ∈ T, w d * deg d ≤ ∑ d : ι, w d * deg d :=
      Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ T)
        (fun d _ _ => mul_nonneg (hw d) (hdeg d))
    linarith
  rcases eq_or_lt_of_le hBnn with hB0 | hBpos
  · have hy0 : y = 0 := by linarith
    have hT0 : ∑ d ∈ T, w d = 0 := by
      have hnnT : ∀ d ∈ T, 0 ≤ w d * deg d := fun d _ => mul_nonneg (hw d) (hdeg d)
      have hsum0 : ∑ d ∈ T, w d * deg d = 0 := by
        have hle : ∑ d ∈ T, w d * deg d ≤ ∑ d : ι, w d * deg d :=
          Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ T)
            (fun d _ _ => mul_nonneg (hw d) (hdeg d))
        have hge : 0 ≤ ∑ d ∈ T, w d * deg d := Finset.sum_nonneg hnnT
        linarith
      refine Finset.sum_eq_zero (fun d hd => ?_)
      have hterm : w d * deg d = 0 := (Finset.sum_eq_zero_iff_of_nonneg hnnT).mp hsum0 d hd
      simp only [T, Finset.mem_filter, Finset.mem_univ, true_and, not_le] at hd
      rcases mul_eq_zero.mp hterm with h | h
      · exact h
      · linarith
    linarith
  · have hT_le : ∑ d ∈ T, w d ≤ 1 / 2 := by
      have h2 : 2 * (B * ∑ d ∈ T, w d) ≤ B := by linarith
      have h1 : B * (2 * ∑ d ∈ T, w d) ≤ B := by
        have h3 : 2 * (B * ∑ d ∈ T, w d) = B * (2 * ∑ d ∈ T, w d) := by ring
        linarith
      have h4 : 2 * ∑ d ∈ T, w d ≤ 1 := by nlinarith
      linarith
    linarith

/-- **Non-Negative `L^1` Coset-Averaged Weight Identity**:
    `cbar_P = (2 c_P + 1) / 3 >= 1/3` whenever the local `L^1` constant `c_P` is non-negative.
    This is the only form in which the `2/3` density weighting may legitimately be applied
    after the Selberg upper bound has replaced the false exact CRT equidistribution. -/
theorem coset_averaged_weight_ge_third (c : ℚ) (hc : 0 ≤ c) :
    (2 * c + 1) / 3 = (2 : ℚ) / 3 * c + (1 : ℚ) / 3 * 1 ∧
      (1 : ℚ) / 3 ≤ (2 * c + 1) / 3 := by
  refine ⟨by ring, ?_⟩
  linarith

end SelbergMarkov

/-! ## Part IV: Riemann--Hurwitz Break-`<= 1` Arithmetic Inequality (`M4` fix) -/

section RiemannHurwitz

/-- **Riemann--Hurwitz Break-`<= 1` Arithmetic Rigidity**:
    Let `g >= 0` be the source genus, `e >= 1` the ramification index at infinity,
    `t >= 1` the tame exponent and `n = |G| = e * k` the deck group order (`k >= 1`).
    The break-`<= 1` different bound `d_inf <= 2e - 1 - t` together with Riemann--Hurwitz
    gives `2g - 2 <= -k (1 + t)`.  Then necessarily `g = 0`, `n = e` and `t = 1`, so
    `G = G_1 / G_2` is an elementary abelian 2-group acting by translations. -/
theorem riemann_hurwitz_break_le_one {g e t n k : ℤ}
    (hg : 0 ≤ g) (he : 1 ≤ e) (ht : 1 ≤ t) (hn : 1 ≤ n) (hk : 1 ≤ k)
    (hnk : n = e * k)
    (hrh : 2 * g - 2 ≤ -k * (1 + t)) :
    g = 0 ∧ n = e ∧ t = 1 := by
  have hk2 : 2 ≤ k * (1 + t) := by
    have hmul : (1 : ℤ) * (1 + t) ≤ k * (1 + t) :=
      mul_le_mul_of_nonneg_right hk (by linarith)
    linarith
  have hg0 : g = 0 := by linarith
  have hkt : k * (1 + t) ≤ 2 := by
    rw [hg0] at hrh
    linarith
  have h1t_le : 1 + t ≤ k * (1 + t) := by
    have hmul : (1 : ℤ) * (1 + t) ≤ k * (1 + t) :=
      mul_le_mul_of_nonneg_right hk (by linarith)
    linarith
  have h1t_eq : 1 + t = 2 := le_antisymm (by linarith) (by linarith)
  have ht1 : t = 1 := by linarith
  have hk1 : k = 1 := by
    rw [ht1] at hkt
    have h2k : 2 * k ≤ 2 := by linarith
    linarith
  exact ⟨hg0, by rw [hnk, hk1, mul_one], ht1⟩

/-- **Divisibility Form of the Riemann--Hurwitz Rigidity**:
    The same conclusion phrased with `e | n` and the quotient `n / e` directly. -/
theorem riemann_hurwitz_break_le_one_dvd {g e t n : ℤ}
    (hg : 0 ≤ g) (he : 1 ≤ e) (ht : 1 ≤ t) (hn : 1 ≤ n)
    (hdvd : e ∣ n)
    (hrh : 2 * g - 2 ≤ -(n / e) * (1 + t)) :
    g = 0 ∧ n = e ∧ t = 1 := by
  rcases hdvd with ⟨k, hk⟩
  have he0 : e ≠ 0 := by linarith
  have hdiv : n / e = k := by
    rw [hk]
    exact Int.mul_ediv_cancel_left k he0
  rw [hdiv] at hrh
  have hk1 : 1 ≤ k := by
    by_contra hlt
    have hk0 : k ≤ 0 := by omega
    have hnonpos : e * k ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by linarith) hk0
    linarith
  exact riemann_hurwitz_break_le_one hg he ht hn hk1 hk hrh

end RiemannHurwitz

/-! ## Part V: 4-Point Pure-Square Imprimitivity Obstruction (`C1` fix) -/

section ImprimitivityObstruction

/-- **Power-of-2 Block System Dividing `r_A^{mid} = 5` is Trivial**:
    The allowed block-system sizes in the pure-square 4-point case are powers of `2`
    and must divide `r_A^{mid} = 5`.  Since `2^k | 5` forces `k = 0`, the only possible
    block system is trivial, so imprimitivity is excluded without the false
    "translation-free poles imply primitive" implication. -/
theorem pure_square_block_divides_five {k : ℕ} (h : (2 : ℕ) ^ k ∣ 5) : k = 0 := by
  rcases h with ⟨c, hc⟩
  match k with
  | 0 => rfl
  | k + 1 =>
    have h2 : 2 ∣ 5 := ⟨2 ^ k * c, by rw [hc]; ring⟩
    rcases h2 with ⟨d, hd⟩
    omega

/-- **Block-System Form**: if `b = 2^k` is an allowed block-system size and `b | 5`,
    then `b = 1` and `k = 0`. -/
theorem pure_square_block_system_trivial {b k : ℕ} (hb : b = 2 ^ k) (hdvd : b ∣ 5) :
    b = 1 ∧ k = 0 := by
  have hdvd' : (2 : ℕ) ^ k ∣ 5 := by
    rw [← hb]
    exact hdvd
  have hk : k = 0 := pure_square_block_divides_five hdvd'
  exact ⟨by rw [hb, hk]; rfl, hk⟩

end ImprimitivityObstruction

/-! ## Part VI: Parseval Half-Space `L^1 <= 1/sqrt(2)` and `e_1 = 0` Non-Vanishing of `J_4` -/

section ParsevalHalfSpace

/-- **Proper Half-Space Support Bound**:
    Let `chi : A -> Z` be a character of the finite elementary abelian 2-group `A`
    (`chi (a + b) = chi a * chi b`) with `chi delta = -1`.  Any set `S` on which
    `chi` is identically `1` is disjoint from its `delta`-translate, hence
    `2 |S| <= |A|`.  This is the exact mechanism by which a non-zero translation period
    forces the Walsh support into a proper half-space. -/
theorem half_space_support_card {A : Type*} [AddCommGroup A] [Fintype A] [DecidableEq A]
    (δ : A) (χ : A → ℤ) (hχ : ∀ a b : A, χ (a + b) = χ a * χ b)
    (hχδ : χ δ = -1) (S : Finset A) (hS : ∀ a ∈ S, χ a = 1) :
    S.card * 2 ≤ Fintype.card A := by
  let T : Finset A := S.image (fun a => a + δ)
  have hdisj : Disjoint S T := by
    rw [Finset.disjoint_left]
    intro a ha hat
    simp only [T, Finset.mem_image] at hat
    rcases hat with ⟨b, hb, rfl⟩
    have h1 : χ (b + δ) = 1 := hS (b + δ) ha
    have h2 : χ b = 1 := hS b hb
    have h3 : χ (b + δ) = χ b * χ δ := hχ b δ
    rw [h2, hχδ] at h3
    omega
  have hcardT : T.card = S.card :=
    Finset.card_image_of_injective S (add_left_injective δ)
  have hsub : S ∪ T ⊆ Finset.univ := Finset.subset_univ (S ∪ T)
  have hcard : (S ∪ T).card ≤ Fintype.card A := by
    have h := Finset.card_le_card hsub
    rw [Finset.card_univ] at h
    exact h
  rw [Finset.card_union_of_disjoint hdisj, hcardT] at hcard
  omega

/-- **Support Cauchy--Schwarz**: `(sum_{x in S} g(x))^2 <= |S| sum_{x in S} g(x)^2`. -/
theorem support_cauchy_schwarz {ι : Type u} {K : Type v} [Fintype ι] [Field K] [LinearOrder K] [IsStrictOrderedRing K]
    (S : Finset ι) (g : ι → K) :
    (∑ x ∈ S, g x) ^ 2 ≤ (S.card : K) * ∑ x ∈ S, (g x) ^ 2 := by
  have hnn : 0 ≤ ∑ x ∈ S, ∑ y ∈ S, (g x - g y) ^ 2 :=
    Finset.sum_nonneg (fun _ _ => Finset.sum_nonneg (fun _ _ => sq_nonneg _))
  have hexp : ∑ x ∈ S, ∑ y ∈ S, (g x - g y) ^ 2 =
      2 * ((S.card : K) * (∑ x ∈ S, (g x) ^ 2) - (∑ x ∈ S, g x) ^ 2) := by
    have h1 : ∀ x y : ι, (g x - g y) ^ 2 = (g x) ^ 2 - 2 * (g x * g y) + (g y) ^ 2 :=
      fun _ _ => by ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      ← Finset.sum_mul, Finset.sum_const, nsmul_eq_mul]
    rw [← Finset.mul_sum]
    ring
  linarith

/-- **Parseval Half-Space `L^1` Bound (Cleared Form)**:
    If `g` is supported on a half-space `S` with `2 |S| <= N` and Parseval gives
    `sum_x g(x)^2 = N`, then `2 (sum_x g(x))^2 <= N^2`. -/
theorem half_space_parseval_l1_cleared {X : Type u} {K : Type v} [Fintype X] [Field K] [LinearOrder K] [IsStrictOrderedRing K]
    (g : X → K) (S : Finset X)
    (hS : S.card * 2 ≤ Fintype.card X)
    (hsupp : ∀ x, x ∉ S → g x = 0)
    (hparseval : ∑ x : X, (g x) ^ 2 = (Fintype.card X : K)) :
    2 * (∑ x : X, g x) ^ 2 ≤ (Fintype.card X : K) ^ 2 := by
  have hsum_S : ∑ x ∈ S, g x = ∑ x : X, g x :=
    Finset.sum_subset (Finset.subset_univ S) (fun x _ hx => hsupp x hx)
  have hsq_S : ∑ x ∈ S, (g x) ^ 2 = ∑ x : X, (g x) ^ 2 :=
    Finset.sum_subset (Finset.subset_univ S) (fun x _ hx => by rw [hsupp x hx]; simp)
  have hcs := support_cauchy_schwarz S g
  rw [hsq_S, hparseval] at hcs
  rw [← hsum_S]
  have hcard : (S.card : K) * 2 ≤ (Fintype.card X : K) := by exact_mod_cast hS
  have hNnn : (0 : K) ≤ (Fintype.card X : K) := Nat.cast_nonneg _
  nlinarith

/-- **Parseval Half-Space `L^1 <= 1/sqrt(2)` (Squared Form over `Q`)**:
    `L_1^2 = ((1/N) sum_x g(x))^2 <= 1/2`. -/
theorem half_space_parseval_l1_sq_le_half {X : Type*} [Fintype X] [Nonempty X]
    (g : X → ℚ) (S : Finset X)
    (hS : S.card * 2 ≤ Fintype.card X)
    (hsupp : ∀ x, x ∉ S → g x = 0)
    (hparseval : ∑ x : X, (g x) ^ 2 = (Fintype.card X : ℚ)) :
    ((∑ x : X, g x) / (Fintype.card X : ℚ)) ^ 2 ≤ 1 / 2 := by
  have h := half_space_parseval_l1_cleared g S hS hsupp hparseval
  have hNpos : (0 : ℚ) < (Fintype.card X : ℚ) := by exact_mod_cast Fintype.card_pos (α := X)
  have hN2pos : (0 : ℚ) < (Fintype.card X : ℚ) ^ 2 := by positivity
  have h2 : ((∑ x : X, g x) / (Fintype.card X : ℚ)) ^ 2 =
      (∑ x : X, g x) ^ 2 / (Fintype.card X : ℚ) ^ 2 := by ring
  rw [h2, div_le_iff₀ hN2pos]
  linarith

/-- **Parseval Half-Space `L^1 <= 1/sqrt(2)` (Sharp Form over `R`)**:
    Under Parseval `sum_x g(x)^2 = N`, non-negativity `g >= 0`, and half-space support
    `2 |S| <= N`, the normalized `L^1` average is at most `1 / sqrt 2`. -/
theorem half_space_parseval_l1_le_inv_sqrt_two {X : Type*} [Fintype X] [Nonempty X]
    (g : X → ℝ) (S : Finset X)
    (hS : S.card * 2 ≤ Fintype.card X)
    (hg0 : ∀ x, 0 ≤ g x)
    (hsupp : ∀ x, x ∉ S → g x = 0)
    (hparseval : ∑ x : X, (g x) ^ 2 = (Fintype.card X : ℝ)) :
    (∑ x : X, g x) / (Fintype.card X : ℝ) ≤ 1 / Real.sqrt 2 := by
  have h := half_space_parseval_l1_cleared g S hS hsupp hparseval
  have hNpos : (0 : ℝ) < (Fintype.card X : ℝ) := by exact_mod_cast Fintype.card_pos (α := X)
  have hN2pos : (0 : ℝ) < (Fintype.card X : ℝ) ^ 2 := by positivity
  set L : ℝ := (∑ x : X, g x) / (Fintype.card X : ℝ) with hL_def
  have hsq : L ^ 2 ≤ 1 / 2 := by
    have h2 : L ^ 2 = (∑ x : X, g x) ^ 2 / (Fintype.card X : ℝ) ^ 2 := by
      rw [hL_def]; ring
    rw [h2, div_le_iff₀ hN2pos]
    linarith
  have hLnn : 0 ≤ L := by
    rw [hL_def]
    exact div_nonneg (Finset.sum_nonneg (fun x _ => hg0 x)) (le_of_lt hNpos)
  have h1 : Real.sqrt (L ^ 2) ≤ Real.sqrt (1 / 2) := Real.sqrt_le_sqrt hsq
  rw [Real.sqrt_sq hLnn] at h1
  have h2 : Real.sqrt (1 / 2) = 1 / Real.sqrt 2 := by
    rw [Real.sqrt_div (by norm_num : (0 : ℝ) ≤ 1), Real.sqrt_one]
  rw [h2] at h1
  exact h1

end ParsevalHalfSpace

section QuarticInvariantJ4

/-- **Exact `J_4` Identity for the `e_1 = 0` Normal Form**:
    Over any characteristic-2 commutative ring, the quartic invariant
    `J_4 = e_2^2 + e_1 e_3` of the translated 4-tuple `(0, a, b, a + b)` equals
    `(a^2 + a b + b^2)^2`. -/
theorem j4_tuple_zero_a_b_a_plus_b {K : Type*} [CommRing K] [CharP K 2] (a b : K) :
    (0 * a + 0 * b + 0 * (a + b) + a * b + a * (a + b) + b * (a + b)) ^ 2 +
      (0 + a + b + (a + b)) *
        (0 * a * b + 0 * a * (a + b) + 0 * b * (a + b) + a * b * (a + b)) =
      (a ^ 2 + a * b + b ^ 2) ^ 2 := by
  have h2 : (2 : K) = 0 := CharP.cast_eq_zero K 2
  have hexp :
      (0 * a + 0 * b + 0 * (a + b) + a * b + a * (a + b) + b * (a + b)) ^ 2 +
        (0 + a + b + (a + b)) *
          (0 * a * b + 0 * a * (a + b) + 0 * b * (a + b) + a * b * (a + b)) =
      (a ^ 2 + a * b + b ^ 2) ^ 2 + (2 : K) * (3 * a * b * (a + b) ^ 2) := by ring
  rw [hexp, h2, zero_mul, add_zero]

/-- **Exact Characteristic-2 Criterion for `a^2 + a b + b^2 = 0`**:
    Over any characteristic-2 field, `a^2 + a b + b^2 = 0` holds exactly when
    `a / b` is a primitive cube root of unity. -/
theorem char2_quad_zero_iff_cube_root {K : Type*} [Field K] [CharP K 2]
    (a b : K) (hb : b ≠ 0) :
    a ^ 2 + a * b + b ^ 2 = 0 ↔ (a / b) ^ 2 + (a / b) + 1 = 0 := by
  have hfac : a ^ 2 + a * b + b ^ 2 = b ^ 2 * ((a / b) ^ 2 + a / b + 1) := by
    field_simp [hb]
  constructor
  · intro h
    rw [hfac] at h
    exact (mul_eq_zero.mp h).resolve_left (pow_ne_zero 2 hb)
  · intro h
    rw [hfac]
    exact mul_eq_zero.mpr (Or.inr h)

/-- **`e_1 = 0` Non-Vanishing of `J_4` (MINOR fix)**:
    Over any characteristic-2 field containing no primitive cube root of unity
    (in particular `F_2(T)` and every `F_{2^r}(T)` with `r` odd), and for distinct
    `a, b` with `b != 0`, the invariant `(a^2 + a b + b^2)^2` does not vanish. -/
theorem char2_j4_e1_zero_nonvanishing {K : Type*} [Field K] [CharP K 2]
    (hno : ∀ w : K, w ^ 2 + w + 1 ≠ 0)
    (a b : K) (ha : a ≠ 0) (hb : b ≠ 0) (hab : a ≠ b) :
    (a ^ 2 + a * b + b ^ 2) ^ 2 ≠ 0 := by
  intro h
  have h1 : a ^ 2 + a * b + b ^ 2 = 0 := sq_eq_zero_iff.mp h
  exact hno (a / b) ((char2_quad_zero_iff_cube_root a b hb).mp h1)

/-- **`ZMod 2` Instance**: over `F_2`, `(a^2 + a b + b^2)^2 != 0` whenever
    `a != 0`, `b != 0` and `a != b`. -/
theorem char2_j4_e1_zero_nonvanishing_zmod2 (a b : ZMod 2)
    (ha : a ≠ 0) (hb : b ≠ 0) (hab : a ≠ b) :
    (a ^ 2 + a * b + b ^ 2) ^ 2 ≠ 0 := by
  revert a b ha hb hab
  decide

end QuarticInvariantJ4

/-! ## Part VII: R2/R3 Precision Fixes -- Per-Class Selberg Markov Bound and the
    Normalized Sixth-Moment Pinch -/

section SelbergPerClassBound

/-- **Corrected Per-Class Selberg Sieve Bound (`C3'` fix)**:
    Let `G_y` be the complete Euler product of the sieve and `G_B` its truncation at
    the support cutoff `B = floor((N - a)/2)`.  The exact unweighted per-class upper
    bound is `C <= q^{N-a} / G_B` (sieve over `P` not dividing `D_1`, divisibility by
    `[d, e]`).  If the Markov truncation gives `G_B >= G_y / 2 > 0`, then the per-class
    count is at most `2 q^{N-a} / G_y`, i.e. the factor against the full Euler product
    is at most two.  This is the CORRECTED direction: the printed `16/5` and `32/5`
    right-hand sides are refuted by the exact enumeration `48 <= 48`. -/
theorem selberg_per_class_markov_bound (C G_B G_y : ℚ) (q N a : ℕ)
    (hGy : 0 < G_y) (hGB : G_y / 2 ≤ G_B)
    (hC : C ≤ (q : ℚ) ^ (N - a) / G_B) :
    C ≤ 2 * (q : ℚ) ^ (N - a) / G_y := by
  have hQ : 0 ≤ (q : ℚ) ^ (N - a) := pow_nonneg (Nat.cast_nonneg q) (N - a)
  have hhalf : 0 < G_y / 2 := by linarith
  have hGy0 : G_y ≠ 0 := ne_of_gt hGy
  have h1 : (q : ℚ) ^ (N - a) / G_B ≤ (q : ℚ) ^ (N - a) / (G_y / 2) :=
    div_le_div_of_nonneg_left hQ hhalf hGB
  have h2 : (q : ℚ) ^ (N - a) / (G_y / 2) = 2 * (q : ℚ) ^ (N - a) / G_y := by
    field_simp [hGy0]
  linarith

/-- **The Suite's Own `C3'` Instance (`48 <= 48`)**:
    At `(D_1 = T^4 + T + 1, N = 12, y = 2, w = 1, B = 4 = 2y)` one has
    `G_{D_1}(B) = G_{D_1}(y) = 16/3`, so the exact unweighted per-class Selberg bound
    is `q^{N-a}/G_{D_1}(B) = 256/(16/3) = 48`, which coincides with the exact density
    `256 * (1/2)(1/2)(3/4) = 48` and is therefore attained tightly. -/
theorem selberg_per_class_bound_exact_48 :
    ((2 : ℚ) ^ (12 - 4) / (16 / 3) = 48) ∧
    ((2 : ℚ) ^ (12 - 4) * ((1 : ℚ) / 2) * ((1 : ℚ) / 2) * ((3 : ℚ) / 4) = 48) ∧
    ((16 : ℚ) / 3 / 2 ≤ 16 / 3) ∧
    ((48 : ℚ) ≤ 2 * (2 : ℚ) ^ (12 - 4) / (16 / 3)) := by
  refine ⟨by norm_num, by norm_num, by norm_num, by norm_num⟩

end SelbergPerClassBound

section SixthMomentPinch

/-- **Raw Sixth-Moment Pinch, Cross-Multiplied Form (self-contained in Part 3)**:
    Cauchy--Schwarz on `(g^2 - 1)^2 = (g - 1) * ((g + 1)(g^2 - 1))` together with
    `(g + 1)^2 <= 2 (g^2 + 1)` gives, for ANY `g : X -> Q` and under the normalization
    hypothesis `sum g^2 <= N`,
    `(sum g^4 - 2 sum g^2 + N)^2 <= 4 (N - sum g) (sum g^6 - sum g^4 - sum g^2 + N)`. -/
theorem sixth_moment_pinch_cross {X : Type*} [Fintype X]
    (g : X → ℚ)
    (E_g2_le_one : ∑ x : X, (g x) ^ 2 ≤ (Fintype.card X : ℚ)) :
    ((∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) ^ 2 ≤
      4 * ((Fintype.card X : ℚ) - ∑ x : X, g x) *
        ((∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
          (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) := by
  let a : X → ℚ := fun x => g x - 1
  let b : X → ℚ := fun x => (g x + 1) * ((g x) ^ 2 - 1)
  have hcs : (∑ x : X, a x * b x) ^ 2 ≤ (∑ x : X, (a x) ^ 2) * (∑ x : X, (b x) ^ 2) := by
    have hnn : 0 ≤ ∑ x : X, ∑ y : X, (a x * b y - a y * b x) ^ 2 :=
      Finset.sum_nonneg (fun _ _ => Finset.sum_nonneg (fun _ _ => sq_nonneg _))
    have hexp :
        (∑ x : X, ∑ y : X, (a x * b y - a y * b x) ^ 2) =
          2 * ((∑ x : X, (a x) ^ 2) * (∑ x : X, (b x) ^ 2) - (∑ x : X, a x * b x) ^ 2) := by
      have h1 : ∀ x y : X,
          (a x * b y - a y * b x) ^ 2 =
            (a x) ^ 2 * (b y) ^ 2 - 2 * ((a x * b x) * (a y * b y)) + (a y) ^ 2 * (b x) ^ 2 :=
        fun x y => by ring
      simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
        ← Finset.sum_mul]
      rw [← Finset.mul_sum]
      ring
    linarith
  have hab :
      (∑ x : X, a x * b x) =
        (∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) := by
    have h1 : ∀ x : X, a x * b x = (g x) ^ 4 - 2 * (g x) ^ 2 + 1 :=
      fun x => by dsimp [a, b]; ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  have ha2 :
      (∑ x : X, (a x) ^ 2) =
        (∑ x : X, (g x) ^ 2) - 2 * (∑ x : X, g x) + (Fintype.card X : ℚ) := by
    have h1 : ∀ x : X, (a x) ^ 2 = (g x) ^ 2 - 2 * g x + 1 := fun x => by dsimp [a]; ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  have hb2_le :
      (∑ x : X, (b x) ^ 2) ≤
        2 * ((∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
          (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) := by
    have hpt : ∀ x : X, (b x) ^ 2 ≤ 2 * ((g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1) := by
      intro x
      have hdiff :
          2 * ((g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1) - (b x) ^ 2 =
            (g x - 1) ^ 2 * ((g x) ^ 2 - 1) ^ 2 := by dsimp [b]; ring
      have hnn : 0 ≤ (g x - 1) ^ 2 * ((g x) ^ 2 - 1) ^ 2 :=
        mul_nonneg (sq_nonneg _) (sq_nonneg _)
      linarith
    have hsum := Finset.sum_le_sum (fun x (_ : x ∈ Finset.univ) => hpt x)
    simp_rw [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_sub_distrib,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one] at hsum
    exact hsum
  have h6_nn :
      0 ≤ (∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
        (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) := by
    have hpt : ∀ x : X, (0 : ℚ) ≤ (g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1 := by
      intro x
      have hf : (g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1 =
          ((g x) ^ 2 + 1) * ((g x) ^ 2 - 1) ^ 2 := by ring
      rw [hf]
      exact mul_nonneg (by positivity) (sq_nonneg _)
    have hsum := Finset.sum_nonneg (fun x (_ : x ∈ Finset.univ) => hpt x)
    simp_rw [Finset.sum_add_distrib, Finset.sum_sub_distrib,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one] at hsum
    exact hsum
  have ha2_nn : 0 ≤ ∑ x : X, (a x) ^ 2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  have hmul := mul_le_mul_of_nonneg_left hb2_le ha2_nn
  rw [hab, ha2] at hcs
  rw [ha2] at hmul
  nlinarith

/-- **Normalized Sixth-Moment Pinch (`eq:sixth` with `E[g^2] <= 1` restored)**:
    Writing `mu_k = E[g^k]`, the cross-multiplied pinch is
    `(mu_4 - 2 mu_2 + 1)^2 <= 4 (1 - mu_1) (mu_6 - mu_4 - mu_2 + 1)`.
    The hypothesis `E_g2_le_one : mu_2 <= 1` is exactly the normalization that the R2
    audit found missing from the printed equation; without it `g = 2` is a
    counterexample.  The cross-multiplied form has NO denominator, so the `g = 1`
    zero-denominator case is covered automatically. -/
theorem sixth_moment_pinch_normalized {X : Type*} [Fintype X] [Nonempty X]
    (g : X → ℚ)
    (E_g2_le_one : (∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ) ≤ 1) :
    (((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
      2 * ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) ^ 2 ≤
      4 * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) *
        (((∑ x : X, (g x) ^ 6) / (Fintype.card X : ℚ)) -
          ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
          ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) := by
  have hNpos : (0 : ℚ) < (Fintype.card X : ℚ) := by
    exact_mod_cast Fintype.card_pos (α := X)
  have hNne : (Fintype.card X : ℚ) ≠ 0 := ne_of_gt hNpos
  have hl2 : ∑ x : X, (g x) ^ 2 ≤ (Fintype.card X : ℚ) :=
    (div_le_one hNpos).mp E_g2_le_one
  have hraw := sixth_moment_pinch_cross g hl2
  have key1 :
      (((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
        2 * ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) ^ 2 =
      ((∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) +
        (Fintype.card X : ℚ)) ^ 2 / (Fintype.card X : ℚ) ^ 2 := by
    field_simp [hNne]
  have key2 :
      4 * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) *
        (((∑ x : X, (g x) ^ 6) / (Fintype.card X : ℚ)) -
          ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
          ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) =
      4 * ((Fintype.card X : ℚ) - ∑ x : X, g x) *
        ((∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
          (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) / (Fintype.card X : ℚ) ^ 2 := by
    field_simp [hNne]
  rw [key1, key2]
  exact div_le_div_of_nonneg_right hraw (sq_nonneg _)

/-- **Divided Form of the Normalized Pinch** (helper):
    from `A <= 4 (1 - B) D` with `D > 0` one gets `B <= 1 - A / (4 D)`. -/
theorem pinch_divided_of_cross {A B D : ℚ}
    (h : A ≤ 4 * (1 - B) * D) (hD : 0 < D) :
    B ≤ 1 - A / (4 * D) := by
  have h4D : (0 : ℚ) < 4 * D := by linarith
  have h1 : A / (4 * D) ≤ 1 - B := by
    rw [div_le_iff₀ h4D]
    linarith [show (1 - B) * (4 * D) = 4 * (1 - B) * D by ring]
  linarith

/-- **Normalized Sixth-Moment Pinch, Divided Form**:
    Whenever the denominator `mu_6 - mu_4 - mu_2 + 1` is positive (which excludes the
    `g^2 = 1` boundary), the printed `eq:sixth` inequality
    `E[g] <= 1 - (mu_4 - 2 mu_2 + 1)^2 / (4 (mu_6 - mu_4 - mu_2 + 1))` holds under
    `E_g2_le_one`. -/
theorem sixth_moment_pinch_normalized_divided {X : Type*} [Fintype X] [Nonempty X]
    (g : X → ℚ)
    (E_g2_le_one : (∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ) ≤ 1)
    (hden : 0 < ((∑ x : X, (g x) ^ 6) / (Fintype.card X : ℚ)) -
      ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
      ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) :
    (∑ x : X, g x) / (Fintype.card X : ℚ) ≤
      1 - (((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
            2 * ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) ^ 2 /
          (4 * (((∑ x : X, (g x) ^ 6) / (Fintype.card X : ℚ)) -
            ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
            ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1)) := by
  exact pinch_divided_of_cross (sixth_moment_pinch_normalized g E_g2_le_one) hden

/-- **Boundary Case `E[g^2] = 1`**: the cross-multiplied pinch still holds, and the
    denominator is allowed to vanish. -/
theorem sixth_moment_pinch_normalized_boundary {X : Type*} [Fintype X] [Nonempty X]
    (g : X → ℚ)
    (E_g2_eq_one : (∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ) = 1) :
    (((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
      2 * ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) ^ 2 ≤
      4 * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) *
        (((∑ x : X, (g x) ^ 6) / (Fintype.card X : ℚ)) -
          ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ)) -
          ((∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ)) + 1) := by
  exact sixth_moment_pinch_normalized g (by linarith)

/-- **Zero-Denominator Lemma**: if `mu_6 - mu_4 - mu_2 + 1 = 0` then `g^2 = 1`
    pointwise, so `g = 1` (and every `g` in `{+1, -1}`) is exactly the boundary case
    that must be handled by the cross-multiplied form rather than the divided one. -/
theorem sixth_moment_pinch_zero_denominator {X : Type*} [Fintype X]
    (g : X → ℚ)
    (hD : (∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
      (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) = 0) :
    ∀ x : X, (g x) ^ 2 = 1 := by
  have hsum : (∑ x : X, ((g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1)) = 0 := by
    simp_rw [Finset.sum_add_distrib, Finset.sum_sub_distrib,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
    exact hD
  have hnn : ∀ x ∈ (Finset.univ : Finset X),
      (0 : ℚ) ≤ (g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1 := by
    intro x _
    have hf : (g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1 =
        ((g x) ^ 2 + 1) * ((g x) ^ 2 - 1) ^ 2 := by ring
    rw [hf]
    exact mul_nonneg (by positivity) (sq_nonneg _)
  intro x
  have hx := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hsum x (Finset.mem_univ x)
  have hf : (g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1 =
      ((g x) ^ 2 + 1) * ((g x) ^ 2 - 1) ^ 2 := by ring
  rw [hf] at hx
  have hpos : (0 : ℚ) < (g x) ^ 2 + 1 := by positivity
  have hsq : ((g x) ^ 2 - 1) ^ 2 = 0 := by
    rcases mul_eq_zero.mp hx with h1 | h2
    · linarith
    · exact h2
  have hsub : (g x) ^ 2 - 1 = 0 := sq_eq_zero_iff.mp hsq
  linarith

/-- **The `g = 2` Loophole Is Closed**: with the printed hypotheses (no `E[g^2] <= 1`)
    the pinch is FALSE, since `g = 2` gives `81 <= -180`.  This is the exact R2
    finding: the hypothesis `E_g2_le_one` is necessary, not cosmetic. -/
theorem sixth_moment_pinch_g_two_loophole_closed :
    ¬ (((16 : ℚ) - 2 * 4 + 1) ^ 2 ≤ 4 * (1 - 2) * ((64 : ℚ) - 16 - 4 + 1)) := by
  norm_num

end SixthMomentPinch

end Char2Monodromy.Part3
