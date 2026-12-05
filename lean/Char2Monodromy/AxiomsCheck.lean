import Char2Monodromy

/-!
# Char2Monodromy.AxiomsCheck

Verifies that all 206 headline theorems across Parts 1-9 depend ONLY on Lean's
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

-- Part 4: Polynomial Sieve (Prop. 6.1, Cor. 1.5) and R2/R3 Polynomial Counterexamples
--          (F_2 non-admissible tuple mod T^2, F_4 parallelogram J_4=0, deg-14 Kummer self-twist)
--          (25 headline theorems)
#print axioms Char2Monodromy.Part4.selberg_quadratic_expansion
#print axioms Char2Monodromy.Part4.selberg_quadratic_majorant_finset
#print axioms Char2Monodromy.Part4.selberg_crt_per_class_bound
#print axioms Char2Monodromy.Part4.class_constant_weight_factoring
#print axioms Char2Monodromy.Part4.sum_Icc_pow_le_two_mul
#print axioms Char2Monodromy.Part4.crt_cutoff_degree_bound
#print axioms Char2Monodromy.Part4.geom_sum_range_le
#print axioms Char2Monodromy.Part4.geom_tail_bound
#print axioms Char2Monodromy.Part4.admissible_density_tail_bound
#print axioms Char2Monodromy.Part4.crt_admissible_defect_tail_bound
#print axioms Char2Monodromy.Part4.f2_non_admissible_tuple_mod_T2
#print axioms Char2Monodromy.Part4.f4_j4_parallelogram_vanishes
#print axioms Char2Monodromy.Part4.kQ_natDegree
#print axioms Char2Monodromy.Part4.kQ_monic
#print axioms Char2Monodromy.Part4.kQ_derivative
#print axioms Char2Monodromy.Part4.kQ_isCoprime
#print axioms Char2Monodromy.Part4.kQ_squarefree
#print axioms Char2Monodromy.Part4.kQ_comp_X_add_one
#print axioms Char2Monodromy.Part4.kQ_kummer_self_twist
#print axioms Char2Monodromy.Part4.kQ_shift_omega
#print axioms Char2Monodromy.Part4.kQ_shift_omega_ne_zero
#print axioms Char2Monodromy.Part4.kQ_translation_coeff_twelve
#print axioms Char2Monodromy.Part4.kQ_translation_coeff_twelve_f4
#print axioms Char2Monodromy.Part4.kQ_root_set_translation_free
#print axioms Char2Monodromy.Part4.f4_deg14_kummer_self_twist

-- Part 5: Finite-Field Characteristic-2 Cubic Sums, 2-Adic Walsh Congruences & J4 Non-Vanishing (39 headline theorems)
#print axioms Char2Monodromy.Part5.frob_bijective_char2
#print axioms Char2Monodromy.Part5.sqrtE_sq
#print axioms Char2Monodromy.Part5.sqrtE_pow_two
#print axioms Char2Monodromy.Part5.psi_add
#print axioms Char2Monodromy.Part5.psi_zero
#print axioms Char2Monodromy.Part5.psi_eq_one_sub_two_val
#print axioms Char2Monodromy.Part5.psi_eq_one_or_neg_one
#print axioms Char2Monodromy.Part5.trace_sq
#print axioms Char2Monodromy.Part5.psi_sq
#print axioms Char2Monodromy.Part5.psi_mul_sq
#print axioms Char2Monodromy.Part5.sum_psi_eq_zero_of_ne_zero
#print axioms Char2Monodromy.Part5.sum_psi_eq_card_of_zero
#print axioms Char2Monodromy.Part5.sum_psi_mul
#print axioms Char2Monodromy.Part5.coprime_three_two_pow_odd
#print axioms Char2Monodromy.Part5.three_dvd_two_pow_even
#print axioms Char2Monodromy.Part5.no_prim_cube_root_of_not_dvd_three
#print axioms Char2Monodromy.Part5.exists_prim_cube_root_of_dvd_three
#print axioms Char2Monodromy.Part5.cube_bijective_on_units
#print axioms Char2Monodromy.Part5.exists_unique_cube_root
#print axioms Char2Monodromy.Part5.trace_one_eq_zero_of_even
#print axioms Char2Monodromy.Part5.cubic_sum_sq_polar
#print axioms Char2Monodromy.Part5.cubic_sum_odd_degree_exact
#print axioms Char2Monodromy.Part5.cubic_sum_even_degree_noncube
#print axioms Char2Monodromy.Part5.cubic_sum_even_degree_cube
#print axioms Char2Monodromy.Part5.S3_zero_eq
#print axioms Char2Monodromy.Part5.S3_zero_term_modEq
#print axioms Char2Monodromy.Part5.S3_odd_term_modEq
#print axioms Char2Monodromy.Part5.oddT_shift
#print axioms Char2Monodromy.Part5.walsh_odd_approx
#print axioms Char2Monodromy.Part5.walsh_congr_odd_degree
#print axioms Char2Monodromy.Part5.S3_even_term_modEq
#print axioms Char2Monodromy.Part5.walsh_congr_even_degree_mod_2m1
#print axioms Char2Monodromy.Part5.S3_even_diff_term_modEq
#print axioms Char2Monodromy.Part5.walsh_diff_even_degree_mod_2m2
#print axioms Char2Monodromy.Part5.e1_add_shift
#print axioms Char2Monodromy.Part5.e2_add_shift
#print axioms Char2Monodromy.Part5.j4_zero_forces_cube_root_of_unity
#print axioms Char2Monodromy.Part5.odd_finrank_no_prim_cube_root
#print axioms Char2Monodromy.Part5.j4_nonvanishing_odd_finrank_all_distinct

-- Part 6: Finite-Field Base-4 Automaton, rho=1 Half-Plane, Selberg Markov/Assembly & Order-3 Reflections (26 headline theorems)
#print axioms Char2Monodromy.Part6.frob_bijective_char2
#print axioms Char2Monodromy.Part6.finite_field_sum_pow
#print axioms Char2Monodromy.Part6.finite_field_sum_pow_char2
#print axioms Char2Monodromy.Part6.base4_unique_path_all_threes
#print axioms Char2Monodromy.Part6.base4_unique_path_S1
#print axioms Char2Monodromy.Part6.base4_no_path_mod4_eq_two
#print axioms Char2Monodromy.Part6.sum_digits_S0
#print axioms Char2Monodromy.Part6.sum_digits_S1
#print axioms Char2Monodromy.Part6.sum_digits_S2
#print axioms Char2Monodromy.Part6.Qf_x0_ne_zero
#print axioms Char2Monodromy.Part6.automaton_S0_sum
#print axioms Char2Monodromy.Part6.automaton_S1_sum
#print axioms Char2Monodromy.Part6.automaton_S2_sum
#print axioms Char2Monodromy.Part6.base4_automaton_S0_exact
#print axioms Char2Monodromy.Part6.base4_automaton_S1_exact
#print axioms Char2Monodromy.Part6.base4_automaton_S2_eq_zero
#print axioms Char2Monodromy.Part6.noncube_indicator_char2_exact
#print axioms Char2Monodromy.Part6.rho1_Nnc_mod2_eq_trace_xi_S0
#print axioms Char2Monodromy.Part6.rho1_Xnc_add_x0_Nnc_eq_xi_S1
#print axioms Char2Monodromy.Part6.rho1_half_plane_nonintegral_count
#print axioms Char2Monodromy.Part6.rho1_exists_good_nonintegral_point
#print axioms Char2Monodromy.Part6.selberg_product_measure_markov
#print axioms Char2Monodromy.Part6.euler_product_l1_exp_bound
#print axioms Char2Monodromy.Part6.global_assembly_hstar_balance_and_kappas
#print axioms Char2Monodromy.Part6.order3_cycle_block_codim_ge_two
#print axioms Char2Monodromy.Part6.shephard_todd_order3_primitive_rank_le_four

-- Part 7: Higher-Order 2-Adic Walsh Congruences, Equianharmonic Obstruction,
--          Char-2 Derivative Multiplicity & Sharp L^inf Exponents (28 headline theorems)
#print axioms Char2Monodromy.Part7.phiA_bijective
#print axioms Char2Monodromy.Part7.cubic_sum_translate
#print axioms Char2Monodromy.Part7.cubic_sum_noncube_exact
#print axioms Char2Monodromy.Part7.cubic_sum_noncube_at_zero
#print axioms Char2Monodromy.Part7.cubic_sum_sq_polar
#print axioms Char2Monodromy.Part7.cubic_sum_even_degree_noncube
#print axioms Char2Monodromy.Part7.cubic_sum_even_degree_cube
#print axioms Char2Monodromy.Part7.prod_one_sub_psi_eq
#print axioms Char2Monodromy.Part7.prod_one_sub_psi_even
#print axioms Char2Monodromy.Part7.walshDiff_eq_sum
#print axioms Char2Monodromy.Part7.kfold_term_modEq
#print axioms Char2Monodromy.Part7.walsh_kfold_diff_congruence
#print axioms Char2Monodromy.Part7.walsh_zero_diff_congruence
#print axioms Char2Monodromy.Part7.equianharmonic_base4_not_dvd
#print axioms Char2Monodromy.Part7.equianharmonic_base4_popcount_le
#print axioms Char2Monodromy.Part7.equianharmonic_normal_form_isCube
#print axioms Char2Monodromy.Part7.char2_finiteField_deriv_eq_sq
#print axioms Char2Monodromy.Part7.char2_deriv_root_mult_even
#print axioms Char2Monodromy.Part7.char2_even_monic_zeroSet_le
#print axioms Char2Monodromy.Part7.sharp_M2s_sq_bound
#print axioms Char2Monodromy.Part7.sharp_M2s_bound
#print axioms Char2Monodromy.Part7.kappa4_conservative_upgrade
#print axioms Char2Monodromy.Part7.kappa4_sq_conservative_upgrade
#print axioms Char2Monodromy.Part7.kappa4_asymp_values
#print axioms Char2Monodromy.Part7.kappa2s_sq_formula
#print axioms Char2Monodromy.Part7.kappa2s_sq_values
#print axioms Char2Monodromy.Part7.wreath_affine_coset_unique_fixed
#print axioms Char2Monodromy.Part7.tensor_cycle_fixed_words_card_two

-- Part 8: Cube-Stratum F_4-Hyperplane Support, Walsh Fibre Decomposition, Theorem W0,
--          Equianharmonic Density Closure, 2s=6 Carry Automaton & J_6 Parity Dictionary (13 headline theorems)
#print axioms Char2Monodromy.Part8.cubic_sum_sq_polar
#print axioms Char2Monodromy.Part8.trace_mul_of_pow_four_eq
#print axioms Char2Monodromy.Part8.sum_psi_fourSet
#print axioms Char2Monodromy.Part8.cubicSum_cube_polar
#print axioms Char2Monodromy.Part8.cubicSum_cube_support
#print axioms Char2Monodromy.Part8.walsh_fibre_decomposition
#print axioms Char2Monodromy.Part8.walsh_row_zero_int_formula
#print axioms Char2Monodromy.Part8.equianharmonic_nonintegral_closure
#print axioms Char2Monodromy.Part8.pathCount_eq_card
#print axioms Char2Monodromy.Part8.sixPoint_carry_path_counts
#print axioms Char2Monodromy.Part8.Htilde_coeff_three
#print axioms Char2Monodromy.Part8.ncInd_eq
#print axioms Char2Monodromy.Part8.sixPoint_parity_dictionary

-- Part 9: Cyclic Cube-Character Bridge, Exact Row Moments, Integrality Criterion,
--          Moment Saturation Obstruction & 6-pt Symmetry Vanishing (10 headline theorems)
#print axioms Char2Monodromy.Part9.chi3_eq_one_iff_isCube
#print axioms Char2Monodromy.Part9.walsh_row_second_moment
#print axioms Char2Monodromy.Part9.walsh_row_difference
#print axioms Char2Monodromy.Part9.walsh_integrality_criterion
#print axioms Char2Monodromy.Part9.walsh_level_m1_bit
#print axioms Char2Monodromy.Part9.walsh_level_m1_u_independent
#print axioms Char2Monodromy.Part9.moment_obstruction_integral_witness
#print axioms Char2Monodromy.Part9.moment_obstruction_second_moment_witness
#print axioms Char2Monodromy.Part9.sixPoint_xnc_vanishing_criterion
#print axioms Char2Monodromy.Part9.sixPoint_F4x_symmetry_vanishing

-- Part 10: Level-(m+2) Bit Identity, Polar Linearization, |E|/2 Density Lower Bound,
--           J_6 = 0 Shift Identities, Parallelogram Criterion & 6-pt Power Sums (12 headline theorems)
#print axioms Char2Monodromy.Part10.noncube_indicator_eq_chi_sum
#print axioms Char2Monodromy.Part10.walsh_level_m2_bit
#print axioms Char2Monodromy.Part10.walsh_level_m2_affine
#print axioms Char2Monodromy.Part10.polar_form_of_Q
#print axioms Char2Monodromy.Part10.polar_form_vanishes_iff_linear
#print axioms Char2Monodromy.Part10.polar_form_eq_G2_vanishes_of_deg_lt
#print axioms Char2Monodromy.Part10.nonintegral_density_lower_bound
#print axioms Char2Monodromy.Part10.j6_shift_identity_e3
#print axioms Char2Monodromy.Part10.j6_shift_identity_e5
#print axioms Char2Monodromy.Part10.parallelogram_free_iff_shift_coprime
#print axioms Char2Monodromy.Part10.sixPoint_power_sum_formulas
#print axioms Char2Monodromy.Part10.sixPoint_S0_vanish_of_not_dvd_three
