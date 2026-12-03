import Char2Monodromy

/-!
# Char2Monodromy.AxiomsCheck

Verifies that all 56 headline theorems across Parts 1-3 depend ONLY on Lean's
standard axioms (`propext`, `Classical.choice`, `Quot.sound`) -- zero incomplete
proofs (`sorryAx`), zero custom axioms, zero unverified compiler reductions.

Build with `lake build AxiomsCheck` inside this package, or run the source-level
equivalent `python -B -I verify_axioms.py --project <mathlib-project>` which
appends the same `#print axioms` lines to each `Part*.lean` source and compiles
it through `lake -d <mathlib-project> env lean --stdin`.
-/

-- Part 1: Fourth-Moment L1 Pinch, Chebyshev Quartic, Char-2 Three-Diagonal Planes,
--          PGL2(F_2) Invariance & Mixed Degree-2 Shift Impossibility (17 headline theorems)
#print axioms Char2Monodromy.Part1.pointwise_fourth_moment_pinch_ineq
#print axioms Char2Monodromy.Part1.fourth_moment_l1_pinch_exact
#print axioms Char2Monodromy.Part1.fourth_moment_l1_pinch
#print axioms Char2Monodromy.Part1.fourth_moment_l1_pinch_int
#print axioms Char2Monodromy.Part1.chebyshev_quartic_pinch
#print axioms Char2Monodromy.Part1.sixth_moment_l1_pinch_raw
#print axioms Char2Monodromy.Part1.sixth_moment_l1_pinch
#print axioms Char2Monodromy.Part1.char2_p1_eq_p4_iff
#print axioms Char2Monodromy.Part1.char2_diag_iff
#print axioms Char2Monodromy.Part1.char2_three_diagonal_planes_exact
#print axioms Char2Monodromy.Part1.char2_three_diagonal_planes_indicator
#print axioms Char2Monodromy.Part1.pgl2_f2_fixes_binary_quadratic
#print axioms Char2Monodromy.Part1.pgl2_f2_card_eq_six
#print axioms Char2Monodromy.Part1.char2_mixed_deg2_affine_impossibility
#print axioms Char2Monodromy.Part1.mobius_odd_shift_impossibility_f2
#print axioms Char2Monodromy.Part1.hole_perturbation_l1_bound
#print axioms Char2Monodromy.Part1.pinch_exponent_positive

-- Part 2: 2-Adic Non-Integrality, Base-4 Automaton, J_4, Cartan Spectral Gap,
--          Assembled 4th/6th-Moment Pinches (15 headline theorems)
#print axioms Char2Monodromy.Part2.walsh_integrality_dvd
#print axioms Char2Monodromy.Part2.two_adic_valuation_drop_non_integral
#print axioms Char2Monodromy.Part2.base4_digit_automaton_uniqueness
#print axioms Char2Monodromy.Part2.j4_translation_invariance_char2
#print axioms Char2Monodromy.Part2.j4_zero_forces_cube_root_of_unity
#print axioms Char2Monodromy.Part2.fourth_moment_eq_one_iff_pm_one
#print axioms Char2Monodromy.Part2.sphere_double_weight_unique
#print axioms Char2Monodromy.Part2.cartan_fiber_fourth_moment_ge
#print axioms Char2Monodromy.Part2.universal_cartan_coset_gap
#print axioms Char2Monodromy.Part2.d4_eq_three_distinct_dims
#print axioms Char2Monodromy.Part2.a4_s4_odd_coset_trap
#print axioms Char2Monodromy.Part2.wave84a_fourth_moment_pinch_assembled
#print axioms Char2Monodromy.Part2.crt_d_coset_averaging_bound
#print axioms Char2Monodromy.Part2.wave84a_unconditional_exponents_pos
#print axioms Char2Monodromy.Part2.wave84a_sixth_moment_pinch_assembled

-- Part 3: R1 Upgrades -- tau_4 >= 2, kappa_4 = 1/3528, Selberg Markov, Riemann-Hurwitz,
--          Pure-Square Imprimitivity, Parseval Half-Space L1, J_4 non-vanishing, and the
--          R2/R3 precision fixes (33 headline theorems)
#print axioms Char2Monodromy.Part3.finset_cauchy_schwarz
#print axioms Char2Monodromy.Part3.cartan_block_cauchy_schwarz
#print axioms Char2Monodromy.Part3.weighted_block_average_cs
#print axioms Char2Monodromy.Part3.tau4_universal_ge_two
#print axioms Char2Monodromy.Part3.tau4_eq_two_single_block
#print axioms Char2Monodromy.Part3.kappa_formula_pos
#print axioms Char2Monodromy.Part3.kappa4_upgrade_exact
#print axioms Char2Monodromy.Part3.kappa4_sq_upgrade_exact
#print axioms Char2Monodromy.Part3.kappa4_old_and_upgrade_relation
#print axioms Char2Monodromy.Part3.selberg_markov_truncation
#print axioms Char2Monodromy.Part3.coset_averaged_weight_ge_third
#print axioms Char2Monodromy.Part3.riemann_hurwitz_break_le_one
#print axioms Char2Monodromy.Part3.riemann_hurwitz_break_le_one_dvd
#print axioms Char2Monodromy.Part3.pure_square_block_divides_five
#print axioms Char2Monodromy.Part3.pure_square_block_system_trivial
#print axioms Char2Monodromy.Part3.half_space_support_card
#print axioms Char2Monodromy.Part3.support_cauchy_schwarz
#print axioms Char2Monodromy.Part3.half_space_parseval_l1_cleared
#print axioms Char2Monodromy.Part3.half_space_parseval_l1_sq_le_half
#print axioms Char2Monodromy.Part3.half_space_parseval_l1_le_inv_sqrt_two
#print axioms Char2Monodromy.Part3.j4_tuple_zero_a_b_a_plus_b
#print axioms Char2Monodromy.Part3.char2_quad_zero_iff_cube_root
#print axioms Char2Monodromy.Part3.char2_j4_e1_zero_nonvanishing
#print axioms Char2Monodromy.Part3.char2_j4_e1_zero_nonvanishing_zmod2

-- Part 3 (continued): R2/R3 precision fixes -- corrected per-class Selberg Markov bound
--          and the normalized sixth-moment pinch with E[g^2] <= 1 restored
#print axioms Char2Monodromy.Part3.selberg_per_class_markov_bound
#print axioms Char2Monodromy.Part3.selberg_per_class_bound_exact_48
#print axioms Char2Monodromy.Part3.sixth_moment_pinch_cross
#print axioms Char2Monodromy.Part3.sixth_moment_pinch_normalized
#print axioms Char2Monodromy.Part3.pinch_divided_of_cross
#print axioms Char2Monodromy.Part3.sixth_moment_pinch_normalized_divided
#print axioms Char2Monodromy.Part3.sixth_moment_pinch_normalized_boundary
#print axioms Char2Monodromy.Part3.sixth_moment_pinch_zero_denominator
#print axioms Char2Monodromy.Part3.sixth_moment_pinch_g_two_loophole_closed
