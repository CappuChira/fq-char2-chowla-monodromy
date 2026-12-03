import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.Polynomial.Derivative
import Mathlib.Algebra.Polynomial.Eval.Defs
import Mathlib.Data.Rat.Defs
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases

/-!
# Char2Monodromy.Part1FourthMomentPinch

Fourth-Moment Additive-Energy L1 Pinch, Sharp Chebyshev Quartic,
Zero-L^inf Sixth-Moment Pinch, Char-2 Three-Diagonal-Plane Identity,
and PGL2(F_2) Mixed Degree-2 Shift Impossibility.

Standalone zero-`sorry`, zero-custom-axiom Lean 4.36 module.  It imports only
`Mathlib.*` and is therefore checkable directly from source with

    lake -d <mathlib-project> env lean Char2Monodromy/Part1FourthMomentPinch.lean

Formalizes the four exact algebraic pillars:

1. **Part I -- Fourth-Moment L1 Pinch, Sharp Parametric Chebyshev Quartic &
   Zero-L^inf Sixth-Moment Pinch**:
   - `pointwise_fourth_moment_pinch_ineq`: `(g^2 - 1)^2 <= (M + 1)^2 (g - 1)^2` for `0 <= g <= M`.
   - `fourth_moment_l1_pinch_exact`: exact corrected expectation inequality
     `(sum g^4 - N) + ((M + 1)^2 + 2)(N - sum g^2) <= 2 (M + 1)^2 (N - sum g)`.
   - `fourth_moment_l1_pinch`: rational expectation form
     `E[g] <= 1 - (E[g^4] - 1) / (2 (M + 1)^2)` whenever `E[g^2] <= 1`.
   - `fourth_moment_l1_pinch_int`: pure integer Walsh-sum form for `|W x| <= M * q`.
   - `chebyshev_quartic_pinch`: exact sharp parametric quartic `(t - r)^2 (M - t)(t + M + 2r) >= 0`
     attaining the extremal 2-point moment bound on `[0, M]`.
   - `sixth_moment_l1_pinch`: zero-`L^inf` sixth-moment pinch requiring NO bound `M`.
2. **Part II -- Exact Characteristic-2 Three-Diagonal-Plane Additive-Energy Identity**:
   - `char2_diag_iff`: in any elementary abelian 2-group, with `p4 = p1 + p2 + p3`,
     the three diagonal planes are characterized by `p1 = p2 v p1 = p3 v p2 = p3`.
   - `char2_three_diagonal_planes_exact`:
     `sum_{diag} chi(p1) chi(p2) chi(p3) chi(p1 + p2 + p3) = 3 (sum chi^2)^2 - 2 sum chi^4`.
   - `char2_three_diagonal_planes_indicator`: indicator specialization `3 |S|^2 - 2 |S|`.
3. **Part III -- PGL2(F_2) Invariance & Mixed Degree-2 Shift Impossibility (`h = T^2 + T + 1`)**:
   - `pgl2_f2_fixes_binary_quadratic`: all 6 matrices in `GL2(F_2) = PGL2(F_2)` fix
     `Q(X, Y) = X^2 + X Y + Y^2` identically.
   - `char2_mixed_deg2_affine_impossibility`: over ANY char-2 integral domain, no invertible
     affine substitution reduces a mixed quadratic to a pure even or pure odd shift.
   - `mobius_odd_shift_impossibility_f2`: over `F_2`, no `(a, b, c, d)` satisfies
     `(a T + b)(c T + d) = T^2 + T + 1`.
4. **Part IV -- Hole-Perturbation L1 Stability & Smooth-Factor Pinch Exponent Coupling**:
   - `hole_perturbation_l1_bound`: `|g_hole x - g_pure x| <= delta` implies
     `sum g_hole <= sum g_pure + N * delta`.
   - `pinch_exponent_positive`: positive smooth-factor decay exponent `delta / (4 (M + 1)^2) > 0`.
-/


open Finset Polynomial

namespace Char2Monodromy.Part1

/-! ## Part I: Fourth-Moment L¹ Pinch, Chebyshev Quartic & Zero-L^∞ Sixth-Moment Pinch -/

section PinchInequalities

/-- **Pointwise 2-Line Fourth-Moment Pinch**:
    For every `g ∈ [0, M]` in `ℚ`, `(g² - 1)² ≤ (M + 1)² (g - 1)²`. -/
lemma pointwise_fourth_moment_pinch_ineq {g M : ℚ} (hg0 : 0 ≤ g) (hgM : g ≤ M) :
    (g ^ 2 - 1) ^ 2 ≤ (M + 1) ^ 2 * (g - 1) ^ 2 := by
  have hfact : (M + 1) ^ 2 * (g - 1) ^ 2 - (g ^ 2 - 1) ^ 2 =
      (g - 1) ^ 2 * (M - g) * (g + M + 2) := by ring
  have h1 : 0 ≤ (g - 1) ^ 2 := sq_nonneg (g - 1)
  have h2 : 0 ≤ M - g := by linarith
  have h3 : 0 ≤ g + M + 2 := by linarith
  have hprod : 0 ≤ (g - 1) ^ 2 * (M - g) * (g + M + 2) := mul_nonneg (mul_nonneg h1 h2) h3
  linarith

/-- **Exact Corrected Fourth-Moment L¹ Pinch (Finset Sum Form over `ℚ`)**:
    Notice the exact coefficient of `N - ∑ g²` is `+((M + 1)² + 2) > 0`, strictly tightening the
    simplified bound whenever `∑ g² < N`! -/
theorem fourth_moment_l1_pinch_exact {X : Type*} [Fintype X]
    (g : X → ℚ) (M : ℚ)
    (hg0 : ∀ x : X, 0 ≤ g x)
    (hgM : ∀ x : X, g x ≤ M) :
    ((∑ x : X, (g x) ^ 4) - (Fintype.card X : ℚ)) +
      ((M + 1) ^ 2 + 2) * ((Fintype.card X : ℚ) - ∑ x : X, (g x) ^ 2) ≤
      2 * (M + 1) ^ 2 * ((Fintype.card X : ℚ) - ∑ x : X, g x) := by
  have hsum :
      ∑ x : X, ((g x) ^ 2 - 1) ^ 2 ≤ ∑ x : X, (M + 1) ^ 2 * (g x - 1) ^ 2 :=
    Finset.sum_le_sum (fun x _ => pointwise_fourth_moment_pinch_ineq (hg0 x) (hgM x))
  have hlhs :
      (∑ x : X, ((g x) ^ 2 - 1) ^ 2) =
        (∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) := by
    have hpt : ∀ x : X, ((g x) ^ 2 - 1) ^ 2 = (g x) ^ 4 - 2 * (g x) ^ 2 + 1 := fun x => by ring
    simp_rw [hpt, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  have hrhs :
      (∑ x : X, (M + 1) ^ 2 * (g x - 1) ^ 2) =
        (M + 1) ^ 2 * ((∑ x : X, (g x) ^ 2) - 2 * (∑ x : X, g x) + (Fintype.card X : ℚ)) := by
    rw [← Finset.mul_sum]
    have hpt : ∀ x : X, (g x - 1) ^ 2 = (g x) ^ 2 - 2 * g x + 1 := fun x => by ring
    simp_rw [hpt, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  rw [hlhs, hrhs] at hsum
  linarith

/-- **Normalized Rational Fourth-Moment L¹ Pinch**:
    If `0 ≤ g x ≤ M` and `E[g²] ≤ 1` on a nonempty finite set `X`, then
    `E[g] ≤ 1 - (E[g⁴] - 1) / (2 * (M + 1)²)`. -/
theorem fourth_moment_l1_pinch {X : Type*} [Fintype X] [Nonempty X]
    (g : X → ℚ) (M : ℚ)
    (hg0 : ∀ x : X, 0 ≤ g x)
    (hgM : ∀ x : X, g x ≤ M)
    (hM0 : 0 ≤ M)
    (hl2 : (∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ) ≤ 1) :
    (∑ x : X, g x) / (Fintype.card X : ℚ) ≤
      1 - ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ) - 1) / (2 * (M + 1) ^ 2) := by
  have hNpos : (0 : ℚ) < (Fintype.card X : ℚ) := by
    exact_mod_cast Fintype.card_pos (α := X)
  have hden_pos : (0 : ℚ) < 2 * (M + 1) ^ 2 := by positivity
  have hl2_sum : ∑ x : X, (g x) ^ 2 ≤ (Fintype.card X : ℚ) := by
    rwa [div_le_one hNpos] at hl2
  have hexact := fourth_moment_l1_pinch_exact g M hg0 hgM
  have hcoeff_nonneg : (0 : ℚ) ≤ (M + 1) ^ 2 + 2 := by positivity
  have hdiff_nonneg : (0 : ℚ) ≤ (Fintype.card X : ℚ) - ∑ x : X, (g x) ^ 2 := by linarith
  have hsimp :
      (∑ x : X, (g x) ^ 4) - (Fintype.card X : ℚ) ≤
        2 * (M + 1) ^ 2 * ((Fintype.card X : ℚ) - ∑ x : X, g x) := by
    have hmul : 0 ≤ ((M + 1) ^ 2 + 2) * ((Fintype.card X : ℚ) - ∑ x : X, (g x) ^ 2) :=
      mul_nonneg hcoeff_nonneg hdiff_nonneg
    linarith
  have hdiv :
      ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ) - 1) ≤
        2 * (M + 1) ^ 2 * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) := by
    have hNne : (Fintype.card X : ℚ) ≠ 0 := ne_of_gt hNpos
    have h1 :
        ((∑ x : X, (g x) ^ 4) - (Fintype.card X : ℚ)) / (Fintype.card X : ℚ) ≤
          (2 * (M + 1) ^ 2 * ((Fintype.card X : ℚ) - ∑ x : X, g x)) / (Fintype.card X : ℚ) :=
      div_le_div_of_nonneg_right hsimp (le_of_lt hNpos)
    have hl :
        ((∑ x : X, (g x) ^ 4) - (Fintype.card X : ℚ)) / (Fintype.card X : ℚ) =
          (∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ) - 1 := by
      field_simp [hNne]
    have hr :
        (2 * (M + 1) ^ 2 * ((Fintype.card X : ℚ) - ∑ x : X, g x)) / (Fintype.card X : ℚ) =
          2 * (M + 1) ^ 2 * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) := by
      field_simp [hNne]
    linarith
  have hstep :
      ((∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ) - 1) / (2 * (M + 1) ^ 2) ≤
        1 - (∑ x : X, g x) / (Fintype.card X : ℚ) := by
    rw [div_le_iff₀ hden_pos]
    linarith
  linarith

/-- **Pure Integer Walsh-Transform Fourth-Moment L¹ Pinch**:
    For integer Walsh coefficients `W : X → ℤ`, `q ≥ 0`, `M ≥ 0` with `|W x| ≤ M * q`,
    directly in pure `ℤ` arithmetic without denominators! -/
theorem fourth_moment_l1_pinch_int {X : Type*} [Fintype X]
    (W : X → ℤ) (q M : ℤ)
    (hq : 0 ≤ q) (hbound : ∀ x : X, |W x| ≤ M * q) :
    ((∑ x : X, (W x) ^ 4) - (Fintype.card X : ℤ) * q ^ 4) +
      ((M + 1) ^ 2 + 2) * q ^ 2 * ((Fintype.card X : ℤ) * q ^ 2 - ∑ x : X, (W x) ^ 2) ≤
      2 * (M + 1) ^ 2 * q ^ 3 * ((Fintype.card X : ℤ) * q - ∑ x : X, |W x|) := by
  have hpt : ∀ x : X, ((W x) ^ 2 - q ^ 2) ^ 2 ≤ (M + 1) ^ 2 * q ^ 2 * (|W x| - q) ^ 2 := by
    intro x
    have habs_nn : 0 ≤ |W x| := abs_nonneg (W x)
    have hsq : |W x| ^ 2 = (W x) ^ 2 := sq_abs (W x)
    have hbx := hbound x
    have hfact :
        (M + 1) ^ 2 * q ^ 2 * (|W x| - q) ^ 2 - (|W x| ^ 2 - q ^ 2) ^ 2 =
          (|W x| - q) ^ 2 * (M * q - |W x|) * (|W x| + (M + 2) * q) := by ring
    have h1 : 0 ≤ (|W x| - q) ^ 2 := sq_nonneg _
    have h2 : 0 ≤ M * q - |W x| := by linarith
    have h3 : 0 ≤ |W x| + (M + 2) * q := by nlinarith
    have hnn : 0 ≤ (|W x| - q) ^ 2 * (M * q - |W x|) * (|W x| + (M + 2) * q) :=
      mul_nonneg (mul_nonneg h1 h2) h3
    rw [← hsq]
    linarith
  have hsum :
      ∑ x : X, ((W x) ^ 2 - q ^ 2) ^ 2 ≤
        ∑ x : X, (M + 1) ^ 2 * q ^ 2 * (|W x| - q) ^ 2 :=
    Finset.sum_le_sum (fun x _ => hpt x)
  have hlhs :
      (∑ x : X, ((W x) ^ 2 - q ^ 2) ^ 2) =
        (∑ x : X, (W x) ^ 4) - 2 * q ^ 2 * (∑ x : X, (W x) ^ 2) +
          (Fintype.card X : ℤ) * q ^ 4 := by
    have h1 : ∀ x : X, ((W x) ^ 2 - q ^ 2) ^ 2 = (W x) ^ 4 - 2 * q ^ 2 * (W x) ^ 2 + q ^ 4 :=
      fun x => by ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  have hrhs :
      (∑ x : X, (M + 1) ^ 2 * q ^ 2 * (|W x| - q) ^ 2) =
        (M + 1) ^ 2 * q ^ 2 *
          ((∑ x : X, (W x) ^ 2) - 2 * q * (∑ x : X, |W x|) + (Fintype.card X : ℤ) * q ^ 2) := by
    rw [← Finset.mul_sum]
    have h1 : ∀ x : X, (|W x| - q) ^ 2 = (W x) ^ 2 - 2 * q * |W x| + q ^ 2 := by
      intro x
      have hsq : |W x| ^ 2 = (W x) ^ 2 := sq_abs (W x)
      nlinarith
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  rw [hlhs, hrhs] at hsum
  linarith

/-- **Sharp Parametric Chebyshev Quartic Pinch (`r > 0`)**:
    For every `r ≥ 0` and `0 ≤ g x ≤ M`, the non-negative quartic
    `Q_r(t) = (t - r)² (M - t) (t + M + 2r) ≥ 0` has ZERO `t³` term and yields the exact
    extremal moment bound (attained by the 2-point measure supported on `{r, M}`).
    At `r = 1`, this specializes identically to `fourth_moment_l1_pinch_exact`! -/
theorem chebyshev_quartic_pinch {X : Type*} [Fintype X]
    (g : X → ℚ) (M r : ℚ)
    (hr : 0 ≤ r)
    (hg0 : ∀ x : X, 0 ≤ g x)
    (hgM : ∀ x : X, g x ≤ M) :
    2 * r * (M + r) ^ 2 * (∑ x : X, g x) ≤
      (M ^ 2 + 2 * r * M + 3 * r ^ 2) * (∑ x : X, (g x) ^ 2) +
        r ^ 2 * M * (M + 2 * r) * (Fintype.card X : ℚ) -
        ∑ x : X, (g x) ^ 4 := by
  have hpt : ∀ x : X,
      2 * r * (M + r) ^ 2 * g x ≤
        (M ^ 2 + 2 * r * M + 3 * r ^ 2) * (g x) ^ 2 +
          r ^ 2 * M * (M + 2 * r) - (g x) ^ 4 := by
    intro x
    have hQ :
        ((M ^ 2 + 2 * r * M + 3 * r ^ 2) * (g x) ^ 2 +
          r ^ 2 * M * (M + 2 * r) - (g x) ^ 4) -
          2 * r * (M + r) ^ 2 * g x =
        (g x - r) ^ 2 * (M - g x) * (g x + M + 2 * r) := by ring
    have h1 : 0 ≤ (g x - r) ^ 2 := sq_nonneg _
    have h2 : 0 ≤ M - g x := by linarith [hgM x]
    have h3 : 0 ≤ g x + M + 2 * r := by linarith [hg0 x, hgM x]
    have hnn : 0 ≤ (g x - r) ^ 2 * (M - g x) * (g x + M + 2 * r) :=
      mul_nonneg (mul_nonneg h1 h2) h3
    linarith
  have hsum := Finset.sum_le_sum (fun x (_ : x ∈ Finset.univ) => hpt x)
  simp_rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum,
    Finset.sum_const, Finset.card_univ, nsmul_eq_mul] at hsum
  linarith

/-- **Zero-`L^∞` Sixth-Moment L¹ Pinch (No Upper Bound `M` Required!)**:
    Using Cauchy–Schwarz on `(g² - 1)² = (g - 1) · ((g + 1)(g² - 1))` together with
    `(g + 1)² ≤ 2 (g² + 1)`, for ANY `g : X → ℚ` (no `L^∞` bound needed!):
    `(∑ g⁴ - 2 ∑ g² + N)² ≤ 2 (∑ g² - 2 ∑ g + N) (∑ g⁶ - ∑ g⁴ - ∑ g² + N)`. -/
theorem sixth_moment_l1_pinch_raw {X : Type*} [Fintype X]
    (g : X → ℚ) :
    ((∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) ^ 2 ≤
      2 * ((∑ x : X, (g x) ^ 2) - 2 * (∑ x : X, g x) + (Fintype.card X : ℚ)) *
        ((∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
          (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) := by
  let a : X → ℚ := fun x => g x - 1
  let b : X → ℚ := fun x => (g x + 1) * ((g x) ^ 2 - 1)
  -- Discrete Cauchy–Schwarz: (∑ a x * b x)² ≤ (∑ a x²) * (∑ b x²)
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
      simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum, ← Finset.sum_mul]
      rw [← Finset.mul_sum]
      ring
    linarith
  have hab :
      (∑ x : X, a x * b x) =
        (∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) := by
    have h1 : ∀ x : X, a x * b x = (g x) ^ 4 - 2 * (g x) ^ 2 + 1 := fun x => by dsimp [a, b]; ring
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
      have hnn : 0 ≤ (g x - 1) ^ 2 * ((g x) ^ 2 - 1) ^ 2 := mul_nonneg (sq_nonneg _) (sq_nonneg _)
      linarith
    have hsum := Finset.sum_le_sum (fun x (_ : x ∈ Finset.univ) => hpt x)
    simp_rw [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_sub_distrib,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one] at hsum
    exact hsum
  have ha2_nn : 0 ≤ ∑ x : X, (a x) ^ 2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  have hmul := mul_le_mul_of_nonneg_left hb2_le ha2_nn
  rw [hab, ha2] at hcs
  rw [ha2] at hmul
  linarith

/-- **Zero-`L^∞` Sixth-Moment L¹ Pinch under `∑ g² ≤ N`**:
    `(∑ g⁴ - 2 ∑ g² + N)² ≤ 4 (N - ∑ g) (∑ g⁶ - ∑ g⁴ - ∑ g² + N)`. -/
theorem sixth_moment_l1_pinch {X : Type*} [Fintype X]
    (g : X → ℚ)
    (hl2 : ∑ x : X, (g x) ^ 2 ≤ (Fintype.card X : ℚ)) :
    ((∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) ^ 2 ≤
      4 * ((Fintype.card X : ℚ) - ∑ x : X, g x) *
        ((∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
          (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) := by
  have hraw := sixth_moment_l1_pinch_raw g
  have h6_nn :
      0 ≤ (∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
        (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) := by
    have hpt : ∀ x : X, (0 : ℚ) ≤ (g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1 := by
      intro x
      have hf : (g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1 = ((g x) ^ 2 + 1) * ((g x) ^ 2 - 1) ^ 2 := by
        ring
      rw [hf]
      exact mul_nonneg (by positivity) (sq_nonneg _)
    have hsum := Finset.sum_nonneg (fun x (_ : x ∈ Finset.univ) => hpt x)
    simp_rw [Finset.sum_add_distrib, Finset.sum_sub_distrib,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one] at hsum
    exact hsum
  nlinarith

end PinchInequalities

/-! ## Part II: Characteristic-2 Exact Three-Diagonal-Plane Additive-Energy Identity -/

section ThreeDiagonalPlanes

/-- In an elementary abelian 2-group (`∀ x, x + x = 0`), setting `p₄ = p₁ + p₂ + p₃`,
    any equality `p₁ = p₄` is equivalent to `p₂ = p₃`! -/
lemma char2_p1_eq_p4_iff {A : Type*} [AddCommGroup A] (h2 : ∀ x : A, x + x = 0)
    (p₁ p₂ p₃ : A) :
    p₁ = p₁ + p₂ + p₃ ↔ p₂ = p₃ := by
  constructor
  · intro h
    have h0 : p₂ + p₃ = 0 := by
      have hstep := congrArg (fun z => p₁ + z) h
      rw [h2 p₁, ← add_assoc, ← add_assoc, h2 p₁, zero_add] at hstep
      exact hstep.symm
    have hstep2 := congrArg (fun z => z + p₃) h0
    rw [add_assoc, h2 p₃, add_zero, zero_add] at hstep2
    exact hstep2
  · intro h
    subst h
    rw [add_assoc, h2 p₂, add_zero]

/-- In an elementary abelian 2-group, the union of the three diagonal planes
    `p₁ = p₂ ∨ p₁ = p₃ ∨ p₁ = p₁ + p₂ + p₃` is characterized cleanly on triples `(p₁, p₂, p₃)`
    by `p₁ = p₂ ∨ p₁ = p₃ ∨ p₂ = p₃`. -/
lemma char2_diag_iff {A : Type*} [AddCommGroup A] (h2 : ∀ x : A, x + x = 0)
    (p₁ p₂ p₃ : A) :
    (p₁ = p₂ ∨ p₁ = p₃ ∨ p₁ = p₁ + p₂ + p₃) ↔ (p₁ = p₂ ∨ p₁ = p₃ ∨ p₂ = p₃) := by
  rw [char2_p1_eq_p4_iff h2]

/-- **Exact Characteristic-2 Three-Diagonal-Plane Additive-Energy Identity**:
    For ANY finite elementary abelian 2-group `A` and ANY function `χ : A → ℤ`, the sum of
    `χ(p₁) χ(p₂) χ(p₃) χ(p₁ + p₂ + p₃)` over the union of the three diagonal planes
    `D_diag = {(p₁, p₂, p₃) : p₁ = p₂ ∨ p₁ = p₃ ∨ p₂ = p₃}` equals
    `3 * (∑ p, (χ p)²)² - 2 * ∑ p, (χ p)⁴`! -/
theorem char2_three_diagonal_planes_exact {A : Type*} [AddCommGroup A] [Fintype A] [DecidableEq A]
    (h2 : ∀ x : A, x + x = 0) (χ : A → ℤ) :
    (∑ t ∈ Finset.univ.filter (fun t : A × A × A => t.1 = t.2.1 ∨ t.1 = t.2.2 ∨ t.2.1 = t.2.2),
      χ t.1 * χ t.2.1 * χ t.2.2 * χ (t.1 + t.2.1 + t.2.2)) =
    3 * (∑ p : A, (χ p) ^ 2) ^ 2 - 2 * ∑ p : A, (χ p) ^ 4 := by
  -- Partition D_diag into 4 pairwise disjoint subsets:
  --   D_all  : p1 = p2 ∧ p2 = p3
  --   D12'   : p1 = p2 ∧ p2 ≠ p3
  --   D13'   : p1 = p3 ∧ p1 ≠ p2
  --   D23'   : p2 = p3 ∧ p1 ≠ p2
  let f : A × A × A → ℤ := fun t => χ t.1 * χ t.2.1 * χ t.2.2 * χ (t.1 + t.2.1 + t.2.2)
  let D := Finset.univ.filter (fun t : A × A × A => t.1 = t.2.1 ∨ t.1 = t.2.2 ∨ t.2.1 = t.2.2)
  let D12 := Finset.univ.filter (fun t : A × A × A => t.1 = t.2.1)
  let D13 := Finset.univ.filter (fun t : A × A × A => t.1 = t.2.2)
  let D23 := Finset.univ.filter (fun t : A × A × A => t.2.1 = t.2.2)
  let Dall := Finset.univ.filter (fun t : A × A × A => t.1 = t.2.1 ∧ t.2.1 = t.2.2)
  -- Compute sums over D12, D13, D23, Dall
  have hsum_D12 : ∑ t ∈ D12, f t = (∑ p : A, (χ p) ^ 2) ^ 2 := by
    have hbij :
        ∑ t ∈ D12, f t = ∑ x : A × A, f (x.1, x.1, x.2) := by
      refine Finset.sum_bij (fun t _ => (t.1, t.2.2)) ?_ ?_ ?_ ?_
      · intro _ _; exact Finset.mem_univ _
      · intro a ha b hb hab
        simp only [D12, Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
        simp only [Prod.mk.injEq] at hab
        ext <;> simp [hab.1, hab.2, ← ha, ← hb]
      · intro x _
        refine ⟨(x.1, x.1, x.2), ?_, rfl⟩
        simp [D12]
      · intro t ht
        simp only [D12, Finset.mem_filter, Finset.mem_univ, true_and] at ht
        simp [f, ht]
    rw [hbij, Fintype.sum_prod_type]
    have hsimp : ∀ a b : A, f (a, a, b) = (χ a) ^ 2 * (χ b) ^ 2 := by
      intro a b
      dsimp [f]
      rw [h2 a, zero_add]
      ring
    simp_rw [hsimp, ← Finset.mul_sum, ← Finset.sum_mul]
    ring
  have hsum_D13 : ∑ t ∈ D13, f t = (∑ p : A, (χ p) ^ 2) ^ 2 := by
    have hbij :
        ∑ t ∈ D13, f t = ∑ x : A × A, f (x.1, x.2, x.1) := by
      refine Finset.sum_bij (fun t _ => (t.1, t.2.1)) ?_ ?_ ?_ ?_
      · intro _ _; exact Finset.mem_univ _
      · intro a ha b hb hab
        simp only [D13, Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
        simp only [Prod.mk.injEq] at hab
        ext <;> simp [hab.1, hab.2, ← ha, ← hb]
      · intro x _
        refine ⟨(x.1, x.2, x.1), ?_, rfl⟩
        simp [D13]
      · intro t ht
        simp only [D13, Finset.mem_filter, Finset.mem_univ, true_and] at ht
        simp [f, ht]
    rw [hbij, Fintype.sum_prod_type]
    have hsimp : ∀ a b : A, f (a, b, a) = (χ a) ^ 2 * (χ b) ^ 2 := by
      intro a b
      dsimp [f]
      have hadd : a + b + a = b := by rw [add_comm a b, add_assoc, h2 a, add_zero]
      rw [hadd]
      ring
    simp_rw [hsimp, ← Finset.mul_sum, ← Finset.sum_mul]
    ring
  have hsum_D23 : ∑ t ∈ D23, f t = (∑ p : A, (χ p) ^ 2) ^ 2 := by
    have hbij :
        ∑ t ∈ D23, f t = ∑ x : A × A, f (x.1, x.2, x.2) := by
      refine Finset.sum_bij (fun t _ => (t.1, t.2.1)) ?_ ?_ ?_ ?_
      · intro _ _; exact Finset.mem_univ _
      · intro a ha b hb hab
        simp only [D23, Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
        simp only [Prod.mk.injEq] at hab
        ext <;> simp [hab.1, hab.2, ← ha, ← hb]
      · intro x _
        refine ⟨(x.1, x.2, x.2), ?_, rfl⟩
        simp [D23]
      · intro t ht
        simp only [D23, Finset.mem_filter, Finset.mem_univ, true_and] at ht
        simp [f, ht]
    rw [hbij, Fintype.sum_prod_type]
    have hsimp : ∀ a b : A, f (a, b, b) = (χ a) ^ 2 * (χ b) ^ 2 := by
      intro a b
      dsimp [f]
      rw [add_assoc, h2 b, add_zero]
      ring
    simp_rw [hsimp, ← Finset.mul_sum, ← Finset.sum_mul]
    ring
  have hsum_Dall : ∑ t ∈ Dall, f t = ∑ p : A, (χ p) ^ 4 := by
    refine Finset.sum_bij (fun t _ => t.1) ?_ ?_ ?_ ?_
    · intro _ _; exact Finset.mem_univ _
    · intro a ha b hb hab
      simp only [Dall, Finset.mem_filter, Finset.mem_univ, true_and] at ha hb
      ext
      · exact hab
      · rw [← ha.1, ← hb.1, hab]
      · rw [← ha.2, ← ha.1, ← hb.2, ← hb.1, hab]
    · intro p _
      refine ⟨(p, p, p), ?_, rfl⟩
      simp [Dall]
    · intro t ht
      simp only [Dall, Finset.mem_filter, Finset.mem_univ, true_and] at ht
      dsimp [f]
      rw [← ht.1, ← ht.2, ← ht.1, h2 t.1, zero_add]
      ring
  -- Inclusion-exclusion: D = D12 ∪ D13 ∪ D23, with every pairwise intersection equal to Dall
  have hD_eq : D = (D12 ∪ D13) ∪ D23 := by
    ext t
    simp [D, D12, D13, D23]
  have hinter12_13 : D12 ∩ D13 = Dall := by
    ext t
    simp only [D12, D13, Dall, Finset.mem_inter, Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · rintro ⟨h1, h2'⟩; exact ⟨h1, h1.symm.trans h2'⟩
    · rintro ⟨h1, h2'⟩; exact ⟨h1, h1.trans h2'⟩
  have hinter1213_23 : (D12 ∪ D13) ∩ D23 = Dall := by
    ext t
    simp only [D12, D13, D23, Dall, Finset.mem_inter, Finset.mem_union, Finset.mem_filter,
      Finset.mem_univ, true_and]
    constructor
    · rintro ⟨h1 | h1, h2'⟩
      · exact ⟨h1, h2'⟩
      · exact ⟨h1.trans h2'.symm, h2'⟩
    · rintro ⟨h1, h2'⟩
      exact ⟨Or.inl h1, h2'⟩
  have hie1 : (∑ t ∈ D12 ∪ D13, f t) + ∑ t ∈ D12 ∩ D13, f t =
      (∑ t ∈ D12, f t) + ∑ t ∈ D13, f t := Finset.sum_union_inter
  have hie2 : (∑ t ∈ (D12 ∪ D13) ∪ D23, f t) + ∑ t ∈ (D12 ∪ D13) ∩ D23, f t =
      (∑ t ∈ D12 ∪ D13, f t) + ∑ t ∈ D23, f t := Finset.sum_union_inter
  rw [hinter12_13] at hie1
  rw [← hD_eq, hinter1213_23] at hie2
  linarith

/-- **Indicator Specialization (`χ : A → {-1, 0, +1}`)**:
    For any `{-1, 0, +1}`-valued character `χ` supported on `S = {p : χ p ≠ 0}`,
    the 3-diagonal-plane additive energy equals `3 * |S|² - 2 * |S|`.
    Setting `|S| = q_P (q_P - 2s)` and dividing by `q_P⁴` immediately gives
    `Diag(P, h) = 3 (1 - 2s / q_P)² - 2 (1 - 2s / q_P) / q_P²`! -/
theorem char2_three_diagonal_planes_indicator {A : Type*} [AddCommGroup A] [Fintype A]
    [DecidableEq A] (h2 : ∀ x : A, x + x = 0) (χ : A → ℤ)
    (hval : ∀ p : A, χ p = 0 ∨ χ p = 1 ∨ χ p = -1) :
    (∑ t ∈ Finset.univ.filter (fun t : A × A × A => t.1 = t.2.1 ∨ t.1 = t.2.2 ∨ t.2.1 = t.2.2),
      χ t.1 * χ t.2.1 * χ t.2.2 * χ (t.1 + t.2.1 + t.2.2)) =
    3 * ((Finset.univ.filter (fun p : A => χ p ≠ 0)).card : ℤ) ^ 2 -
      2 * ((Finset.univ.filter (fun p : A => χ p ≠ 0)).card : ℤ) := by
  rw [char2_three_diagonal_planes_exact h2 χ]
  let S := Finset.univ.filter (fun p : A => χ p ≠ 0)
  have hsq : ∀ p : A, (χ p) ^ 2 = if χ p ≠ 0 then 1 else 0 := by
    intro p
    rcases hval p with h | h | h <;> simp [h]
  have hq4 : ∀ p : A, (χ p) ^ 4 = if χ p ≠ 0 then 1 else 0 := by
    intro p
    rcases hval p with h | h | h <;> simp [h]
  have hsum2 : (∑ p : A, (χ p) ^ 2) = (S.card : ℤ) := by
    simp_rw [hsq, Finset.sum_boole, S]
  have hsum4 : (∑ p : A, (χ p) ^ 4) = (S.card : ℤ) := by
    simp_rw [hq4, Finset.sum_boole, S]
  rw [hsum2, hsum4]

end ThreeDiagonalPlanes

/-! ## Part III: PGL₂(𝔽₂) Invariance & Mixed Degree-2 Shift Impossibility (`h = T² + T + 1`) -/

section PGL2MixedShiftObstruction

/-- Binary quadratic form `Q(X, Y) = X² + X Y + Y²` over `𝔽₂`. -/
def binQuadF2 (X Y : ZMod 2) : ZMod 2 := X ^ 2 + X * Y + Y ^ 2

/-- **Exact `PGL₂(𝔽₂)` Invariance of `X² + X Y + Y²`**:
    Every invertible `2 × 2` matrix `[[a, b], [c, d]] ∈ GL₂(𝔽₂) = PGL₂(𝔽₂)` (`a*d + b*c = 1`)
    fixes the coefficients of `Q(X, Y) = X² + X Y + Y²` identically:
    `a² + a c + c² = 1`, `a d + b c = 1`, `b² + b d + d² = 1`, hence
    `Q(a X + b Y, c X + d Y) = Q(X, Y)` for ALL `X, Y`. -/
theorem pgl2_f2_fixes_binary_quadratic (a b c d : ZMod 2)
    (hdet : a * d + b * c = 1) :
    (a ^ 2 + a * c + c ^ 2 = 1) ∧
    (a * d + b * c = 1) ∧
    (b ^ 2 + b * d + d ^ 2 = 1) ∧
    (∀ X Y : ZMod 2, binQuadF2 (a * X + b * Y) (c * X + d * Y) = binQuadF2 X Y) := by
  revert a b c d hdet
  decide

/-- Exact order `|PGL₂(𝔽₂)| = |GL₂(𝔽₂)| = 6`. -/
theorem pgl2_f2_card_eq_six :
    (Finset.univ.filter (fun m : ZMod 2 × ZMod 2 × ZMod 2 × ZMod 2 =>
      m.1 * m.2.2.2 + m.2.1 * m.2.2.1 = 1)).card = 6 := by
  decide

/-- **Universal Characteristic-2 Affine Impossibility for Mixed Quadratics**:
    Over ANY characteristic-2 integral domain `K` (including `𝔽_q` for every `q = 2^r`!),
    for ANY quadratic polynomial `h(T) = c₂ T² + c₁ T + c₀` with `c₂ ≠ 0` and `c₁ ≠ 0`
    (in particular `h(T) = T² + T + 1`!) and ANY invertible affine substitution `T ↦ a T + b`
    (`a ≠ 0`), the transformed polynomial `h(a T + b)` satisfies BOTH:
    1. `coeff (h.comp (a T + b)) 2 = c₂ * a² ≠ 0` (so NOT purely odd!), and
    2. `coeff (h.comp (a T + b)) 1 = c₁ * a ≠ 0` (so NOT purely even, derivative `≠ 0`!). -/
theorem char2_mixed_deg2_affine_impossibility {K : Type*} [CommRing K] [IsDomain K] [CharP K 2]
    (c₀ c₁ c₂ a b : K) (hc₂ : c₂ ≠ 0) (hc₁ : c₁ ≠ 0) (ha : a ≠ 0) :
    let h : K[X] := C c₂ * X ^ 2 + C c₁ * X + C c₀
    let sub : K[X] := C a * X + C b
    (h.comp sub).coeff 2 ≠ 0 ∧ (h.comp sub).coeff 1 ≠ 0 ∧ Polynomial.derivative (h.comp sub) ≠ 0 := by
  intro h sub
  have h2zero : (2 : K) = 0 := CharP.cast_eq_zero K 2
  have hexpand :
      h.comp sub =
        C (c₂ * a ^ 2) * X ^ 2 + C (c₁ * a) * X + C (c₂ * b ^ 2 + c₁ * b + c₀) := by
    dsimp [h, sub]
    simp only [Polynomial.add_comp, Polynomial.mul_comp, Polynomial.C_comp, Polynomial.X_comp,
      Polynomial.pow_comp]
    have hsq : (C a * X + C b) ^ 2 = C (a ^ 2) * X ^ 2 + C (b ^ 2) := by
      have h1 : (C a * X + C b) ^ 2 =
          C (a ^ 2) * X ^ 2 + C (2 : K) * C a * C b * X + C (b ^ 2) := by
        simp only [map_pow, map_ofNat]
        ring
      rw [h1, h2zero, map_zero, zero_mul, zero_mul, zero_mul, add_zero]
    rw [hsq]
    simp only [map_add, map_mul]
    ring
  have hcoeff2 : (h.comp sub).coeff 2 = c₂ * a ^ 2 := by
    rw [hexpand]
    simp only [Polynomial.coeff_add, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow,
      Polynomial.coeff_X, Polynomial.coeff_C]
    simp
  have hcoeff1 : (h.comp sub).coeff 1 = c₁ * a := by
    rw [hexpand]
    simp only [Polynomial.coeff_add, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow,
      Polynomial.coeff_X, Polynomial.coeff_C]
    simp
  have hne2 : c₂ * a ^ 2 ≠ 0 := mul_ne_zero hc₂ (pow_ne_zero 2 ha)
  have hne1 : c₁ * a ≠ 0 := mul_ne_zero hc₁ ha
  have hderiv : Polynomial.derivative (h.comp sub) ≠ 0 := by
    intro hd
    have h0 : (Polynomial.derivative (h.comp sub)).coeff 0 = 0 := by rw [hd]; simp
    rw [Polynomial.coeff_derivative] at h0
    simp only [zero_add, hcoeff1, Nat.cast_zero, mul_one] at h0
    exact hne1 h0
  exact ⟨by rw [hcoeff2]; exact hne2, by rw [hcoeff1]; exact hne1, hderiv⟩

/-- **Exact Möbius Single-Frobenius Obstruction for `h = T² + T + 1` over `𝔽₂`**:
    Recall `h ∈ τ · 𝔽₂(τ²)` for a Möbius generator `τ = (a T + b)/(c T + d)` (`a d + b c = 1`)
    is equivalent to `(h / τ)' = 0 ↔ (a T + b)(c T + d) = T² + T + 1`!
    We prove that NO `(a, b, c, d) ∈ 𝔽₂⁴` satisfies `(a T + b)(c T + d) = T² + T + 1`,
    and `T² + T + 1` has no root in `𝔽₂` (hence is irreducible over `𝔽₂`). -/
theorem mobius_odd_shift_impossibility_f2 :
    (∀ a b c d : ZMod 2,
      (C a * X + C b) * (C c * X + C d) ≠ (X ^ 2 + X + 1 : (ZMod 2)[X])) ∧
    (∀ x : ZMod 2, Polynomial.eval x (X ^ 2 + X + 1 : (ZMod 2)[X]) ≠ 0) := by
  constructor
  · intro a b c d h
    have heq2 := congrArg (fun p : (ZMod 2)[X] => p.coeff 2) h
    have heq1 := congrArg (fun p : (ZMod 2)[X] => p.coeff 1) h
    have heq0 := congrArg (fun p : (ZMod 2)[X] => p.coeff 0) h
    have hlhs :
        (C a * X + C b) * (C c * X + C d) =
          C (a * c) * X ^ 2 + C (a * d + b * c) * X + C (b * d) := by
      simp only [map_add, map_mul]
      ring
    rw [hlhs] at heq2 heq1 heq0
    clear h hlhs
    simp only [Polynomial.coeff_add, Polynomial.coeff_C_mul, Polynomial.coeff_X_pow,
      Polynomial.coeff_X, Polynomial.coeff_C, Polynomial.coeff_one] at heq2 heq1 heq0
    have h2 : a * c = 1 := by simpa using heq2
    have h1 : a * d + b * c = 1 := by simpa using heq1
    have h0 : b * d = 1 := by simpa using heq0
    clear heq2 heq1 heq0
    revert a b c d h2 h1 h0
    decide
  · intro x
    simp only [Polynomial.eval_add, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_one]
    fin_cases x <;> decide

end PGL2MixedShiftObstruction

/-! ## Part IV: Hole-Perturbation L¹ Stability & Smooth-Factor Pinch Exponent Coupling -/

section HolePerturbationAndExponent

/-- **Hole-Perturbation L¹ Stability Lemma**:
    If adding `L - |I|` admissibility holes perturbs each normalized Walsh coefficient by at most
    `δ` (`|g_hole x - g_pure x| ≤ δ`), then the `L¹` average increases by at most `δ`. -/
theorem hole_perturbation_l1_bound {X : Type*} [Fintype X]
    (g_hole g_pure : X → ℚ) (δ : ℚ)
    (hpert : ∀ x : X, |g_hole x - g_pure x| ≤ δ) :
    ∑ x : X, g_hole x ≤ (∑ x : X, g_pure x) + (Fintype.card X : ℚ) * δ := by
  have hpt : ∀ x : X, g_hole x ≤ g_pure x + δ := by
    intro x
    have h1 := (abs_le.mp (hpert x)).2
    linarith
  have hsum := Finset.sum_le_sum (fun x (_ : x ∈ Finset.univ) => hpt x)
  rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul] at hsum
  exact hsum

/-- **Pinch-to-Wave-82A Smooth-Factor Exponent Positivity**:
    For any uniform `L^∞` bound `M ≥ 0` and fourth-moment excess `δ = E[g⁴] - 1 > 0`
    (with `δ ≤ 2 (M + 1)²`), the pinched local `L¹` constant `c = 1 - δ / (2 (M + 1)²)` satisfies
    `c < 1` and yields a strictly positive Wave 82-A polynomial decay exponent
    `(1 - c) / 2 = δ / (4 (M + 1)²) > 0`. -/
theorem pinch_exponent_positive (M δ : ℚ) (hM : 0 ≤ M) (hδ : 0 < δ) :
    let c : ℚ := 1 - δ / (2 * (M + 1) ^ 2)
    c < 1 ∧ (1 - c) / 2 = δ / (4 * (M + 1) ^ 2) ∧ 0 < (1 - c) / 2 := by
  intro c
  have hden : (0 : ℚ) < 2 * (M + 1) ^ 2 := by positivity
  have hquot : 0 < δ / (2 * (M + 1) ^ 2) := div_pos hδ hden
  have hlt : c < 1 := by dsimp [c]; linarith
  have heq : (1 - c) / 2 = δ / (4 * (M + 1) ^ 2) := by
    dsimp [c]
    have hMne : M + 1 ≠ 0 := by linarith
    field_simp [hMne]
    ring
  have hpos : 0 < (1 - c) / 2 := by
    rw [heq]
    positivity
  exact ⟨hlt, heq, hpos⟩

end HolePerturbationAndExponent

end Char2Monodromy.Part1
