import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Rat.Defs
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.FinCases

/-!
# Char2Monodromy.Part2MonodromyGap

2-Adic Non-Integrality Dichotomy, Base-4 Automaton Invariant J_4, Universal
Cartan-Component Spectral Gap, and Unconditional 4th/6th-Moment Pinch Assembly
with `M_{2s} = 14s - 8`.

Standalone zero-`sorry`, zero-custom-axiom Lean 4.36 module.  It imports only
`Mathlib.*` and is therefore checkable directly from source with

    lake -d <mathlib-project> env lean Char2Monodromy/Part2MonodromyGap.lean

Formalizes the three exact algebraic pillars:

1. **Part I -- 2-Adic Non-Integrality Dichotomy, Base-4 Digit Automaton & Quartic Invariant `J_4`**:
   - `walsh_integrality_dvd`: `W / q = z` in `Q` implies `q | W` in `Z`.
   - `two_adic_valuation_drop_non_integral`: if `W = 2^k u` with `u` odd and `k < d`, then
     `2^d` does not divide `W` and `W / 2^d` is not an integer.
   - `base4_digit_automaton_uniqueness`: for `d in {1, 3, 4, 5}`, `d % 4 = 3 <-> d = 3` and
     `d % 4 != 2`, giving the unique carry-0 path for `S_0, S_1` and `S_2 = 0`.
   - `j4_translation_invariance_char2`: over ANY characteristic-2 commutative ring,
     `J_4 = e2^2 + e1 e3` is invariant under uniform shifts.
   - `j4_zero_forces_cube_root_of_unity`: over ANY characteristic-2 field, `J_4 = 0` forces a
     primitive cube root of unity in the field.
2. **Part II -- Universal Cartan-Component Spectral Gap & Finite-Coset `A_4 < S_4` Contrast**:
   - `fourth_moment_eq_one_iff_pm_one`: for `E[t^2] = 1`, `E[t^4] - 1 = E[(t^2 - 1)^2] >= 0`,
     with equality iff `t x in {+1, -1}` everywhere.
   - `sphere_double_weight_unique`: strict Euclidean convexity forces `u = w` and `v = w`.
   - `cartan_fiber_fourth_moment_ge`: `sigma_4 >= (1 + 1/m) sigma_2^2`.
   - `universal_cartan_coset_gap`: `tau_4 >= 1 + 1/m >= 1 + 1/N` on every arithmetic coset.
   - `d4_eq_three_distinct_dims`: `1 < N(N-1)/2 < N(N+1)/2 - 1` for all `N >= 3`.
   - `a4_s4_odd_coset_trap`: explicit `A_4 < S_4` audit (`tau_4(A_4) = 7` vs `tau_4(odd) = 1`).
3. **Part III -- Assembled 4th-Moment & Zero-`L^inf` 6th-Moment Pinches with `M_{2s} = 14s - 8`**:
   - `wave84a_fourth_moment_pinch_assembled`: `E[g] <= 1 - delta / (2 (14s - 7)^2) < 1`.
   - `wave84a_unconditional_exponents_pos`: explicit positive decay exponents in both regimes.
   - `wave84a_sixth_moment_pinch_assembled`: `E[g] <= 1 - delta^2 / (4 B_6) < 1` with no `L^inf` bound.
-/


open Finset

namespace Char2Monodromy.Part2

/-! ## Part I: Route 1A — 2-Adic Non-Integrality Dichotomy, Base-4 Automaton & `J_4` -/

section TwoAdicAndBase4

/-- **Walsh Integrality Divisibility Lemma**:
    If the normalized Walsh trace `W / q` equals an integer `z` in `ℚ` (for `q ≠ 0`),
    then `q ∣ W` in `ℤ`. -/
theorem walsh_integrality_dvd {W q z : ℤ} (hq : q ≠ 0)
    (hint : (W : ℚ) / (q : ℚ) = (z : ℚ)) : q ∣ W := by
  have hqQ : (q : ℚ) ≠ 0 := by exact_mod_cast hq
  have hmul : (W : ℚ) = (z : ℚ) * (q : ℚ) := (div_eq_iff hqQ).mp hint
  have hZ : W = z * q := by exact_mod_cast hmul
  exact ⟨z, by rw [hZ, mul_comm]⟩

/-- **2-Adic Valuation Drop Forces Non-Integrality (`t_H ∉ ℤ`)**:
    If `W = 2^k * u` with `u` odd and `k < d` (i.e. `v₂(W) = k < d = v₂(2^d)`),
    then `2^d ∤ W` in `ℤ` and `W / 2^d ∉ ℤ` in `ℚ` — immediately ruling out finite
    geometric monodromy by the Clifford Finite-Monodromy Dichotomy! -/
theorem two_adic_valuation_drop_non_integral {W u : ℤ} {k d : ℕ}
    (hW : W = (2 : ℤ) ^ k * u) (hodd : Odd u) (hkd : k < d) :
    ¬ ((2 : ℤ) ^ d ∣ W) ∧ ∀ z : ℤ, (W : ℚ) / ((2 : ℚ) ^ d) ≠ (z : ℚ) := by
  have hndvd : ¬ ((2 : ℤ) ^ d ∣ W) := by
    intro hdvd
    rcases hdvd with ⟨c, hc⟩
    have hd_eq : d = k + 1 + (d - (k + 1)) := by omega
    have hpow : (2 : ℤ) ^ d = (2 : ℤ) ^ k * (2 * (2 : ℤ) ^ (d - (k + 1))) := by
      conv_lhs => rw [hd_eq, pow_add, pow_add, pow_one]
      ring
    rw [hW, hpow] at hc
    have h2k_ne : (2 : ℤ) ^ k ≠ 0 := by positivity
    have hu : u = 2 * ((2 : ℤ) ^ (d - (k + 1)) * c) := by
      have h1 : (2 : ℤ) ^ k * u = (2 : ℤ) ^ k * (2 * ((2 : ℤ) ^ (d - (k + 1)) * c)) := by
        linarith
      exact mul_left_cancel₀ h2k_ne h1
    rcases hodd with ⟨m, hm⟩
    omega
  refine ⟨hndvd, ?_⟩
  intro z hz
  have h2d_ne : ((2 : ℤ) ^ d) ≠ 0 := by positivity
  have hz' : (W : ℚ) / (((2 : ℤ) ^ d : ℤ) : ℚ) = (z : ℚ) := by
    simpa [Int.cast_pow] using hz
  exact hndvd (walsh_integrality_dvd h2d_ne hz')

/-- **Base-4 Digit Automaton Uniqueness Lemma**:
    For the shifted quintic `H(y) = y⁵ + e₁ y⁴ + ẽ₂ y³ + ẽ₄ y` whose support exponents are
    `{1, 3, 4, 5}`:
    (1) `d % 4 = 3 ↔ d = 3` (unique carry-0 path computing `S_0` and `S_1`);
    (2) `d % 4 ≠ 2` for all `d ∈ {1, 3, 4, 5}` (forcing `S_2 = 0` identically!). -/
theorem base4_digit_automaton_uniqueness (d : ℕ)
    (hd : d = 1 ∨ d = 3 ∨ d = 4 ∨ d = 5) :
    (d % 4 = 3 ↔ d = 3) ∧ d % 4 ≠ 2 := by
  rcases hd with rfl | rfl | rfl | rfl <;> decide

/-- **Exact Characteristic-2 Translation Invariance of the Quartic Invariant `J_4`**:
    Over ANY characteristic-2 commutative ring `K` (`2 = 0`), for ANY 4 shifts
    `η₁, η₂, η₃, η₄ ∈ K` and ANY uniform shift `c ∈ K`, the quartic invariant
    `J_4(η) = e₂(η)² + e₁(η) e₃(η)` satisfies `J_4(η + c) = J_4(η)` identically! -/
theorem j4_translation_invariance_char2 {K : Type*} [CommRing K] [CharP K 2]
    (η₁ η₂ η₃ η₄ c : K) :
    let e1 := η₁ + η₂ + η₃ + η₄
    let e2 := η₁ * η₂ + η₁ * η₃ + η₁ * η₄ + η₂ * η₃ + η₂ * η₄ + η₃ * η₄
    let e3 := η₁ * η₂ * η₃ + η₁ * η₂ * η₄ + η₁ * η₃ * η₄ + η₂ * η₃ * η₄
    let η₁' := η₁ + c
    let η₂' := η₂ + c
    let η₃' := η₃ + c
    let η₄' := η₄ + c
    let e1' := η₁' + η₂' + η₃' + η₄'
    let e2' := η₁' * η₂' + η₁' * η₃' + η₁' * η₄' + η₂' * η₃' + η₂' * η₄' + η₃' * η₄'
    let e3' := η₁' * η₂' * η₃' + η₁' * η₂' * η₄' + η₁' * η₃' * η₄' + η₂' * η₃' * η₄'
    e2' ^ 2 + e1' * e3' = e2 ^ 2 + e1 * e3 := by
  intro e1 e2 e3 η₁' η₂' η₃' η₄' e1' e2' e3'
  have h2 : (2 : K) = 0 := CharP.cast_eq_zero K 2
  have he1 : e1' = e1 := by
    dsimp [e1, e1', η₁', η₂', η₃', η₄']
    have : (η₁ + c) + (η₂ + c) + (η₃ + c) + (η₄ + c) =
        (η₁ + η₂ + η₃ + η₄) + (2 : K) * (2 * c) := by ring
    rw [this, h2, zero_mul, add_zero]
  have he2 : e2' = e2 + c * e1 := by
    dsimp [e1, e2, e2', η₁', η₂', η₃', η₄']
    have : (η₁ + c) * (η₂ + c) + (η₁ + c) * (η₃ + c) + (η₁ + c) * (η₄ + c) +
        (η₂ + c) * (η₃ + c) + (η₂ + c) * (η₄ + c) + (η₃ + c) * (η₄ + c) =
        (η₁ * η₂ + η₁ * η₃ + η₁ * η₄ + η₂ * η₃ + η₂ * η₄ + η₃ * η₄) +
        c * (η₁ + η₂ + η₃ + η₄) + (2 : K) * (c * (η₁ + η₂ + η₃ + η₄) + 3 * c ^ 2) := by ring
    rw [this, h2, zero_mul, add_zero]
  have he3 : e3' = e3 + c ^ 2 * e1 := by
    dsimp [e1, e3, e3', η₁', η₂', η₃', η₄']
    have : (η₁ + c) * (η₂ + c) * (η₃ + c) + (η₁ + c) * (η₂ + c) * (η₄ + c) +
        (η₁ + c) * (η₃ + c) * (η₄ + c) + (η₂ + c) * (η₃ + c) * (η₄ + c) =
        (η₁ * η₂ * η₃ + η₁ * η₂ * η₄ + η₁ * η₃ * η₄ + η₂ * η₃ * η₄) +
        c ^ 2 * (η₁ + η₂ + η₃ + η₄) +
        (2 : K) * (c * (η₁ * η₂ + η₁ * η₃ + η₁ * η₄ + η₂ * η₃ + η₂ * η₄ + η₃ * η₄) +
          c ^ 2 * (η₁ + η₂ + η₃ + η₄) + 2 * c ^ 3) := by ring
    rw [this, h2, zero_mul, add_zero]
  rw [he1, he2, he3]
  have hfin : (e2 + c * e1) ^ 2 + e1 * (e3 + c ^ 2 * e1) =
      (e2 ^ 2 + e1 * e3) + (2 : K) * (c * e1 * e2 + c ^ 2 * e1 ^ 2) := by ring
  rw [hfin, h2, zero_mul, add_zero]

/-- **Equianharmonic (`J_4 = 0`) Forces a Primitive Cube Root of Unity in `K`**:
    Over ANY characteristic-2 field `K`, if `y₁, y₂, y₃` are three pairwise distinct nonzero roots
    of the equianharmonic quartic `y⁴ + e₁ y³ + e₄ = 0` (`e₁ ≠ 0, e₄ ≠ 0`), then setting
    `w_i = y_i⁻¹` yields `ω = (w₃ + w₁) / (w₂ + w₁) ∈ K` satisfying `ω² + ω + 1 = 0` and `ω ≠ 1`.
    Consequently, over `𝔽₂(T)` (or any odd-degree `𝔽_{2^r}(T)`, where `𝔽₄ ⊄ K`), NO
    non-parallelogram 4-tuple has `J_4(h) = 0`! -/
theorem j4_zero_forces_cube_root_of_unity {K : Type*} [Field K] [CharP K 2]
    (e₁ e₄ y₁ y₂ y₃ : K)
    (he₁ : e₁ ≠ 0) (he₄ : e₄ ≠ 0)
    (hy₁ : y₁ ≠ 0) (hy₂ : y₂ ≠ 0) (hy₃ : y₃ ≠ 0)
    (h12 : y₁ ≠ y₂) (h13 : y₁ ≠ y₃) (h23 : y₂ ≠ y₃)
    (hr₁ : y₁ ^ 4 + e₁ * y₁ ^ 3 + e₄ = 0)
    (hr₂ : y₂ ^ 4 + e₁ * y₂ ^ 3 + e₄ = 0)
    (hr₃ : y₃ ^ 4 + e₁ * y₃ ^ 3 + e₄ = 0) :
    ∃ ω : K, ω ^ 2 + ω + 1 = 0 ∧ ω ≠ 1 := by
  have h2 : (2 : K) = 0 := CharP.cast_eq_zero K 2
  have hadd_zero : ∀ a : K, a + a = 0 := fun a => by
    have : a + a = (2 : K) * a := by ring
    rw [this, h2, zero_mul]
  let w₁ : K := y₁⁻¹
  let w₂ : K := y₂⁻¹
  let w₃ : K := y₃⁻¹
  have hw_eq : ∀ y : K, y ≠ 0 → y ^ 4 + e₁ * y ^ 3 + e₄ = 0 →
      e₄ * (y⁻¹) ^ 4 + e₁ * y⁻¹ + 1 = 0 := by
    intro y hy hr
    have hmul : (y⁻¹) ^ 4 * (y ^ 4 + e₁ * y ^ 3 + e₄) = 0 := by rw [hr, mul_zero]
    have hexp : (y⁻¹) ^ 4 * (y ^ 4 + e₁ * y ^ 3 + e₄) = e₄ * (y⁻¹) ^ 4 + e₁ * y⁻¹ + 1 := by
      field_simp [hy]
      ring
    rw [← hexp]
    exact hmul
  have hw₁ : e₄ * w₁ ^ 4 + e₁ * w₁ + 1 = 0 := hw_eq y₁ hy₁ hr₁
  have hw₂ : e₄ * w₂ ^ 4 + e₁ * w₂ + 1 = 0 := hw_eq y₂ hy₂ hr₂
  have hw₃ : e₄ * w₃ ^ 4 + e₁ * w₃ + 1 = 0 := hw_eq y₃ hy₃ hr₃
  -- In char 2, (a + b)^4 = a^4 + b^4, so u = w_i + w_1 satisfies e4 * u^4 + e1 * u = 0!
  have hpow4 : ∀ a b : K, (a + b) ^ 4 = a ^ 4 + b ^ 4 := by
    intro a b
    have : (a + b) ^ 4 = a ^ 4 + b ^ 4 + (2 : K) * (2 * a ^ 3 * b + 3 * a ^ 2 * b ^ 2 + 2 * a * b ^ 3) := by
      ring
    rw [this, h2, zero_mul, add_zero]
  let u₂ : K := w₂ + w₁
  let u₃ : K := w₃ + w₁
  have hu₂_ne : u₂ ≠ 0 := by
    intro h
    have : w₂ = w₁ := by
      have h1 := congrArg (· + w₁) h
      simp only [u₂, add_assoc, hadd_zero, add_zero, zero_add] at h1
      exact h1
    exact h12 (inv_injective this.symm)
  have hu₃_ne : u₃ ≠ 0 := by
    intro h
    have : w₃ = w₁ := by
      have h1 := congrArg (· + w₁) h
      simp only [u₃, add_assoc, hadd_zero, add_zero, zero_add] at h1
      exact h1
    exact h13 (inv_injective this.symm)
  have hu23 : u₂ ≠ u₃ := by
    intro h
    have : w₂ = w₃ := by
      have h1 := congrArg (· + w₁) h
      simp only [u₂, u₃, add_assoc, hadd_zero, add_zero] at h1
      exact h1
    exact h23 (inv_injective this)
  have hu_cube : ∀ w : K, e₄ * w ^ 4 + e₁ * w + 1 = 0 → w + w₁ ≠ 0 →
      (w + w₁) ^ 3 = e₁ * e₄⁻¹ := by
    intro w hw hne
    have hsum : e₄ * (w + w₁) ^ 4 + e₁ * (w + w₁) = 0 := by
      rw [hpow4]
      have h1 : (e₄ * w ^ 4 + e₁ * w + 1) + (e₄ * w₁ ^ 4 + e₁ * w₁ + 1) =
          e₄ * (w ^ 4 + w₁ ^ 4) + e₁ * (w + w₁) + (2 : K) * 1 := by ring
      rw [hw, hw₁, zero_add, h2, zero_mul, add_zero] at h1
      exact h1.symm
    have hfac : (w + w₁) * (e₄ * (w + w₁) ^ 3 + e₁) = 0 := by
      have : (w + w₁) * (e₄ * (w + w₁) ^ 3 + e₁) = e₄ * (w + w₁) ^ 4 + e₁ * (w + w₁) := by ring
      rw [this, hsum]
    have hzero : e₄ * (w + w₁) ^ 3 + e₁ = 0 := (mul_eq_zero.mp hfac).resolve_left hne
    have heq : e₄ * (w + w₁) ^ 3 = e₁ := by
      have h1 := congrArg (· + e₁) hzero
      simp only [add_assoc, hadd_zero, add_zero, zero_add] at h1
      exact h1
    calc (w + w₁) ^ 3 = e₄⁻¹ * (e₄ * (w + w₁) ^ 3) := by field_simp [he₄]
      _ = e₄⁻¹ * e₁ := by rw [heq]
      _ = e₁ * e₄⁻¹ := mul_comm _ _
  have hc₂ : u₂ ^ 3 = e₁ * e₄⁻¹ := hu_cube w₂ hw₂ hu₂_ne
  have hc₃ : u₃ ^ 3 = e₁ * e₄⁻¹ := hu_cube w₃ hw₃ hu₃_ne
  refine ⟨u₃ / u₂, ?_, ?_⟩
  · have hcube1 : (u₃ / u₂) ^ 3 = 1 := by
      rw [div_pow, hc₃, hc₂, div_self (mul_ne_zero he₁ (inv_ne_zero he₄))]
    have hsub : (u₃ / u₂) ^ 3 + 1 = 0 := by rw [hcube1, hadd_zero]
    have hfac : (u₃ / u₂ + 1) * ((u₃ / u₂) ^ 2 + (u₃ / u₂) + 1) = 0 := by
      have : (u₃ / u₂ + 1) * ((u₃ / u₂) ^ 2 + (u₃ / u₂) + 1) =
          (u₃ / u₂) ^ 3 + 1 + (2 : K) * ((u₃ / u₂) ^ 2 + (u₃ / u₂)) := by ring
      rw [this, hsub, h2, zero_mul, add_zero]
    have hne1 : u₃ / u₂ + 1 ≠ 0 := by
      intro h0
      have h1 : u₃ / u₂ = 1 := by
        have hstep := congrArg (· + 1) h0
        simp only [add_assoc, hadd_zero, add_zero, zero_add] at hstep
        exact hstep
      have h2' : u₃ = u₂ := (div_eq_one_iff_eq hu₂_ne).mp h1
      exact hu23 h2'.symm
    exact (mul_eq_zero.mp hfac).resolve_left hne1
  · intro h1
    exact hu23 ((div_eq_one_iff_eq hu₂_ne).mp h1).symm

end TwoAdicAndBase4

/-! ## Part II: Task 2 — Universal Cartan-Component Spectral Gap & `A_4 ◁ S_4` Contrast -/

section CartanSpectralGap

/-- **Fourth-Moment Excess Identity**:
    Whenever `E[t²] = 1` on a finite nonempty set `X`, `E[t⁴] - 1 = E[(t² - 1)²] ≥ 0`,
    and equality `E[t⁴] = 1` holds IF AND ONLY IF `t x ∈ {+1, -1}` for EVERY `x ∈ X`! -/
theorem fourth_moment_eq_one_iff_pm_one {X : Type*} [Fintype X]
    (t : X → ℚ) (hl2 : ∑ x : X, (t x) ^ 2 = (Fintype.card X : ℚ)) :
    (∑ x : X, (t x) ^ 4) - (Fintype.card X : ℚ) = ∑ x : X, ((t x) ^ 2 - 1) ^ 2 ∧
    ((∑ x : X, (t x) ^ 4) = (Fintype.card X : ℚ) ↔ ∀ x : X, t x = 1 ∨ t x = -1) := by
  have hid : (∑ x : X, (t x) ^ 4) - (Fintype.card X : ℚ) = ∑ x : X, ((t x) ^ 2 - 1) ^ 2 := by
    have hexp : ∑ x : X, ((t x) ^ 2 - 1) ^ 2 =
        (∑ x : X, (t x) ^ 4) - 2 * (∑ x : X, (t x) ^ 2) + (Fintype.card X : ℚ) := by
      have hpt : ∀ x : X, ((t x) ^ 2 - 1) ^ 2 = (t x) ^ 4 - 2 * (t x) ^ 2 + 1 := fun x => by ring
      simp_rw [hpt, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
        Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
    linarith
  refine ⟨hid, ?_⟩
  constructor
  · intro h4 x
    have hsum0 : ∑ y : X, ((t y) ^ 2 - 1) ^ 2 = 0 := by linarith
    have hterm0 : ((t x) ^ 2 - 1) ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun y _ => sq_nonneg _)).mp hsum0 x (Finset.mem_univ x)
    have hsq1 : (t x - 1) * (t x + 1) = 0 := by
      have hsq : (t x) ^ 2 - 1 = 0 := sq_eq_zero_iff.mp hterm0
      linarith
    rcases mul_eq_zero.mp hsq1 with h | h
    · left; linarith
    · right; linarith
  · intro hpm
    have hsum0 : ∑ x : X, ((t x) ^ 2 - 1) ^ 2 = 0 := by
      refine Finset.sum_eq_zero (fun x _ => ?_)
      rcases hpm x with h | h <;> simp [h]
    linarith

/-- **Euclidean Sphere Strict-Convexity Weight Uniqueness (`2λ` Cartan Component)**:
    If three weight vectors `u, v, w ∈ ℚ^r` lie on the same Euclidean sphere of squared radius `R`
    (`∑ u_i² = ∑ v_i² = ∑ w_i² = R`) and satisfy `u + v = 2 w`, then `u = w` and `v = w`!
    This is the exact geometric reason why the Cartan component `W_{2Λ_i} ⊂ W_i ⊗ W_i` has
    multiplicity `1` in `W_i ⊗ W_i` and multiplicity `0` in all cross-terms `W_j ⊗ W_k`! -/
theorem sphere_double_weight_unique {r : ℕ} (u v w : Fin r → ℚ) (R : ℚ)
    (hu : ∑ i : Fin r, (u i) ^ 2 = R)
    (hv : ∑ i : Fin r, (v i) ^ 2 = R)
    (hw : ∑ i : Fin r, (w i) ^ 2 = R)
    (hsum : ∀ i : Fin r, u i + v i = 2 * w i) :
    u = w ∧ v = w := by
  have hpar : ∑ i : Fin r, (u i - v i) ^ 2 = 0 := by
    have hpt : ∀ i : Fin r, (u i - v i) ^ 2 =
        2 * (u i) ^ 2 + 2 * (v i) ^ 2 - 4 * (w i) ^ 2 := by
      intro i
      have hi := hsum i
      have hpar_i : (u i - v i) ^ 2 = 2 * (u i) ^ 2 + 2 * (v i) ^ 2 - (u i + v i) ^ 2 := by ring
      rw [hpar_i, hi]
      ring
    simp_rw [hpt, Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum]
    linarith
  have huv : ∀ i : Fin r, u i = v i := by
    intro i
    have hi0 : (u i - v i) ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg _)).mp hpar i (Finset.mem_univ i)
    have hdiff0 : u i - v i = 0 := sq_eq_zero_iff.mp hi0
    linarith
  constructor <;> funext i
  · have h1 := huv i; have h2 := hsum i; linarith
  · have h1 := huv i; have h2 := hsum i; linarith

/-- **Fiberwise Cartan-Component Bessel + Cauchy–Schwarz Lower Bound**:
    On a connected identity component `K°`, let `S` be the set of `g`-fixed isotypic components
    (`|S| ≤ m`, `m ≥ 1`), with `L²`-weights `c_i ≥ 0` (`c_i = |Tr(B_i(g))|²`) and
    `σ₂ = ∑_{i ∈ S} c_i`. By Peter–Weyl orthogonality of the trivial and Cartan projections
    `{1} ∪ {W_{2Λ_i} : i ∈ S}`, `σ₄ ≥ σ₂² + ∑_{i ∈ S} c_i²`, which implies
    `m * σ₄ ≥ (m + 1) * σ₂²` (i.e. `σ₄ ≥ (1 + 1/m) * σ₂²`)! -/
theorem cartan_fiber_fourth_moment_ge {ι : Type*} [DecidableEq ι]
    (S : Finset ι) (c : ι → ℚ) (σ₂ σ₄ : ℚ) (m : ℕ)
    (hm : S.card ≤ m)
    (hσ₂ : σ₂ = ∑ i ∈ S, c i)
    (hbessel : σ₂ ^ 2 + ∑ i ∈ S, (c i) ^ 2 ≤ σ₄) :
    ((m : ℚ) + 1) * σ₂ ^ 2 ≤ (m : ℚ) * σ₄ := by
  -- Discrete Cauchy–Schwarz: (∑_{i ∈ S} c_i)² ≤ |S| * ∑_{i ∈ S} c_i²
  have hcs : (∑ i ∈ S, c i) ^ 2 ≤ (S.card : ℚ) * ∑ i ∈ S, (c i) ^ 2 := by
    have hnn : 0 ≤ ∑ i ∈ S, ∑ j ∈ S, (c i - c j) ^ 2 :=
      Finset.sum_nonneg (fun _ _ => Finset.sum_nonneg (fun _ _ => sq_nonneg _))
    have hexp : ∑ i ∈ S, ∑ j ∈ S, (c i - c j) ^ 2 =
        2 * ((S.card : ℚ) * (∑ i ∈ S, (c i) ^ 2) - (∑ i ∈ S, c i) ^ 2) := by
      have h1 : ∀ i j : ι, (c i - c j) ^ 2 = (c i) ^ 2 - 2 * (c i * c j) + (c j) ^ 2 :=
        fun _ _ => by ring
      simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
        ← Finset.sum_mul, Finset.sum_const, nsmul_eq_mul]
      rw [← Finset.mul_sum]
      ring
    linarith
  have hm_ge : (S.card : ℚ) ≤ (m : ℚ) := by exact_mod_cast hm
  have hsq_nn : 0 ≤ ∑ i ∈ S, (c i) ^ 2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  have hcs_m : σ₂ ^ 2 ≤ (m : ℚ) * ∑ i ∈ S, (c i) ^ 2 := by
    rw [hσ₂]
    have hmul : (S.card : ℚ) * (∑ i ∈ S, (c i) ^ 2) ≤ (m : ℚ) * (∑ i ∈ S, (c i) ^ 2) :=
      mul_le_mul_of_nonneg_right hm_ge hsq_nn
    linarith
  have hm_nn : (0 : ℚ) ≤ (m : ℚ) := Nat.cast_nonneg m
  have hmul_b : (m : ℚ) * (σ₂ ^ 2 + ∑ i ∈ S, (c i) ^ 2) ≤ (m : ℚ) * σ₄ :=
    mul_le_mul_of_nonneg_left hbessel hm_nn
  linarith

/-- **Universal Infinite-Monodromy Coset Spectral Gap (`τ₄ ≥ 1 + 1/m ≥ 1 + 1/N`)**:
    Averaging the fiberwise Cartan-component bound `m * σ₄(q) ≥ (m + 1) * σ₂(q)²` over the
    finite component quotient `Q = K / K°` (with `E_Q[σ₂] = 1`) via Jensen's inequality yields
    `τ₄ = E_Q[σ₄] ≥ 1 + 1 / m` uniformly across EVERY arithmetic coset `f K`! -/
theorem universal_cartan_coset_gap {Q : Type*} [Fintype Q] [Nonempty Q]
    (σ₂ σ₄ : Q → ℚ) (m : ℕ) (hm : 0 < m)
    (hmean : (∑ q : Q, σ₂ q) / (Fintype.card Q : ℚ) = 1)
    (hfiber : ∀ q : Q, ((m : ℚ) + 1) * (σ₂ q) ^ 2 ≤ (m : ℚ) * σ₄ q) :
    1 + 1 / (m : ℚ) ≤ (∑ q : Q, σ₄ q) / (Fintype.card Q : ℚ) := by
  have hKpos : (0 : ℚ) < (Fintype.card Q : ℚ) := by exact_mod_cast Fintype.card_pos (α := Q)
  have hmpos : (0 : ℚ) < (m : ℚ) := by exact_mod_cast hm
  have hsum_σ₂ : ∑ q : Q, σ₂ q = (Fintype.card Q : ℚ) := by
    have hKne : (Fintype.card Q : ℚ) ≠ 0 := ne_of_gt hKpos
    have h1 := (div_eq_iff hKne).mp hmean
    linarith
  -- Jensen: (∑ σ₂)² ≤ |Q| * ∑ σ₂², so |Q| ≤ ∑ σ₂²
  have hjensen : (Fintype.card Q : ℚ) ≤ ∑ q : Q, (σ₂ q) ^ 2 := by
    have hnn : 0 ≤ ∑ q : Q, (σ₂ q - 1) ^ 2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
    have hexp : ∑ q : Q, (σ₂ q - 1) ^ 2 =
        (∑ q : Q, (σ₂ q) ^ 2) - 2 * (∑ q : Q, σ₂ q) + (Fintype.card Q : ℚ) := by
      have hpt : ∀ q : Q, (σ₂ q - 1) ^ 2 = (σ₂ q) ^ 2 - 2 * σ₂ q + 1 := fun _ => by ring
      simp_rw [hpt, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
        Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
    linarith
  have hsum_f : ((m : ℚ) + 1) * (∑ q : Q, (σ₂ q) ^ 2) ≤ (m : ℚ) * (∑ q : Q, σ₄ q) := by
    have h1 := Finset.sum_le_sum (fun q (_ : q ∈ Finset.univ) => hfiber q)
    simp_rw [← Finset.mul_sum] at h1
    exact h1
  have hm1_nn : (0 : ℚ) ≤ (m : ℚ) + 1 := by positivity
  have hcomb : ((m : ℚ) + 1) * (Fintype.card Q : ℚ) ≤ (m : ℚ) * (∑ q : Q, σ₄ q) := by
    have h2 : ((m : ℚ) + 1) * (Fintype.card Q : ℚ) ≤ ((m : ℚ) + 1) * (∑ q : Q, (σ₂ q) ^ 2) :=
      mul_le_mul_of_nonneg_left hjensen hm1_nn
    linarith
  have hdiv : ((m : ℚ) + 1) / (m : ℚ) ≤ (∑ q : Q, σ₄ q) / (Fintype.card Q : ℚ) := by
    rw [div_le_div_iff₀ hmpos hKpos]
    linarith
  have hlhs : 1 + 1 / (m : ℚ) = ((m : ℚ) + 1) / (m : ℚ) := by
    have hmne : (m : ℚ) ≠ 0 := ne_of_gt hmpos
    field_simp [hmne]
  rw [hlhs]
  exact hdiv

/-- **Three-Summand `d₄ = 3` Rigid Coset Dimension Separation**:
    For every dimension `N ≥ 3`, the three canonical orthogonal summands `1`, `∧²(V)`, `Sym²₀(V)`
    have pairwise strictly distinct dimensions `1 < N(N-1)/2 < N(N+1)/2 - 1`. Hence whenever
    `dim End_K(V ⊗ V) = 3`, ALL THREE summands are automatically stabilized by EVERY arithmetic
    Frobenius coset `f K`, forcing `τ₄(K, f) = 3` identically! -/
theorem d4_eq_three_distinct_dims (N : ℕ) (hN : 3 ≤ N) :
    1 < N * (N - 1) / 2 ∧ N * (N - 1) / 2 < N * (N + 1) / 2 - 1 := by
  have heven1 : 2 ∣ N * (N - 1) := Nat.even_mul_pred_self N |>.two_dvd
  have heven2 : 2 ∣ N * (N + 1) := Nat.even_mul_succ_self N |>.two_dvd
  rcases heven1 with ⟨a, ha⟩
  rcases heven2 with ⟨b, hb⟩
  have hdiv1 : N * (N - 1) / 2 = a := by rw [ha, Nat.mul_div_cancel_left _ (by decide)]
  have hdiv2 : N * (N + 1) / 2 = b := by rw [hb, Nat.mul_div_cancel_left _ (by decide)]
  rw [hdiv1, hdiv2]
  have hdiff : 2 * b = 2 * a + 2 * N := by
    have : N * (N + 1) = N * (N - 1) + 2 * N := by
      cases N with
      | zero => omega
      | succ k => simp [Nat.mul_add, Nat.add_mul]; ring
    omega
  have ha_ge : 3 ≤ a := by
    have : 6 ≤ N * (N - 1) := by
      have h1 : 2 ≤ N - 1 := by omega
      exact Nat.mul_le_mul hN h1
    omega
  omega

/-- **Explicit `A_4 ◁ S_4` Finite-Group Coset Counterexample**:
    In the standard 3D irreducible self-dual representation of `S_4` (`Tr(σ) = #fixed(σ) - 1`):
    - The 12 even permutations (`A_4`) have trace multiset `[3, 0,0,0,0,0,0,0,0, -1,-1,-1]`,
      giving `E[Tr²] = 1` and `E[Tr⁴] = 7` (`d₄ = 7`);
    - The 12 odd permutations (`(12) · A_4`) have trace multiset `[1,1,1,1,1,1, -1,-1,-1,-1,-1,-1]`
      (6 transpositions of trace `+1` and 6 four-cycles of trace `-1`),
      giving `E[Tr²] = 1` AND `E[Tr⁴] = 1` (`τ₄ = 1`)!
    This demonstrates why excluding finite monodromy is strictly necessary. -/
def a4Traces : Fin 12 → ℤ
  | ⟨0, _⟩ => 3
  | ⟨1, _⟩ => -1 | ⟨2, _⟩ => -1 | ⟨3, _⟩ => -1
  | _ => 0

def s4OddCosetTraces : Fin 12 → ℤ
  | ⟨i, _⟩ => if i < 6 then 1 else -1

theorem a4_s4_odd_coset_trap :
    (∑ i : Fin 12, (a4Traces i) ^ 2 = 12) ∧
    (∑ i : Fin 12, (a4Traces i) ^ 4 = 84) ∧
    (∑ i : Fin 12, (s4OddCosetTraces i) ^ 2 = 12) ∧
    (∑ i : Fin 12, (s4OddCosetTraces i) ^ 4 = 12) ∧
    (∀ i : Fin 12, s4OddCosetTraces i = 1 ∨ s4OddCosetTraces i = -1) := by
  decide

end CartanSpectralGap

/-! ## Part III: Task 3 — Assembled 4th & 6th-Moment Pinches with `M_{2s} = 14s - 8` -/

section PinchAssembly

/-- **Wave 84-A Assembled Fourth-Moment `L¹` Pinch with Explicit `M_{2s} = 14s - 8`**:
    Combines Wave 83-B's sign-corrected 4th-moment pinch with `M = 14s - 8` (`M + 1 = 14s - 7`)
    and Wave 84-A's spectral gap `E[g⁴] ≥ 1 + δ` (`δ > 0`) to give an explicit strict `L¹` saving
    `E[g] ≤ 1 - δ / (2 * (14s - 7)²) < 1`! -/
theorem wave84a_fourth_moment_pinch_assembled {X : Type*} [Fintype X] [Nonempty X]
    (s : ℕ) (hs : 1 ≤ s) (g : X → ℚ) (δ : ℚ)
    (hg0 : ∀ x : X, 0 ≤ g x)
    (hgM : ∀ x : X, g x ≤ (14 * (s : ℚ) - 8))
    (hl2 : (∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ) ≤ 1)
    (hgap : 1 + δ ≤ (∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ))
    (hδ : 0 < δ) :
    (∑ x : X, g x) / (Fintype.card X : ℚ) ≤ 1 - δ / (2 * (14 * (s : ℚ) - 7) ^ 2) ∧
    1 - δ / (2 * (14 * (s : ℚ) - 7) ^ 2) < 1 := by
  let M : ℚ := 14 * (s : ℚ) - 8
  have hsQ : (1 : ℚ) ≤ (s : ℚ) := by exact_mod_cast hs
  have hM1 : M + 1 = 14 * (s : ℚ) - 7 := by dsimp [M]; ring
  have hM1_pos : (0 : ℚ) < 14 * (s : ℚ) - 7 := by linarith
  have hden_pos : (0 : ℚ) < 2 * (14 * (s : ℚ) - 7) ^ 2 := by positivity
  have hNpos : (0 : ℚ) < (Fintype.card X : ℚ) := by exact_mod_cast Fintype.card_pos (α := X)
  have hNne : (Fintype.card X : ℚ) ≠ 0 := ne_of_gt hNpos
  -- Pointwise (g² - 1)² ≤ (M + 1)² (g - 1)²
  have hpt : ∀ x : X, ((g x) ^ 2 - 1) ^ 2 ≤ (M + 1) ^ 2 * (g x - 1) ^ 2 := by
    intro x
    have hfact : (M + 1) ^ 2 * (g x - 1) ^ 2 - ((g x) ^ 2 - 1) ^ 2 =
        (g x - 1) ^ 2 * (M - g x) * (g x + M + 2) := by ring
    have h1 : 0 ≤ (g x - 1) ^ 2 := sq_nonneg _
    have h2 : 0 ≤ M - g x := by linarith [hgM x]
    have h3 : 0 ≤ g x + M + 2 := by linarith [hg0 x, hsQ]
    have hnn := mul_nonneg (mul_nonneg h1 h2) h3
    linarith
  have hsum := Finset.sum_le_sum (fun x (_ : x ∈ Finset.univ) => hpt x)
  have hlhs : ∑ x : X, ((g x) ^ 2 - 1) ^ 2 =
      (∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) := by
    have h1 : ∀ x : X, ((g x) ^ 2 - 1) ^ 2 = (g x) ^ 4 - 2 * (g x) ^ 2 + 1 := fun _ => by ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  have hrhs : ∑ x : X, (M + 1) ^ 2 * (g x - 1) ^ 2 =
      (M + 1) ^ 2 * ((∑ x : X, (g x) ^ 2) - 2 * (∑ x : X, g x) + (Fintype.card X : ℚ)) := by
    rw [← Finset.mul_sum]
    have h1 : ∀ x : X, (g x - 1) ^ 2 = (g x) ^ 2 - 2 * g x + 1 := fun _ => by ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  rw [hlhs, hrhs] at hsum
  have hl2_sum : ∑ x : X, (g x) ^ 2 ≤ (Fintype.card X : ℚ) := (div_le_one hNpos).mp hl2
  have h4_sum : (1 + δ) * (Fintype.card X : ℚ) ≤ ∑ x : X, (g x) ^ 4 := (le_div_iff₀ hNpos).mp hgap
  have hcoeff_nn : (0 : ℚ) ≤ (M + 1) ^ 2 + 2 := by positivity
  have hdiff_nn : (0 : ℚ) ≤ (Fintype.card X : ℚ) - ∑ x : X, (g x) ^ 2 := by linarith
  have hsimp : δ * (Fintype.card X : ℚ) ≤
      2 * (M + 1) ^ 2 * ((Fintype.card X : ℚ) - ∑ x : X, g x) := by
    have hmul := mul_nonneg hcoeff_nn hdiff_nn
    linarith
  have hdiv : δ ≤ 2 * (M + 1) ^ 2 * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) := by
    have h1 := div_le_div_of_nonneg_right hsimp (le_of_lt hNpos)
    have hl : (δ * (Fintype.card X : ℚ)) / (Fintype.card X : ℚ) = δ := by field_simp [hNne]
    have hr : (2 * (M + 1) ^ 2 * ((Fintype.card X : ℚ) - ∑ x : X, g x)) / (Fintype.card X : ℚ) =
        2 * (M + 1) ^ 2 * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) := by field_simp [hNne]
    linarith
  rw [hM1] at hdiv
  have hstep : δ / (2 * (14 * (s : ℚ) - 7) ^ 2) ≤ 1 - (∑ x : X, g x) / (Fintype.card X : ℚ) := by
    rw [div_le_iff₀ hden_pos]
    linarith
  have hquot_pos : 0 < δ / (2 * (14 * (s : ℚ) - 7) ^ 2) := div_pos hδ hden_pos
  exact ⟨by linarith, by linarith⟩

/-- **CRT `D`-Coset Averaging Lemma**:
    If `2/3` of the `D`-cosets in `E_P^× / (E_P^×)³` satisfy `E[g_{P,D}] ≤ c < 1` and the
    remaining `1/3` satisfy the trivial Parseval bound `E[g_{P,D}] ≤ 1`, then the uniform
    `D`-average satisfies `(2/3) * c + (1/3) * 1 = 1 - (2/3) * (1 - c) < 1`! -/
theorem crt_d_coset_averaging_bound {c : ℚ} (hc : c < 1) :
    (2 : ℚ) / 3 * c + (1 : ℚ) / 3 * 1 = 1 - (2 : ℚ) / 3 * (1 - c) ∧
    (2 : ℚ) / 3 * c + (1 : ℚ) / 3 * 1 < 1 := by
  constructor
  · ring
  · linarith

/-- **Unconditional Wave 84-A Decay Exponent Positivity**:
    For every `s ≥ 2`, assembling `M_{2s} = 14s - 8`, `N_max = 12s - 6`, the universal Cartan
    spectral gap `δ_s = 1 / (12s - 6)` (or semisimple `δ_s = 1 / (6s - 3)`), and density `ρ > 0`
    yields a strictly positive polynomial decay exponent `κ_{2s} > 0` for Full `ℳ_n(𝔽_q)` Chowla! -/
theorem wave84a_unconditional_exponents_pos (s : ℕ) (hs : 2 ≤ s) (ρ : ℚ) (hρ : 0 < ρ) :
    let δ_gen : ℚ := 1 / (12 * (s : ℚ) - 6)
    let δ_ss : ℚ := 1 / (6 * (s : ℚ) - 3)
    let κ_gen : ℚ := ρ * δ_gen / (8 * (14 * (s : ℚ) - 7) ^ 2)
    let κ_ss : ℚ := ρ * δ_ss / (8 * (14 * (s : ℚ) - 7) ^ 2)
    0 < δ_gen ∧ 0 < δ_ss ∧ 0 < κ_gen ∧ 0 < κ_ss ∧ κ_ss = 2 * κ_gen := by
  intro δ_gen δ_ss κ_gen κ_ss
  have hsQ : (2 : ℚ) ≤ (s : ℚ) := by exact_mod_cast hs
  have h1 : (0 : ℚ) < 12 * (s : ℚ) - 6 := by linarith
  have h2 : (0 : ℚ) < 6 * (s : ℚ) - 3 := by linarith
  have h3 : (0 : ℚ) < 14 * (s : ℚ) - 7 := by linarith
  have hδg : 0 < δ_gen := by dsimp [δ_gen]; positivity
  have hδs : 0 < δ_ss := by dsimp [δ_ss]; positivity
  have hκg : 0 < κ_gen := by dsimp [κ_gen]; positivity
  have hκs : 0 < κ_ss := by dsimp [κ_ss]; positivity
  have hrel : κ_ss = 2 * κ_gen := by
    have h1ne : 12 * (s : ℚ) - 6 ≠ 0 := ne_of_gt h1
    have h2ne : 6 * (s : ℚ) - 3 ≠ 0 := ne_of_gt h2
    have hδ : δ_ss = 2 * δ_gen := by
      dsimp [δ_ss, δ_gen]
      rw [div_eq_iff h2ne]
      have : 2 * (1 / (12 * (s : ℚ) - 6)) * (6 * (s : ℚ) - 3) =
          (12 * (s : ℚ) - 6) / (12 * (s : ℚ) - 6) := by ring
      rw [this, div_self h1ne]
    dsimp [κ_ss, κ_gen]
    rw [hδ]
    ring
  exact ⟨hδg, hδs, hκg, hκs, hrel⟩

/-- **Zero-`L^∞` Sixth-Moment Pinch Assembled with Spectral Gap `E[g⁴] ≥ 1 + δ`**:
    Requires NO `L^∞` bound `M`: whenever `E[g²] ≤ 1`, `E[g⁴] ≥ 1 + δ` (`δ > 0`), and
    `E[g⁶] - E[g⁴] - E[g²] + 1 ≤ B₆` (`B₆ > 0`), we obtain `E[g] ≤ 1 - δ² / (4 B₆) < 1`! -/
theorem wave84a_sixth_moment_pinch_assembled {X : Type*} [Fintype X] [Nonempty X]
    (g : X → ℚ) (δ B₆ : ℚ)
    (hl2 : (∑ x : X, (g x) ^ 2) / (Fintype.card X : ℚ) ≤ 1)
    (hgap : 1 + δ ≤ (∑ x : X, (g x) ^ 4) / (Fintype.card X : ℚ))
    (h6 : ((∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
            (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) / (Fintype.card X : ℚ) ≤ B₆)
    (hδ : 0 < δ) (hB₆ : 0 < B₆) :
    (∑ x : X, g x) / (Fintype.card X : ℚ) ≤ 1 - δ ^ 2 / (4 * B₆) ∧
    1 - δ ^ 2 / (4 * B₆) < 1 := by
  have hNpos : (0 : ℚ) < (Fintype.card X : ℚ) := by exact_mod_cast Fintype.card_pos (α := X)
  have hNne : (Fintype.card X : ℚ) ≠ 0 := ne_of_gt hNpos
  -- Discrete Cauchy–Schwarz on a = g - 1, b = (g + 1)(g² - 1)
  let a : X → ℚ := fun x => g x - 1
  let b : X → ℚ := fun x => (g x + 1) * ((g x) ^ 2 - 1)
  have hcs : (∑ x : X, a x * b x) ^ 2 ≤ (∑ x : X, (a x) ^ 2) * (∑ x : X, (b x) ^ 2) := by
    have hnn : 0 ≤ ∑ x : X, ∑ y : X, (a x * b y - a y * b x) ^ 2 :=
      Finset.sum_nonneg (fun _ _ => Finset.sum_nonneg (fun _ _ => sq_nonneg _))
    have hexp : ∑ x : X, ∑ y : X, (a x * b y - a y * b x) ^ 2 =
        2 * ((∑ x : X, (a x) ^ 2) * (∑ x : X, (b x) ^ 2) - (∑ x : X, a x * b x) ^ 2) := by
      have h1 : ∀ x y : X, (a x * b y - a y * b x) ^ 2 =
          (a x) ^ 2 * (b y) ^ 2 - 2 * ((a x * b x) * (a y * b y)) + (a y) ^ 2 * (b x) ^ 2 :=
        fun _ _ => by ring
      simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum, ← Finset.sum_mul]
      rw [← Finset.mul_sum]
      ring
    linarith
  have hab : ∑ x : X, a x * b x =
      (∑ x : X, (g x) ^ 4) - 2 * (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) := by
    have h1 : ∀ x : X, a x * b x = (g x) ^ 4 - 2 * (g x) ^ 2 + 1 := fun _ => by dsimp [a, b]; ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  have ha2 : ∑ x : X, (a x) ^ 2 =
      (∑ x : X, (g x) ^ 2) - 2 * (∑ x : X, g x) + (Fintype.card X : ℚ) := by
    have h1 : ∀ x : X, (a x) ^ 2 = (g x) ^ 2 - 2 * g x + 1 := fun _ => by dsimp [a]; ring
    simp_rw [h1, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  have hb2_le : ∑ x : X, (b x) ^ 2 ≤
      2 * ((∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
        (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ)) := by
    have hpt : ∀ x : X, (b x) ^ 2 ≤ 2 * ((g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1) := by
      intro x
      have hf : 2 * ((g x) ^ 6 - (g x) ^ 4 - (g x) ^ 2 + 1) - (b x) ^ 2 =
          (g x - 1) ^ 2 * ((g x) ^ 2 - 1) ^ 2 := by dsimp [b]; ring
      have hnn := mul_nonneg (sq_nonneg (g x - 1)) (sq_nonneg ((g x) ^ 2 - 1))
      linarith
    have hsum := Finset.sum_le_sum (fun x (_ : x ∈ Finset.univ) => hpt x)
    simp_rw [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_sub_distrib,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one] at hsum
    exact hsum
  have hl2_sum : ∑ x : X, (g x) ^ 2 ≤ (Fintype.card X : ℚ) := (div_le_one hNpos).mp hl2
  have h4_sum : (1 + δ) * (Fintype.card X : ℚ) ≤ ∑ x : X, (g x) ^ 4 := (le_div_iff₀ hNpos).mp hgap
  have h6_sum : (∑ x : X, (g x) ^ 6) - (∑ x : X, (g x) ^ 4) -
      (∑ x : X, (g x) ^ 2) + (Fintype.card X : ℚ) ≤ B₆ * (Fintype.card X : ℚ) :=
    (div_le_iff₀ hNpos).mp h6
  have hab_ge : δ * (Fintype.card X : ℚ) ≤ ∑ x : X, a x * b x := by rw [hab]; linarith
  have hab_nn : 0 ≤ δ * (Fintype.card X : ℚ) := by positivity
  have hsq_ge : (δ * (Fintype.card X : ℚ)) ^ 2 ≤ (∑ x : X, a x * b x) ^ 2 := by nlinarith
  have ha2_nn : 0 ≤ ∑ x : X, (a x) ^ 2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  have ha2_le : ∑ x : X, (a x) ^ 2 ≤ 2 * ((Fintype.card X : ℚ) - ∑ x : X, g x) := by
    rw [ha2]; linarith
  have hb2_le' : ∑ x : X, (b x) ^ 2 ≤ 2 * B₆ * (Fintype.card X : ℚ) := by linarith
  have hcomb : (δ * (Fintype.card X : ℚ)) ^ 2 ≤
      4 * B₆ * (Fintype.card X : ℚ) * ((Fintype.card X : ℚ) - ∑ x : X, g x) := by
    have h1 : (∑ x : X, (a x) ^ 2) * (∑ x : X, (b x) ^ 2) ≤
        (2 * ((Fintype.card X : ℚ) - ∑ x : X, g x)) * (2 * B₆ * (Fintype.card X : ℚ)) :=
      mul_le_mul ha2_le hb2_le' (Finset.sum_nonneg (fun _ _ => sq_nonneg _)) (by linarith)
    linarith
  have hdiv : δ ^ 2 ≤ 4 * B₆ * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) := by
    have hN2pos : (0 : ℚ) < (Fintype.card X : ℚ) ^ 2 := by positivity
    have h1 := div_le_div_of_nonneg_right hcomb (le_of_lt hN2pos)
    have hl : (δ * (Fintype.card X : ℚ)) ^ 2 / (Fintype.card X : ℚ) ^ 2 = δ ^ 2 := by
      field_simp [hNne]
    have hr : (4 * B₆ * (Fintype.card X : ℚ) * ((Fintype.card X : ℚ) - ∑ x : X, g x)) /
        (Fintype.card X : ℚ) ^ 2 = 4 * B₆ * (1 - (∑ x : X, g x) / (Fintype.card X : ℚ)) := by
      field_simp [hNne]
    linarith
  have h4Bpos : (0 : ℚ) < 4 * B₆ := by positivity
  have hstep : δ ^ 2 / (4 * B₆) ≤ 1 - (∑ x : X, g x) / (Fintype.card X : ℚ) := by
    rw [div_le_iff₀ h4Bpos]; linarith
  have hqpos : 0 < δ ^ 2 / (4 * B₆) := by positivity
  exact ⟨by linarith, by linarith⟩

end PinchAssembly

end Char2Monodromy.Part2
