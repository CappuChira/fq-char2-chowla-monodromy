#!/usr/bin/env python3
"""
verify_axioms.py -- source-level axiom audit for the Char2Monodromy Lean 4.36 package.

For each of Char2Monodromy/Part1FourthMomentPinch.lean, Part2MonodromyGap.lean,
Part3UpgradesAndSieve.lean, Part4PolySieveAndWitnesses.lean,
Part5FiniteFieldCubicAndJ4.lean, Part6Base4AutomatonAndGlobalAssembly.lean,
Part7HigherWalshAndSharpBounds.lean,
Part8EquianharmonicAndSixPointAutomaton.lean, and
Part9RowMomentsAndSixPointSymmetry.lean (206 headline theorems across Parts 1-9)
this script

  1. strips any leading UTF-8 BOM,
  2. appends one `#print axioms <name>` line per headline theorem,
  3. compiles the augmented source through

         lake -d <mathlib-project> env lean --stdin

     (read-only use of the prebuilt Mathlib project; nothing is written to it),
  4. asserts: process exit code 0, zero `error:` diagnostics, zero `sorryAx`
     occurrences anywhere in the output, and every reported axiom lies inside
     {propext, Classical.choice, Quot.sound}.

Usage
-----
    python -B -I verify_axioms.py --project <path-to-mathlib-lake-project>

The Mathlib project may also be supplied through the environment variable
CHAR2_MONODROMY_MATHLIB_PROJECT.  Exit code 0 iff every check passes.
"""

import argparse
import os
import re
import subprocess
import sys
import time

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- theorem lists

PART1 = [
    "pointwise_fourth_moment_pinch_ineq",
    "fourth_moment_l1_pinch_exact",
    "fourth_moment_l1_pinch",
    "fourth_moment_l1_pinch_int",
    "chebyshev_quartic_pinch",
    "sixth_moment_l1_pinch_raw",
    "sixth_moment_l1_pinch",
    "char2_p1_eq_p4_iff",
    "char2_diag_iff",
    "char2_three_diagonal_planes_exact",
    "char2_three_diagonal_planes_indicator",
    "pgl2_f2_fixes_binary_quadratic",
    "pgl2_f2_card_eq_six",
    "char2_mixed_deg2_affine_impossibility",
    "mobius_odd_shift_impossibility_f2",
    "hole_perturbation_l1_bound",
    "pinch_exponent_positive",
]

PART2 = [
    "walsh_integrality_dvd",
    "two_adic_valuation_drop_non_integral",
    "base4_digit_automaton_uniqueness",
    "j4_translation_invariance_char2",
    "j4_zero_forces_cube_root_of_unity",
    "fourth_moment_eq_one_iff_pm_one",
    "sphere_double_weight_unique",
    "cartan_fiber_fourth_moment_ge",
    "universal_cartan_coset_gap",
    "d4_eq_three_distinct_dims",
    "a4_s4_odd_coset_trap",
    "wave84a_fourth_moment_pinch_assembled",
    "crt_d_coset_averaging_bound",
    "wave84a_unconditional_exponents_pos",
    "wave84a_sixth_moment_pinch_assembled",
]

PART3 = [
    "finset_cauchy_schwarz",
    "cartan_block_cauchy_schwarz",
    "weighted_block_average_cs",
    "tau4_universal_ge_two",
    "tau4_eq_two_single_block",
    "kappa_formula_pos",
    "kappa4_upgrade_exact",
    "kappa4_sq_upgrade_exact",
    "kappa4_old_and_upgrade_relation",
    "selberg_markov_truncation",
    "coset_averaged_weight_ge_third",
    "riemann_hurwitz_break_le_one",
    "riemann_hurwitz_break_le_one_dvd",
    "pure_square_block_divides_five",
    "pure_square_block_system_trivial",
    "half_space_support_card",
    "support_cauchy_schwarz",
    "half_space_parseval_l1_cleared",
    "half_space_parseval_l1_sq_le_half",
    "half_space_parseval_l1_le_inv_sqrt_two",
    "j4_tuple_zero_a_b_a_plus_b",
    "char2_quad_zero_iff_cube_root",
    "char2_j4_e1_zero_nonvanishing",
    "char2_j4_e1_zero_nonvanishing_zmod2",
    # R2/R3 precision fixes (Wave 86-B)
    "selberg_per_class_markov_bound",
    "selberg_per_class_bound_exact_48",
    "sixth_moment_pinch_cross",
    "sixth_moment_pinch_normalized",
    "pinch_divided_of_cross",
    "sixth_moment_pinch_normalized_divided",
    "sixth_moment_pinch_normalized_boundary",
    "sixth_moment_pinch_zero_denominator",
    "sixth_moment_pinch_g_two_loophole_closed",
]

PART4 = [
    "selberg_quadratic_expansion",
    "selberg_quadratic_majorant_finset",
    "selberg_crt_per_class_bound",
    "class_constant_weight_factoring",
    "sum_Icc_pow_le_two_mul",
    "crt_cutoff_degree_bound",
    "geom_sum_range_le",
    "geom_tail_bound",
    "admissible_density_tail_bound",
    "crt_admissible_defect_tail_bound",
    "f2_non_admissible_tuple_mod_T2",
    "f4_j4_parallelogram_vanishes",
    "kQ_natDegree",
    "kQ_monic",
    "kQ_derivative",
    "kQ_isCoprime",
    "kQ_squarefree",
    "kQ_comp_X_add_one",
    "kQ_kummer_self_twist",
    "kQ_shift_omega",
    "kQ_shift_omega_ne_zero",
    "kQ_translation_coeff_twelve",
    "kQ_translation_coeff_twelve_f4",
    "kQ_root_set_translation_free",
    "f4_deg14_kummer_self_twist",
]

PART5 = [
    "frob_bijective_char2",
    "sqrtE_sq",
    "sqrtE_pow_two",
    "psi_add",
    "psi_zero",
    "psi_eq_one_sub_two_val",
    "psi_eq_one_or_neg_one",
    "trace_sq",
    "psi_sq",
    "psi_mul_sq",
    "sum_psi_eq_zero_of_ne_zero",
    "sum_psi_eq_card_of_zero",
    "sum_psi_mul",
    "coprime_three_two_pow_odd",
    "three_dvd_two_pow_even",
    "no_prim_cube_root_of_not_dvd_three",
    "exists_prim_cube_root_of_dvd_three",
    "cube_bijective_on_units",
    "exists_unique_cube_root",
    "trace_one_eq_zero_of_even",
    "cubic_sum_sq_polar",
    "cubic_sum_odd_degree_exact",
    "cubic_sum_even_degree_noncube",
    "cubic_sum_even_degree_cube",
    "S3_zero_eq",
    "S3_zero_term_modEq",
    "S3_odd_term_modEq",
    "oddT_shift",
    "walsh_odd_approx",
    "walsh_congr_odd_degree",
    "S3_even_term_modEq",
    "walsh_congr_even_degree_mod_2m1",
    "S3_even_diff_term_modEq",
    "walsh_diff_even_degree_mod_2m2",
    "e1_add_shift",
    "e2_add_shift",
    "j4_zero_forces_cube_root_of_unity",
    "odd_finrank_no_prim_cube_root",
    "j4_nonvanishing_odd_finrank_all_distinct",
]

PART6 = [
    "frob_bijective_char2",
    "finite_field_sum_pow",
    "finite_field_sum_pow_char2",
    "base4_unique_path_all_threes",
    "base4_unique_path_S1",
    "base4_no_path_mod4_eq_two",
    "sum_digits_S0",
    "sum_digits_S1",
    "sum_digits_S2",
    "Qf_x0_ne_zero",
    "automaton_S0_sum",
    "automaton_S1_sum",
    "automaton_S2_sum",
    "base4_automaton_S0_exact",
    "base4_automaton_S1_exact",
    "base4_automaton_S2_eq_zero",
    "noncube_indicator_char2_exact",
    "rho1_Nnc_mod2_eq_trace_xi_S0",
    "rho1_Xnc_add_x0_Nnc_eq_xi_S1",
    "rho1_half_plane_nonintegral_count",
    "rho1_exists_good_nonintegral_point",
    "selberg_product_measure_markov",
    "euler_product_l1_exp_bound",
    "global_assembly_hstar_balance_and_kappas",
    "order3_cycle_block_codim_ge_two",
    "shephard_todd_order3_primitive_rank_le_four",
]

PART7 = [
    "phiA_bijective",
    "cubic_sum_translate",
    "cubic_sum_noncube_exact",
    "cubic_sum_noncube_at_zero",
    "cubic_sum_sq_polar",
    "cubic_sum_even_degree_noncube",
    "cubic_sum_even_degree_cube",
    "prod_one_sub_psi_eq",
    "prod_one_sub_psi_even",
    "walshDiff_eq_sum",
    "kfold_term_modEq",
    "walsh_kfold_diff_congruence",
    "walsh_zero_diff_congruence",
    "equianharmonic_base4_not_dvd",
    "equianharmonic_base4_popcount_le",
    "equianharmonic_normal_form_isCube",
    "char2_finiteField_deriv_eq_sq",
    "char2_deriv_root_mult_even",
    "char2_even_monic_zeroSet_le",
    "sharp_M2s_sq_bound",
    "sharp_M2s_bound",
    "kappa4_conservative_upgrade",
    "kappa4_sq_conservative_upgrade",
    "kappa4_asymp_values",
    "kappa2s_sq_formula",
    "kappa2s_sq_values",
    "wreath_affine_coset_unique_fixed",
    "tensor_cycle_fixed_words_card_two",
]

PART8 = [
    "cubic_sum_sq_polar",
    "trace_mul_of_pow_four_eq",
    "sum_psi_fourSet",
    "cubicSum_cube_polar",
    "cubicSum_cube_support",
    "walsh_fibre_decomposition",
    "walsh_row_zero_int_formula",
    "equianharmonic_nonintegral_closure",
    "pathCount_eq_card",
    "sixPoint_carry_path_counts",
    "Htilde_coeff_three",
    "ncInd_eq",
    "sixPoint_parity_dictionary",
]

PART9 = [
    "chi3_eq_one_iff_isCube",
    "walsh_row_second_moment",
    "walsh_row_difference",
    "walsh_integrality_criterion",
    "walsh_level_m1_bit",
    "walsh_level_m1_u_independent",
    "moment_obstruction_integral_witness",
    "moment_obstruction_second_moment_witness",
    "sixPoint_xnc_vanishing_criterion",
    "sixPoint_F4x_symmetry_vanishing",
]

PART10 = [
    "noncube_indicator_eq_chi_sum",
    "walsh_level_m2_bit",
    "walsh_level_m2_affine",
    "polar_form_of_Q",
    "polar_form_vanishes_iff_linear",
    "polar_form_eq_G2_vanishes_of_deg_lt",
    "nonintegral_density_lower_bound",
    "j6_shift_identity_e3",
    "j6_shift_identity_e5",
    "parallelogram_free_iff_shift_coprime",
    "sixPoint_power_sum_formulas",
    "sixPoint_S0_vanish_of_not_dvd_three",
]

MODULES = [
    ("Char2Monodromy/Part1FourthMomentPinch.lean", "Char2Monodromy.Part1", PART1),
    ("Char2Monodromy/Part2MonodromyGap.lean", "Char2Monodromy.Part2", PART2),
    ("Char2Monodromy/Part3UpgradesAndSieve.lean", "Char2Monodromy.Part3", PART3),
    ("Char2Monodromy/Part4PolySieveAndWitnesses.lean", "Char2Monodromy.Part4", PART4),
    ("Char2Monodromy/Part5FiniteFieldCubicAndJ4.lean", "Char2Monodromy.Part5", PART5),
    ("Char2Monodromy/Part6Base4AutomatonAndGlobalAssembly.lean", "Char2Monodromy.Part6", PART6),
    ("Char2Monodromy/Part7HigherWalshAndSharpBounds.lean", "Char2Monodromy.Part7", PART7),
    ("Char2Monodromy/Part8EquianharmonicAndSixPointAutomaton.lean", "Char2Monodromy.Part8", PART8),
    ("Char2Monodromy/Part9RowMomentsAndSixPointSymmetry.lean", "Char2Monodromy.Part9", PART9),
    ("Char2Monodromy/Part10LevelM2AndSixPointStrata.lean", "Char2Monodromy.Part10", PART10),
]

AXIOM_LINE = re.compile(r"^'([^']+)' depends on axioms: \[(.*)\]\s*$")
NOAXIOM_LINE = re.compile(r"^'([^']+)' does not depend on any axioms\s*$")
ERROR_LINE = re.compile(r"^.*error(\(.*\))?:", re.IGNORECASE)


def run_lean(project, source_bytes):
    """Compile `source_bytes` with `lake -d <project> env lean --stdin`."""
    if os.name == "nt":
        cmd = ["cmd", "/c", "lake", "-d", project, "env", "lean", "--stdin"]
    else:
        cmd = ["lake", "-d", project, "env", "lean", "--stdin"]
    proc = subprocess.run(cmd, input=source_bytes,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return proc.returncode, proc.stdout.decode("utf-8", "replace")


def audit_module(project, rel_path, namespace, theorems):
    path = os.path.join(HERE, rel_path)
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8")

    tail = "\n\n-- appended by verify_axioms.py\n"
    for name in theorems:
        tail += "#print axioms %s.%s\n" % (namespace, name)
    payload = (text + tail).encode("utf-8")

    t0 = time.time()
    rc, out = run_lean(project, payload)
    dt = time.time() - t0

    failures = []
    reported = {}
    # Lean wraps long `#print axioms` reports over several lines (the closing `]`
    # then lands on a continuation line), so rejoin indented continuation lines
    # before applying the single-line regexes below.
    joined = []
    for raw in out.splitlines():
        if raw[:1] in (" ", "\t") and joined:
            joined[-1] = joined[-1] + " " + raw.strip()
        else:
            joined.append(raw.strip())
    for s in joined:
        m = AXIOM_LINE.match(s)
        if m:
            reported[m.group(1)] = [a.strip() for a in m.group(2).split(",") if a.strip()]
            continue
        m0 = NOAXIOM_LINE.match(s)
        if m0:
            reported[m0.group(1)] = []
            continue
        if s.startswith("<stdin>") and ERROR_LINE.match(s):
            failures.append("diagnostic: " + s)
    if rc != 0:
        failures.append("non-zero exit code %d" % rc)
    if "sorryAx" in out:
        failures.append("sorryAx detected")
    if "sorry" in text:
        # source-level `sorry` keyword guard (comments are stripped first)
        stripped = re.sub(r"/-.*?-/", "", text, flags=re.S)
        stripped = re.sub(r"--[^\n]*", "", stripped)
        if re.search(r"\bsorry\b", stripped):
            failures.append("`sorry` present in source")

    expected = ["%s.%s" % (namespace, n) for n in theorems]
    missing = [n for n in expected if n not in reported]
    if missing:
        failures.append("no axiom report for: " + ", ".join(missing))

    bad = []
    for name in expected:
        for ax in reported.get(name, []):
            if ax not in ALLOWED_AXIOMS:
                bad.append("%s -> %s" % (name, ax))
    if bad:
        failures.append("disallowed axioms: " + "; ".join(bad))

    print("=" * 78)
    print("MODULE  %s" % rel_path)
    print("  exit code            : %d" % rc)
    print("  wall time            : %.2f s" % dt)
    print("  headline theorems    : %d" % len(theorems))
    print("  axiom reports parsed : %d" % len(reported))
    for name in expected:
        print("    %-58s %s" % (name, "[" + ", ".join(reported.get(name, ["?"])) + "]"
                               if name in reported else "MISSING"))
    if failures:
        print("  RESULT               : FAIL")
        for f in failures:
            print("    - " + f)
    else:
        print("  RESULT               : PASS (0 errors, 0 sorryAx, axioms within "
              "{propext, Classical.choice, Quot.sound})")
    return (not failures), len(reported)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--project", default=os.environ.get(
        "CHAR2_MONODROMY_MATHLIB_PROJECT", ""),
        help="path to a prebuilt Lake project that requires Mathlib "
             "(default: $CHAR2_MONODROMY_MATHLIB_PROJECT)")
    args = ap.parse_args()
    if not args.project or not os.path.isdir(args.project):
        sys.stderr.write(
            "error: pass --project <path-to-mathlib-lake-project> "
            "(or set CHAR2_MONODROMY_MATHLIB_PROJECT)\n")
        return 2

    total_theorems = 0
    ok = True
    for rel_path, namespace, theorems in MODULES:
        good, n = audit_module(args.project, rel_path, namespace, theorems)
        ok = ok and good
        total_theorems += n

    print("=" * 78)
    print("TOTAL HEADLINE THEOREMS AUDITED : %d" % total_theorems)
    print("OVERALL                         : %s" % ("PASS" if ok else "FAIL"))
    print("EXIT=%d" % (0 if ok else 1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
