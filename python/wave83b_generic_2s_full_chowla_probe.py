#!/usr/bin/env python3
"""
Wave 83-B Verification Probe:
Fourth-Moment Additive-Energy L1 Pinch, Explicit L^inf Bound M_{2s},
Off-Diagonal Cancellation & Monodromy Census (F_2 & F_4),
Full M_n^{adm}(F_2) Even Rademacher Moments & Antipodal Sign-Pattern Equidistribution (n <= 18),
and PGL_2(F_2) Mixed Degree-2 Shift Impossibility.

Pure Python standard library; verified under `python -B -I`.
"""

import math
import random
import time
from collections import Counter


# ==============================================================================
# Core F_2[T] & F_4[T] Polynomial & Extension Field Arithmetic
# ==============================================================================

def poly_mul_f2(a: int, b: int) -> int:
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        b >>= 1
    return res


def poly_mod_f2(a: int, m: int) -> int:
    dm = m.bit_length() - 1
    while a.bit_length() - 1 >= dm:
        a ^= m << (a.bit_length() - 1 - dm)
    return a


def poly_gcd_f2(a: int, b: int) -> int:
    while b:
        a, b = b, poly_mod_f2(a, b)
    return a


def poly_deriv_f2(a: int) -> int:
    res = 0
    i = 1
    while (a >> i) > 0:
        if ((a >> i) & 1) and (i & 1):
            res ^= 1 << (i - 1)
        i += 1
    return res


def is_irred_f2(p: int) -> bool:
    d = p.bit_length() - 1
    if d < 1:
        return False
    x = 2
    xp = x
    for _ in range(1, d // 2 + 1):
        xp = poly_mod_f2(poly_mul_f2(xp, xp), p)
        if poly_gcd_f2(xp ^ x, p) != 1:
            return False
    return True


def irreds_f2(d: int):
    return [p for p in range(1 << d, 1 << (d + 1)) if is_irred_f2(p)]


def split_frob_f2(h: int):
    """Return (h00, h01) such that h = h00^2 + T * h01^2 in F_2[T]."""
    h00 = 0
    h01 = 0
    i = 0
    while (h >> i) > 0:
        if (h >> i) & 1:
            if i & 1:
                h01 |= 1 << (i >> 1)
            else:
                h00 |= 1 << (i >> 1)
        i += 1
    return h00, h01


class GF2Ext:
    """Finite field GF(2^d) = F_2[T]/(mod)."""

    def __init__(self, mod: int):
        self.mod = mod
        self.d = mod.bit_length() - 1
        self.q = 1 << self.d
        # Find primitive element
        g = 2
        while True:
            seen = set()
            v = 1
            for _ in range(self.q - 1):
                seen.add(v)
                v = poly_mod_f2(poly_mul_f2(v, g), mod)
            if len(seen) == self.q - 1:
                break
            g += 1
        self.exp = [0] * (2 * self.q)
        self.log = [0] * self.q
        v = 1
        for i in range(self.q - 1):
            self.exp[i] = v
            self.exp[i + self.q - 1] = v
            self.log[v] = i
            v = poly_mod_f2(poly_mul_f2(v, g), mod)
        self.tr = [0] * self.q
        for a in range(self.q):
            s = 0
            cur = a
            for _ in range(self.d):
                s ^= cur
                cur = self.mul(cur, cur)
            assert s in (0, 1)
            self.tr[a] = s

    def mul(self, a: int, b: int) -> int:
        if a == 0 or b == 0:
            return 0
        return self.exp[self.log[a] + self.log[b]]

    def inv(self, a: int) -> int:
        assert a != 0
        return self.exp[(self.q - 1) - self.log[a]]

    def pow(self, a: int, e: int) -> int:
        if a == 0:
            return 1 if e == 0 else 0
        return self.exp[(self.log[a] * e) % (self.q - 1)]

    def sqrt(self, a: int) -> int:
        return self.pow(a, self.q >> 1)


# --- F_4 arithmetic: elements {0, 1, 2=w, 3=w^2} with w^2 + w + 1 = 0 ---
F4_MUL = (
    (0, 0, 0, 0),
    (0, 1, 2, 3),
    (0, 2, 3, 1),
    (0, 3, 1, 2),
)
F4_INV = (0, 1, 3, 2)
F4_SQRT = (0, 1, 3, 2)  # x -> x^2 in F_4 is x^(4/2) = x^2


def poly_trim_f4(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return tuple(p)


def poly_add_f4(a, b):
    n = max(len(a), len(b))
    out = [((a[i] if i < len(a) else 0) ^ (b[i] if i < len(b) else 0)) for i in range(n)]
    return poly_trim_f4(out)


def poly_mul_f4(a, b):
    if not a or not b:
        return ()
    out = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        if ca:
            row = F4_MUL[ca]
            for j, cb in enumerate(b):
                if cb:
                    out[i + j] ^= row[cb]
    return poly_trim_f4(out)


def poly_mod_f4(a, m):
    a = list(a)
    dm = len(m) - 1
    lc_inv = F4_INV[m[-1]]
    while len(a) - 1 >= dm:
        if a[-1] != 0:
            shift = len(a) - 1 - dm
            factor = F4_MUL[a[-1]][lc_inv]
            row = F4_MUL[factor]
            for i, cm in enumerate(m):
                if cm:
                    a[shift + i] ^= row[cm]
        a.pop()
    return poly_trim_f4(a)


def poly_gcd_f4(a, b):
    while b:
        a, b = b, poly_mod_f4(a, b)
    if not a:
        return ()
    inv_lc = F4_INV[a[-1]]
    return tuple(F4_MUL[c][inv_lc] for c in a)


def poly_deriv_f4(a):
    out = [a[i] if (i & 1) else 0 for i in range(1, len(a))]
    return poly_trim_f4(out)


def is_irred_f4(p):
    d = len(p) - 1
    if d < 1 or p[-1] != 1:
        return False
    x = (0, 1)
    xp = x
    for _ in range(1, d // 2 + 1):
        # xp <- xp^4 mod p
        xp = poly_mod_f4(poly_mul_f4(xp, xp), p)
        xp = poly_mod_f4(poly_mul_f4(xp, xp), p)
        if len(poly_gcd_f4(poly_add_f4(xp, x), p)) != 1:
            return False
    return True


def irreds_f4(d: int):
    res = []
    # monic of degree d: 4^d choices of lower coeffs
    for mask in range(4 ** d):
        coeffs = []
        v = mask
        for _ in range(d):
            coeffs.append(v & 3)
            v >>= 2
        coeffs.append(1)
        p = tuple(coeffs)
        if is_irred_f4(p):
            res.append(p)
    return res


def split_frob_f4(h):
    """Return (h00, h01) in F_4[T] such that h = h00^2 + T * h01^2."""
    # (sum c_i T^i)^2 = sum c_i^2 T^{2i}, so c_i = sqrt(coeff_{2i})
    h00 = []
    h01 = []
    for i, c in enumerate(h):
        if i % 2 == 0:
            while len(h00) <= i // 2:
                h00.append(0)
            h00[i // 2] = F4_SQRT[c]
        else:
            while len(h01) <= i // 2:
                h01.append(0)
            h01[i // 2] = F4_SQRT[c]
    return poly_trim_f4(h00), poly_trim_f4(h01)


class GF4Ext:
    """Finite field F_4[T]/(mod) of size 4^d = 2^(2d)."""

    def __init__(self, mod):
        self.mod = mod
        self.d = len(mod) - 1
        self.q = 1 << (2 * self.d)
        self.bits = 2 * self.d

        def to_int(p):
            v = 0
            for i, c in enumerate(p):
                v |= c << (2 * i)
            return v

        def to_poly(v):
            coeffs = []
            for i in range(self.d):
                coeffs.append((v >> (2 * i)) & 3)
            return poly_trim_f4(coeffs)

        self.to_int = to_int
        self.to_poly = to_poly

        # Find primitive element
        g_int = 2
        while True:
            g_poly = to_poly(g_int)
            seen = set()
            v = (1,)
            for _ in range(self.q - 1):
                vi = to_int(v)
                seen.add(vi)
                v = poly_mod_f4(poly_mul_f4(v, g_poly), mod)
            if len(seen) == self.q - 1:
                break
            g_int += 1

        self.exp = [0] * (2 * self.q)
        self.log = [0] * self.q
        g_poly = to_poly(g_int)
        v = (1,)
        for i in range(self.q - 1):
            vi = to_int(v)
            self.exp[i] = vi
            self.exp[i + self.q - 1] = vi
            self.log[vi] = i
            v = poly_mod_f4(poly_mul_f4(v, g_poly), mod)

        self.tr = [0] * self.q
        for a in range(self.q):
            s = 0
            cur = a
            for _ in range(self.bits):
                s ^= cur
                cur = self.mul(cur, cur)
            assert s in (0, 1)
            self.tr[a] = s

    def mul(self, a: int, b: int) -> int:
        if a == 0 or b == 0:
            return 0
        return self.exp[self.log[a] + self.log[b]]

    def inv(self, a: int) -> int:
        assert a != 0
        return self.exp[(self.q - 1) - self.log[a]]

    def pow(self, a: int, e: int) -> int:
        if a == 0:
            return 1 if e == 0 else 0
        return self.exp[(self.log[a] * e) % (self.q - 1)]

    def sqrt(self, a: int) -> int:
        return self.pow(a, self.q >> 1)


def fwht_2d(grid, q: int):
    arr = list(grid)
    for a in range(q):
        base = a * q
        h = 1
        while h < q:
            for i in range(0, q, 2 * h):
                for j in range(i, i + h):
                    u = arr[base + j]
                    v = arr[base + j + h]
                    arr[base + j] = u + v
                    arr[base + j + h] = u - v
            h <<= 1
    h = 1
    while h < q:
        for i in range(0, q, 2 * h):
            for j in range(i, i + h):
                b1 = j * q
                b2 = (j + h) * q
                for b in range(q):
                    u = arr[b1 + b]
                    v = arr[b2 + b]
                    arr[b1 + b] = u + v
                    arr[b2 + b] = u - v
        h <<= 1
    return arr


# ==============================================================================
# Suite 1: Exact Fourth-Moment L1 Pinch, Sharp Chebyshev Quartic & 6th-Moment Pinch
# ==============================================================================

def pinch_r(M: float, mu2: float, mu4: float, r: float) -> float:
    num = (M * M + 2.0 * r * M + 3.0 * r * r) * mu2 + r * r * M * (M + 2.0 * r) - mu4
    den = 2.0 * r * (M + r) ** 2
    return num / den


def pinch_optimal_chebyshev(M: float, mu2: float, mu4: float) -> float:
    """
    Exact sharp upper bound on E[g] over all probability measures on [0, M]
    with E[g^2] = mu2 and E[g^4] = mu4 (assuming mu2^2 <= mu4 <= M^2 * mu2).
    Attained by the 2-point measure on {r, M} where r^2 = (M^2*mu2 - mu4)/(M^2 - mu2).
    """
    if M * M * mu2 <= mu4 + 1e-15:
        return math.sqrt(mu2)
    r2 = (M * M * mu2 - mu4) / (M * M - mu2)
    if r2 <= 0.0:
        return mu2 / M
    r = math.sqrt(r2)
    return pinch_r(M, mu2, mu4, r)


def run_suite1():
    print("=" * 78)
    print("SUITE 1: FOURTH-MOMENT L1 PINCH, CHEBYSHEV QUARTIC & SIXTH-MOMENT PINCH AUDIT")
    print("=" * 78)

    rng = random.Random(20261203)
    violations_2line = 0
    violations_simple = 0
    violations_cheb = 0
    violations_6th = 0
    n_trials = 2000

    for _ in range(n_trials):
        M = rng.uniform(1.5, 12.0)
        k = rng.randint(2, 20)
        vals = [rng.uniform(0.0, M) for _ in range(k)]
        ws = [rng.random() for _ in range(k)]
        sw = sum(ws)
        ws = [w / sw for w in ws]
        e1 = sum(w * v for w, v in zip(ws, vals))
        e2 = sum(w * v * v for w, v in zip(ws, vals))
        e4 = sum(w * (v ** 4) for w, v in zip(ws, vals))
        e6 = sum(w * (v ** 6) for w, v in zip(ws, vals))

        # Rescale if e2 > 1 so we test e2 <= 1 regime as well as general e2
        if e2 > 1.0:
            scale = rng.uniform(0.5, 1.0) / math.sqrt(e2)
            vals = [v * scale for v in vals]
            M = max(M * scale, max(vals) + 1e-6)
            e1 = sum(w * v for w, v in zip(ws, vals))
            e2 = sum(w * v * v for w, v in zip(ws, vals))
            e4 = sum(w * (v ** 4) for w, v in zip(ws, vals))
            e6 = sum(w * (v ** 6) for w, v in zip(ws, vals))

        # 1. Exact corrected 2-line pinch (r=1 Chebyshev quartic):
        b_exact = 1.0 - (e4 - 1.0 + ((M + 1.0) ** 2 + 2.0) * (1.0 - e2)) / (2.0 * (M + 1.0) ** 2)
        if e1 > b_exact + 1e-12:
            violations_2line += 1

        # 2. Simplified pinch (valid whenever e2 <= 1):
        b_simple = 1.0 - (e4 - 1.0) / (2.0 * (M + 1.0) ** 2)
        if e2 <= 1.0 + 1e-12 and e1 > b_simple + 1e-12:
            violations_simple += 1

        # 3. Sharp optimal Chebyshev quartic:
        b_cheb = pinch_optimal_chebyshev(M, e2, e4)
        if e1 > b_cheb + 1e-12:
            violations_cheb += 1
        assert b_cheb <= b_exact + 1e-11

        # 4. Zero-L^inf sixth-moment pinch (valid whenever e2 <= 1):
        denom6 = 4.0 * (e6 - e4 - e2 + 1.0)
        if e2 <= 1.0 + 1e-12 and denom6 > 1e-15:
            b_6th = 1.0 - ((e4 - 2.0 * e2 + 1.0) ** 2) / denom6
            if e1 > b_6th + 1e-12:
                violations_6th += 1

    # Verify exact sign-correction catch vs draft formula (2 - (M+1)^2)
    M_test = 4.0
    # g = 0 with prob 1 -> e1=0, e2=0, e4=0
    draft_num = (0.0 - 1.0) + (2.0 - (M_test + 1.0) ** 2) * (1.0 - 0.0)  # -24
    corrected_num = (0.0 - 1.0) + ((M_test + 1.0) ** 2 + 2.0) * (1.0 - 0.0)  # +26
    assert draft_num == -24.0 and corrected_num == 26.0
    # Concrete case where draft (2 - (M+1)^2) FAILS to imply 1 - (e4-1)/(2(M+1)^2)
    # Take g in {0, 1.5} with p(1.5) = 0.4 -> e2 = 0.9 < 1, e4 = 2.025 > 1, M = 4
    p_hi = 0.4
    e1_ex = p_hi * 1.5
    e2_ex = p_hi * (1.5 ** 2)
    e4_ex = p_hi * (1.5 ** 4)
    b_draft_middle = 1.0 - (e4_ex - 1.0 + (2.0 - 25.0) * (1.0 - e2_ex)) / 50.0  # > 1!
    b_corr_middle = 1.0 - (e4_ex - 1.0 + (25.0 + 2.0) * (1.0 - e2_ex)) / 50.0  # < b_simple
    b_simple_ex = 1.0 - (e4_ex - 1.0) / 50.0
    assert b_draft_middle > 1.0 and b_corr_middle < b_simple_ex and e1_ex <= b_corr_middle

    # Verify sharpness of optimal Chebyshev quartic on 2-point extremal measure {r, M}
    M_sh = 4.0
    mu2_sh, mu4_sh = 1.0, 3.0
    r2_sh = (M_sh * M_sh * mu2_sh - mu4_sh) / (M_sh * M_sh - mu2_sh)  # 13/15
    r_sh = math.sqrt(r2_sh)
    p_M = (mu2_sh - r2_sh) / (M_sh * M_sh - r2_sh)
    e1_ext = (1.0 - p_M) * r_sh + p_M * M_sh
    b_r1 = 1.0 - (mu4_sh - 1.0) / (2.0 * (M_sh + 1.0) ** 2)
    b_opt = pinch_optimal_chebyshev(M_sh, mu2_sh, mu4_sh)
    assert abs(e1_ext - b_opt) < 1e-14

    # Verify Zero-L^inf 6th-moment pinch on standard Gaussian |Z|, Z ~ N(0, 1)
    # E[|Z|] = sqrt(2/pi) = 0.79788, E[Z^2] = 1, E[Z^4] = 3, E[Z^6] = 15
    b_gauss_6th = 1.0 - ((3.0 - 2.0 + 1.0) ** 2) / (4.0 * (15.0 - 3.0 - 1.0 + 1.0))
    assert abs(b_gauss_6th - 11.0 / 12.0) < 1e-15 and math.sqrt(2.0 / math.pi) < b_gauss_6th

    print(f"  Random/rescaled distributions tested: {n_trials}")
    print(f"  Violations: 2-line={violations_2line}, simple={violations_simple}, "
          f"Chebyshev-opt={violations_cheb}, 6th-moment={violations_6th}")
    print(f"  Sign-correction check (M=4, e2=0.9, e4=2.025): draft_mid={b_draft_middle:.4f} (>1!), "
          f"corrected_mid={b_corr_middle:.4f} < simple={b_simple_ex:.4f}")
    print(f"  Extremal sharpness (M=4, mu2=1, mu4=3): r=sqrt(13/15)={r_sh:.5f}, "
          f"E[g]_ext={e1_ext:.6f} == b_opt={b_opt:.6f} (vs r=1: {b_r1:.6f})")
    print(f"  Zero-L^inf 6th-moment pinch on |N(0,1)|: E[|Z|]={math.sqrt(2/math.pi):.5f} <= 11/12={b_gauss_6th:.5f}")
    assert violations_2line == 0 and violations_simple == 0 and violations_cheb == 0 and violations_6th == 0
    print("  [PASS] Suite 1 passed with 0 violations.\n")


# ==============================================================================
# Suite 2: Exact 3-Diagonal-Plane Identity, Off-Diagonal Scaling, M_{2s} & Hole Perturbation
# ==============================================================================

def compute_spectrum_f2(P: int, shifts, extra_holes=()):
    F = GF2Ext(P)
    q = F.q
    T = 2 % q
    s2 = F.sqrt(T)
    sigma = F.sqrt(s2)
    Dp = poly_mod_f2(poly_deriv_f2(P), P)
    D = F.sqrt(Dp)
    D2_inv = F.inv(F.mul(D, D))

    h_parts = []
    etas = set()
    for h in shifts:
        h00, h01 = split_frob_f2(h)
        a0 = poly_mod_f2(h00, P)
        b0 = poly_mod_f2(h01, P)
        eta = a0 ^ F.mul(s2, b0)
        etas.add(eta)
        h_parts.append((a0, b0, eta))
    if len(etas) != len(shifts):
        return None

    hole_etas = set(etas)
    for h in extra_holes:
        h00, h01 = split_frob_f2(h)
        a0 = poly_mod_f2(h00, P)
        b0 = poly_mod_f2(h01, P)
        eta = a0 ^ F.mul(s2, b0)
        hole_etas.add(eta)
    if len(hole_etas) != len(shifts) + len(extra_holes):
        return None

    invs = [0] + [F.inv(x) for x in range(1, q)]
    cubes = [F.mul(x, F.mul(x, x)) for x in range(q)]

    # Use (x, y) coordinates (linear bijection with (a, b) -> identical Walsh multiset!)
    grid = [0] * (q * q)
    for x in range(q):
        if x in hole_etas:
            continue
        base = x * q
        for y in range(q):
            acc = 0
            for (_, b0, eta) in h_parts:
                acc ^= F.mul(cubes[y ^ b0], invs[x ^ eta])
            tr = F.tr[F.mul(acc, D2_inv)]
            grid[base + y] = 1 if tr == 0 else -1

    W = fwht_2d(grid, q)
    return q, grid, W


def compute_spectrum_f4(P, shifts):
    F = GF4Ext(P)
    q = F.q
    T = F.to_int((0, 1))
    s2 = F.sqrt(T)
    Dp = poly_mod_f4(poly_deriv_f4(P), P)
    D = F.sqrt(F.to_int(Dp))
    D2_inv = F.inv(F.mul(D, D))

    h_parts = []
    etas = set()
    for h in shifts:
        h00, h01 = split_frob_f4(h)
        a0 = F.to_int(poly_mod_f4(h00, P))
        b0 = F.to_int(poly_mod_f4(h01, P))
        eta = a0 ^ F.mul(s2, b0)
        etas.add(eta)
        h_parts.append((a0, b0, eta))
    if len(etas) != len(shifts):
        return None

    invs = [0] + [F.inv(x) for x in range(1, q)]
    cubes = [F.mul(x, F.mul(x, x)) for x in range(q)]

    grid = [0] * (q * q)
    for x in range(q):
        if x in etas:
            continue
        base = x * q
        for y in range(q):
            acc = 0
            for (_, b0, eta) in h_parts:
                acc ^= F.mul(cubes[y ^ b0], invs[x ^ eta])
            tr = F.tr[F.mul(acc, D2_inv)]
            grid[base + y] = 1 if tr == 0 else -1

    W = fwht_2d(grid, q)
    return q, grid, W


def summarize_W(q: int, W, L_holes: int):
    N = q * q
    s1 = sum(abs(w) for w in W)
    s2 = sum(w * w for w in W)
    s4 = sum(w ** 4 for w in W)
    s6 = sum(w ** 6 for w in W)
    e1 = s1 / (N * q)
    e2 = s2 / (N * q * q)
    e4 = s4 / (N * q ** 4)
    e6 = s6 / (N * q ** 6)
    max_g = max(abs(w) for w in W) / q
    non_int = sum(1 for w in W if w % q != 0) / N
    diag = 3.0 * (1.0 - L_holes / q) ** 2 - 2.0 * (1.0 - L_holes / q) / (q * q)
    off = e4 - diag
    # Assert exact Parseval
    assert abs(e2 - (1.0 - L_holes / q)) < 1e-13
    p4 = 1.0 - (e4 - 1.0 + ((max_g + 1.0) ** 2 + 2.0) * (1.0 - e2)) / (2.0 * (max_g + 1.0) ** 2)
    p4_opt = pinch_optimal_chebyshev(max_g, e2, e4)
    p6 = 1.0 - ((e4 - 2.0 * e2 + 1.0) ** 2) / (4.0 * (e6 - e4 - e2 + 1.0))
    assert e1 <= p4_opt + 1e-12 <= p4 + 1e-12
    assert e1 <= p6 + 1e-12
    return {
        "q": q, "e1": e1, "e2": e2, "e4": e4, "e6": e6, "max_g": max_g,
        "diag": diag, "off": off, "off_sq": off * math.sqrt(q),
        "non_int": non_int, "p4": p4, "p4_opt": p4_opt, "p6": p6,
    }


def run_suite2():
    print("=" * 78)
    print("SUITE 2: 3-DIAGONAL-PLANE IDENTITY, OFF-DIAGONAL SCALING, M_{2s} & HOLE LEMMA")
    print("=" * 78)

    # 2A: Brute-force verification of exact 3-diagonal-plane decomposition at q=8 (P=T^3+T+1)
    P3 = irreds_f2(3)[0]
    for sh_name, sh in [("2pt(0,1)", [0, 1]), ("4pt_gen(0,1,T,T^2)", [0, 1, 2, 4])]:
        q, grid, W = compute_spectrum_f2(P3, sh)
        N = q * q
        # Direct sum over p1+p2+p3+p4 = 0 in (F_q^2, XOR)
        diag_sum = 0
        off_sum = 0
        for p1 in range(N):
            c1 = grid[p1]
            if c1 == 0:
                continue
            for p2 in range(N):
                c2 = grid[p2]
                if c2 == 0:
                    continue
                p12 = p1 ^ p2
                for p3 in range(N):
                    c3 = grid[p3]
                    if c3 == 0:
                        continue
                    p4 = p12 ^ p3
                    c4 = grid[p4]
                    if c4 == 0:
                        continue
                    prod = c1 * c2 * c3 * c4
                    if p1 == p2 or p1 == p3 or p1 == p4:
                        diag_sum += prod
                    else:
                        off_sum += prod
        S_size = q * (q - len(sh))
        expected_diag = 3 * S_size * S_size - 2 * S_size
        w4_sum = sum(w ** 4 for w in W)
        assert diag_sum == expected_diag
        assert (diag_sum + off_sum) * N == w4_sum
        print(f"  [Brute-Force H_4 q=8] {sh_name}: Diag={diag_sum}=={expected_diag}, "
              f"Off={off_sum}, E[g^4]={(diag_sum+off_sum)/(q**4):.6f} (EXACT MATCH)")

    # 2B: F_2 census across degrees 4..7
    print("\n  --- F_2[T] Census (degrees 4..6 all primes; degree 7 sample of 4 primes) ---")
    tuples_f2 = [
        ("2pt(0,1)", [0, 1], 4),
        ("4pt_par(0,1,T,T+1)", [0, 1, 2, 3], 20),
        ("4pt_gen(0,1,T,T^2)", [0, 1, 2, 4], 20),
        ("4pt_gen(0,1,T^2,T^4)", [0, 1, 4, 16], 16),
        ("4pt_gen(0,1,T,T^3)", [0, 1, 2, 8], 20),
        ("6pt_gen(0,1,T,T+1,T^2,T^3)", [0, 1, 2, 3, 4, 8], 34),
        ("6pt_gen(0,1,T,T^2,T^3,T^4)", [0, 1, 2, 4, 8, 16], 34),
    ]
    total_f2_spectra = 0
    for name, sh, M_th in tuples_f2:
        print(f"  Tuple {name} (Theorem M_{{2s}}={M_th}):")
        for d in (4, 5, 6, 7):
            ps = irreds_f2(d)
            if d == 7:
                ps = ps[:4]
            rows = []
            for P in ps:
                res = compute_spectrum_f2(P, sh)
                if res is not None:
                    q, _, W = res
                    st = summarize_W(q, W, len(sh))
                    assert st["max_g"] <= M_th + 1e-12
                    rows.append(st)
                    total_f2_spectra += 1
            if not rows:
                continue
            q = rows[0]["q"]
            e1_mx = max(r["e1"] for r in rows)
            e4_mn = min(r["e4"] for r in rows)
            e4_mx = max(r["e4"] for r in rows)
            off_mx = max(abs(r["off"]) for r in rows)
            off_sq = max(abs(r["off_sq"]) for r in rows)
            mg_mx = max(r["max_g"] for r in rows)
            ni_mn = min(r["non_int"] for r in rows)
            p4_mx = max(r["p4_opt"] for r in rows)
            p6_mx = max(r["p6"] for r in rows)
            print(f"    d={d} (q={q:3d}, nP={len(rows):2d}): E[g]<={e1_mx:.4f} | "
                  f"E[g^4]=[{e4_mn:.3f},{e4_mx:.3f}] | |off|={off_mx:.4f} (|off|√q={off_sq:.2f}) | "
                  f"max_g={mg_mx:.3f}<={M_th} | non_int>={ni_mn:.3f} | p4*<={p4_mx:.4f} | p6<={p6_mx:.4f}")

    # 2C: F_4 census across degrees 2 (q=16) & 3 (q=64)
    print("\n  --- F_4[T] Census (deg 2 all 6 primes; deg 3 sample of 5 primes) ---")
    # Polynomials in F_4[T]: ()=0, (1,)=1, (2,)=w, (3,)=w^2, (0,1)=T, (1,1)=T+1, (0,0,1)=T^2
    tuples_f4 = [
        ("F4 2pt(0,1)", [(), (1,)], 4),
        ("F4 4pt_par(0,1,T,T+1)", [(), (1,), (0, 1), (1, 1)], 20),
        ("F4 4pt_gen(0,1,T,T^2)", [(), (1,), (0, 1), (0, 0, 1)], 20),
        ("F4 4pt_gen(0,1,w,T)", [(), (1,), (2,), (0, 1)], 20),
        ("F4 6pt_gen(0,1,w,w^2,T,T^2)", [(), (1,), (2,), (3,), (0, 1), (0, 0, 1)], 34),
    ]
    total_f4_spectra = 0
    for name, sh, M_th in tuples_f4:
        print(f"  Tuple {name} (Theorem M_{{2s}}={M_th}):")
        for d in (2, 3):
            ps = irreds_f4(d)
            if d == 3:
                ps = ps[:5]
            rows = []
            for P in ps:
                res = compute_spectrum_f4(P, sh)
                if res is not None:
                    q, _, W = res
                    st = summarize_W(q, W, len(sh))
                    assert st["max_g"] <= M_th + 1e-12
                    rows.append(st)
                    total_f4_spectra += 1
            if not rows:
                continue
            q = rows[0]["q"]
            e1_mx = max(r["e1"] for r in rows)
            e4_mn = min(r["e4"] for r in rows)
            e4_mx = max(r["e4"] for r in rows)
            off_mx = max(abs(r["off"]) for r in rows)
            off_sq = max(abs(r["off_sq"]) for r in rows)
            mg_mx = max(r["max_g"] for r in rows)
            print(f"    d={d} (q={q:3d}, nP={len(rows):2d}): E[g]<={e1_mx:.4f} | "
                  f"E[g^4]=[{e4_mn:.3f},{e4_mx:.3f}] | |off|={off_mx:.4f} (|off|√q={off_sq:.2f}) | "
                  f"max_g={mg_mx:.3f}<={M_th}")

    # 2D: Verify Hole-Perturbation Lemma ||g_{P, I; h} - g_{P, I}||_inf <= 2(L - |I|) / sqrt(q_P)
    print("\n  --- Hole-Perturbation Lemma Audit (|I|=2 inside L=4,6; |I|=4 par inside L=6) ---")
    hole_tests = [
        ("I=(0,1) in L=4 (0,1,T,T^2)", [0, 1], [2, 4]),
        ("I=(0,1) in L=6 (0,1,T,T+1,T^2,T^3)", [0, 1], [2, 3, 4, 8]),
        ("I=(0,1,T,T+1) par in L=6", [0, 1, 2, 3], [4, 8]),
    ]
    hole_checked = 0
    for label, I_sh, J_sh in hole_tests:
        max_ratio = 0.0
        for d in (4, 5, 6):
            for P in irreds_f2(d):
                r1 = compute_spectrum_f2(P, I_sh, extra_holes=())
                r2 = compute_spectrum_f2(P, I_sh, extra_holes=J_sh)
                if r1 is None or r2 is None:
                    continue
                q, _, W1 = r1
                _, _, W2 = r2
                bound = 2.0 * len(J_sh) / math.sqrt(q)
                max_diff = max(abs(abs(a) - abs(b)) for a, b in zip(W1, W2)) / q
                assert max_diff <= bound + 1e-12
                max_ratio = max(max_ratio, max_diff / bound)
                hole_checked += 1
        print(f"    {label}: max(|g_hole - g_pure| / (2|J|/√q_P)) = {max_ratio:.4f} <= 1.0000 (0 violations)")

    print(f"  [PASS] Suite 2 passed: {total_f2_spectra} F_2 spectra, {total_f4_spectra} F_4 spectra, "
          f"{hole_checked} hole-perturbation checks, 0 violations.\n")


# ==============================================================================
# Suite 3: Full-Space M_n^{adm}(F_2) Even Rademacher Moments & Sign Patterns (n <= 18)
# ==============================================================================

def build_mu_table_f2(max_deg: int):
    """
    Compute exact Mobius mu(F) in {-1, 0, +1} for ALL monic polynomials F in F_2[T]
    of degree <= max_deg via recursive squarefree product generation from irreducibles.
    """
    # Step 1: sieve all irreducibles of degree <= max_deg
    # Mark composites using all pairs of monic polys of deg >= 1
    size = 1 << (max_deg + 1)
    is_comp = bytearray(size)
    irreds_by_deg = [[] for _ in range(max_deg + 1)]
    for d in range(1, max_deg + 1):
        lo = 1 << d
        hi = 1 << (d + 1)
        for p in range(lo, hi):
            if not is_comp[p]:
                irreds_by_deg[d].append(p)
                # mark multiples of p
                max_q_deg = max_deg - d
                if max_q_deg >= d:
                    for q in range(p, 1 << (max_q_deg + 1)):
                        is_comp[poly_mul_f2(p, q)] = 1

    # Step 2: generate every monic squarefree polynomial of degree <= max_deg once
    mu = bytearray(size)  # encode: 0 -> 0, 1 -> +1, 2 -> -1
    mu[1] = 1

    # Flatten irreducibles with their degrees
    primes = []
    for d in range(1, max_deg + 1):
        for p in irreds_by_deg[d]:
            primes.append((d, p))

    # Iterative DFS / DP by multiplying primes
    # Maintain list of (deg, poly, sign_bit) for deg <= max_deg // 2?
    # Even simpler: recursion with index!
    # Wait: primes of degree > max_deg // 2 can only appear once at the end!
    # So build all squarefree products using primes of degree <= max_deg // 2,
    # then multiply by 1 or a single large prime!
    half = max_deg // 2
    small_sqf = [(0, 1, 0)]  # (deg, poly, parity)
    for d in range(1, half + 1):
        for p in irreds_by_deg[d]:
            limit = max_deg - d
            add = []
            for cd, cp, cpar in small_sqf:
                if cd <= limit:
                    np = poly_mul_f2(cp, p)
                    npar = cpar ^ 1
                    mu[np] = 2 if npar else 1
                    add.append((cd + d, np, npar))
            small_sqf.extend(add)

    # Group small_sqf by degree for fast multiplication with large primes
    by_deg = [[] for _ in range(max_deg + 1)]
    for cd, cp, cpar in small_sqf:
        by_deg[cd].append((cp, cpar))

    for d in range(half + 1, max_deg + 1):
        rem = max_deg - d
        for p in irreds_by_deg[d]:
            for cd in range(0, rem + 1):
                for cp, cpar in by_deg[cd]:
                    np = poly_mul_f2(cp, p)
                    mu[np] = 1 if cpar else 2  # flip parity

    # Sanity check: number of monic squarefree polynomials of deg n >= 2 in F_2[T] is 2^(n-1)
    for n in range(2, max_deg + 1):
        cnt = sum(1 for f in range(1 << n, 1 << (n + 1)) if mu[f] != 0)
        assert cnt == (1 << (n - 1)), f"Mismatch at deg {n}: {cnt} vs {1<<(n-1)}"
    return mu, irreds_by_deg


def rademacher_even_moments(L: int, max_r: int = 3):
    """Exact E[(sum_{j=1}^L eps_j)^(2r)] for i.i.d. fair Rademacher eps_j in {+-1}."""
    # Exact binomial distribution
    moments = {}
    for r in range(1, max_r + 1):
        total = 0
        for k in range(L + 1):
            c = math.comb(L, k)
            s = L - 2 * k
            total += c * (s ** (2 * r))
        moments[2 * r] = total / (2 ** L)
    return moments


def euler_density_f2(shifts_h0, irreds_by_deg, max_p_deg=12):
    """Approximate exact Euler product c_2(h) = prod_P (1 - nu_h(P) / 2^(2 deg P))."""
    prod = 1.0
    for d in range(1, max_p_deg + 1):
        q2 = float(1 << (2 * d))
        for P in irreds_by_deg[d]:
            residues = {poly_mod_f2(h, P) for h in shifts_h0}
            prod *= 1.0 - len(residues) / q2
    return prod


def run_suite3():
    print("=" * 78)
    print("SUITE 3: FULL-SPACE M_n^{adm}(F_2) EVEN RADEMACHER MOMENTS & SIGN PATTERNS")
    print("=" * 78)
    t0 = time.time()
    max_n = 18
    mu, irreds_by_deg = build_mu_table_f2(max_n)
    print(f"  Built exact F_2[T] Mobius table up to deg {max_n} (2^{max_n}={1<<max_n} monic polys) in {time.time()-t0:.2f}s")

    # Decode mu[f]: 0->0, 1->+1, 2->-1
    dec = (0, 1, -1)

    configs = [
        ("4pt_gen h0=(0,1,T,T^2) [shifts 0,1,T^2,T^4]", [0, 1, 2, 4]),
        ("4pt_par h0=(0,1,T,T+1) [shifts 0,1,T^2,T^2+1]", [0, 1, 2, 3]),
        ("6pt_gen h0=(0,1,T,T+1,T^2,T^3)", [0, 1, 2, 3, 4, 8]),
    ]

    for label, h0_list in configs:
        L = len(h0_list)
        sq_shifts = [poly_mul_f2(h, h) for h in h0_list]
        rad = rademacher_even_moments(L, max_r=3)
        c_euler = euler_density_f2(h0_list, irreds_by_deg, max_p_deg=10)
        print(f"\n  === {label} ===")
        print(f"    Predicted Euler density c_2(h) ≈ {c_euler:.6f}; "
              f"Rademacher moments: M2={rad[2]:.1f}, M4={rad[4]:.1f}, M6={rad[6]:.1f}; "
              f"antipodal target = {1.0/(1<<(L-1)):.5f}")

        for n in (12, 14, 15, 16, 17, 18):
            lo = 1 << n
            hi = 1 << (n + 1)
            adm = 0
            m2 = 0
            m4 = 0
            m6 = 0
            full_prod = 0
            pair01 = 0
            patterns = Counter()
            s0 = sq_shifts[0]
            s1 = sq_shifts[1]
            for F in range(lo, hi):
                # Check simultaneous admissibility
                ok = True
                s_val = 0
                prod_val = 1
                pat = 0
                first_bit = 0
                for idx, sh in enumerate(sq_shifts):
                    mv = dec[mu[F ^ sh]]
                    if mv == 0:
                        ok = False
                        break
                    s_val += mv
                    prod_val *= mv
                    bit = 0 if mv == 1 else 1
                    if idx == 0:
                        first_bit = bit
                    else:
                        pat = (pat << 1) | (bit ^ first_bit)
                if ok:
                    adm += 1
                    sv2 = s_val * s_val
                    m2 += sv2
                    m4 += sv2 * sv2
                    m6 += sv2 * sv2 * sv2
                    full_prod += prod_val
                    patterns[pat] += 1
                # Also full-space binary correlation (0, 1)
                pair01 += dec[mu[F ^ s0]] * dec[mu[F ^ s1]]

            dens = adm / (1 << n)
            e_m2 = m2 / adm
            e_m4 = m4 / adm
            e_m6 = m6 / adm
            e_prod = full_prod / adm
            target_p = 1.0 / (1 << (L - 1))
            max_pat_err = max(abs(patterns[k] / adm - target_p) for k in range(1 << (L - 1)))
            seen_pats = sum(1 for k in range(1 << (L - 1)) if patterns[k] > 0)
            print(f"    n={n:2d}: adm={adm:6d} (dens={dens:.5f}) | "
                  f"M2={e_m2:5.3f} M4={e_m4:7.2f} M6={e_m6:8.1f} | "
                  f"C_{L}pt={e_prod:+.4f} | antipodal {seen_pats}/{1<<(L-1)} max_err={max_pat_err:.4f}")
            if n == 18:
                # Verify close convergence at n = 18
                assert abs(dens - c_euler) < 0.005
                assert seen_pats == (1 << (L - 1))
                assert abs(e_m2 - rad[2]) / rad[2] < 0.04
                assert abs(e_m4 - rad[4]) / rad[4] < 0.08
                assert max_pat_err < 0.01

    print("  [PASS] Suite 3 passed: exact full-space density, moments & antipodal equidistribution verified.\n")


# ==============================================================================
# Suite 4: PGL_2(F_2) Action, Orbits of Binary Quadratics & Mixed-Shift Impossibility
# ==============================================================================

def run_suite4():
    print("=" * 78)
    print("SUITE 4: PGL_2(F_2) INVARIANCE & MIXED DEGREE-2 SHIFT IMPOSSIBILITY")
    print("=" * 78)

    # 4A: All 6 matrices of PGL_2(F_2) = GL_2(F_2)
    pgl2 = [
        (a, b, c, d)
        for a in (0, 1) for b in (0, 1) for c in (0, 1) for d in (0, 1)
        if ((a * d) ^ (b * c)) == 1
    ]
    assert len(pgl2) == 6

    def act_quad(mat, q_form):
        # q_form = (c2, c1, c0) representing c2 X^2 + c1 X Y + c0 Y^2 over F_2
        a, b, c, d = mat
        c2, c1, c0 = q_form
        # c2 (aX+bY)^2 + c1 (aX+bY)(cX+dY) + c0 (cX+dY)^2
        n2 = (c2 * a * a ^ c1 * a * c ^ c0 * c * c) & 1
        n1 = (c1 * (a * d ^ b * c)) & 1
        n0 = (c2 * b * b ^ c1 * b * d ^ c0 * d * d) & 1
        return (n2, n1, n0)

    # Check pointwise invariance of Q(X,Y) = X^2 + X Y + Y^2 = (1, 1, 1)
    for m in pgl2:
        assert act_quad(m, (1, 1, 1)) == (1, 1, 1)

    # Compute exact orbit partition of all 7 nonzero binary quadratic forms over F_2
    nonzero_quads = [
        (c2, c1, c0)
        for c2 in (0, 1) for c1 in (0, 1) for c0 in (0, 1)
        if (c2, c1, c0) != (0, 0, 0)
    ]
    orbits = []
    seen = set()
    for qf in nonzero_quads:
        if qf in seen:
            continue
        orb = frozenset(act_quad(m, qf) for m in pgl2)
        orbits.append(orb)
        seen |= orb
    orbit_sizes = sorted(len(o) for o in orbits)
    assert orbit_sizes == [1, 3, 3]
    print(f"  |PGL_2(F_2)| = {len(pgl2)}; nonzero binary quadratic forms = {len(nonzero_quads)}")
    print(f"  Exact PGL_2(F_2) orbit sizes = {orbit_sizes}:")
    for orb in sorted(orbits, key=len):
        print(f"    size {len(orb)}: {sorted(orb)}")

    # 4B: Direct verification of Mobius odd-shift criterion:
    # (aT + b)(cT + d) == T^2 + T + 1 has ZERO solutions in F_2^4
    sols_f2 = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                for d in (0, 1):
                    # (aT+b)(cT+d) = (ac)T^2 + (ad+bc)T + (bd)
                    if (a & c) == 1 and ((a & d) ^ (b & c)) == 1 and (b & d) == 1:
                        sols_f2 += 1
    assert sols_f2 == 0
    print(f"  Solutions to (aT+b)(cT+d) = T^2+T+1 in F_2^4: {sols_f2} (EXACT IMPOSSIBILITY)")

    # 4C: Verify affine non-reduction over F_2, F_4, F_8 for all irreducible quadratics
    # Over F_4: every irreducible quadratic c2 T^2 + c1 T + c0 has c2 != 0 and c1 != 0
    irred_f4_deg2 = irreds_f4(2)
    assert len(irred_f4_deg2) == 6
    aff_hits = 0
    for h in irred_f4_deg2:
        c0, c1, c2 = h
        for a in (1, 2, 3):  # F_4^*
            for b in (0, 1, 2, 3):  # F_4
                # h(aT + b) = c2 a^2 T^2 + c1 a T + (c2 b^2 + c1 b + c0)
                new_c2 = F4_MUL[c2][F4_MUL[a][a]]
                new_c1 = F4_MUL[c1][a]
                if new_c1 == 0 or new_c2 == 0:
                    aff_hits += 1
    assert aff_hits == 0
    # Also check Mobius factorization impossibility over F_4 for all 6 irred quadratics
    mob_hits_f4 = 0
    for h in irred_f4_deg2:
        c0, c1, c2 = h
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        det = F4_MUL[a][d] ^ F4_MUL[b][c]
                        if det == 0:
                            continue
                        # Check c1 * (aT+b)(cT+d) == det * (c2 T^2 + c1 T + c0)
                        lhs2 = F4_MUL[c1][F4_MUL[a][c]]
                        lhs1 = F4_MUL[c1][det]
                        lhs0 = F4_MUL[c1][F4_MUL[b][d]]
                        if (lhs2 == F4_MUL[det][c2] and
                                lhs1 == F4_MUL[det][c1] and
                                lhs0 == F4_MUL[det][c0]):
                            mob_hits_f4 += 1
    assert mob_hits_f4 == 0
    print(f"  All {len(irred_f4_deg2)} irreducible quadratics over F_4: "
          f"affine reductions={aff_hits}, Mobius odd-shift reductions={mob_hits_f4}")
    print("  [PASS] Suite 4 passed with 0 violations.\n")


def main():
    t_start = time.time()
    run_suite1()
    run_suite2()
    run_suite3()
    run_suite4()
    print(f"ALL 4 SUITES PASSED CLEANLY in {time.time() - t_start:.2f}s (EXIT=0).")


if __name__ == "__main__":
    main()
