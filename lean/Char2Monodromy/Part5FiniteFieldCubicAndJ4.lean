import Mathlib.FieldTheory.Finite.Trace
import Mathlib.FieldTheory.Perfect
import Mathlib.Data.Int.ModEq
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.GroupTheory.Perm.Cycle.Type
import Mathlib.Algebra.GroupWithZero.Units.Fintype
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Data.ZMod.Basic

/-!
# Char2Monodromy.Part5FiniteFieldCubicAndJ4

Real finite-field characteristic-`2` cubic sums, exact `2`-adic Walsh congruences, and
unconditional non-vanishing of the quartic invariant `J_4` over odd-degree finite fields.

Standalone Lean module containing no unproved placeholders, no compiler-trusting evaluation
and no user-introduced assumptions.  It imports only `Mathlib.*` modules and is therefore
checkable directly from source.

The whole file works over a genuine Mathlib finite field
`(E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]` with the real field trace
`Algebra.trace (ZMod 2) E`.

## Part I -- the characteristic-`2` additive character `psi` and its orthogonality

* `psi E x = (-1)^{Tr_{E/𝔽₂}(x)}` and `psi_eq_one_sub_two_val : psi E x = 1 - 2 · (Tr x).val`.
* `psi_add`, `psi_sq` (Frobenius invariance of the trace), `frob_bijective_char2`.
* `sum_psi_eq_zero_of_ne_zero : c ≠ 0 → ∑_y psi E (c * y) = 0`, via surjectivity of the trace.

## Part II -- Lemma `lem:cubic`: exact characteristic-`2` cubic sums

* `cubic_sum_sq_polar`: the polarization identity
  `S_3(a,b)² = |E| · ∑_{t : a t (1 + a t³) = 0} ψ(a t³ + b t)`.
* `cubic_sum_odd_degree_exact`: for `|E| = 2^{2m+1}`, `∃! t₀, a t₀³ = 1`, and `S_3(a,b) = 0`
  when `Tr(1 + b t₀) = 1`, while `S_3(a,b) = ±2^{m+1}` when `Tr(1 + b t₀) = 0`.
* `cubic_sum_even_degree_noncube`: for `|E| = 2^{2m}` (`m ≥ 1`) and `a ∉ (Eˣ)³`,
  `S_3(a,b) = ±2^m`.
* `cubic_sum_even_degree_cube`: for `|E| = 2^{2m}` (`m ≥ 1`) and `a ∈ (Eˣ)³`,
  `S_3(a,b) ∈ {0, +2^{m+1}, -2^{m+1}}`.

## Part III -- Proposition `prop:walsh2adic`: exact `2`-adic Walsh congruences

* `walsh_congr_odd_degree`: for `|E| = 2^{2m+1}` (`m ≥ 1`), `2^{m+1} ∣ W(u,w)` and
  `W(u,w) ≡ W(u,0) + 2^{m+1} Tr(w · ∑_{A(x) ≠ 0} A(x)^{-1/3}) mod 2^{m+2}`.
* `walsh_congr_even_degree_mod_2m1`: for `|E| = 2^{2m}` (`m ≥ 2`),
  `W(u,w) ≡ 2^m N_nc(A) mod 2^{m+1}`.
* `walsh_diff_even_degree_mod_2m2`: for `|E| = 2^{2m}` (`m ≥ 2`) and `N_nc(A)` even,
  `W(u,w) - W(0,w) ≡ 2^{m+1} Tr(u · X_nc(A)) mod 2^{m+2}`.

## Part IV -- Proposition `prop:J4`: automatic non-vanishing of `J_4`

* `j4_zero_forces_cube_root_of_unity`: over ANY characteristic-`2` field, three distinct nonzero
  roots of `y⁴ + e₁ y³ + e₄ = 0` (`e₁, e₄ ≠ 0`) produce a primitive cube root of unity.
* `odd_finrank_no_prim_cube_root`: `Odd (Module.finrank (ZMod 2) F) → ∀ ω, ω² + ω + 1 ≠ 0`.
* `j4_nonvanishing_odd_finrank_all_distinct`: `Odd (Module.finrank (ZMod 2) F)` and `h₁, …, h₄`
  pairwise distinct imply `J_4(h₁,h₂,h₃,h₄) ≠ 0`.
-/

set_option pp.unicode.fun true
set_option autoImplicit false
set_option relaxedAutoImplicit false

open Finset

namespace Char2Monodromy.Part5

/-! ## Part I: characteristic-2 trace, the additive character `psi` and its orthogonality -/

section Char2

lemma two_eq_zero (K : Type*) [Field K] [CharP K 2] : (2 : K) = 0 := CharP.cast_eq_zero K 2

lemma add_self_eq_zero {K : Type*} [Field K] [CharP K 2] (a : K) : a + a = 0 := by
  have h : a + a = (2 : K) * a := by ring
  rw [h, two_eq_zero K, zero_mul]

lemma sq_add {K : Type*} [Field K] [CharP K 2] (a b : K) : (a + b) ^ 2 = a ^ 2 + b ^ 2 := by
  have h : (a + b) ^ 2 = a ^ 2 + b ^ 2 + (2 : K) * (a * b) := by ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

lemma cube_add {K : Type*} [Field K] [CharP K 2] (a b : K) :
    (a + b) ^ 3 = a ^ 3 + a ^ 2 * b + a * b ^ 2 + b ^ 3 := by
  have h : (a + b) ^ 3 = a ^ 3 + a ^ 2 * b + a * b ^ 2 + b ^ 3 +
      (2 : K) * (a ^ 2 * b + a * b ^ 2) := by ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

lemma sq_injective {K : Type*} [Field K] [CharP K 2] :
    Function.Injective (fun y : K => y ^ 2) := by
  intro a b h
  have hab : a ^ 2 = b ^ 2 := h
  have h0 : a + b = 0 := by
    have h1 : (a + b) ^ 2 = 0 := by rw [sq_add, hab, add_self_eq_zero]
    exact sq_eq_zero_iff.mp h1
  calc a = a + 0 := (add_zero a).symm
    _ = a + (b + b) := by rw [add_self_eq_zero b]
    _ = (a + b) + b := (add_assoc a b b).symm
    _ = 0 + b := by rw [h0]
    _ = b := zero_add b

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
  have h : (sqrtE E (c ^ 2)) ^ 2 = c ^ 2 := sqrtE_sq E (c ^ 2)
  exact h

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
    [Algebra (ZMod 2) E] (x : E) : psi E x = 1 ∨ psi E x = -1 := by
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


lemma eq_of_add_eq_zero {K : Type*} [Field K] [CharP K 2] {a b : K} (h : a + b = 0) : a = b := by
  calc a = a + 0 := (add_zero a).symm
    _ = a + (b + b) := by rw [add_self_eq_zero b]
    _ = (a + b) + b := (add_assoc a b b).symm
    _ = 0 + b := by rw [h]
    _ = b := zero_add b

lemma eq_of_add_eq_zero_right {K : Type*} [Field K] [CharP K 2] {a b : K} (h : a + b = 0) :
    b = a := (eq_of_add_eq_zero h).symm

end Char2

/-! ## Part II: Lemma `lem:cubic` — exact characteristic-2 cubic sums -/

section Cubic

/-- The characteristic-`2` cubic exponential sum `S_3(a,b) = ∑_y ψ(a y³ + b y)`. -/
noncomputable def S3 (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (a b : E) : ℤ :=
  ∑ y : E, psi E (a * y ^ 3 + b * y)

lemma four_pow_mod_three (m : ℕ) : (4 : ℕ) ^ m % 3 = 1 := by
  have h4 : (4 : ℕ) % 3 = 1 := by decide
  induction m with
  | zero => simp
  | succ m ih => rw [pow_succ, Nat.mul_mod, ih, h4]

lemma coprime_three_two_pow_odd (m : ℕ) : Nat.Coprime 3 (2 ^ (2 * m + 1) - 1) := by
  rw [Nat.Prime.coprime_iff_not_dvd (by decide)]
  intro hdvd
  have hmod : (4 : ℕ) ^ m % 3 = 1 := four_pow_mod_three m
  have h4m : (4 : ℕ) ^ m = 3 * ((4 : ℕ) ^ m / 3) + 1 := by
    have := Nat.div_add_mod ((4 : ℕ) ^ m) 3
    omega
  have hpow : (2 : ℕ) ^ (2 * m + 1) = 2 * (4 : ℕ) ^ m := by
    rw [pow_succ, pow_mul]
    ring
  have hq : (2 : ℕ) ^ (2 * m + 1) - 1 = 3 * (2 * ((4 : ℕ) ^ m / 3)) + 1 := by
    rw [hpow, h4m]
    omega
  obtain ⟨k, hk⟩ := hdvd
  omega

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

lemma no_prim_cube_root_of_not_dvd_three (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [DecidableEq E] (h : ¬ (3 ∣ Fintype.card E - 1)) (ω : E) : ω ^ 2 + ω + 1 ≠ 0 := by
  intro hω
  have hω0 : ω ≠ 0 := by
    intro h0; rw [h0] at hω; norm_num at hω
  have hω1 : ω ≠ 1 := by
    intro h1
    rw [h1] at hω
    have h3 : (1 : E) ^ 2 + 1 + 1 = (2 : E) + 1 := by ring
    rw [h3, two_eq_zero E, zero_add] at hω
    exact one_ne_zero hω
  have h1 : ω ^ 2 + ω = 1 := eq_of_add_eq_zero hω
  have h2 : ω ^ 3 + (ω ^ 2 + ω) = 0 := by
    have hmul : ω * (ω ^ 2 + ω + 1) = 0 := by rw [hω, mul_zero]
    have hid : ω * (ω ^ 2 + ω + 1) = ω ^ 3 + (ω ^ 2 + ω) := by ring
    rw [hid] at hmul
    exact hmul
  have hω3 : ω ^ 3 = 1 := by
    rw [eq_of_add_eq_zero h2, h1]
  have hu3 : (Units.mk0 ω hω0) ^ 3 = 1 := by
    ext
    rw [Units.val_pow_eq_pow_val, Units.val_one]
    exact hω3
  have hu1 : (Units.mk0 ω hω0) ≠ 1 := by
    intro h
    have hv : (Units.mk0 ω hω0).val = 1 := by rw [h, Units.val_one]
    exact hω1 hv
  have hord : orderOf (Units.mk0 ω hω0) ∣ 3 := by
    rw [orderOf_dvd_iff_pow_eq_one]
    exact hu3
  have hord1 : orderOf (Units.mk0 ω hω0) ≠ 1 := by
    intro h
    exact hu1 (orderOf_eq_one_iff.mp h)
  have hp3 : Nat.Prime 3 := by decide
  have hord3 : orderOf (Units.mk0 ω hω0) = 3 := by
    rcases (Nat.dvd_prime hp3).mp hord with h | h
    · exact absurd h hord1
    · exact h
  have hdvd : 3 ∣ Fintype.card Eˣ := by
    have hcard := orderOf_dvd_card (x := Units.mk0 ω hω0)
    rw [hord3] at hcard
    exact hcard
  rw [Fintype.card_units] at hdvd
  exact h hdvd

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

lemma cube_bijective_on_units (E : Type*) [Field E] [Fintype E] [CharP E 2] [DecidableEq E]
    (h : ¬ (3 ∣ Fintype.card E - 1)) : Function.Bijective (fun u : Eˣ => u ^ 3) := by
  refine (Fintype.bijective_iff_injective_and_card _).mpr ⟨?_, rfl⟩
  intro u v huv
  have huv' : u ^ 3 = v ^ 3 := huv
  have hw3 : (u * v⁻¹ : Eˣ) ^ 3 = 1 := by
    rw [mul_pow, inv_pow, huv', mul_inv_cancel]
  by_cases hne : u * v⁻¹ = 1
  · exact mul_inv_eq_one.mp hne
  · exfalso
    set w : E := (u * v⁻¹ : Eˣ).val
    have hw3' : w ^ 3 = 1 := by
      have hv := congrArg Units.val hw3
      simpa [w, Units.val_pow_eq_pow_val, Units.val_one] using hv
    have hw1 : w ≠ 1 := by
      intro h1
      exact hne (Units.ext (by simpa [w] using h1))
    have hfac : (w - 1) * (w ^ 2 + w + 1) = 0 := by
      have : (w - 1) * (w ^ 2 + w + 1) = w ^ 3 - 1 := by ring
      rw [this, hw3', sub_self]
    have hwz : w ^ 2 + w + 1 = 0 := (mul_eq_zero.mp hfac).resolve_left (sub_ne_zero.mpr hw1)
    exact no_prim_cube_root_of_not_dvd_three E h w hwz

lemma exists_unique_cube_root (E : Type*) [Field E] [Fintype E] [CharP E 2] [DecidableEq E]
    (h : ¬ (3 ∣ Fintype.card E - 1)) {a : E} (ha : a ≠ 0) :
    ∃! t₀ : E, a * t₀ ^ 3 = 1 := by
  have hbij := cube_bijective_on_units E h
  have hau : a⁻¹ ≠ 0 := inv_ne_zero ha
  obtain ⟨u, hu⟩ := hbij.2 (Units.mk0 a⁻¹ hau)
  have hval : u.val ^ 3 = a⁻¹ := by
    have hv := congrArg Units.val hu
    simpa [Units.val_pow_eq_pow_val, Units.val_mk0] using hv
  have hroot : a * u.val ^ 3 = 1 := by rw [hval, mul_inv_cancel₀ ha]
  refine ⟨u.val, hroot, ?_⟩
  intro t ht
  have ht0 : t ≠ 0 := by
    intro h0; rw [h0] at ht; simp at ht
  have ht3 : t ^ 3 = a⁻¹ := by
    have : a * t ^ 3 = a * a⁻¹ := by rw [ht, mul_inv_cancel₀ ha]
    exact mul_left_cancel₀ ha this
  have htu : (Units.mk0 t ht0) ^ 3 = Units.mk0 a⁻¹ hau := by
    ext
    rw [Units.val_pow_eq_pow_val, Units.val_mk0, Units.val_mk0]
    exact ht3
  have heq : Units.mk0 t ht0 = u := hbij.1 (htu.trans hu.symm)
  exact congrArg Units.val heq

lemma sum_ite_pair {α : Type*} [Fintype α] [DecidableEq α] [Zero α] (P : α → Prop)
    [DecidablePred P] (f : α → ℤ) {t₀ : α} (ht₀ : t₀ ≠ 0) (hP : ∀ t, P t ↔ t = 0 ∨ t = t₀) :
    ∑ t : α, (if P t then f t else 0) = f 0 + f t₀ := by
  rw [← Finset.sum_filter]
  have hs : Finset.univ.filter P = ({0, t₀} : Finset α) := by
    ext t
    simp [hP t]
  rw [hs, Finset.sum_pair (Ne.symm ht₀)]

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
    S3 E a b ^ 2 = (Fintype.card E : ℤ) *
      ∑ t : E, if a * t * (1 + a * t ^ 3) = 0 then psi E (a * t ^ 3 + b * t) else 0 := by
  have hsq : S3 E a b ^ 2 = ∑ y : E, ∑ t : E,
      psi E (a * y ^ 3 + b * y) * psi E (a * t ^ 3 + b * t) := by
    unfold S3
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
  have hsq2 : S3 E a b ^ 2 = ∑ t : E, ∑ y : E,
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

/-- **Lemma `lem:cubic`(i)**: for `|E| = 2^{2m+1}` the equation `a t³ = 1` has a unique root
    `t₀ = a^{-1/3}`, and `S_3(a,b) = 0` when `Tr(1 + b t₀) = 1`, while `S_3(a,b) = ±2^{m+1}`
    when `Tr(1 + b t₀) = 0`. -/
theorem cubic_sum_odd_degree_exact (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ}
    (hcard : Fintype.card E = 2 ^ (2 * m + 1)) {a : E} (ha : a ≠ 0) (b : E) :
    (∃! t₀ : E, a * t₀ ^ 3 = 1) ∧
    ∀ t₀ : E, a * t₀ ^ 3 = 1 →
      (Algebra.trace (ZMod 2) E (1 + b * t₀) = 1 → S3 E a b = 0) ∧
      (Algebra.trace (ZMod 2) E (1 + b * t₀) = 0 →
        S3 E a b = 2 ^ (m + 1) ∨ S3 E a b = -(2 ^ (m + 1))) := by
  have hndvd : ¬ (3 ∣ Fintype.card E - 1) := by
    rw [hcard]
    intro hdvd
    exact (Nat.Prime.coprime_iff_not_dvd (by decide)).mp (coprime_three_two_pow_odd m) hdvd
  refine ⟨exists_unique_cube_root E hndvd ha, fun t₀ ht₀ => ?_⟩
  have ht₀0 : t₀ ≠ 0 := by
    intro h0; rw [h0] at ht₀; simp at ht₀
  have hP : ∀ t : E, a * t * (1 + a * t ^ 3) = 0 ↔ t = 0 ∨ t = t₀ := by
    intro t
    constructor
    · intro h
      rcases mul_eq_zero.mp h with h2 | h2
      · left; exact (mul_eq_zero.mp h2).resolve_left ha
      · right
        have h3 : a * t ^ 3 = 1 := eq_of_add_eq_zero_right h2
        have ht0 : t ≠ 0 := by
          intro h0; rw [h0] at h3; simp at h3
        have h5 : t ^ 3 = t₀ ^ 3 := by
          have : a * t ^ 3 = a * t₀ ^ 3 := by rw [h3, ht₀]
          exact mul_left_cancel₀ ha this
        have hu : (Units.mk0 t ht0) ^ 3 = (Units.mk0 t₀ ht₀0) ^ 3 := by
          ext
          rw [Units.val_pow_eq_pow_val, Units.val_pow_eq_pow_val, Units.val_mk0, Units.val_mk0]
          exact h5
        exact congrArg Units.val ((cube_bijective_on_units E hndvd).1 hu)
    · rintro (h | h)
      · rw [h]; simp
      · rw [h]
        have h3 : 1 + a * t₀ ^ 3 = 0 := by rw [ht₀]; exact add_self_eq_zero 1
        rw [h3, mul_zero]
  have hpol : S3 E a b ^ 2 = (Fintype.card E : ℤ) * (1 + psi E (1 + b * t₀)) := by
    rw [cubic_sum_sq_polar E a b,
        sum_ite_pair _ _ ht₀0 hP]
    have hp0 : psi E (a * 0 ^ 3 + b * 0) = 1 := by simp [psi_zero]
    have hp1 : psi E (a * t₀ ^ 3 + b * t₀) = psi E (1 + b * t₀) := by rw [ht₀]
    rw [hp0, hp1]
  constructor
  · intro htr1
    have hp : psi E (1 + b * t₀) = -1 := by simp [psi, htr1]
    have h2 : S3 E a b ^ 2 = 0 := by rw [hpol, hp]; ring
    exact sq_eq_zero_iff.mp h2
  · intro htr0
    have hp : psi E (1 + b * t₀) = 1 := by simp [psi, htr0]
    have h2 : S3 E a b ^ 2 = ((2 : ℤ) ^ (m + 1)) ^ 2 := by
      rw [hpol, hp, hcard]
      push_cast
      have h3 : (2 : ℤ) ^ (2 * m + 1) * 2 = (2 : ℤ) ^ (2 * m + 2) := by
        rw [← pow_succ]
      rw [h3]
      have h4 : (2 : ℤ) ^ (2 * m + 2) = ((2 : ℤ) ^ (m + 1)) ^ 2 := by
        rw [← pow_mul]
        congr 1
        ring
      rw [h4]
    exact sq_eq_sq_iff_eq_or_eq_neg.mp h2

/-- **Lemma `lem:cubic`(ii), non-cube case**: for `|E| = 2^{2m}` (`m ≥ 1`) and `a ∉ (Eˣ)³`,
    `S_3(a,b) = ±2^m` for every `b`. -/
theorem cubic_sum_even_degree_noncube (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m)) {a : E} (ha : a ≠ 0) (b : E)
    (hnc : ∀ t : E, a * t ^ 3 ≠ 1) :
    S3 E a b = 2 ^ m ∨ S3 E a b = -(2 ^ m) := by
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
  have h2 : S3 E a b ^ 2 = ((2 : ℤ) ^ m) ^ 2 := by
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
    S3 E a b = 0 ∨ S3 E a b = 2 ^ (m + 1) ∨ S3 E a b = -(2 ^ (m + 1)) := by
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
  have hS : S3 E a b ^ 2 = (Fintype.card E : ℤ) *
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
    have h2 : S3 E a b ^ 2 = 0 := by rw [hS, h, mul_zero]
    exact sq_eq_zero_iff.mp h2
  · right
    have h2 : S3 E a b ^ 2 = ((2 : ℤ) ^ (m + 1)) ^ 2 := by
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

end Cubic

/-! ## Part III: Proposition `prop:walsh2adic` — exact 2-adic Walsh congruences -/

section Walsh

open Classical

lemma ite_eq_of {c : Prop} [Decidable c] {a b : ℤ} (hc : c) : (if c then a else b) = a := by
  split_ifs; rfl

lemma ite_eq_of_not {c : Prop} [Decidable c] {a b : ℤ} (hc : ¬ c) : (if c then a else b) = b := by
  split_ifs; rfl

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

/-- The general finite-field Walsh sum attached to `A, B, C_0 : E → E` and `(u, w) ∈ E × E`. -/
noncomputable def walshSum (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (A B C0 : E → E) (u w : E) : ℤ :=
  ∑ x : E, psi E (u * x) * S3 E (A x) (w + B x + C0 x)

lemma S3_zero_eq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] (L : E) :
    S3 E 0 L = if L = 0 then (Fintype.card E : ℤ) else 0 := by
  unfold S3
  have h1 : ∀ y : E, 0 * y ^ 3 + L * y = L * y := fun y => by ring
  simp_rw [h1]
  exact sum_psi_mul E L

lemma S3_zero_term_modEq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m + 1))
    (L : E) :
    S3 E 0 L ≡ 0 [ZMOD ((2 : ℤ) ^ (m + 2))] := by
  rw [S3_zero_eq E L]
  by_cases hL : L = 0
  · rw [ite_eq_of hL, hcard]
    push_cast
    rw [Int.modEq_iff_dvd]
    have h2 : ((2 : ℤ) ^ (2 * m + 1)) = ((2 : ℤ) ^ (m + 2)) * ((2 : ℤ) ^ (m - 1)) := by
      rw [← pow_add]
      congr 1
      omega
    refine ⟨-((2 : ℤ) ^ (m - 1)), ?_⟩
    rw [h2]
    ring
  · rw [ite_eq_of_not hL]

lemma S3_odd_term_modEq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {m : ℕ} (hcard : Fintype.card E = 2 ^ (2 * m + 1))
    {a : E} (ha : a ≠ 0) {t₀ : E} (ht₀ : a * t₀ ^ 3 = 1) (L : E) :
    S3 E a L ≡ (2 : ℤ) ^ (m + 1) *
      (1 + ((Algebra.trace (ZMod 2) E (1 + L * t₀)).val : ℤ)) [ZMOD ((2 : ℤ) ^ (m + 2))] := by
  obtain ⟨_, hval⟩ := cubic_sum_odd_degree_exact E hcard ha L
  obtain ⟨h1, h0⟩ := hval t₀ ht₀
  rcases zmod2_cases (Algebra.trace (ZMod 2) E (1 + L * t₀)) with htr | htr
  · have hv : ((Algebra.trace (ZMod 2) E (1 + L * t₀)).val : ℤ) = 0 := by rw [htr]; decide
    rw [hv]
    simp only [add_zero, mul_one]
    rcases h0 htr with hS | hS
    · rw [hS]
    · rw [hS]
      exact neg_two_pow_modEq (m + 1)
  · have hv : ((Algebra.trace (ZMod 2) E (1 + L * t₀)).val : ℤ) = 1 := by rw [htr]; decide
    rw [hv, h1 htr]
    have h2 : (1 : ℤ) + 1 = 2 := by norm_num
    rw [h2, Int.modEq_iff_dvd]
    refine ⟨1, ?_⟩
    rw [two_pow_succ_mul (m + 1)]
    ring

/-- The `2^{m+1}`-scaled trace term appearing in the odd-degree Walsh congruence. -/
noncomputable def oddT (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (m : ℕ) (B C0 Ainv3 : E → E) (v x : E) : ℤ :=
  (2 : ℤ) ^ (m + 1) *
    (1 + ((Algebra.trace (ZMod 2) E (1 + (v + B x + C0 x) * Ainv3 x)).val : ℤ))

lemma oddT_shift (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    (m : ℕ) (B C0 Ainv3 : E → E) (u v x : E) :
    psi E (u * x) * oddT E m B C0 Ainv3 v x ≡
      psi E (u * x) * oddT E m B C0 Ainv3 0 x +
        (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (v * Ainv3 x)).val : ℤ)
      [ZMOD ((2 : ℤ) ^ (m + 2))] := by
  set A0 : ZMod 2 := Algebra.trace (ZMod 2) E (1 + (0 + B x + C0 x) * Ainv3 x)
  set Bv : ZMod 2 := Algebra.trace (ZMod 2) E (v * Ainv3 x)
  have htr : Algebra.trace (ZMod 2) E (1 + (v + B x + C0 x) * Ainv3 x) = A0 + Bv := by
    rw [← map_add]
    congr 1
    ring
  have hval : ((Algebra.trace (ZMod 2) E (1 + (v + B x + C0 x) * Ainv3 x)).val : ℤ) ≡
      (A0.val : ℤ) + (Bv.val : ℤ) [ZMOD (2 : ℤ)] := by
    rw [htr]
    exact zmod2_val_add A0 Bv
  have hval2 : (1 : ℤ) + ((Algebra.trace (ZMod 2) E (1 + (v + B x + C0 x) * Ainv3 x)).val : ℤ) ≡
      (1 : ℤ) + (A0.val : ℤ) + (Bv.val : ℤ) [ZMOD (2 : ℤ)] := by
    have hh : (1 : ℤ) + ((Algebra.trace (ZMod 2) E (1 + (v + B x + C0 x) * Ainv3 x)).val : ℤ) ≡
        (1 : ℤ) + ((A0.val : ℤ) + (Bv.val : ℤ)) [ZMOD (2 : ℤ)] := hval.add_left 1
    have h2 : (1 : ℤ) + ((A0.val : ℤ) + (Bv.val : ℤ)) =
        (1 : ℤ) + (A0.val : ℤ) + (Bv.val : ℤ) := by ring
    rwa [h2] at hh
  have h3 := modEq_mul_two_pow (k := m + 1) hval2
  have h4 : (2 : ℤ) ^ (m + 1) * ((1 : ℤ) + (A0.val : ℤ) + (Bv.val : ℤ)) =
      (2 : ℤ) ^ (m + 1) * (1 + (A0.val : ℤ)) + (2 : ℤ) ^ (m + 1) * (Bv.val : ℤ) := by ring
  have h5 : oddT E m B C0 Ainv3 v x ≡
      oddT E m B C0 Ainv3 0 x + (2 : ℤ) ^ (m + 1) * (Bv.val : ℤ) [ZMOD ((2 : ℤ) ^ (m + 2))] := by
    unfold oddT
    rw [h4] at h3
    exact h3
  have h6 := h5.mul_left (psi E (u * x))
  have h7 : psi E (u * x) * (oddT E m B C0 Ainv3 0 x + (2 : ℤ) ^ (m + 1) * (Bv.val : ℤ)) =
      psi E (u * x) * oddT E m B C0 Ainv3 0 x +
        (2 : ℤ) ^ (m + 1) * (psi E (u * x) * (Bv.val : ℤ)) := by ring
  rw [h7] at h6
  have h8 := modEq_mul_two_pow (k := m + 1) (psi_mul_modEq_two E (u * x) (Bv.val : ℤ))
  exact h6.trans ((Int.ModEq.refl _).add h8)

noncomputable def walshF (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] (m : ℕ) (A B C0 Ainv3 : E → E) (u v x : E) : ℤ :=
  if A x ≠ 0 then psi E (u * x) * oddT E m B C0 Ainv3 v x else 0

lemma walsh_odd_approx (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m + 1))
    (A B C0 Ainv3 : E → E) (hAinv : ∀ x : E, A x ≠ 0 → A x * (Ainv3 x) ^ 3 = 1)
    (u v : E) :
    walshSum E A B C0 u v ≡ ∑ x : E, walshF E m A B C0 Ainv3 u v x
      [ZMOD ((2 : ℤ) ^ (m + 2))] := by
  unfold walshSum
  refine intModEq_sum Finset.univ _ _ _ fun x _ => ?_
  by_cases hAx : A x ≠ 0
  · have hmod := S3_odd_term_modEq E hcard hAx (hAinv x hAx) (v + B x + C0 x)
    have hmul := hmod.mul_left (psi E (u * x))
    have hw : walshF E m A B C0 Ainv3 u v x = psi E (u * x) * oddT E m B C0 Ainv3 v x := by
      unfold walshF
      rw [ite_eq_of hAx]
    rw [hw]
    exact hmul
  · have hA0 : A x = 0 := not_not.mp hAx
    have hmod := S3_zero_term_modEq E hm hcard (v + B x + C0 x)
    have hmul := hmod.mul_left (psi E (u * x))
    rw [mul_zero] at hmul
    have hw : walshF E m A B C0 Ainv3 u v x = 0 := by
      unfold walshF
      rw [ite_eq_of_not hAx]
    rw [hw, hA0]
    exact hmul

/-- **Proposition `prop:walsh2adic`(i)**: for `|E| = 2^{2m+1}` (`m ≥ 1`) the Walsh sum is
    divisible by `2^{m+1}` and satisfies the exact congruence modulo `2^{m+2}` whose `w`-linear
    coefficient is the trace of `w · ∑_{A(x) ≠ 0} A(x)^{-1/3}`. -/
theorem walsh_congr_odd_degree (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 1 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m + 1))
    (A sqrtB C0 : E → E) (Ainv3 : E → E)
    (hAinv : ∀ x : E, A x ≠ 0 → A x * (Ainv3 x) ^ 3 = 1)
    (u w : E) :
    (2 ^ (m + 1) : ℤ) ∣ walshSum E A sqrtB C0 u w ∧
    walshSum E A sqrtB C0 u w ≡
      walshSum E A sqrtB C0 u 0 +
        2 ^ (m + 1) * ((Algebra.trace (ZMod 2) E
          (w * ∑ x ∈ Finset.univ.filter (fun x : E => A x ≠ 0), Ainv3 x)).val : ℤ)
      [ZMOD (2 ^ (m + 2))] := by
  set U : Finset E := Finset.univ.filter (fun x : E => A x ≠ 0)
  constructor
  · -- divisibility
    have hdvd : ∀ x : E, (2 ^ (m + 1) : ℤ) ∣
        psi E (u * x) * S3 E (A x) (w + sqrtB x + C0 x) := by
      intro x
      by_cases hAx : A x ≠ 0
      · obtain ⟨_, hval⟩ := cubic_sum_odd_degree_exact E hcard hAx (w + sqrtB x + C0 x)
        obtain ⟨h1, h0⟩ := hval (Ainv3 x) (hAinv x hAx)
        have hS : (2 ^ (m + 1) : ℤ) ∣ S3 E (A x) (w + sqrtB x + C0 x) := by
          rcases zmod2_cases (Algebra.trace (ZMod 2) E
              (1 + (w + sqrtB x + C0 x) * Ainv3 x)) with htr | htr
          · rcases h0 htr with h | h
            · simp only [h, dvd_refl]
            · simp only [h, dvd_neg, dvd_refl]
          · simp only [h1 htr, dvd_zero]
        obtain ⟨k, hk⟩ := hS
        exact ⟨k * psi E (u * x), by rw [hk]; ring⟩
      · have hA0 : A x = 0 := not_not.mp hAx
        rw [hA0, S3_zero_eq E (w + sqrtB x + C0 x)]
        by_cases hL : w + sqrtB x + C0 x = 0
        · rw [ite_eq_of hL, hcard]
          push_cast
          refine ⟨psi E (u * x) * (2 : ℤ) ^ m, ?_⟩
          have h2 : ((2 : ℤ) ^ (2 * m + 1)) = ((2 : ℤ) ^ (m + 1)) * ((2 : ℤ) ^ m) := by
            rw [← pow_add]
            congr 1
            ring
          rw [h2]
          ring
        · rw [ite_eq_of_not hL, mul_zero]
          exact dvd_zero _
    exact Finset.dvd_sum fun x _ => hdvd x
  · -- congruence
    have h1 := walsh_odd_approx E hm hcard A sqrtB C0 Ainv3 hAinv u w
    have h1' := walsh_odd_approx E hm hcard A sqrtB C0 Ainv3 hAinv u 0
    have h2 : (∑ x : E, walshF E m A sqrtB C0 Ainv3 u w x) ≡
        (∑ x : E, walshF E m A sqrtB C0 Ainv3 u 0 x) +
          (2 : ℤ) ^ (m + 1) *
            ∑ x ∈ U, ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ)
        [ZMOD ((2 : ℤ) ^ (m + 2))] := by
      have hterm : ∀ x : E, walshF E m A sqrtB C0 Ainv3 u w x ≡
          walshF E m A sqrtB C0 Ainv3 u 0 x +
            (if A x ≠ 0 then (2 : ℤ) ^ (m + 1) *
              ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ) else 0)
          [ZMOD ((2 : ℤ) ^ (m + 2))] := by
        intro x
        by_cases hAx : A x ≠ 0
        · have hw1 : walshF E m A sqrtB C0 Ainv3 u w x =
              psi E (u * x) * oddT E m sqrtB C0 Ainv3 w x := by
            unfold walshF
            rw [ite_eq_of hAx]
          have hw2 : walshF E m A sqrtB C0 Ainv3 u 0 x =
              psi E (u * x) * oddT E m sqrtB C0 Ainv3 0 x := by
            unfold walshF
            rw [ite_eq_of hAx]
          have hw3 : (if A x ≠ 0 then (2 : ℤ) ^ (m + 1) *
              ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ) else 0) =
              (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ) :=
            ite_eq_of hAx
          rw [hw1, hw2, hw3]
          exact oddT_shift E m sqrtB C0 Ainv3 u w x
        · have hw1 : walshF E m A sqrtB C0 Ainv3 u w x = 0 := by
            unfold walshF
            rw [ite_eq_of_not hAx]
          have hw2 : walshF E m A sqrtB C0 Ainv3 u 0 x = 0 := by
            unfold walshF
            rw [ite_eq_of_not hAx]
          have hw3 : (if A x ≠ 0 then (2 : ℤ) ^ (m + 1) *
              ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ) else 0) = 0 :=
            ite_eq_of_not hAx
          rw [hw1, hw2, hw3, add_zero]
      have hsum := intModEq_sum Finset.univ _ _ ((2 : ℤ) ^ (m + 2)) (fun x _ => hterm x)
      rw [Finset.sum_add_distrib] at hsum
      have hsum2 : (∑ x : E, if A x ≠ 0 then (2 : ℤ) ^ (m + 1) *
            ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ) else 0) =
          (2 : ℤ) ^ (m + 1) *
            ∑ x ∈ U, ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ) := by
        rw [← Finset.sum_filter, Finset.mul_sum]
      rw [hsum2] at hsum
      exact hsum
    have h4 : (2 : ℤ) ^ (m + 1) *
          ∑ x ∈ U, ((Algebra.trace (ZMod 2) E (w * Ainv3 x)).val : ℤ) ≡
        (2 : ℤ) ^ (m + 1) *
          ((Algebra.trace (ZMod 2) E (w * ∑ x ∈ U, Ainv3 x)).val : ℤ)
        [ZMOD ((2 : ℤ) ^ (m + 2))] := by
      refine modEq_mul_two_pow (k := m + 1) ?_
      rw [Finset.mul_sum, map_sum]
      exact (zmod2_val_sum U (fun x => Algebra.trace (ZMod 2) E (w * Ainv3 x))).symm
    exact h1.trans (h2.trans (h1'.symm.add h4))

/-- The number of `x` with `A(x) ≠ 0` and `A(x) ∉ (Eˣ)³`. -/
noncomputable def Nnc (E : Type*) [Field E] [Fintype E] [DecidableEq E] (A : E → E) : ℕ :=
  (Finset.univ.filter (fun x : E => A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1)).card

/-- The sum of those `x`. -/
noncomputable def Xnc (E : Type*) [Field E] [Fintype E] [DecidableEq E] (A : E → E) : E :=
  ∑ x ∈ Finset.univ.filter (fun x : E => A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1), x

lemma S3_even_term_modEq (E : Type*) [Field E] [Fintype E] [CharP E 2] [Algebra (ZMod 2) E]
    [DecidableEq E] {m : ℕ} (hm : 1 ≤ m) (hcard : Fintype.card E = 2 ^ (2 * m))
    (A : E → E) (u x L : E) :
    psi E (u * x) * S3 E (A x) L ≡
      (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then (2 : ℤ) ^ m else 0)
      [ZMOD ((2 : ℤ) ^ (m + 1))] := by
  by_cases hA : A x ≠ 0
  · by_cases hnc : ∀ t : E, A x * t ^ 3 ≠ 1
    · have hP : A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 := ⟨hA, hnc⟩
      rw [ite_eq_of hP]
      have hS2 := cubic_sum_even_degree_noncube E hm hcard hA L hnc
      rcases hS2 with hS | hS
      · rw [hS, mul_comm]
        have h := modEq_mul_two_pow (k := m) (psi_mul_modEq_two E (u * x) 1)
        simpa using h
      · rw [hS]
        have h1 : psi E (u * x) * -((2 : ℤ) ^ m) = -((2 : ℤ) ^ m * psi E (u * x)) := by ring
        rw [h1]
        have h := modEq_mul_two_pow (k := m) (psi_mul_modEq_two E (u * x) 1)
        simp only [mul_one] at h
        exact (Int.neg_modEq_neg.mpr h).trans (neg_two_pow_modEq m)
    · have hP : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => hnc h.2
      rw [ite_eq_of_not hP]
      have hc : ∃ t₁ : E, A x * t₁ ^ 3 = 1 := by
        by_contra hne
        exact hnc fun t ht => hne ⟨t, ht⟩
      have hS2 := cubic_sum_even_degree_cube E hm hcard hA L hc
      rcases hS2 with hS | hS | hS
      · rw [hS, mul_zero]
      · rw [hS, Int.modEq_iff_dvd]
        refine ⟨-psi E (u * x), by ring⟩
      · rw [hS, Int.modEq_iff_dvd]
        refine ⟨psi E (u * x), by ring⟩
  · have hP : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => hA h.1
    rw [ite_eq_of_not hP]
    have hA0 : A x = 0 := not_not.mp hA
    rw [hA0, S3_zero_eq E L]
    by_cases hL : L = 0
    · rw [ite_eq_of hL, hcard]
      push_cast
      rw [Int.modEq_iff_dvd]
      have h2 : ((2 : ℤ) ^ (2 * m)) = ((2 : ℤ) ^ (m + 1)) * ((2 : ℤ) ^ (m - 1)) := by
        rw [← pow_add]
        congr 1
        omega
      refine ⟨-psi E (u * x) * (2 : ℤ) ^ (m - 1), ?_⟩
      rw [h2]
      ring
    · rw [ite_eq_of_not hL, mul_zero]

/-- **Proposition `prop:walsh2adic`(ii), first congruence**: for `|E| = 2^{2m}` (`m ≥ 2`),
    `W(u,w) ≡ 2^m N_nc(A) mod 2^{m+1}` for every `(u,w)`. -/
theorem walsh_congr_even_degree_mod_2m1 (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 2 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (A sqrtB C0 : E → E) (u w : E) :
    walshSum E A sqrtB C0 u w ≡
      (2 : ℤ) ^ m * ((Nnc E A : ℕ) : ℤ)
      [ZMOD ((2 : ℤ) ^ (m + 1))] := by
  have hm1 : 1 ≤ m := by omega
  have hsum : walshSum E A sqrtB C0 u w ≡
      ∑ x : E, (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then (2 : ℤ) ^ m else 0)
      [ZMOD ((2 : ℤ) ^ (m + 1))] := by
    unfold walshSum
    refine intModEq_sum Finset.univ _ _ _ fun x _ => ?_
    exact S3_even_term_modEq E hm1 hcard A u x (w + sqrtB x + C0 x)
  have hval : (∑ x : E, if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then (2 : ℤ) ^ m else 0) =
      (2 : ℤ) ^ m * ((Nnc E A : ℕ) : ℤ) := by
    rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
    unfold Nnc
    ring
  rw [hval] at hsum
  exact hsum

lemma S3_even_diff_term_modEq (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 2 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (A : E → E) (u x L : E) :
    (psi E (u * x) - 1) * S3 E (A x) L ≡
      (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then
        (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (u * x)).val : ℤ) else 0)
      [ZMOD ((2 : ℤ) ^ (m + 2))] := by
  have hm1 : 1 ≤ m := by omega
  set v : ℤ := ((Algebra.trace (ZMod 2) E (u * x)).val : ℤ)
  have hpsi : psi E (u * x) - 1 = -2 * v := by
    have hv := psi_eq_one_sub_two_val E (u * x)
    linarith
  by_cases hA : A x ≠ 0
  · by_cases hnc : ∀ t : E, A x * t ^ 3 ≠ 1
    · have hP : A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 := ⟨hA, hnc⟩
      rw [ite_eq_of hP]
      have hS2 := cubic_sum_even_degree_noncube E hm1 hcard hA L hnc
      rcases hS2 with hS | hS
      · rw [hS, hpsi]
        have h1 : -2 * v * ((2 : ℤ) ^ m) = ((2 : ℤ) ^ (m + 1)) * (-(1 * v)) := by
          have hp : ((2 : ℤ) ^ (m + 1)) = ((2 : ℤ) ^ m) * 2 := pow_succ 2 m
          rw [hp]
          ring
        rw [h1]
        exact modEq_mul_two_pow (k := m + 1) (neg_mul_modEq_two (v := v) (Or.inl rfl))
      · rw [hS, hpsi]
        have h1 : -2 * v * -((2 : ℤ) ^ m) = ((2 : ℤ) ^ (m + 1)) * (-(-1 * v)) := by
          have hp : ((2 : ℤ) ^ (m + 1)) = ((2 : ℤ) ^ m) * 2 := pow_succ 2 m
          rw [hp]
          ring
        rw [h1]
        exact modEq_mul_two_pow (k := m + 1) (neg_mul_modEq_two (v := v) (Or.inr rfl))
    · have hP : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => hnc h.2
      rw [ite_eq_of_not hP]
      have hc : ∃ t₁ : E, A x * t₁ ^ 3 = 1 := by
        by_contra hne
        exact hnc fun t ht => hne ⟨t, ht⟩
      have hS2 := cubic_sum_even_degree_cube E hm1 hcard hA L hc
      have hp2 : ((2 : ℤ) ^ (m + 2)) = ((2 : ℤ) ^ (m + 1)) * 2 := pow_succ 2 (m + 1)
      rcases hS2 with hS | hS | hS
      · rw [hS, mul_zero]
      · rw [hS, hpsi, Int.modEq_iff_dvd]
        refine ⟨v, ?_⟩
        rw [hp2]
        ring
      · rw [hS, hpsi, Int.modEq_iff_dvd]
        refine ⟨-v, ?_⟩
        rw [hp2]
        ring
  · have hP : ¬ (A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1) := fun h => hA h.1
    rw [ite_eq_of_not hP]
    have hA0 : A x = 0 := not_not.mp hA
    rw [hA0, S3_zero_eq E L]
    by_cases hL : L = 0
    · rw [ite_eq_of hL, hcard]
      push_cast
      rw [Int.modEq_iff_dvd]
      have h2 : ((2 : ℤ) ^ (2 * m)) = ((2 : ℤ) ^ (m + 2)) * ((2 : ℤ) ^ (m - 2)) := by
        rw [← pow_add]
        congr 1
        omega
      refine ⟨-(psi E (u * x) - 1) * (2 : ℤ) ^ (m - 2), ?_⟩
      rw [h2]
      ring
    · rw [ite_eq_of_not hL, mul_zero]

/-- **Proposition `prop:walsh2adic`(ii), second congruence**: for `|E| = 2^{2m}` (`m ≥ 2`)
    and `N_nc(A)` even, `(W(u,w) - W(0,w)) ≡ 2^{m+1} Tr(u X_nc(A)) mod 2^{m+2}`. -/
theorem walsh_diff_even_degree_mod_2m2 (E : Type*) [Field E] [Fintype E] [CharP E 2]
    [Algebra (ZMod 2) E] [DecidableEq E] {m : ℕ} (hm : 2 ≤ m)
    (hcard : Fintype.card E = 2 ^ (2 * m))
    (A sqrtB C0 : E → E) (u w : E)
    (heven : Even (Nnc E A)) :
    walshSum E A sqrtB C0 u w - walshSum E A sqrtB C0 0 w ≡
      (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (u * Xnc E A)).val : ℤ)
      [ZMOD ((2 : ℤ) ^ (m + 2))] := by
  have _ := heven
  have hsub : walshSum E A sqrtB C0 u w - walshSum E A sqrtB C0 0 w =
      ∑ x : E, (psi E (u * x) - 1) * S3 E (A x) (w + sqrtB x + C0 x) := by
    unfold walshSum
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun x _ => ?_
    have hz : psi E (0 * x) = 1 := by simp [psi_zero]
    rw [hz]
    ring
  rw [hsub]
  have hsum : (∑ x : E, (psi E (u * x) - 1) * S3 E (A x) (w + sqrtB x + C0 x)) ≡
      ∑ x : E, (if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then
        (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (u * x)).val : ℤ) else 0)
      [ZMOD ((2 : ℤ) ^ (m + 2))] := by
    refine intModEq_sum Finset.univ _ _ _ fun x _ => ?_
    exact S3_even_diff_term_modEq E hm hcard A u x (w + sqrtB x + C0 x)
  have hval : (∑ x : E, if A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1 then
        (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (u * x)).val : ℤ) else 0) =
      (2 : ℤ) ^ (m + 1) *
        ∑ x ∈ Finset.univ.filter (fun x : E => A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1),
          ((Algebra.trace (ZMod 2) E (u * x)).val : ℤ) := by
    rw [← Finset.sum_filter, Finset.mul_sum]
  rw [hval] at hsum
  have h4 : (2 : ℤ) ^ (m + 1) *
        ∑ x ∈ Finset.univ.filter (fun x : E => A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1),
          ((Algebra.trace (ZMod 2) E (u * x)).val : ℤ) ≡
      (2 : ℤ) ^ (m + 1) * ((Algebra.trace (ZMod 2) E (u * Xnc E A)).val : ℤ)
      [ZMOD ((2 : ℤ) ^ (m + 2))] := by
    refine modEq_mul_two_pow (k := m + 1) ?_
    unfold Xnc
    rw [Finset.mul_sum, map_sum]
    exact (zmod2_val_sum
      (Finset.univ.filter (fun x : E => A x ≠ 0 ∧ ∀ t : E, A x * t ^ 3 ≠ 1))
      (fun x => Algebra.trace (ZMod 2) E (u * x))).symm
  exact hsum.trans h4

end Walsh

/-! ## Part IV: Proposition `prop:J4` — automatic non-vanishing of `J_4` -/

section J4

/-- First elementary symmetric function of the four arguments. -/
def e1 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K := h₁ + h₂ + h₃ + h₄

/-- Second elementary symmetric function of the four arguments. -/
def e2 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K :=
  h₁ * h₂ + h₁ * h₃ + h₁ * h₄ + h₂ * h₃ + h₂ * h₄ + h₃ * h₄

/-- Third elementary symmetric function of the four arguments. -/
def e3 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K :=
  h₁ * h₂ * h₃ + h₁ * h₂ * h₄ + h₁ * h₃ * h₄ + h₂ * h₃ * h₄

/-- Fourth elementary symmetric function of the four arguments. -/
def e4 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K := h₁ * h₂ * h₃ * h₄

/-- The quartic invariant `J_4(h) = e_2(h)² + e_1(h) e_3(h)`. -/
def J4 {K : Type*} [Field K] (h₁ h₂ h₃ h₄ : K) : K :=
  e2 h₁ h₂ h₃ h₄ ^ 2 + e1 h₁ h₂ h₃ h₄ * e3 h₁ h₂ h₃ h₄

lemma e1_add_shift {K : Type*} [Field K] [CharP K 2] (h₁ h₂ h₃ h₄ c : K) :
    e1 (h₁ + c) (h₂ + c) (h₃ + c) (h₄ + c) = e1 h₁ h₂ h₃ h₄ := by
  dsimp [e1]
  have h : (h₁ + c) + (h₂ + c) + (h₃ + c) + (h₄ + c) =
      (h₁ + h₂ + h₃ + h₄) + (2 : K) * (2 * c) := by ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

lemma e2_add_shift {K : Type*} [Field K] [CharP K 2] (h₁ h₂ h₃ h₄ c : K) :
    e2 (h₁ + c) (h₂ + c) (h₃ + c) (h₄ + c) = e2 h₁ h₂ h₃ h₄ + c * e1 h₁ h₂ h₃ h₄ := by
  dsimp [e1, e2]
  have h : (h₁ + c) * (h₂ + c) + (h₁ + c) * (h₃ + c) + (h₁ + c) * (h₄ + c) +
      (h₂ + c) * (h₃ + c) + (h₂ + c) * (h₄ + c) + (h₃ + c) * (h₄ + c) =
      (h₁ * h₂ + h₁ * h₃ + h₁ * h₄ + h₂ * h₃ + h₂ * h₄ + h₃ * h₄) +
      c * (h₁ + h₂ + h₃ + h₄) + (2 : K) * (c * (h₁ + h₂ + h₃ + h₄) + 3 * c ^ 2) := by ring
  rw [h, two_eq_zero K, zero_mul, add_zero]

/-- **Equianharmonic (`J_4 = 0`) forces a primitive cube root of unity**: over ANY
    characteristic-`2` field `K`, if `y₁, y₂, y₃` are three pairwise distinct nonzero roots of
    the equianharmonic quartic `y⁴ + e₁ y³ + e₄ = 0` with `e₁ ≠ 0, e₄ ≠ 0`, then
    `ω = (w₃ + w₁)/(w₂ + w₁)` (where `w_i = y_i⁻¹`) satisfies `ω² + ω + 1 = 0` and `ω ≠ 1`. -/
theorem j4_zero_forces_cube_root_of_unity {K : Type*} [Field K] [CharP K 2]
    (E₁ E₄ y₁ y₂ y₃ : K)
    (hE₁ : E₁ ≠ 0) (hE₄ : E₄ ≠ 0)
    (hy₁ : y₁ ≠ 0) (hy₂ : y₂ ≠ 0) (hy₃ : y₃ ≠ 0)
    (h12 : y₁ ≠ y₂) (h13 : y₁ ≠ y₃) (h23 : y₂ ≠ y₃)
    (hr₁ : y₁ ^ 4 + E₁ * y₁ ^ 3 + E₄ = 0)
    (hr₂ : y₂ ^ 4 + E₁ * y₂ ^ 3 + E₄ = 0)
    (hr₃ : y₃ ^ 4 + E₁ * y₃ ^ 3 + E₄ = 0) :
    ∃ ω : K, ω ^ 2 + ω + 1 = 0 ∧ ω ≠ 1 := by
  let w₁ : K := y₁⁻¹
  let w₂ : K := y₂⁻¹
  let w₃ : K := y₃⁻¹
  have hw_eq : ∀ y : K, y ≠ 0 → y ^ 4 + E₁ * y ^ 3 + E₄ = 0 →
      E₄ * (y⁻¹) ^ 4 + E₁ * y⁻¹ + 1 = 0 := by
    intro y hy hr
    have hmul : (y⁻¹) ^ 4 * (y ^ 4 + E₁ * y ^ 3 + E₄) = 0 := by rw [hr, mul_zero]
    have hexp : (y⁻¹) ^ 4 * (y ^ 4 + E₁ * y ^ 3 + E₄) = E₄ * (y⁻¹) ^ 4 + E₁ * y⁻¹ + 1 := by
      field_simp [hy]
      ring
    rw [← hexp]
    exact hmul
  have hw₁ : E₄ * w₁ ^ 4 + E₁ * w₁ + 1 = 0 := hw_eq y₁ hy₁ hr₁
  have hw₂ : E₄ * w₂ ^ 4 + E₁ * w₂ + 1 = 0 := hw_eq y₂ hy₂ hr₂
  have hw₃ : E₄ * w₃ ^ 4 + E₁ * w₃ + 1 = 0 := hw_eq y₃ hy₃ hr₃
  have hpow4 : ∀ a b : K, (a + b) ^ 4 = a ^ 4 + b ^ 4 := by
    intro a b
    have h : (a + b) ^ 4 = a ^ 4 + b ^ 4 +
        (2 : K) * (2 * a ^ 3 * b + 3 * a ^ 2 * b ^ 2 + 2 * a * b ^ 3) := by ring
    rw [h, two_eq_zero K, zero_mul, add_zero]
  let u₂ : K := w₂ + w₁
  let u₃ : K := w₃ + w₁
  have hu₂_ne : u₂ ≠ 0 := by
    intro h
    have h1 : w₂ = w₁ := eq_of_add_eq_zero h
    exact h12 (inv_injective h1.symm)
  have hu₃_ne : u₃ ≠ 0 := by
    intro h
    have h1 : w₃ = w₁ := eq_of_add_eq_zero h
    exact h13 (inv_injective h1.symm)
  have hu23 : u₂ ≠ u₃ := by
    intro h
    have h1 : w₂ = w₃ := by
      have h2 : w₂ + w₁ = w₃ + w₁ := h
      exact add_right_cancel h2
    exact h23 (inv_injective h1)
  have hu_cube : ∀ w : K, E₄ * w ^ 4 + E₁ * w + 1 = 0 → w + w₁ ≠ 0 →
      (w + w₁) ^ 3 = E₁ * E₄⁻¹ := by
    intro w hw hne
    have hsum : E₄ * (w + w₁) ^ 4 + E₁ * (w + w₁) = 0 := by
      rw [hpow4]
      have h1 : (E₄ * w ^ 4 + E₁ * w + 1) + (E₄ * w₁ ^ 4 + E₁ * w₁ + 1) =
          E₄ * (w ^ 4 + w₁ ^ 4) + E₁ * (w + w₁) + (2 : K) * 1 := by ring
      rw [hw, hw₁, zero_add, two_eq_zero K, zero_mul, add_zero] at h1
      exact h1.symm
    have hfac : (w + w₁) * (E₄ * (w + w₁) ^ 3 + E₁) = 0 := by
      have h1 : (w + w₁) * (E₄ * (w + w₁) ^ 3 + E₁) = E₄ * (w + w₁) ^ 4 + E₁ * (w + w₁) := by ring
      rw [h1, hsum]
    have hzero : E₄ * (w + w₁) ^ 3 + E₁ = 0 := (mul_eq_zero.mp hfac).resolve_left hne
    have heq : E₄ * (w + w₁) ^ 3 = E₁ := eq_of_add_eq_zero hzero
    calc (w + w₁) ^ 3 = E₄⁻¹ * (E₄ * (w + w₁) ^ 3) := by field_simp [hE₄]
      _ = E₄⁻¹ * E₁ := by rw [heq]
      _ = E₁ * E₄⁻¹ := mul_comm _ _
  have hc₂ : u₂ ^ 3 = E₁ * E₄⁻¹ := hu_cube w₂ hw₂ hu₂_ne
  have hc₃ : u₃ ^ 3 = E₁ * E₄⁻¹ := hu_cube w₃ hw₃ hu₃_ne
  refine ⟨u₃ / u₂, ?_, ?_⟩
  · have hcube1 : (u₃ / u₂) ^ 3 = 1 := by
      rw [div_pow, hc₃, hc₂, div_self (mul_ne_zero hE₁ (inv_ne_zero hE₄))]
    have hsub : (u₃ / u₂) ^ 3 + 1 = 0 := by rw [hcube1, add_self_eq_zero]
    have hfac : (u₃ / u₂ + 1) * ((u₃ / u₂) ^ 2 + (u₃ / u₂) + 1) = 0 := by
      have h1 : (u₃ / u₂ + 1) * ((u₃ / u₂) ^ 2 + (u₃ / u₂) + 1) =
          (u₃ / u₂) ^ 3 + 1 + (2 : K) * ((u₃ / u₂) ^ 2 + (u₃ / u₂)) := by ring
      rw [h1, hsub, two_eq_zero K, zero_mul, add_zero]
    have hne1 : u₃ / u₂ + 1 ≠ 0 := by
      intro h0
      have h1 : u₃ / u₂ = 1 := eq_of_add_eq_zero h0
      have h2 : u₃ = u₂ := (div_eq_one_iff_eq hu₂_ne).mp h1
      exact hu23 h2.symm
    exact (mul_eq_zero.mp hfac).resolve_left hne1
  · intro h1
    exact hu23 ((div_eq_one_iff_eq hu₂_ne).mp h1).symm

/-- **No primitive cube root of unity in odd degree**: if `Odd (Module.finrank (ZMod 2) F)` then
    `X² + X + 1` has no root in `F`. -/
theorem odd_finrank_no_prim_cube_root (F : Type*) [Field F] [Fintype F] [CharP F 2]
    [Algebra (ZMod 2) F] (hodd : Odd (Module.finrank (ZMod 2) F)) (ω : F) :
    ω ^ 2 + ω + 1 ≠ 0 := by
  have hndvd : ¬ (3 ∣ Fintype.card F - 1) := by
    have hcard : Fintype.card F = 2 ^ Module.finrank (ZMod 2) F := by
      rw [Module.card_eq_pow_finrank (K := ZMod 2), ZMod.card]
    rw [hcard]
    obtain ⟨k, hk⟩ := hodd
    rw [hk]
    intro hdvd
    exact (Nat.Prime.coprime_iff_not_dvd (by decide)).mp (coprime_three_two_pow_odd k) hdvd
  classical
  exact no_prim_cube_root_of_not_dvd_three F hndvd ω

/-- **Proposition `prop:J4`(ii)+(iii)**: over any finite field `F` of characteristic `2` with
    `Odd (Module.finrank (ZMod 2) F)`, the quartic invariant `J_4(h₁,h₂,h₃,h₄)` is nonzero for
    every pairwise distinct four-tuple. -/
theorem j4_nonvanishing_odd_finrank_all_distinct (F : Type*) [Field F] [Fintype F] [CharP F 2]
    [Algebra (ZMod 2) F] (hodd : Odd (Module.finrank (ZMod 2) F))
    (h₁ h₂ h₃ h₄ : F) (h12 : h₁ ≠ h₂) (h13 : h₁ ≠ h₃) (h14 : h₁ ≠ h₄)
    (h23 : h₂ ≠ h₃) (h24 : h₂ ≠ h₄) (h34 : h₃ ≠ h₄) :
    J4 h₁ h₂ h₃ h₄ ≠ 0 := by
  have _ := h14
  have _ := h24
  have _ := h34
  have hno := odd_finrank_no_prim_cube_root F hodd
  set E1 : F := e1 h₁ h₂ h₃ h₄
  set E2 : F := e2 h₁ h₂ h₃ h₄
  set E3 : F := e3 h₁ h₂ h₃ h₄
  set Q : F → F := fun x => x ^ 4 + E1 * x ^ 3 + E2 * x ^ 2 + E3 * x + e4 h₁ h₂ h₃ h₄
  have hQ : ∀ x : F, (x + h₁) * (x + h₂) * (x + h₃) * (x + h₄) = Q x := by
    intro x
    dsimp [Q, E1, E2, E3, e1, e2, e3, e4]
    ring
  have hQ1 : Q h₁ = 0 := by
    have h1 : Q h₁ = (h₁ + h₁) * (h₁ + h₂) * (h₁ + h₃) * (h₁ + h₄) := (hQ h₁).symm
    rw [h1, add_self_eq_zero]
    ring
  have hQ2 : Q h₂ = 0 := by
    have h1 : Q h₂ = (h₂ + h₁) * (h₂ + h₂) * (h₂ + h₃) * (h₂ + h₄) := (hQ h₂).symm
    rw [h1, add_self_eq_zero]
    ring
  have hQ3 : Q h₃ = 0 := by
    have h1 : Q h₃ = (h₃ + h₁) * (h₃ + h₂) * (h₃ + h₃) * (h₃ + h₄) := (hQ h₃).symm
    rw [h1, add_self_eq_zero]
    ring
  have hQ4 : Q h₄ = 0 := by
    have h1 : Q h₄ = (h₄ + h₁) * (h₄ + h₂) * (h₄ + h₃) * (h₄ + h₄) := (hQ h₄).symm
    rw [h1, add_self_eq_zero]
    ring
  by_cases he1 : E1 = 0
  · -- Case `e₁ = 0`: the tuple is a parallelogram and `J₄ = (a² + ab + b²)²`.
    set a : F := h₂ + h₁
    set b : F := h₃ + h₁
    have ha0 : a ≠ 0 := fun h => h12 (eq_of_add_eq_zero h).symm
    have hb0 : b ≠ 0 := fun h => h13 (eq_of_add_eq_zero h).symm
    have he1' : e1 h₁ h₂ h₃ h₄ = 0 := he1
    have hh4 : h₄ = h₁ + h₂ + h₃ := by
      have h1 : (h₁ + h₂ + h₃) + h₄ = 0 := he1
      exact eq_of_add_eq_zero_right h1
    have h4eq : h₄ + h₁ = a + b := by
      dsimp [a, b]
      rw [hh4]
      ring
    have he2val : e2 h₁ h₂ h₃ h₄ = a ^ 2 + a * b + b ^ 2 := by
      have hs := e2_add_shift h₁ h₂ h₃ h₄ h₁
      have h1 : h₁ + h₁ = 0 := add_self_eq_zero h₁
      rw [h1, he1', mul_zero, add_zero] at hs
      rw [← hs]
      dsimp [a, b]
      rw [h4eq]
      dsimp [e2]
      have h2 : 0 * (h₂ + h₁) + 0 * (h₃ + h₁) + 0 * ((h₂ + h₁) + (h₃ + h₁)) +
          (h₂ + h₁) * (h₃ + h₁) + (h₂ + h₁) * ((h₂ + h₁) + (h₃ + h₁)) +
          (h₃ + h₁) * ((h₂ + h₁) + (h₃ + h₁)) =
          (h₂ + h₁) ^ 2 + (h₂ + h₁) * (h₃ + h₁) + (h₃ + h₁) ^ 2 +
          (2 : F) * ((h₂ + h₁) * (h₃ + h₁)) := by ring
      rw [h2, two_eq_zero F, zero_mul, add_zero]
    have hJeq : J4 h₁ h₂ h₃ h₄ = (a ^ 2 + a * b + b ^ 2) ^ 2 := by
      unfold J4
      rw [he2val, he1', zero_mul, add_zero]
    have hq : a ^ 2 + a * b + b ^ 2 ≠ 0 := by
      intro h0
      set ω : F := b * a⁻¹
      have hfac : a ^ 2 + a * b + b ^ 2 = a ^ 2 * (1 + ω + ω ^ 2) := by
        dsimp [ω]
        field_simp [ha0]
      rw [hfac] at h0
      have hz : 1 + ω + ω ^ 2 = 0 := (mul_eq_zero.mp h0).resolve_left (pow_ne_zero 2 ha0)
      have hz' : ω ^ 2 + ω + 1 = 0 := by
        calc ω ^ 2 + ω + 1 = 1 + ω + ω ^ 2 := by ring
          _ = 0 := hz
      exact hno ω hz'
    rw [hJeq]
    exact pow_ne_zero 2 hq
  · -- Case `e₁ ≠ 0`: `J₄ = 0` forces a primitive cube root of unity.
    intro hJ
    set x₀ : F := E2 / E1
    have hJ' : E2 ^ 2 = E1 * E3 := by
      have h1 : E2 ^ 2 + E1 * E3 = 0 := hJ
      exact eq_of_add_eq_zero h1
    have hc1 : E1 * x₀ + E2 = 0 := by
      have h1 : E1 * x₀ = E2 := mul_div_cancel₀ E2 he1
      rw [h1, add_self_eq_zero]
    have hc2 : E1 * x₀ ^ 2 + E3 = 0 := by
      have h1 : E1 * x₀ ^ 2 = E2 ^ 2 / E1 := by
        dsimp [x₀]
        field_simp [he1]
      rw [h1]
      have h2 : E2 ^ 2 / E1 + E3 = (E2 ^ 2 + E1 * E3) / E1 := by field_simp [he1]
      rw [h2, hJ', add_self_eq_zero, zero_div]
    have hshift : ∀ y : F, Q (y + x₀) = y ^ 4 + E1 * y ^ 3 + Q x₀ := by
      intro y
      dsimp [Q]
      have h1 : (y + x₀) ^ 4 + E1 * (y + x₀) ^ 3 + E2 * (y + x₀) ^ 2 + E3 * (y + x₀) +
          e4 h₁ h₂ h₃ h₄ =
          y ^ 4 + E1 * y ^ 3 + (E1 * x₀ + E2) * y ^ 2 + (E1 * x₀ ^ 2 + E3) * y +
          (x₀ ^ 4 + E1 * x₀ ^ 3 + E2 * x₀ ^ 2 + E3 * x₀ + e4 h₁ h₂ h₃ h₄) +
          (2 : F) * (2 * y ^ 3 * x₀ + 3 * y ^ 2 * x₀ ^ 2 + E1 * x₀ * y ^ 2 + 2 * y * x₀ ^ 3 +
            E1 * x₀ ^ 2 * y + E2 * x₀ * y) := by ring
      rw [h1, two_eq_zero F, zero_mul, add_zero, hc1, hc2, zero_mul, zero_mul, add_zero, add_zero]
    have hy1 : Q (h₁ + x₀ + x₀) = 0 := by
      have h1 : h₁ + x₀ + x₀ = h₁ := by rw [add_assoc, add_self_eq_zero, add_zero]
      rw [h1, hQ1]
    have hy2 : Q (h₂ + x₀ + x₀) = 0 := by
      have h1 : h₂ + x₀ + x₀ = h₂ := by rw [add_assoc, add_self_eq_zero, add_zero]
      rw [h1, hQ2]
    have hy3 : Q (h₃ + x₀ + x₀) = 0 := by
      have h1 : h₃ + x₀ + x₀ = h₃ := by rw [add_assoc, add_self_eq_zero, add_zero]
      rw [h1, hQ3]
    have hr1 : (h₁ + x₀) ^ 4 + E1 * (h₁ + x₀) ^ 3 + Q x₀ = 0 := by
      have h1 := hshift (h₁ + x₀)
      rw [hy1] at h1
      exact h1.symm
    have hr2 : (h₂ + x₀) ^ 4 + E1 * (h₂ + x₀) ^ 3 + Q x₀ = 0 := by
      have h1 := hshift (h₂ + x₀)
      rw [hy2] at h1
      exact h1.symm
    have hr3 : (h₃ + x₀) ^ 4 + E1 * (h₃ + x₀) ^ 3 + Q x₀ = 0 := by
      have h1 := hshift (h₃ + x₀)
      rw [hy3] at h1
      exact h1.symm
    have hy12 : h₁ + x₀ ≠ h₂ + x₀ := fun h => h12 (add_right_cancel h)
    have hy13 : h₁ + x₀ ≠ h₃ + x₀ := fun h => h13 (add_right_cancel h)
    have hy23 : h₂ + x₀ ≠ h₃ + x₀ := fun h => h23 (add_right_cancel h)
    by_cases hQ0 : Q x₀ = 0
    · exfalso
      have hv1 : (h₁ + x₀) = 0 ∨ (h₁ + x₀) = E1 := by
        have h1 := hr1
        rw [hQ0, add_zero] at h1
        have hfac : (h₁ + x₀) ^ 3 * ((h₁ + x₀) + E1) = 0 := by
          have h2 : (h₁ + x₀) ^ 3 * ((h₁ + x₀) + E1) =
              (h₁ + x₀) ^ 4 + E1 * (h₁ + x₀) ^ 3 := by ring
          rw [h2, h1]
        rcases mul_eq_zero.mp hfac with h3 | h4
        · left
          have hh : (h₁ + x₀) ^ 3 = (h₁ + x₀) ^ 2 * (h₁ + x₀) := by ring
          rw [hh] at h3
          rcases mul_eq_zero.mp h3 with h5 | h5
          · exact sq_eq_zero_iff.mp h5
          · exact h5
        · right; exact eq_of_add_eq_zero h4
      have hv2 : (h₂ + x₀) = 0 ∨ (h₂ + x₀) = E1 := by
        have h1 := hr2
        rw [hQ0, add_zero] at h1
        have hfac : (h₂ + x₀) ^ 3 * ((h₂ + x₀) + E1) = 0 := by
          have h2 : (h₂ + x₀) ^ 3 * ((h₂ + x₀) + E1) =
              (h₂ + x₀) ^ 4 + E1 * (h₂ + x₀) ^ 3 := by ring
          rw [h2, h1]
        rcases mul_eq_zero.mp hfac with h3 | h4
        · left
          have hh : (h₂ + x₀) ^ 3 = (h₂ + x₀) ^ 2 * (h₂ + x₀) := by ring
          rw [hh] at h3
          rcases mul_eq_zero.mp h3 with h5 | h5
          · exact sq_eq_zero_iff.mp h5
          · exact h5
        · right; exact eq_of_add_eq_zero h4
      have hv3 : (h₃ + x₀) = 0 ∨ (h₃ + x₀) = E1 := by
        have h1 := hr3
        rw [hQ0, add_zero] at h1
        have hfac : (h₃ + x₀) ^ 3 * ((h₃ + x₀) + E1) = 0 := by
          have h2 : (h₃ + x₀) ^ 3 * ((h₃ + x₀) + E1) =
              (h₃ + x₀) ^ 4 + E1 * (h₃ + x₀) ^ 3 := by ring
          rw [h2, h1]
        rcases mul_eq_zero.mp hfac with h3 | h4
        · left
          have hh : (h₃ + x₀) ^ 3 = (h₃ + x₀) ^ 2 * (h₃ + x₀) := by ring
          rw [hh] at h3
          rcases mul_eq_zero.mp h3 with h5 | h5
          · exact sq_eq_zero_iff.mp h5
          · exact h5
        · right; exact eq_of_add_eq_zero h4
      rcases hv1 with a1 | a1 <;> rcases hv2 with a2 | a2 <;> rcases hv3 with a3 | a3
      · exact hy12 (a1.trans a2.symm)
      · exact hy12 (a1.trans a2.symm)
      · exact hy13 (a1.trans a3.symm)
      · exact hy23 (a2.trans a3.symm)
      · exact hy23 (a2.trans a3.symm)
      · exact hy13 (a1.trans a3.symm)
      · exact hy12 (a1.trans a2.symm)
      · exact hy12 (a1.trans a2.symm)
    · obtain ⟨ω, hω, _⟩ := j4_zero_forces_cube_root_of_unity E1 (Q x₀) (h₁ + x₀) (h₂ + x₀)
        (h₃ + x₀) he1 hQ0
        (fun h0 => hQ0 (by rw [h0] at hr1; simpa using hr1))
        (fun h0 => hQ0 (by rw [h0] at hr2; simpa using hr2))
        (fun h0 => hQ0 (by rw [h0] at hr3; simpa using hr3))
        hy12 hy13 hy23 hr1 hr2 hr3
      exact hno ω hω

end J4

end Char2Monodromy.Part5
