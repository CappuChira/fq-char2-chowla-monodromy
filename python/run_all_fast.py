#!/usr/bin/env python3
"""
run_all_fast.py -- run the complete Fruit 2 Python verification suite.

Executes, in order,

    wave83b_generic_2s_full_chowla_probe.py
    wave84a_close_h4_probe.py
    wave84b_2adic_and_6pt_probe.py --offline
    verify_fruit2_r2_checks.py
    wave100b_exponent_monodromy_probe.py
    wave101b_equianharmonic_and_6pt_probe.py

each in a fresh `python -B -I` subprocess, prints the exact suite pass counts and
exits 0 iff every script exits 0 and every suite reports zero violations.

    python -B -I run_all_fast.py
"""

import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

SUITES = [
    ("wave83b_generic_2s_full_chowla_probe.py", [],
     "Wave 83-B generic 2s full-space Chowla probe"),
    ("wave84a_close_h4_probe.py", [],
     "Wave 84-A closing-(H_4) monodromy probe"),
    ("wave84b_2adic_and_6pt_probe.py", ["--offline"],
     "Wave 84-B 2-adic & 6-point census (offline)"),
    ("verify_fruit2_r2_checks.py", [],
     "Fruit 2 R2 adversarial verification (all R1 counterexamples & fixes)"),
    ("wave100b_exponent_monodromy_probe.py", [],
     "Wave 100-B sharp L^inf / Swan exponent upgrade & tau4=2 counterexamples"),
    ("wave101b_equianharmonic_and_6pt_probe.py", [],
     "Wave 101-B equianharmonic c(w) up to q_P=4096 & 2s=6 automaton"),
]

PASS_RE = re.compile(r"\[PASS\]")
OK_RE = re.compile(r"\[OK\]")
FAIL_RE = re.compile(r"\[FAIL\]|FAILURES \(|Traceback")


def run_one(script, args):
    cmd = [sys.executable, "-B", "-I", os.path.join(HERE, script)] + args
    t0 = time.time()
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    dt = time.time() - t0
    out = proc.stdout.decode("utf-8", "replace")
    return proc.returncode, dt, out


def main():
    total_t0 = time.time()
    results = []
    all_ok = True

    for script, args, desc in SUITES:
        rc, dt, out = run_one(script, args)
        n_pass = len(PASS_RE.findall(out))
        n_ok = len(OK_RE.findall(out))
        n_fail = len(FAIL_RE.findall(out))
        ok = (rc == 0) and (n_fail == 0)
        all_ok = all_ok and ok
        results.append((script, args, desc, rc, dt, n_pass, n_ok, n_fail, ok))

        print("=" * 78)
        print("SCRIPT : %s %s" % (script, " ".join(args)))
        print("DESC   : %s" % desc)
        print("EXIT   : %d   RUNTIME : %.2f s" % (rc, dt))
        print("COUNTS : [PASS] suites = %d | [OK] assertions = %d | "
              "[FAIL]/error markers = %d" % (n_pass, n_ok, n_fail))
        print("-" * 78)
        sys.stdout.write(out)
        sys.stdout.flush()

    print("=" * 78)
    print("SUMMARY")
    print("-" * 78)
    print("%-40s %6s %8s %7s %7s %7s  %s"
          % ("script", "exit", "time(s)", "[PASS]", "[OK]", "[FAIL]", "status"))
    for (script, args, desc, rc, dt, n_pass, n_ok, n_fail, ok) in results:
        print("%-40s %6d %8.2f %7d %7d %7d  %s"
              % (script, rc, dt, n_pass, n_ok, n_fail, "PASS" if ok else "FAIL"))
    total_pass = sum(r[5] for r in results)
    total_ok = sum(r[6] for r in results)
    total_fail = sum(r[7] for r in results)
    print("-" * 78)
    print("TOTAL : [PASS] suites = %d | [OK] assertions = %d | "
          "[FAIL]/error markers = %d | wall time = %.2f s"
          % (total_pass, total_ok, total_fail, time.time() - total_t0))
    print("OVERALL : %s" % ("PASS" if all_ok else "FAIL"))
    print("EXIT=%d" % (0 if all_ok else 1))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
