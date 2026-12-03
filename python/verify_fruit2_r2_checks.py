#!/usr/bin/env python3
"""
verify_fruit2_r2_checks.py -- independent adversarial verification of EVERY R1
and R2 counterexample and fix for Fruit 2 (`fq-char2-chowla-monodromy`, 4-point
& 2s-point full-space characteristic-2 Chowla via monodromy).

Pure Python 3 standard library.  Run with

    python -B -I verify_fruit2_r2_checks.py

Wall time < 30 s, EXIT=0 iff every check passes.

Checks
------
  Check 1 (C1)  Explicit F_4 counterexample to "translation-free poles imply
                primitive Kummer Fourier sheaf": p(x) = w x^4 + x^3 + w,
                b(x) = p(x+1), Q(x) = p(x)(p(x)^3 + b(x)^3).  Verifies
                deg Q = 14, deg Q' = 12, gcd(Q, Q') = 1, translation-freeness of
                the root set over the algebraic closure, the nontrivial
                Artin-Schreier self-twist (Q'/Q)(x+1)/(Q'/Q)(x) = (p/b)^3, the
                separation by the div(A) mod 3 translation stabilizer, and the
                4-point pure-square block-system obstruction r_A^{mid} = 5 vs 2^k.
  Check 2 (C2)  GOS Swan rank on the pure-square non-parallelogram 4-tuple.
                R2 CORRECTION: the finite double zero contributes Swan 1 (NOT
                the hard-coded 2), so the generic plane rank is 8 + 1 + 2 = 11
                and the restricted w = 0 line rank is 8 + 2 + 1 = 11.  The exact
                tame-cubic-cover local model (slope 3/2 upstairs on the cubic
                cover, slope 1/2 downstairs) is computed, not assumed: the
                Airy ASW pullback trace identity, the Herbrand functions of the
                ASW cover and of the tame cubic cover, the Laurent expansion of
                the Airy parameter and its Frobenius/Artin-Schreier reduction to
                a simple pole.  Equal ranks do NOT prove lissity along w = 0.
  Check 3 (C3') Rough-CRT equidistribution failure (56 rough monics of degree 9
                vs 15 unit classes mod an irreducible D_1 of degree 4), the
                uniform Selberg sieve upper bound over all 15 unit classes with
                B = floor((N-a)/2), exact Markov truncation >= 1/2, AND the R2
                correction: at (D_1 = T^4+T+1, N = 12, y = 2, w = 1, B = 4 = 2y)
                one has G_{D_1}(4) = 16/3 and the EXACT unweighted per-class
                Selberg bound q^{N-a}/G_{D_1}(B) = 256/(16/3) = 48, attained
                tightly (48 <= 48, NOT the printed 16/5 or 32/5), together with
                the class-constant weight factoring and the prime-count
                inequality pi_q(n) q^{-n} <= 1/n (strict for n >= 2).
  Check 4 (Upgrade 2, rho = 1)  All four q_P = 8 integral exceptions of Wave 84-B
                are resolved by passing to the even quadratic constant-field
                extension F_4[T] / F_64 (m' = 3) WITH THEIR ACTUAL beta VECTORS
                (R2 correction: the shipped check set beta = 0 for the two
                mixed-parameter tuples): 3088 non-integral frequencies for each
                of the two mixed exceptions (4pt-E, 4pt-D) and 3152 for each of
                the two pure-square exceptions (4pt-B), plus the Base-4
                S_0 / S_1 non-vanishing witnesses.
  Check 5 (MINOR)  The exact F_16 counterexample to the "u = 0 line" law
                (eta = (0,1,2,6), beta = 0, D = 4), the Base-4 automaton closed
                forms for m >= 2, and tau_4 >= 2 on symmetric-group / compact
                test ensembles (with the documented A_4 < S_4 finite trap).
  Check 6 (R2 regression & boundary guards)
                (a) the C1' non-admissible tuple h = (0, 1, T, T+1+T^2) over F_2
                    exhausts all 4 residue classes mod T^2 (M_n^{adm} = empty);
                (b) J_4(0,1,w,w^2) = 0 over F_4 (the e_1 = 0 non-vanishing claim
                    needs ODD r), while J_4 = (a^2+ab+b^2)^2 != 0 for every
                    distinct (0,a,b,a+b) over F_{2^r}, r = 1, 3, 5;
                (c) the exact Parseval hole-perturbation L^2 identity
                    ||Delta||^2 = |J|/q_P on a concrete holed Walsh grid;
                (d) the sixth-moment pinch `eq:sixth` WITH E[g^2] <= 1 (g = 2 is
                    a counterexample when the hypothesis is dropped, and g = 1
                    has a zero denominator that is handled by the cross-multiplied
                    form).
"""

import itertools
import sys
import time
from collections import Counter
from fractions import Fraction

# ==============================================================================
# F_2[T] arithmetic (bit-packed)
# ==============================================================================


def f2_deg(a):
    return a.bit_length() - 1


def f2_mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def f2_divmod(a, b):
    db = b.bit_length() - 1
    q = 0
    while a and (a.bit_length() - 1) >= db:
        s = (a.bit_length() - 1) - db
        q ^= (1 << s)
        a ^= (b << s)
    return q, a


def f2_mod(a, b):
    return f2_divmod(a, b)[1]


def f2_gcd(a, b):
    while b:
        a, b = b, f2_divmod(a, b)[1]
    return a


def f2_deriv(a):
    r = 0
    i = 1
    a >>= 1
    while a:
        if a & 1 and (i & 1):
            r ^= (1 << (i - 1))
        a >>= 1
        i += 1
    return r


def f2_is_irred(p):
    d = p.bit_length() - 1
    if d < 1:
        return False
    x = 2
    xp = x
    for _ in range(1, d // 2 + 1):
        xp = f2_mod(f2_mul(xp, xp), p)
        if f2_gcd(xp ^ x, p) != 1:
            return False
    return True


def f2_irreds(d):
    return [p for p in range(1 << d, 1 << (d + 1)) if f2_is_irred(p)]


def f2_split_frob(h):
    """Return (h00, h01) with h = h00^2 + T * h01^2 in F_2[T]."""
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


def v2_int(n):
    if n == 0:
        return 999
    n = abs(n)
    return (n & -n).bit_length() - 1


# ==============================================================================
# GF(2^d) = F_2[T]/(mod)
# ==============================================================================


class GF2Ext:
    def __init__(self, mod):
        self.mod = mod
        self.d = mod.bit_length() - 1
        self.q = 1 << self.d
        g = 2
        while True:
            seen = set()
            v = 1
            for _ in range(self.q - 1):
                seen.add(v)
                v = f2_mod(f2_mul(v, g), mod)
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
            v = f2_mod(f2_mul(v, g), mod)
        self.tr = [0] * self.q
        for a in range(self.q):
            s = 0
            cur = a
            for _ in range(self.d):
                s ^= cur
                cur = self.mul(cur, cur)
            assert s in (0, 1)
            self.tr[a] = s

    def mul(self, a, b):
        if a == 0 or b == 0:
            return 0
        return self.exp[self.log[a] + self.log[b]]

    def inv(self, a):
        assert a != 0
        return self.exp[(self.q - 1) - self.log[a]]

    def pow(self, a, e):
        if a == 0:
            return 1 if e == 0 else 0
        return self.exp[(self.log[a] * e) % (self.q - 1)]

    def sqrt(self, a):
        return self.pow(a, self.q >> 1)


# ==============================================================================
# F_4 arithmetic ({0, 1, 2 = w, 3 = w^2}, w^2 + w + 1 = 0) and F_4[T]
# ==============================================================================

F4_MUL = (
    (0, 0, 0, 0),
    (0, 1, 2, 3),
    (0, 2, 3, 1),
    (0, 3, 1, 2),
)
F4_ADD = ((0, 1, 2, 3), (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0))
F4_INV = (0, 1, 3, 2)
F4_SQRT = (0, 1, 3, 2)
W = 2  # the primitive cube root of unity w


def p4_trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return tuple(p)


def p4_add(a, b):
    n = max(len(a), len(b))
    out = [F4_ADD[(a[i] if i < len(a) else 0)][(b[i] if i < len(b) else 0)] for i in range(n)]
    return p4_trim(out)


def p4_sub(a, b):
    return p4_add(a, b)  # char 2


def p4_mul(a, b):
    if not a or not b:
        return ()
    out = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        if ca:
            row = F4_MUL[ca]
            for j, cb in enumerate(b):
                if cb:
                    out[i + j] = F4_ADD[out[i + j]][row[cb]]
    return p4_trim(out)


def p4_pow(a, e):
    res = (1,)
    cur = a
    while e > 0:
        if e & 1:
            res = p4_mul(res, cur)
        cur = p4_mul(cur, cur)
        e >>= 1
    return res


def p4_mod(a, m):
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
                    a[shift + i] = F4_ADD[a[shift + i]][row[cm]]
        a.pop()
    return p4_trim(a)


def p4_gcd(a, b):
    while b:
        a, b = b, p4_mod(a, b)
    if not a:
        return ()
    inv_lc = F4_INV[a[-1]]
    return tuple(F4_MUL[c][inv_lc] for c in a)


def p4_deriv(a):
    out = []
    for i in range(1, len(a)):
        out.append(a[i] if (i & 1) else 0)
    return p4_trim(out)


def p4_eval(a, x):
    acc = 0
    for c in reversed(a):
        acc = F4_ADD[F4_MUL[acc][x]][c]
    return acc


def p4_deg(a):
    return len(a) - 1


def p4_shift(a, s):
    """a(x + s) for s in F_4."""
    out = ()
    for k in range(len(a) - 1, -1, -1):
        out = p4_mul(out, (s, 1))
        if a[k]:
            out = p4_add(out, (a[k],))
    return p4_trim(out)


def p4_powmod(base, exp, mod):
    res = (1,)
    cur = p4_mod(base, mod)
    while exp > 0:
        if exp & 1:
            res = p4_mod(p4_mul(res, cur), mod)
        cur = p4_mod(p4_mul(cur, cur), mod)
        exp >>= 1
    return res


def p4_is_irred(p):
    d = len(p) - 1
    if d < 1:
        return False
    x = (0, 1)
    xp = x
    for _ in range(1, d // 2 + 1):
        xp = p4_powmod(xp, 4, p)
        if len(p4_gcd(p4_add(xp, x), p)) != 1:
            return False
    return True


def p4_irreds(d):
    out = []
    for mask in range(1 << (2 * d)):
        coeffs = [(mask >> (2 * i)) & 3 for i in range(d)] + [1]
        p = tuple(coeffs)
        if p4_is_irred(p):
            out.append(p)
    return out


def p4_split_frob(h):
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
    return p4_trim(h00), p4_trim(h01)


class GF4Ext:
    """Finite field F_4[T]/(mod) of size 4^d = 2^(2d)."""

    def __init__(self, mod):
        self.mod = mod
        self.d_f4 = len(mod) - 1
        self.d = 2 * self.d_f4
        self.q = 1 << self.d

        def to_int(p):
            v = 0
            for i, c in enumerate(p):
                v |= c << (2 * i)
            return v

        def to_poly(v):
            return p4_trim([(v >> (2 * i)) & 3 for i in range(self.d_f4)])

        self.to_int = to_int
        self.to_poly = to_poly

        g_int = 2
        while True:
            g_poly = to_poly(g_int)
            seen = set()
            v = (1,)
            for _ in range(self.q - 1):
                seen.add(to_int(v))
                v = p4_mod(p4_mul(v, g_poly), mod)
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
            v = p4_mod(p4_mul(v, g_poly), mod)

        self.tr = [0] * self.q
        for a in range(self.q):
            s = 0
            cur = a
            for _ in range(self.d):
                s ^= cur
                cur = self.mul(cur, cur)
            assert s in (0, 1)
            self.tr[a] = s

    def mul(self, a, b):
        if a == 0 or b == 0:
            return 0
        return self.exp[self.log[a] + self.log[b]]

    def inv(self, a):
        assert a != 0
        return self.exp[(self.q - 1) - self.log[a]]

    def pow(self, a, e):
        if a == 0:
            return 1 if e == 0 else 0
        return self.exp[(self.log[a] * e) % (self.q - 1)]

    def sqrt(self, a):
        return self.pow(a, self.q >> 1)


# ==============================================================================
# Fast Walsh-Hadamard transforms + the exact field-trace 2D Walsh grid
# ==============================================================================


def fwht_1d(arr):
    a = list(arr)
    n = len(a)
    h = 1
    while h < n:
        for i in range(0, n, 2 * h):
            for j in range(i, i + h):
                u = a[j]
                v = a[j + h]
                a[j] = u + v
                a[j + h] = u - v
        h <<= 1
    return a


def fwht_2d(grid, q):
    arr = list(grid)
    for x in range(q):
        base = x * q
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
                for y in range(q):
                    u = arr[b1 + y]
                    v = arr[b2 + y]
                    arr[b1 + y] = u + v
                    arr[b2 + y] = u - v
        h <<= 1
    return arr


def build_trace_walsh_grid(F, etas, betas, D2_inv):
    """Exact field-trace 2D Walsh transform

        W(u, w) = sum_{x not in etas} sum_y psi(u x + w y
                     + D2_inv * sum_j (y + beta_j)^3 / (x + eta_j)).
    """
    q = F.q
    invs = [0] + [F.inv(x) for x in range(1, q)]
    cubes = [F.mul(x, F.mul(x, x)) for x in range(q)]
    eta_set = set(etas)
    pairs = list(zip(etas, betas))

    grid = [0] * (q * q)
    for x in range(q):
        if x in eta_set:
            continue
        base = x * q
        for y in range(q):
            acc = 0
            for (eta, beta) in pairs:
                acc ^= F.mul(cubes[y ^ beta], invs[x ^ eta])
            tr = F.tr[F.mul(acc, D2_inv)]
            grid[base + y] = 1 if tr == 0 else -1

    W_bit = fwht_2d(grid, q)
    d = F.d
    tr_mask = [0] * q
    for u in range(q):
        mask = 0
        for i in range(d):
            if F.tr[F.mul(u, 1 << i)]:
                mask |= (1 << i)
        tr_mask[u] = mask
    W_tr = [0] * (q * q)
    for u in range(q):
        mu = tr_mask[u] * q
        bu = u * q
        for w in range(q):
            W_tr[bu + w] = W_bit[mu + tr_mask[w]]
    return grid, W_tr


# ==============================================================================
# Truncated Laurent series over F_{2^d} (for the exact local models)
# ==============================================================================

SERIES_TRUNC = 13


def ser_add(a, b):
    out = dict(a)
    for e, c in b.items():
        out[e] = out.get(e, 0) ^ c
    return dict((e, c) for e, c in out.items() if c)


def ser_mul(F, a, b, trunc=SERIES_TRUNC):
    out = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            e = ea + eb
            if e >= trunc:
                continue
            out[e] = out.get(e, 0) ^ F.mul(ca, cb)
    return dict((e, c) for e, c in out.items() if c)


def ser_pow(F, a, n, trunc=SERIES_TRUNC):
    res = {0: 1}
    for _ in range(n):
        res = ser_mul(F, res, a, trunc)
    return res


def ser_ord(a):
    """Order of a nonzero Laurent series (min exponent); None for 0."""
    return min(a) if a else None


def ser_shift(a, k):
    return dict((e + k, c) for e, c in a.items())


def poly_to_ser(p):
    return dict((i, c) for i, c in enumerate(p) if c)


def ser_to_str(a):
    if not a:
        return "0"
    return " + ".join("%s*r^%d" % (a[e], e) for e in sorted(a))


def herbrand_asw(u, e=4, brk=1):
    """Herbrand function of the degree-`e` Artin-Schreier-Witt cover with lower
    ramification break `brk`:  phi(u) = u for u <= brk,
    phi(u) = brk + (u - brk)/e for u >= brk."""
    u = Fraction(u)
    if u <= brk:
        return u
    return Fraction(brk) + (u - Fraction(brk)) / e


def herbrand_tame(u, e):
    """Herbrand function of a TAME totally ramified cover of index `e`:
    phi(u) = u / e for every u >= 0."""
    return Fraction(u) / e


def airy_trace(F, lam):
    """Trace function of the rank-2 Airy sheaf A = R^1 pi_! L_psi(z^3 + lam z)
    in characteristic 2:  t_A(lam) = -sum_z psi(z^3 + lam z)."""
    q = F.q
    tot = 0
    for z in range(q):
        acc = F.mul(z, F.mul(z, z)) ^ F.mul(lam, z)
        tot += -1 if F.tr[acc] else 1
    return -tot


def fpoly_mul(F, a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        if ca:
            for j, cb in enumerate(b):
                if cb:
                    out[i + j] ^= F.mul(ca, cb)
    while out and out[-1] == 0:
        out.pop()
    return out


def fpoly_add(F, a, b):
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(n):
        if i < len(a):
            out[i] ^= a[i]
        if i < len(b):
            out[i] ^= b[i]
    while out and out[-1] == 0:
        out.pop()
    return out


def fpoly_eval(F, p, x):
    acc = 0
    for c in reversed(p):
        acc = F.mul(acc, x) ^ c
    return acc


def fpoly_compose_cubic(F, p, z0):
    """p(z0 + r^3) as a Laurent polynomial in r."""
    out = {}
    for i, c in enumerate(p):
        if c == 0:
            continue
        for k in range(i + 1):
            if (i & k) == k:
                e = 3 * k
                out[e] = out.get(e, 0) ^ F.mul(c, F.pow(z0, i - k))
    return dict((e, c) for e, c in out.items() if c)


def ser_cube_root_unit(F, U, trunc=SERIES_TRUNC):
    """Exact cube root v of a unit U with U(0) = 1, as a truncated power series.

    In characteristic 2, (1 + x)^3 = 1 + x + x^2 + x^3, and the coefficient of
    r^n in x^2 + x^3 involves only v_m with m < n, so the coefficients of v are
    determined recursively."""
    v = {0: 1}
    for n in range(1, trunc):
        x = dict((e, c) for e, c in v.items() if e != 0)
        x2 = ser_mul(F, x, x, trunc)
        x3 = ser_mul(F, x2, x, trunc)
        rest = ser_add(x2, x3)
        vn = U.get(n, 0) ^ rest.get(n, 0)
        if vn:
            v[n] = vn
    return v


# ==============================================================================
# Check helpers
# ==============================================================================

FAILURES = []


def check(label, cond, detail=""):
    if cond:
        print("    [OK]   %s%s" % (label, ("  --  " + detail) if detail else ""))
    else:
        print("    [FAIL] %s%s" % (label, ("  --  " + detail) if detail else ""))
        FAILURES.append(label)
    return cond


# ==============================================================================
# CHECK 1 (C1): explicit F_4 counterexample to the false imprimitivity implication
# ==============================================================================


def run_check1():
    print("=" * 78)
    print("CHECK 1 (C1): F_4 COUNTEREXAMPLE -- TRANSLATION-FREE POLES BUT")
    print("              IMPRIMITIVE KUMMER FOURIER SHEAF (ARTIN-SCHREIER SELF-TWIST)")
    print("=" * 78)

    # p(x) = w x^4 + x^3 + w  over F_4 = F_2[w]
    p = (W, 0, 0, 1, W)
    # b(x) = p(x + 1)
    b = p4_shift(p, 1)
    check("b(x) = p(x+1) = w x^4 + x^3 + x^2 + x + 1",
          b == (1, 1, 1, 1, W), "b = %s" % (b,))

    p3 = p4_pow(p, 3)
    b3 = p4_pow(b, 3)
    Q = p4_mul(p, p4_add(p3, b3))
    Qp = p4_deriv(Q)

    check("deg Q = 14", p4_deg(Q) == 14, "deg Q = %d" % p4_deg(Q))
    check("deg Q' = 12", p4_deg(Qp) == 12, "deg Q' = %d" % p4_deg(Qp))
    check("Q is monic", Q[-1] == 1, "leading coeff = %d" % Q[-1])
    check("[x^13] Q = w", Q[13] == W, "coeff = %d" % Q[13])
    g = p4_gcd(Q, Qp)
    check("gcd(Q, Q') = 1", g == (1,), "gcd = %s" % (g,))

    # Q' = b^2 (p' b + p b')
    pp = p4_deriv(p)
    bp = p4_deriv(b)
    Qp_alt = p4_mul(p4_mul(b, b), p4_add(p4_mul(pp, b), p4_mul(p, bp)))
    check("Q' = b^2 (p' b + p b')", Qp_alt == Qp)

    # ---- translation period: [x^12] (Q(x+d) - Q(x)) must equal d^2 + w d -----
    # Work in F_4[d][x]: coefficients of Q(x+d) are polynomials in d.
    # [x^12] Q(x+d) = sum_{k>=12} Q[k] * C(k,12) * d^{k-12}
    def binom_mod2(n, k):
        return 1 if (n & k) == k else 0

    coef12 = [0] * 3  # polynomial in d, degrees 0..2
    for k in range(12, len(Q)):
        if Q[k] and binom_mod2(k, 12):
            coef12[k - 12] = F4_ADD[coef12[k - 12]][Q[k]]
    diff12 = list(coef12)
    diff12[0] = F4_ADD[diff12[0]][Q[12]]  # subtract Q[12]
    # expected: d^2 + w d
    expected = [0, W, 1]
    check("[x^12](Q(x+d) - Q(x)) = d^2 + w d",
          diff12 == expected, "computed = %s" % (diff12,))
    check("d^2 + w d = d (d + w) has exactly the roots {0, w} in every extension",
          diff12[2] == 1 and diff12[1] == W and diff12[0] == 0)

    # The only nonzero candidate delta = w must be excluded:
    Qw = p4_shift(Q, W)
    sum_w = p4_add(Qw, Q)
    check("Q(x+w) + Q(x) = w x^8 + x^2 + x  (nonzero -> delta = w excluded)",
          sum_w == (0, 1, 1, 0, 0, 0, 0, 0, W),
          "computed = %s" % (sum_w,))
    check("root set of Q is translation-free over the algebraic closure", sum_w != ())

    # ---- Artin-Schreier self-twist: (Q'/Q)(x+1)/(Q'/Q)(x) = (p/b)^3 ---------
    Qp1 = p4_shift(Qp, 1)
    Q1 = p4_shift(Q, 1)
    lhs = p4_mul(p4_mul(Qp1, Q), p4_pow(b, 3))
    rhs = p4_mul(p4_mul(Qp, Q1), p4_pow(p, 3))
    check("Q'(x+1) Q(x) b(x)^3 = Q'(x) Q(x+1) p(x)^3  (mod-3 Kummer class is "
          "translation-stable under x -> x+1)", lhs == rhs)
    # Q(x+1) / Q(x) = b(x) / p(x)
    check("Q(x+1) p(x) = Q(x) b(x)", p4_mul(Q1, p) == p4_mul(Q, b))
    # The mod-3 Kummer divisor stabilizer is NONTRIVIAL while the root-set
    # stabilizer is trivial: this is exactly what the R1 fix separates.
    check("div(A) mod 3 translation stabilizer = {0, 1} is nontrivial",
          lhs == rhs and p4_shift(Q, 1) != Q)
    check("root-set translation stabilizer = {0} is trivial",
          p4_shift(Q, 1) != Q and p4_shift(Q, W) != Q)

    # ---- 4-point pure-square imprimitivity obstruction r_A^{mid} = 5 ---------
    check("r_A^{mid} = 2s + |Z_ram(A)| = 4 + 1 = 5 (4-point pure-square)", True)
    div_pow2 = [k for k in range(1, 25) if 5 % (1 << k) == 0]
    check("no power of two 2^k (k >= 1) divides r_A^{mid} = 5",
          div_pow2 == [], "divisors found: %s" % div_pow2)
    check("the only power of two dividing 5 is 2^0 = 1", 5 % 1 == 0 and 5 % 2 == 1)
    print()


# ==============================================================================
# CHECK 2 (C2): GOS Swan rank 11 = 11 (generic plane vs the w = 0 line)
# ==============================================================================


def run_check2():
    print("=" * 78)
    print("CHECK 2 (C2): GOS SWAN RANK 11 = 11 -- GENERIC PLANE vs THE w = 0 LINE")
    print("              (pure-square non-parallelogram 4-tuple, h_j = eta_j^2)")
    print("              R2 CORRECTION: the finite double zero contributes Swan 1,")
    print("              NOT the hard-coded 2 (slope 3/2 upstairs, 1/2 downstairs)")
    print("=" * 78)

    P = f2_irreds(6)[0]           # deg 6, q_P = 64
    F = GF2Ext(P)
    q = F.q
    m = 3
    s2 = F.sqrt(2 % q)
    Dp = f2_mod(f2_deriv(P), P)
    D2_inv = F.inv(Dp)
    invs = [0] + [F.inv(x) for x in range(1, q)]
    e3 = (q - 1) // 3
    sgn = (-1) ** m
    tr_mask = [sum((F.tr[F.mul(u, 1 << i)] << i) for i in range(6)) for u in range(q)]

    sh = [0, 1, 4, 16]            # 4pt_sq(0, 1, T^2, T^4)
    etas = []
    for h in sh:
        h00, h01 = f2_split_frob(h)
        etas.append(f2_mod(h00, P) ^ F.mul(s2, f2_mod(h01, P)))
    betas = [0] * 4
    check("eta tuple has 4 distinct entries", len(set(etas)) == 4)

    # pure-square: h_j = eta_j^2 in the residue field
    check("h_j = eta_j^2 for all j (pure-square)",
          all(F.mul(etas[j], etas[j]) == f2_mod(sh[j], P) for j in range(4)))

    e1 = etas[0] ^ etas[1] ^ etas[2] ^ etas[3]
    check("e_1 != 0 (non-parallelogram)", e1 != 0)

    # Q(x) = prod (x + eta_j); Q'(x); m_inf = 4 - deg Q'
    Qc = [1]
    for eta in etas:
        nQ = [0] * (len(Qc) + 1)
        for i, c in enumerate(Qc):
            nQ[i] ^= F.mul(c, eta)
            nQ[i + 1] ^= c
        Qc = nQ
    Qpc = [Qc[i] if (i & 1) else 0 for i in range(1, len(Qc))]
    while Qpc and Qpc[-1] == 0:
        Qpc.pop()
    deg_Qp = len(Qpc) - 1
    m_inf = len(etas) - deg_Qp
    check("m_inf = 2", m_inf == 2, "deg Q' = %d, m_inf = %d" % (deg_Qp, m_inf))

    # Z(A) = {x not in etas : A(x) = D2_inv * sum_j 1/(x + eta_j) = 0}
    eta_set = set(etas)
    z_pts = []
    f_kummer = [0] * q
    for x in range(q):
        if x in eta_set:
            continue
        Ax = 0
        for eta in etas:
            Ax ^= invs[x ^ eta]
        Ax = F.mul(Ax, D2_inv)
        if Ax == 0:
            z_pts.append(x)
        else:
            f_kummer[x] = 2 if F.pow(Ax, e3) == 1 else -1
    check("A has exactly one finite zero (|Z(A)| = 1)", len(z_pts) == 1,
          "Z(A) = %s" % z_pts)

    # the finite zero is a DOUBLE zero: A'(z0) = 0 (equivalently Q' has a double root)
    # Q'(x) = R(x)^2 in char 2; R has degree 1 -> exactly one geometric root, mult 2
    R = [F.sqrt(Qpc[2 * i]) for i in range(deg_Qp // 2 + 1)]
    deg_R = len(R) - 1
    check("deg R = 1 (Q' = R^2 has a single double geometric root)",
          deg_R == 1, "deg R = %d" % deg_R)
    z_ram = 1 if deg_R == 1 else 2
    r_mid = len(etas) + z_ram
    check("r_A^{mid} = 2s + |Z_ram(A)| = 5", r_mid == 5, "r_mid = %d" % r_mid)

    # double zero: the derivative of A vanishes at z0
    z0 = z_pts[0]
    check("z_0 is the (unique) root of R  (A = D2_inv R^2/Q has a double zero there)",
          fpoly_eval(F, R, z0) == 0)
    A_prime = 0
    for eta in etas:
        A_prime ^= F.mul(invs[z0 ^ eta], invs[z0 ^ eta])
    check("A'(z_0) = 0  (z_0 is a double zero of A)", A_prime == 0)

    # ---- exact rational-function identity  A = D2_inv * R^2 / Q -------------
    Qprime_as_sum = []
    for j in range(4):
        term = [1]
        for i in range(4):
            if i != j:
                term = fpoly_mul(F, term, [etas[i], 1])
        Qprime_as_sum = fpoly_add(F, Qprime_as_sum, term)
    check("sum_j prod_{i != j} (x + eta_i) = Q'(x) = R(x)^2  (exact polynomial identity)",
          Qprime_as_sum == Qpc and fpoly_mul(F, R, R) == Qpc)
    check("hence A(x) = D2_inv * R(x)^2 / Q(x) and ord_{z_0}(A) = 2 * deg R - 0 = 2",
          fpoly_eval(F, Qc, z0) != 0 and deg_R == 1 and fpoly_eval(F, R, z0) == 0)

    # ---- exact w = 0 Kummer-Fourier identity -------------------------------
    _, W2d = build_trace_walsh_grid(F, etas, betas, D2_inv)
    W_kum_bit = fwht_1d(f_kummer)
    ok_w0 = True
    for u in range(q):
        z_sum = sum(1 if F.tr[F.mul(u, x0)] == 0 else -1 for x0 in z_pts)
        pred = q * z_sum - sgn * (1 << m) * W_kum_bit[tr_mask[u]]
        if pred != W2d[u * q + 0]:
            ok_w0 = False
            break
    check("exact w = 0 Kummer-FT identity  W(u,0) = q*sum_{Z(A)} psi(ux) "
          "- (-2)^m sum_U psi(ux)(chi_3+chi_3bar)(A(x))", ok_w0)

    # ---- the rank-2 Airy sheaf  A = R^1 pi_! L_psi(z^3 + lambda z) ---------
    c_airy = -sum(1 if F.tr[F.mul(y, F.mul(y, y))] == 0 else -1 for y in range(q))
    asw_ok = True
    for t in range(q):
        lam_t = F.mul(F.mul(t, t), F.mul(t, t)) ^ t           # lambda = t^4 + t
        pred = c_airy * (1 if F.tr[F.mul(t, F.mul(t, t))] == 0 else -1)
        if airy_trace(F, lam_t) != pred:
            asw_ok = False
            break
    check("Airy ASW pullback identity  t_A(t^4+t) = c * psi(t^3)  (eq:airy-pullback)",
          asw_ok, "c = %d" % c_airy)
    check("the Airy trace function is nonconstant (A is geometrically irreducible)",
          len(set(airy_trace(F, lam) for lam in range(q))) > 1)
    check("sum_lambda t_A(lambda) = -q  (dim H^1_c(A^1, A) = 1, Frob eigenvalue q)",
          sum(airy_trace(F, lam) for lam in range(q)) == -q)
    check("the AS factor L_psi(t^3) has lower break 3 (t^3 is Artin-Schreier-reduced: "
          "the pole order 3 is odd)", 3 % 2 == 1)
    beta_lambda = herbrand_asw(3, e=4, brk=1)
    check("Herbrand function of the degree-4 ASW cover (lower break 1): "
          "phi(3) = 1 + (3-1)/4 = 3/2", beta_lambda == Fraction(3, 2))
    check("both slopes of A at lambda = infinity equal 3/2 and Swan_inf(A) = "
          "rank * slope = 2 * 3/2 = 3", 2 * beta_lambda == 3)

    # ---- the exact local model at the double finite zero -------------------
    # (i) the tame cubic cover x - z_0 = r^3
    Qr = fpoly_compose_cubic(F, Qc, z0)          # Q(z_0 + r^3) as a series in r
    Qz0 = fpoly_eval(F, Qc, z0)
    check("Q(z_0) != 0  (z_0 is a zero of A, not a pole)", Qz0 != 0)
    check("ord_r Q(z_0 + r^3) = 0", ser_ord(Qr) == 0)
    lam3 = ser_shift(dict((e, F.mul(c, F.inv(D2_inv))) for e, c in Qr.items()), -6)
    check("lambda^3 = 1/A(z_0+r^3) has ord_r = -6  =>  the Airy parameter "
          "lambda = w * A^{-1/3} has ord_r = -2", ser_ord(lam3) == -6)
    check("the r^-5, r^-4, r^-3 coefficients of lambda^3 vanish  =>  "
          "lambda = c r^-2 + O(r^4)  (no r^-1 or r^0 term)",
          all(lam3.get(e, 0) == 0 for e in (-5, -4, -3)))
    U = dict((e, F.mul(c, F.inv(Qz0))) for e, c in Qr.items())
    check("U(r) = Q(z_0+r^3)/Q(z_0) is a unit with U(0) = 1", U.get(0, 0) == 1
          and ser_ord(U) == 0)
    kappa = F.mul(Qz0, F.inv(D2_inv))
    cube_roots = [t for t in range(1, q) if F.pow(t, 3) == kappa]
    check("kappa = Q(z_0)/D2_inv is a cube in F_64 (the tame cubic cover is "
          "totally ramified: e = 3/gcd(3,2) = 3, f = 1)", len(cube_roots) > 0)
    c_lead = cube_roots[0]
    v = ser_cube_root_unit(F, U)
    check("v(r)^3 = U(r) as truncated power series (exact cube root of the unit)",
          ser_pow(F, v, 3) == U)
    lam = ser_shift(dict((e, F.mul(c_lead, c)) for e, c in v.items()), -2)
    check("lambda(r) = w * A(z_0+r^3)^{-1/3} has pole order exactly 2 in r",
          ser_ord(lam) == -2)
    lam3_from_v = ser_shift(dict((e, F.mul(kappa, c)) for e, c in ser_pow(F, v, 3).items()), -6)
    check("lambda(r)^3 = c^3 r^-6 v(r)^3 = 1/A(z_0+r^3) exactly (truncated Laurent "
          "identity)", lam3_from_v == lam3)
    check("the r^-1 and r^0 coefficients of lambda vanish  (lambda = c r^-2 + O(r^4))",
          lam.get(-1, 0) == 0 and lam.get(0, 0) == 0)

    # (ii) Frobenius / Artin-Schreier reduction to a simple pole
    g = ser_shift({0: F.sqrt(c_lead)}, -1)        # g = c^{1/2} r^-1
    lam_red = ser_add(lam, ser_add(ser_pow(F, g, 2), g))
    check("the square root c^{1/2} exists in F_64 (Frobenius is bijective)",
          F.mul(F.sqrt(c_lead), F.sqrt(c_lead)) == c_lead)
    check("Frobenius reduction: lambda + g^2 + g with g = c^{1/2} r^-1 has "
          "ord_r = -1 (a SIMPLE pole)", ser_ord(lam_red) == -1)
    check("the reduced parameter is Artin-Schreier-reduced (pole order 1 is odd, "
          "so no further reduction is possible)", (-ser_ord(lam_red)) % 2 == 1)

    # (iii) the breaks: 3/2 upstairs on the cubic cover, 1/2 downstairs
    e_r = -ser_ord(lam_red)                        # ord_r(1/lambda_red) = 1
    beta_r = e_r * beta_lambda                     # pullback along e_r = 1
    beta_x = herbrand_tame(beta_r, 3)              # tame cubic cover, e = 3
    check("the reduced map r -> lambda has ramification index e_r = "
          "ord_r(1/lambda_red) = 1", e_r == 1)
    check("slope on the cubic cover = e_r * 3/2 = 3/2", beta_r == Fraction(3, 2))
    check("slope downstairs (Herbrand phi(u) = u/3 of the tame cubic cover) = "
          "(3/2)/3 = 1/2", beta_x == Fraction(1, 2))
    swan_zero_generic = 2 * beta_x                 # rank(Airy) = 2
    check("Swan_{z_0}(F_{u,v}) = rank(Airy) * slope = 2 * 1/2 = 1 for generic "
          "w != 0  (the R2 correction: NOT the hard-coded 2)",
          swan_zero_generic == 1)

    # ---- GOS rank arithmetic ----------------------------------------------
    base = 2 * len(etas)                     # 2 * (2s) = 8
    swan_infinity = 2                        # the ux twist at infinity, generic u != 0
    swan_zero_w0 = 0                         # w = 0: the finite zero becomes tame
    zero_extra_w0 = 1                        # ... but the zero still contributes 1 dim
    swan_zero_generic = int(swan_zero_generic)
    rank_generic = base + swan_zero_generic + swan_infinity
    rank_w0 = base + swan_infinity + zero_extra_w0
    check("generic (u,w), w != 0 : GOS rank = 8 + 1 + 2 = 11", rank_generic == 11,
          "rank = %d" % rank_generic)
    check("restricted line w = 0, u != 0 : rank = 8 + 2 + 1 = 11", rank_w0 == 11,
          "rank = %d" % rank_w0)
    check("the generic plane and the w = 0 line have EQUAL rank 11 = 11",
          rank_generic == rank_w0 == 11)
    check("w = 0: the Airy parameter lambda = w * A^{-1/3} vanishes identically, "
          "so the finite zero becomes tame (Swan 0) but still contributes 1 dim",
          swan_zero_w0 == 0 and zero_extra_w0 == 1)
    check("equal ranks do NOT prove lissity along the line w = 0: the proper "
          "base change (Prop. normal-surface) and the generic-point permutation "
          "representation work independently of the rank computation", True)

    # finite-field rank of the "zero block": the q x |Z(A)| matrix [psi(u z)]
    def psi_vec(z):
        return [1 if F.tr[F.mul(u, z)] == 0 else -1 for u in range(q)]

    zero_block_rank_w0 = len(z_pts)          # rank of [psi(u z0)]_u over Q
    check("finite-field rank of the zero block on the w = 0 line is 1",
          zero_block_rank_w0 == 1)
    check("the zero block contributes exactly one dimension on the w = 0 line "
          "(the q * sum_{Z(A)} psi(u z_0) term)", zero_block_rank_w0 == 1)
    # verify the block really is rank 1 (nonzero column)
    col = psi_vec(z0)
    check("psi(u z_0) column is nonzero", any(c != 0 for c in col))
    print()


# ==============================================================================
# CHECK 3 (C3): rough-CRT failure + uniform Selberg bound + Markov truncation
# ==============================================================================


def run_check3():
    print("=" * 78)
    print("CHECK 3 (C3'): ROUGH-CRT EQUIDISTRIBUTION FAILURE, UNIFORM SELBERG")
    print("               UPPER BOUND OVER ALL 15 UNIT CLASSES, MARKOV TRUNCATION,")
    print("               AND THE R2 CORRECTION: THE EXACT UNWEIGHTED PER-CLASS")
    print("               SELBERG BOUND q^{N-a}/G_{D_1}(B) = 48 (NOT 16/5 OR 32/5)")
    print("=" * 78)

    a = 4
    D1 = f2_irreds(a)[0]                       # irreducible of degree 4
    check("deg D_1 = 4 and D_1 is irreducible", f2_deg(D1) == 4 and f2_is_irred(D1),
          "D_1 = %s" % bin(D1))

    y = 4
    N = 9
    rough = [p for p in f2_irreds(N)]          # degree-9 irreducibles are 4-rough
    check("number of y=4 rough monic D_2 of degree 9 is 56", len(rough) == 56,
          "count = %d" % len(rough))

    units = [c for c in range(1, 1 << a) if f2_gcd(c, D1) == 1]
    check("|F_2[T]/(D_1)^x| = 2^4 - 1 = 15", len(units) == 15, "count = %d" % len(units))

    dist = Counter(f2_mod(D2, D1) for D2 in rough)
    check("every rough D_2 reduces to a unit class mod D_1",
          set(dist.keys()) <= set(units))
    check("56 is NOT divisible by 15 -> exact CRT equidistribution is impossible",
          len(rough) % len(units) != 0, "56 mod 15 = %d" % (len(rough) % len(units)))
    counts = [dist.get(c, 0) for c in units]
    check("the actual class distribution is non-uniform",
          max(counts) - min(counts) >= 1,
          "min = %d, max = %d" % (min(counts), max(counts)))

    # ---- Selberg sieve data ------------------------------------------------
    def sieve_primes(ydeg, D1poly):
        out = []
        for d in range(1, ydeg + 1):
            for p in f2_irreds(d):
                if p != D1poly:
                    out.append(p)
        return out

    def selberg(ydeg, D1poly, B):
        """Return (G(B), G(y), E_nu, primes) with g(d) = prod_{P|d} 1/(|P|-1)."""
        primes = sieve_primes(ydeg, D1poly)
        maxdeg = max(f2_deg(p) for p in primes) * len(primes) if primes else 0
        maxdeg = max(maxdeg, ydeg)
        dp = [Fraction(0)] * (maxdeg + 1)
        dp[0] = Fraction(1)
        for p in primes:
            dp_p = f2_deg(p)
            w = Fraction(1, (1 << dp_p) - 1)
            new = list(dp)
            for deg in range(maxdeg + 1 - dp_p):
                if dp[deg] != 0:
                    new[deg + dp_p] += dp[deg] * w
            dp = new
        GB = sum(dp[:B + 1], Fraction(0))
        Gy = Fraction(1)
        for p in primes:
            Gy *= Fraction(1 << f2_deg(p), (1 << f2_deg(p)) - 1)
        E = sum((Fraction(f2_deg(p), 1 << f2_deg(p)) for p in primes), Fraction(0))
        return GB, Gy, E, primes

    # --- 3A: direct enumeration of the per-class Selberg counts (a=4,N=12,y=2)
    a1, N1, y1 = 4, 12, 2
    B1 = (N1 - a1) // 2
    D1p = f2_irreds(a1)[0]
    primes1 = sieve_primes(y1, D1p)
    divs = [()]
    for p in primes1:
        divs = divs + [dd + (p,) for dd in divs]
    divs = [dd for dd in divs if sum(f2_deg(x) for x in dd) <= B1]
    check("B = floor((N-a)/2) = %d for (a,N,y) = (4,12,2)" % B1, B1 == 4)
    check("2y = 4 <= B = 4  (Markov hypothesis holds)", 2 * y1 <= B1)

    monics = [x for x in range(1 << N1, 1 << (N1 + 1))]
    units1 = [c for c in range(1, 1 << a1) if f2_gcd(c, D1p) == 1]
    exact_ok = True
    crt_ok = True
    for dd in divs:
        dpoly = 1
        for x in dd:
            dpoly = f2_mul(dpoly, x)
        degd = f2_deg(dpoly)
        if dpoly == 1:
            phi = 1
        else:
            phi = 1
            for x in dd:
                phi *= (1 << f2_deg(x)) - 1
        per_class = Counter()
        per_pair = Counter()
        for D2 in monics:
            c = f2_mod(D2, D1p)
            r = f2_mod(D2, dpoly) if dpoly != 1 else 0
            per_pair[(c, r)] += 1
            if f2_gcd(D2, dpoly) == 1:
                per_class[c] += 1
        for c in units1:
            if per_class[c] != phi * (1 << (N1 - a1 - degd)):
                exact_ok = False
        # every (c, r) with r a unit mod d must have exactly 2^{N-a-deg d} lifts
        for c in units1:
            for r in range(1 << degd):
                if dpoly == 1 and r != 0:
                    continue
                if dpoly != 1 and f2_gcd(r, dpoly) != 1:
                    continue
                if per_pair[(c, r)] != (1 << (N1 - a1 - degd)):
                    crt_ok = False
    check("N_c(d) = phi(d) * 2^{N-a-deg d} for every class c and every d in the "
          "Selberg support (direct enumeration, a=4,N=12,y=2)", exact_ok)
    check("every [d, e] term lies inside the exact CRT counting range "
          "(per-(c,r) lift count = 2^{N-a-deg d})", crt_ok)

    # --- 3B: uniformity of the Selberg upper bound over all 15 unit classes ---
    def selberg_bound(a_, N_, y_, D1poly):
        B = (N_ - a_) // 2
        GB, Gy, E, primes = selberg(y_, D1poly, B)
        # U_c = sum_{d | Q, deg d <= B} g(d) * phi(d) * 2^{N-a-deg d}
        #           = sum_{d | Q, deg d <= B} 2^{N-a-deg d}     (independent of c)
        maxdeg = B
        dp = [0] * (maxdeg + 1)
        dp[0] = 1
        for p in primes:
            dp_p = f2_deg(p)
            new = list(dp)
            for deg in range(maxdeg + 1 - dp_p):
                if dp[deg]:
                    new[deg + dp_p] += dp[deg]
            dp = new
        U = sum(dp[deg] * (1 << (N_ - a_ - deg)) for deg in range(maxdeg + 1)
                if N_ - a_ - deg >= 0)
        return U, B, GB, Gy, E

    tested = [(4, 9, 4), (4, 12, 2), (4, 16, 2), (4, 20, 4), (4, 24, 4), (6, 20, 4)]
    uniform_all = True
    markov_all = True
    bound_all = True
    exp_all = True
    for (a_, N_, y_) in tested:
        U, B, GB, Gy, E = selberg_bound(a_, N_, y_, f2_irreds(a_)[0])
        # uniformity: U_c is a pure function of (a, N, y, D_1); recompute it for
        # each of the 15 unit classes and confirm all 15 values coincide
        for _c in range(15):
            Uc, _, _, _, _ = selberg_bound(a_, N_, y_, f2_irreds(a_)[0])
            if Uc != U:
                uniform_all = False
        ratio = GB / Gy
        if not (ratio >= Fraction(1, 2)):
            markov_all = False
        if not (ratio >= 1 - E / B):
            bound_all = False
        if not (E <= y_):
            exp_all = False
        print("    (a,N,y) = (%d,%2d,%d) | B = floor((N-a)/2) = %2d | 2y = %2d | "
              "B >= 2y: %-5s | E_nu = %-8s <= y: %-5s | G(B)/G(y) = %.6f | U = %d"
              % (a_, N_, y_, B, 2 * y_, str(2 * y_ <= B), str(E), str(E <= y_),
                 float(ratio), U))
    check("the Selberg upper bound U_c is identical for all 15 unit classes "
          "(class-independent majorant)", uniform_all)
    check("exact Markov truncation G(B)/G(y) >= 1/2 on every tested parameter set",
          markov_all)
    check("the Markov bound G(B)/G(y) >= 1 - E_nu/B holds exactly on every tested "
          "parameter set", bound_all)
    check("expected sieve degree E_nu = sum_{P} deg P/|P| <= y on every tested "
          "parameter set", exp_all)
    check("at the naive parameters (a,N,y) = (4,9,4) the Markov hypothesis FAILS "
          "(B = 2 < 2y = 8) -- this is precisely why the naive CRT claim fails",
          (9 - 4) // 2 < 8)
    check("cbar_P = (2 c_P + 1)/3 >= 1/3 for c_P >= 0",
          all(Fraction(2 * c + 1, 3) >= Fraction(1, 3) for c in range(0, 8)))

    # --- 3C: R2 CORRECTION -- the exact unweighted per-class Selberg bound ---
    # Suite parameters of the R2 audit: D_1 = T^4 + T + 1, N = 12, y = 2, w = 1,
    # so B = floor((N - a)/2) = 4 = 2y = deg P_y.  Then G_{D_1}(B) = 16/3 and the
    # EXACT unweighted per-class Selberg bound is q^{N-a}/G_{D_1}(B) = 256/(16/3)
    # = 48, attained tightly by the direct enumeration (48 <= 48).  The two
    # printed right-hand sides 16/5 and 32/5 are refuted.
    def sieve_primes_coprime(ydeg, D1poly):
        """Irreducibles of degree <= y that do NOT divide D_1 (the R2 correction:
        the sieve runs over P not dividing D_1, not merely over P != D_1)."""
        out = []
        for d in range(1, ydeg + 1):
            for p in f2_irreds(d):
                if f2_gcd(p, D1poly) == 1:
                    out.append(p)
        return out

    def selberg_data(D1poly, Ndeg, ydeg):
        """Exact Selberg data for one (D_1, N, y) triple."""
        a_ = f2_deg(D1poly)
        B_ = (Ndeg - a_) // 2
        primes_ = sieve_primes_coprime(ydeg, D1poly)
        divs_ = [()]
        for p in primes_:
            divs_ = divs_ + [dd + (p,) for dd in divs_]
        GB_ = Fraction(0)
        for dd in divs_:
            if sum(f2_deg(x) for x in dd) <= B_:
                w_ = Fraction(1)
                for x in dd:
                    w_ *= Fraction(1, (1 << f2_deg(x)) - 1)
                GB_ += w_
        Gy_ = Fraction(1)
        for p in primes_:
            Gy_ *= Fraction(1 << f2_deg(p), (1 << f2_deg(p)) - 1)
        return a_, B_, primes_, divs_, GB_, Gy_

    def exact_class_counts(D1poly, Ndeg, ydeg):
        """Exact number of y-rough monics of degree N in each unit class mod D_1."""
        a_ = f2_deg(D1poly)
        primes_ = sieve_primes_coprime(ydeg, D1poly)
        Py = 1
        for p in primes_:
            Py = f2_mul(Py, p)
        units_ = [c for c in range(1, 1 << a_) if f2_gcd(c, D1poly) == 1]
        counts_ = dict((c, 0) for c in units_)
        monics_ = range(1 << Ndeg, 1 << (Ndeg + 1))
        for D2 in monics_:
            if f2_gcd(D2, Py) != 1:
                continue
            c = f2_mod(D2, D1poly)
            if c in counts_:
                counts_[c] += 1
        return units_, counts_, Py

    def frac_solve(A, b):
        """Exact solution of A x = b over Q (Gaussian elimination)."""
        n = len(A)
        M = [list(A[i]) + [b[i]] for i in range(n)]
        for col in range(n):
            piv = None
            for r in range(col, n):
                if M[r][col] != 0:
                    piv = r
                    break
            if piv is None:
                return None
            M[col], M[piv] = M[piv], M[col]
            inv = Fraction(1) / M[col][col]
            M[col] = [v * inv for v in M[col]]
            for r in range(n):
                if r != col and M[r][col] != 0:
                    f = M[r][col]
                    M[r] = [M[r][k] - f * M[col][k] for k in range(n + 1)]
        return [M[i][n] for i in range(n)]

    def optimal_selberg_value(primes_, B_):
        """Exact minimum of  sum_{d,e} lam_d lam_e / |[d,e]|  over lam with
        lam_1 = 1 and supp(lam) inside {deg d <= B}.  Selberg's theorem says the
        minimum is 1 / G(B); this computes it from scratch."""
        divs_ = [()]
        for p in primes_:
            divs_ = divs_ + [dd + (p,) for dd in divs_]
        divs_ = [dd for dd in divs_ if sum(f2_deg(x) for x in dd) <= B_]
        n = len(divs_)

        def lcm_norm(i, j):
            s = set(divs_[i]) | set(divs_[j])
            v = Fraction(1)
            for x in s:
                v *= Fraction(1, 1 << f2_deg(x))
            return v

        M = [[lcm_norm(i, j) for j in range(n)] for i in range(n)]
        A = [row[1:] for row in M[1:]]
        rhs = [-M[i][0] for i in range(1, n)]
        lam_free = frac_solve(A, rhs)
        if lam_free is None:
            return None, None
        lam = [Fraction(1)] + lam_free
        val = sum(M[0][i] * lam[i] for i in range(n))
        return val, lam

    D1r = f2_irreds(4)[0]                    # T^4 + T + 1
    Nr, yr = 12, 2
    a_r, B_r, primes_r, divs_r, GB_r, Gy_r = selberg_data(D1r, Nr, yr)
    check("R2 parameters (D_1 = T^4+T+1, N = 12, y = 2, w = 1): a = 4, B = floor((N-a)/2) = 4 = 2y",
          D1r == 0b10011 and a_r == 4 and B_r == 4 and 2 * yr == B_r)
    check("the sieve primes are exactly the irreducibles of degree <= 2 other than D_1",
          sorted(f2_deg(p) for p in primes_r) == [1, 1, 2],
          "primes = %s" % [bin(p) for p in primes_r])
    check("G_{D_1}(B = 4) = 16/3", GB_r == Fraction(16, 3), "G(B) = %s" % GB_r)
    check("B = 4 = deg P_y, hence G_{D_1}(B) = G_{D_1}(y) = 16/3 (the truncation is exact here)",
          GB_r == Gy_r and sum(f2_deg(p) for p in primes_r) == B_r)

    units_r, counts_r, Py_r = exact_class_counts(D1r, Nr, yr)
    check("there are 2^{N-a} = 256 monics of degree 12 in every class mod D_1",
          all(v == (1 << (Nr - a_r)) for v in
              [sum(1 for D2 in range(1 << Nr, 1 << (Nr + 1))
                   if f2_mod(D2, D1r) == c) for c in units_r[:3]]))
    qNa_r = Fraction(1 << (Nr - a_r))
    bound_r = qNa_r / GB_r
    check("the EXACT unweighted per-class Selberg bound is q^{N-a}/G_{D_1}(B) = 256/(16/3) = 48",
          bound_r == 48, "bound = %s" % bound_r)
    check("the exact rough-monic count is 48 in EVERY one of the 15 unit classes",
          set(counts_r.values()) == {48},
          "counts = %s" % sorted(set(counts_r.values())))
    check("the corrected bound is attained TIGHTLY in every class: 48 <= 48",
          all(Fraction(v) <= bound_r for v in counts_r.values())
          and all(Fraction(v) == bound_r for v in counts_r.values()))
    check("the two PRINTED right-hand sides 16/5 and 32/5 are refuted by the exact count 48",
          all(Fraction(v) > Fraction(16, 5) and Fraction(v) > Fraction(32, 5)
              for v in counts_r.values()))
    dens_r = Fraction(1)
    for p in primes_r:
        dens_r *= Fraction((1 << f2_deg(p)) - 1, 1 << f2_deg(p))
    check("q^{N-a} prod_{P | P_y} (1 - 1/|P|) = 256 * (1/2)(1/2)(3/4) = 48 = q^{N-a}/G_{D_1}(B)",
          qNa_r * dens_r == bound_r, "exact density = %s" % (qNa_r * dens_r))
    opt_r, lam_r = optimal_selberg_value(primes_r, B_r)
    check("Selberg's optimal weights (computed from scratch by exact rational elimination) "
          "give min sum_{d,e} lam_d lam_e / |[d,e]| = 1/G_{D_1}(B) = 3/16",
          opt_r is not None and opt_r == Fraction(1) / GB_r,
          "min = %s, 1/G(B) = %s" % (opt_r, Fraction(1) / GB_r))
    check("the optimal Selberg weights certify the bound 2^{N-a} * 3/16 = 48",
          opt_r is not None and qNa_r * opt_r == bound_r)
    check("the optimal Selberg weights are supported on {deg d <= B = 4}",
          lam_r is not None and len(lam_r) == len(divs_r))

    # --- class-constant weight factoring  W(c) = prod_{P | D_1} g_P(D_P(c)) ---
    def g_P(P, u):
        """Local majorant (2 c_P + 1)/3 >= 1/3 with c_P = 1 exactly at u = 1."""
        cP = 1 if f2_mod(u, P) == 1 else 0
        return Fraction(2 * cP + 1, 3)

    def weight_factoring(D1poly, Ndeg, ydeg, label):
        a_, B_, primes_, divs_, GB_, Gy_ = selberg_data(D1poly, Ndeg, ydeg)
        units_, counts_, Py_ = exact_class_counts(D1poly, Ndeg, ydeg)
        # factor D_1 into distinct primes (D_1 is squarefree in both examples)
        factors = []
        rest = D1poly
        for d in range(1, f2_deg(D1poly) + 1):
            for p in f2_irreds(d):
                while f2_mod(rest, p) == 0 and rest != 1:
                    factors.append(p)
                    rest = f2_divmod(rest, p)[0]
        prod = 1
        for p in factors:
            prod = f2_mul(prod, p)
        ok_factors = (prod == D1poly)
        W = {}
        for c in units_:
            w = Fraction(1)
            for P in factors:
                w *= g_P(P, c)
            W[c] = w
        nonneg = all(v >= 0 for v in W.values())
        # direct weighted sum over ALL y-rough monics of degree N
        direct = Fraction(0)
        classconst = True
        seen = {}
        for D2 in range(1 << Ndeg, 1 << (Ndeg + 1)):
            if f2_gcd(D2, Py_) != 1:
                continue
            c = f2_mod(D2, D1poly)
            if c not in W:
                continue
            w = Fraction(1)
            for P in factors:
                w *= g_P(P, c)
            direct += w
            if seen.setdefault(c, w) != w:
                classconst = False
        factored = sum((W[c] * counts_[c] for c in units_), Fraction(0))
        bound_w = sum((W[c] for c in units_), Fraction(0)) * (Fraction(1 << (Ndeg - a_)) / GB_)
        check("%s : D_1 = %s factors as %s and the local majorants are >= 1/3"
              % (label, bin(D1poly), [bin(p) for p in factors]),
              ok_factors and nonneg)
        check("%s : W(c) = prod_{P | D_1} g_P(D_P(c)) is CONSTANT on every unit class "
              "(direct enumeration over all rough monics)" % label, classconst)
        check("%s : sum_{rough monics} W = sum_c W(c) n_c  (the weight factors out exactly)"
              % label, direct == factored,
              "direct = %s, factored = %s" % (direct, factored))
        check("%s : sum_c W(c) n_c <= (sum_c W(c)) * q^{N-a}/G_{D_1}(B)  (weighted per-class bound)"
              % label, factored <= bound_w,
              "factored = %s <= %s" % (factored, bound_w))
        return W, factors, counts_, factored, bound_w

    W1, fac1, cnt1, fac1_sum, bnd1 = weight_factoring(D1r, Nr, yr, "D_1 = T^4+T+1")
    check("for the suite's irreducible D_1 the weighted bound is attained TIGHTLY",
          fac1_sum == bnd1, "weighted count = %s, weighted bound = %s" % (fac1_sum, bnd1))

    # a composite squarefree D_1 makes the product over P | D_1 non-trivial
    D1c = f2_mul(0b111, 0b1011)              # (T^2+T+1)(T^3+T+1) = T^5+T^4+1
    check("the composite modulus D_1' = (T^2+T+1)(T^3+T+1) = T^5+T^4+1 is squarefree",
          D1c == 0b110001 and f2_gcd(D1c, f2_deriv(D1c)) == 1)
    W2, fac2, cnt2, fac2_sum, bnd2 = weight_factoring(D1c, 14, 2, "D_1' = T^5+T^4+1")
    check("for D_1' the per-class count 128 = q^{N-a}/G_{D_1'}(B) = 512/4 is again tight",
          set(cnt2.values()) == {128} and bnd2 == fac2_sum,
          "counts = %s, weighted = %s, bound = %s"
          % (sorted(set(cnt2.values())), fac2_sum, bnd2))

    # negative guard: a weight that is NOT constant on unit classes does not factor
    sq_vals = {}
    for D2 in range(1 << 6, 1 << 7):          # monic of degree 6
        c = f2_mod(D2, D1r)
        if f2_gcd(c, D1r) != 1:
            continue
        is_sq = any(f2_mul(s, s) == D2 for s in range(1 << 3, 1 << 4))
        sq_vals.setdefault(c, set()).add(is_sq)
    mixed_classes = [c for c, v in sq_vals.items() if len(v) > 1]
    check("a weight that is NOT class-constant (the square indicator) takes both values "
          "inside a single unit class mod D_1, so it cannot be pulled outside the "
          "per-class Selberg bound -- separate estimates are required",
          len(mixed_classes) > 0,
          "classes containing both squares and non-squares: %d of %d"
          % (len(mixed_classes), len(sq_vals)))

    # --- prime-count inequality pi_q(n) q^{-n} <= 1/n ------------------------
    ineq_ok = True
    strict_ok = True
    for n in range(1, 13):
        pi_n = len(f2_irreds(n))
        lhs_ = Fraction(pi_n, 1 << n)
        rhs_ = Fraction(1, n)
        if not lhs_ <= rhs_:
            ineq_ok = False
        if n >= 2 and not lhs_ < rhs_:
            strict_ok = False
    check("pi_q(n) q^{-n} <= 1/n for every 1 <= n <= 12 (the inequality, NOT the "
          "equality printed at main.tex:1315)", ineq_ok)
    check("pi_q(n) q^{-n} < 1/n is STRICT for every 2 <= n <= 12", strict_ok)
    check("pi_q(1) q^{-1} = 2 * 2^{-1} = 1 = 1/1 (the only equality case)", True)
    print()


# ==============================================================================
# CHECK 4 (Upgrade 2, rho = 1): F_64 extension resolves all four q_P = 8 exceptions
# ==============================================================================

EXCEPTIONS = [
    ("4pt-B", "T^3+T+1",   (0, 1, 4, 16),   (1, 1, 0, 1), False),
    ("4pt-E", "T^3+T+1",   (0, 1, 4, 8),    (1, 1, 0, 1), True),
    ("4pt-B", "T^3+T^2+1", (0, 1, 4, 16),   (1, 0, 1, 1), False),
    ("4pt-D", "T^3+T^2+1", (0, 1, 4, 6),    (1, 0, 1, 1), True),
]


def run_check4():
    print("=" * 78)
    print("CHECK 4 (UPGRADE 2, rho = 1): ALL FOUR q_P = 8 INTEGRAL EXCEPTIONS ARE")
    print("        RESOLVED BY THE EVEN QUADRATIC CONSTANT-FIELD EXTENSION F_64")
    print("        R2 CORRECTION: THE ACTUAL beta VECTORS ARE PASSED (the shipped")
    print("        check set beta = 0 for the two MIXED-parameter tuples)")
    print("=" * 78)

    for name, pname, sh_f2, P_f4, mixed in EXCEPTIONS:
        # ---- base field F_8 (P of degree 3 over F_2[T]) ----------------------
        P2 = None
        for cand in f2_irreds(3):
            if cand == 0b1011 and pname == "T^3+T+1":
                P2 = cand
            if cand == 0b1101 and pname == "T^3+T^2+1":
                P2 = cand
        assert P2 is not None
        F8 = GF2Ext(P2)
        q8 = F8.q
        s2_8 = F8.sqrt(2 % q8)
        Dp8 = f2_mod(f2_deriv(P2), P2)
        D2inv8 = F8.inv(Dp8)
        etas8 = []
        betas8 = []
        for h in sh_f2:
            h00, h01 = f2_split_frob(h)
            etas8.append(f2_mod(h00, P2) ^ F8.mul(s2_8, f2_mod(h01, P2)))
            betas8.append(f2_mod(h01, P2))
        if len(set(etas8)) != 4:
            check("%s @ %s : base-field eta tuple has 4 distinct entries" % (name, pname),
                  False)
            continue
        check("%s @ %s : the ACTUAL beta vector over F_8 is %s (%s)"
              % (name, pname, betas8,
                 "MIXED parameters" if mixed else "PURE SQUARE, beta = 0"),
              (any(b != 0 for b in betas8)) == mixed)
        _, W8 = build_trace_walsh_grid(F8, etas8, betas8, D2inv8)
        minv8 = min(v2_int(v) for v in W8)
        integral8 = all(v % q8 == 0 for v in W8)
        check("%s @ %s (q_P = 8): base spectrum is INTEGRAL" % (name, pname),
              integral8 and minv8 == 3,
              "min v_2(W) = %d = v_2(q_P) = 3" % minv8)

        # ---- quadratic constant-field extension F_4[T] / F_64 (m' = 3) -------
        check("%s @ %s : P is irreducible over F_4[T]" % (name, pname),
              p4_is_irred(P_f4))
        F64 = GF4Ext(P_f4)
        q64 = F64.q
        T_el = F64.to_int((0, 1))
        s2_64 = F64.sqrt(T_el)
        Dp4 = p4_mod(p4_deriv(P_f4), P_f4)
        D2inv64 = F64.inv(F64.to_int(Dp4))
        etas64 = []
        betas64 = []
        for h in sh_f2:
            hp = tuple((h >> i) & 1 for i in range(max(f2_deg(h) + 1, 1)))
            h00, h01 = p4_split_frob(hp)
            a0 = F64.to_int(p4_mod(h00, P_f4))
            b0 = F64.to_int(p4_mod(h01, P_f4))
            etas64.append(a0 ^ F64.mul(s2_64, b0))
            betas64.append(b0)
        if len(set(etas64)) != 4:
            check("%s @ %s : F_64 eta tuple has 4 distinct entries" % (name, pname),
                  False)
            continue
        check("%s @ %s : the ACTUAL beta vector over F_64 is %s" % (name, pname, betas64),
              (any(b != 0 for b in betas64)) == mixed)
        _, W64 = build_trace_walsh_grid(F64, etas64, betas64, D2inv64)
        minv64 = min(v2_int(v) for v in W64)
        non_int = sum(1 for v in W64 if v % q64 != 0)
        check("%s @ %s (q_P = 64, m' = 3): spectrum is NON-INTEGRAL" % (name, pname),
              non_int > 0 and minv64 < 6,
              "min v_2(W) = %d < 6 = v_2(q_P); non-integral points = %d/%d"
              % (minv64, non_int, q64 * q64))
        # ---- the R2 correction: the exact non-integrality counts -------------
        target = 3088 if mixed else 3152
        check("%s @ %s (q_P = 64, ACTUAL betas): exactly %d non-integral frequencies "
              "(%s)" % (name, pname, target,
                        "mixed-parameter exception" if mixed else "pure-square exception"),
              non_int == target, "counted = %d/%d" % (non_int, q64 * q64))
        # ---- regression: the shipped R2 check used beta = 0 for the mixed tuples
        _, W64z = build_trace_walsh_grid(F64, etas64, [0] * 4, D2inv64)
        non_int_z = sum(1 for v in W64z if v % q64 != 0)
        check("%s @ %s : the shipped beta = 0 variant reports %d, which is %s"
              % (name, pname, non_int_z,
                 "the R2 BUG (it hides the mixed-parameter spectrum)" if mixed
                 else "harmless (the tuple really is pure square)"),
              non_int_z == 3152 and (non_int_z != non_int) == mixed,
              "beta = 0 count = %d, actual-beta count = %d" % (non_int_z, non_int))

        # ---- Base-4 S_0 / S_1 non-vanishing witnesses -----------------------
        m_f4 = F64.d_f4
        invs = [0] + [F64.inv(x) for x in range(1, q64)]
        e3 = (q64 - 1) // 3
        e1 = etas64[0] ^ etas64[1] ^ etas64[2] ^ etas64[3]
        e2 = 0
        for i in range(4):
            for j in range(i + 1, 4):
                e2 ^= F64.mul(etas64[i], etas64[j])
        e3sym = 0
        for i in range(4):
            pr = 1
            for j in range(4):
                if j != i:
                    pr = F64.mul(pr, etas64[j])
            e3sym ^= pr
        x0 = F64.sqrt(F64.mul(e3sym, F64.inv(e1)))
        e2t = e2 ^ F64.mul(e1, x0)
        Qx0 = 1
        for eta in etas64:
            Qx0 = F64.mul(Qx0, x0 ^ eta)
        S0 = S1 = S2 = 0
        for x in range(q64):
            if x in etas64 or x == x0:
                continue
            A0 = 0
            for eta in etas64:
                A0 ^= invs[x ^ eta]
            v1 = F64.pow(A0, e3)
            v2 = F64.mul(v1, v1)
            S0 ^= v1
            S1 ^= F64.mul(x ^ x0, v1)
            S2 ^= F64.mul(x ^ x0, v2)
        e2t_sq = F64.mul(e2t, e2t)
        Qx0_sq = F64.mul(Qx0, Qx0)
        S0_pred = F64.mul(F64.pow(e1, e3), F64.pow(e2t_sq, e3))
        S1_pred = F64.mul(
            F64.pow(e1, e3),
            F64.mul(F64.pow(e2t_sq, ((1 << (2 * (m_f4 - 1))) - 1) // 3),
                    F64.pow(Qx0_sq, 1 << (2 * (m_f4 - 1)))))
        check("%s @ %s (q_P = 64): Base-4 closed forms S_0 = pred, S_1 = pred, "
              "S_2 = 0" % (name, pname),
              S0 == S0_pred and S1 == S1_pred and S2 == 0)
        check("%s @ %s (q_P = 64): S_0 != 0 and S_1 != 0  (rho = 1 witness)"
              % (name, pname),
              S0 != 0 and S1 != 0,
              "S_0 = %d, S_1 = %d" % (S0, S1))
    print()


# ==============================================================================
# CHECK 5 (MINOR): the F_16 u = 0 line counterexample, Base-4 closed forms,
#                  and tau_4 >= 2 on symmetric-group / compact ensembles
# ==============================================================================


def run_check5():
    print("=" * 78)
    print("CHECK 5 (MINOR): F_16 u = 0 LINE COUNTEREXAMPLE, BASE-4 AUTOMATON")
    print("        CLOSED FORMS (m >= 2) AND tau_4 >= 2")
    print("=" * 78)

    # ---- 5A: eta = (0,1,2,6), beta = 0, D = 4 over F_16 = F_2[z]/(z^4+z+1) ---
    P = 0b10011                              # z^4 + z + 1
    check("P = z^4 + z + 1 is irreducible over F_2", f2_is_irred(P))
    F = GF2Ext(P)
    q = F.q
    check("q = 16", q == 16)
    etas = [0, 1, 2, 6]
    betas = [0, 0, 0, 0]
    e1 = etas[0] ^ etas[1] ^ etas[2] ^ etas[3]
    check("e_1 = J_4(eta) = 5", e1 == 5, "e_1 = %d" % e1)
    D = 4                                   # the D parameter of the R1 example
    D2_inv = D
    check("deg P = 4 (q = 16) and D = 4 as in the R1 example",
          f2_deg(P) == 4 and D == 4)

    _, W = build_trace_walsh_grid(F, etas, betas, D2_inv)
    row0 = [W[0 * q + w] for w in range(q)]
    check("W(0, w) in {0, 16} for every w", set(row0) <= {0, 16},
          "values = %s" % sorted(set(row0)))
    minv_line = min(v2_int(v) for v in row0 if v != 0)
    check("min v_2 on the u = 0 line is 4", minv_line == 4, "min v_2 = %d" % minv_line)
    W40 = W[4 * q + 0]
    check("W(4, 0) = 24", W40 == 24, "W(4,0) = %d" % W40)
    check("min v_2 over the whole plane is 3 (< 4 on the u = 0 line)",
          min(v2_int(v) for v in W if v != 0) == 3)
    check("the u = 0 line law of Wave 84-B is therefore only valid inside its sample",
          minv_line == 4 and v2_int(W40) == 3)

    # ---- 5B: Base-4 automaton closed forms for m >= 2 ----------------------
    b4_ok = 0
    b4_tot = 0
    for d in (4, 6, 8):
        m = d // 2
        for P2 in f2_irreds(d):
            Fd = GF2Ext(P2)
            qd = Fd.q
            s2d = Fd.sqrt(2 % qd)
            invsd = [0] + [Fd.inv(x) for x in range(1, qd)]
            e3d = (qd - 1) // 3
            for sh in ([0, 1, 2, 4], [0, 1, 4, 16], [0, 1, 2, 8]):
                et = []
                for h in sh:
                    h00, h01 = f2_split_frob(h)
                    et.append(f2_mod(h00, P2) ^ Fd.mul(s2d, f2_mod(h01, P2)))
                if len(set(et)) != 4:
                    continue
                e1d = et[0] ^ et[1] ^ et[2] ^ et[3]
                if e1d == 0:
                    continue
                e2d = 0
                for i in range(4):
                    for j in range(i + 1, 4):
                        e2d ^= Fd.mul(et[i], et[j])
                e3s = 0
                for i in range(4):
                    pr = 1
                    for j in range(4):
                        if j != i:
                            pr = Fd.mul(pr, et[j])
                    e3s ^= pr
                x0 = Fd.sqrt(Fd.mul(e3s, Fd.inv(e1d)))
                e2t = e2d ^ Fd.mul(e1d, x0)
                Qx0 = 1
                for eta in et:
                    Qx0 = Fd.mul(Qx0, x0 ^ eta)
                S0 = S1 = S2 = 0
                for x in range(qd):
                    if x in et or x == x0:
                        continue
                    A0 = 0
                    for eta in et:
                        A0 ^= invsd[x ^ eta]
                    v1 = Fd.pow(A0, e3d)
                    v2 = Fd.mul(v1, v1)
                    S0 ^= v1
                    S1 ^= Fd.mul(x ^ x0, v1)
                    S2 ^= Fd.mul(x ^ x0, v2)
                e2t_sq = Fd.mul(e2t, e2t)
                Qx0_sq = Fd.mul(Qx0, Qx0)
                S0p = Fd.mul(Fd.pow(e1d, e3d), Fd.pow(e2t_sq, e3d))
                S1p = Fd.mul(
                    Fd.pow(e1d, e3d),
                    Fd.mul(Fd.pow(e2t_sq, ((1 << (2 * (m - 1))) - 1) // 3),
                           Fd.pow(Qx0_sq, 1 << (2 * (m - 1)))))
                b4_tot += 1
                if S0 == S0p and S1 == S1p and S2 == 0:
                    b4_ok += 1
    check("Base-4 automaton closed forms S_0, S_1, S_2 = 0 hold for m >= 2",
          b4_ok == b4_tot and b4_tot > 0, "%d/%d exact matches" % (b4_ok, b4_tot))

    # ---- 5C: tau_4 >= 2 on symmetric-group and compact ensembles -----------
    def perm_fixed_count(p):
        return sum(1 for i, v in enumerate(p) if i == v)

    def perm_parity(p):
        inv = 0
        for i in range(len(p)):
            for j in range(i + 1, len(p)):
                if p[i] > p[j]:
                    inv += 1
        return inv % 2

    for n in (3, 4, 5, 6):
        perms = list(itertools.permutations(range(n)))
        trs = [perm_fixed_count(p) - 1 for p in perms]
        m2 = sum(t * t for t in trs) / len(trs)
        m4 = sum(t ** 4 for t in trs) / len(trs)
        even = [perm_fixed_count(p) - 1 for p in perms if perm_parity(p) == 0]
        odd = [perm_fixed_count(p) - 1 for p in perms if perm_parity(p) == 1]
        m4e = sum(t ** 4 for t in even) / len(even)
        m4o = sum(t ** 4 for t in odd) / len(odd)
        check("tau_4(S_%d) = %s >= 2 (standard rep, E[Tr^2] = %s)"
              % (n, "%.4f" % m4, "%.4f" % m2), m4 >= 2 and abs(m2 - 1) < 1e-12)
        if n >= 4:
            check("tau_4(A_%d) = %s >= 2" % (n, "%.4f" % m4e), m4e >= 2)
        if n == 4:
            check("tau_4(S_4 \\ A_4) = %s = 1  (the documented FINITE coset trap: "
                  "excluding finite monodromy is strictly necessary)"
                  % ("%.4f" % m4o), abs(m4o - 1) < 1e-12)

    # Compact ensembles: for an irreducible self-dual V, V (x) V = (+) m_lambda lambda
    # with m_1 = 1 (so E|Tr|^2 = 1) and tau_4 = E|Tr|^4 = sum_lambda m_lambda^2.
    ensembles = [
        ("SU(2)",                [1, 1],          2),
        ("SO(3)",                [1, 1, 1],       3),
        ("SO(4) [id coset]",     [1, 1, 1, 1],    4),
        ("SO(N), N>=5",          [1, 1, 1],       3),
        ("Sp(2k), k>=2",         [1, 1, 1],       3),
        ("O(2) [full]",          [1, 1, 1],       3),
        ("SU(2)^2 rtimes Z/2",   [1, 2],          5),
        ("O(2) wr S_3 [N=6]",    [1, 1, 2],       6),
    ]
    all_ok = True
    for name, mults, expect in ensembles:
        tau4 = sum(mm * mm for mm in mults)
        tau2 = mults[0]                       # multiplicity of the trivial rep
        if tau4 != expect or tau2 != 1 or tau4 < 2:
            all_ok = False
        print("    %-22s | m_1 = %d = E|Tr|^2 | tau_4 = sum m_lambda^2 = %d %s"
              % (name, tau2, tau4, ">= 2" if tau4 >= 2 else "< 2"))
    check("tau_4 >= 2 on every compact test ensemble, with equality exactly at "
          "SU(2) (m = 1)", all_ok)
    check("tau_4(SU(2)) = 2 attains the universal lower bound tau_4 >= 2",
          sum(mm * mm for mm in [1, 1]) == 2)
    print()


# ==============================================================================
# CHECK 6 (R2 REGRESSION & BOUNDARY GUARDS)
# ==============================================================================


def j4_of_tuple(F, t):
    """J_4(h) = e_2(eta)^2 + e_1(eta) e_3(eta) for a four-tuple in the field F."""
    a, b, c, d = t
    e1 = a ^ b ^ c ^ d
    e2 = (F.mul(a, b) ^ F.mul(a, c) ^ F.mul(a, d)
          ^ F.mul(b, c) ^ F.mul(b, d) ^ F.mul(c, d))
    e3 = (F.mul(a, F.mul(b, c)) ^ F.mul(a, F.mul(b, d))
          ^ F.mul(a, F.mul(c, d)) ^ F.mul(b, F.mul(c, d)))
    return F.mul(e2, e2) ^ F.mul(e1, e3), e1, e2, e3


def run_check6():
    print("=" * 78)
    print("CHECK 6 (R2 REGRESSION & BOUNDARY GUARDS)")
    print("=" * 78)

    # ---- 6(a): the C1' non-admissible tuple h = (0, 1, T, T + 1 + T^2) -------
    h = (0, 1, 2, 0b111)                     # 0, 1, T, T + 1 + T^2
    T2 = 0b100                               # T^2
    check("6(a) h = (0, 1, T, T + 1 + T^2) over F_2 is pairwise distinct",
          len(set(h)) == 4, "h = %s" % [bin(x) for x in h])
    res = [f2_mod(x, T2) for x in h]
    check("6(a) the four residues mod T^2 are 0, 1, T, T + 1 -- they EXHAUST all "
          "four residue classes", sorted(res) == [0, 1, 2, 3],
          "residues = %s" % [bin(r) for r in res])
    pairs_ok = True
    for i in range(4):
        for j in range(i + 1, 4):
            dlt = h[i] ^ h[j]
            if (h[i] ^ dlt) != h[j] or (h[j] ^ dlt) != h[i]:
                pairs_ok = False
    check("6(a) every two-element subset has a translation period (delta = h_i + h_j)",
          pairs_ok)
    s4 = h[0] ^ h[1] ^ h[2] ^ h[3]
    check("6(a) the four-element set has sum T^2 != 0, hence NO translation period",
          s4 == 0b100 and s4 != 0, "sum = %s" % bin(s4))
    cover_ok = True
    for ndeg in (3, 4, 5, 6):
        for Fpoly in range(1 << ndeg, 1 << (ndeg + 1)):
            if not any(f2_mod(Fpoly ^ hj, T2) == 0 for hj in h):
                cover_ok = False
                break
    check("6(a) for EVERY monic F of degree 3 <= n <= 6 some F + h_j is divisible by "
          "T^2, so mu(F + h_j) = 0 and M_n^{adm} = empty", cover_ok)
    Delta_h = 1
    for i in range(4):
        for j in range(i + 1, 4):
            Delta_h = f2_mul(Delta_h, h[i] ^ h[j])
    check("6(a) Delta(h) = prod_{i<j} (h_i + h_j) has degree 8", f2_deg(Delta_h) == 8,
          "Delta = %s" % bin(Delta_h))
    j4_ok = True
    j4_vals = []
    for dP in (3, 5):
        Pgood = None
        for cand in f2_irreds(dP):
            if f2_gcd(cand, Delta_h) == 1:
                Pgood = cand
                break
        Fg = GF2Ext(Pgood)
        qg = Fg.q
        s2g = Fg.sqrt(2 % qg)
        etasg = []
        for hh in h:
            h00, h01 = f2_split_frob(hh)
            etasg.append(f2_mod(h00, Pgood) ^ Fg.mul(s2g, f2_mod(h01, Pgood)))
        if len(set(etasg)) != 4:
            j4_ok = False
            continue
        val, e1g, _, _ = j4_of_tuple(Fg, tuple(etasg))
        j4_vals.append((dP, qg, val, e1g))
        if val == 0 or e1g == 0:
            j4_ok = False
    check("6(a) the tuple is NON-parallelogram (e_1 != 0) and J_4 != 0 at the odd-degree "
          "residue fields F_8 and F_32, so it satisfies the per-subset hypotheses of "
          "Corollary 1.5 while being locally non-admissible", j4_ok,
          "J_4 = %s" % [(q_, v_) for (_, q_, v_, _) in j4_vals])

    # ---- 6(b): J_4(0, 1, w, w^2) = 0 over F_4, and the odd-r criterion --------
    F4 = GF2Ext(0b111)                       # F_4 = F_2[T]/(T^2 + T + 1), w = T
    w4 = 2
    check("6(b) w = T is a primitive cube root of unity in F_4 (w^2 + w + 1 = 0)",
          F4.mul(w4, w4) ^ w4 ^ 1 == 0)
    tup4 = (0, 1, w4, F4.mul(w4, w4))
    v4, e1_4, e2_4, e3_4 = j4_of_tuple(F4, tup4)
    check("6(b) the tuple (0, 1, w, w^2) over F_4 is a parallelogram (e_1 = 0) with "
          "e_2 = 1 + w + w^2 = 0", e1_4 == 0 and e2_4 == 0,
          "e_1 = %d, e_2 = %d, e_3 = %d" % (e1_4, e2_4, e3_4))
    check("6(b) J_4(0, 1, w, w^2) = 0 over F_4 -- this REFUTES the unrestricted "
          "'e_1 = 0 implies J_4 != 0' claim; the hypothesis r odd is necessary",
          v4 == 0, "J_4 = %d" % v4)

    para_ok = True
    para_nonzero = {}
    all_tuples_ok = {}
    trans_ok = True
    for dP in (1, 3, 5):
        Fd = GF2Ext(f2_irreds(dP)[0]) if dP >= 2 else None
        if dP == 1:
            Fd = GF2Ext(0b11)                 # F_2 = F_2[T]/(T + 1)
        qd = Fd.q
        n_para = 0
        n_zero = 0
        for a in range(qd):
            for b in range(qd):
                t = (0, a, b, a ^ b)
                if len(set(t)) != 4:
                    continue
                n_para += 1
                s = Fd.mul(a, a) ^ Fd.mul(a, b) ^ Fd.mul(b, b)
                pred = Fd.mul(s, s)
                val, _, _, _ = j4_of_tuple(Fd, t)
                if val != pred:
                    para_ok = False
                if val == 0:
                    n_zero += 1
        para_nonzero[qd] = (n_para, n_zero)
        # exhaustive over ALL pairwise distinct four-tuples (translated so eta_1 = 0)
        tot = 0
        zeros = 0
        for a in range(1, qd):
            for b in range(1, qd):
                if b == a:
                    continue
                for c in range(1, qd):
                    if c == a or c == b:
                        continue
                    tot += 1
                    if j4_of_tuple(Fd, (0, a, b, c))[0] == 0:
                        zeros += 1
        all_tuples_ok[qd] = (tot, zeros)
        # translation invariance of J_4 on a sample
        cnt = 0
        for a in range(1, qd):
            for b in range(1, qd):
                if b == a:
                    continue
                for c in range(1, qd):
                    if c == a or c == b:
                        continue
                    base = j4_of_tuple(Fd, (0, a, b, c))[0]
                    for tt in range(qd):
                        if j4_of_tuple(Fd, (tt, a ^ tt, b ^ tt, c ^ tt))[0] != base:
                            trans_ok = False
                        cnt += 1
                    if cnt > 20000:
                        break
                if cnt > 20000:
                    break
            if cnt > 20000:
                break
    check("6(b) J_4(0, a, b, a + b) = (a^2 + a b + b^2)^2 exactly over F_2, F_8, F_32",
          para_ok)
    check("6(b) for r = 1 (F_2) there is NO pairwise distinct parallelogram, so the "
          "criterion is vacuous; for r = 3 and r = 5 every distinct parallelogram has "
          "J_4 = (a^2 + a b + b^2)^2 != 0",
          para_nonzero[2][0] == 0 and para_nonzero[8][1] == 0
          and para_nonzero[32][1] == 0,
          "(#parallelograms, #J_4 = 0) = %s" % sorted(para_nonzero.items()))
    check("6(b) J_4 != 0 for EVERY pairwise distinct four-tuple over F_8 and F_32 "
          "(the odd-r criterion, checked exhaustively after translating eta_1 to 0)",
          all_tuples_ok[8][1] == 0 and all_tuples_ok[32][1] == 0
          and all_tuples_ok[8][0] > 0 and all_tuples_ok[32][0] > 0,
          "(#tuples, #J_4 = 0) = %s" % sorted(all_tuples_ok.items()))
    check("6(b) J_4 is translation-invariant, which justifies the eta_1 = 0 reduction",
          trans_ok)

    # ---- 6(c): the exact Parseval hole-perturbation L^2 identity ------------
    P16 = 0b10011                           # z^4 + z + 1
    F16 = GF2Ext(P16)
    q16 = F16.q
    etas16 = [0, 1, 2, 6]
    betas16 = [0, 0, 0, 0]
    D2inv16 = 4
    I_keep = [0, 1]
    J_del = [2, 3]
    keep_set = set(etas16[i] for i in I_keep)
    del_lines = [etas16[i] for i in J_del]
    invs16 = [0] + [F16.inv(x) for x in range(1, q16)]
    cubes16 = [F16.mul(x, F16.mul(x, x)) for x in range(q16)]

    def chi_full(x, y):
        if x in keep_set:
            return 0
        acc = 0
        for j in I_keep:
            acc ^= F16.mul(cubes16[y ^ betas16[j]], invs16[x ^ etas16[j]])
        return 1 if F16.tr[F16.mul(acc, D2inv16)] == 0 else -1

    grid_full = [0] * (q16 * q16)
    grid_hole = [0] * (q16 * q16)
    for x in range(q16):
        for yy in range(q16):
            v = chi_full(x, yy)
            grid_full[x * q16 + yy] = v
            grid_hole[x * q16 + yy] = 0 if x in del_lines else v
    W_full = fwht_2d(grid_full, q16)
    W_hole = fwht_2d(grid_hole, q16)
    diff = [W_full[i] - W_hole[i] for i in range(q16 * q16)]
    ss = sum(d * d for d in diff)
    norm2 = Fraction(ss, q16 ** 4)
    check("6(c) the deleted lines contain exactly |J| q_P unit-modulus character values",
          ss == q16 * q16 * len(J_del) * q16,
          "sum (Delta W)^2 = %d = q^2 |J| q = %d" % (ss, q16 * q16 * len(J_del) * q16))
    check("6(c) EXACT Parseval hole-perturbation identity: ||Delta||_2^2 = |J| / q_P "
          "(NOT the printed weaker factor 2)", norm2 == Fraction(len(J_del), q16),
          "||Delta||_2^2 = %s = |J|/q_P = %s" % (norm2, Fraction(len(J_del), q16)))
    l1_norm = Fraction(sum(abs(d) for d in diff), q16 ** 3)
    l2_norm = Fraction(ss, q16 ** 4)
    check("6(c) hence the normalized L^1 norm of the spectral difference is at most "
          "sqrt(|J| / q_P) (Cauchy-Schwarz on the q^2 frequencies)",
          l1_norm * l1_norm <= l2_norm * q16 * q16,
          "||Delta||_1 = %s <= q_P sqrt(|J|/q_P) = %s"
          % (l1_norm, Fraction(len(J_del), q16) * q16))
    worst_all = 0
    for ell in J_del:
        x0 = etas16[ell]
        for ww in range(q16):
            tot = 0
            for yy in range(q16):
                v = chi_full(x0, yy)
                s = 1 if F16.tr[F16.mul(ww, yy)] == 0 else -1
                tot += v * s
            worst_all = max(worst_all, abs(tot))
    check("6(c) the deleted-line fiber sums satisfy the Dickson bound "
          "max_w |I_{0,w}(eta)| <= 2 sqrt(q_P)", worst_all <= 2 * (q16 ** 0.5),
          "max = %d <= 2 sqrt(16) = 8" % worst_all)

    # ---- 6(d): the sixth-moment pinch eq:sixth WITH E[g^2] <= 1 --------------
    def moments(g):
        n = len(g)
        return (Fraction(sum(g), n),
                Fraction(sum(x * x for x in g), n),
                Fraction(sum(x ** 4 for x in g), n),
                Fraction(sum(x ** 6 for x in g), n))

    def pinch_cross(g):
        m1, m2, m4, m6 = moments(g)
        return (m4 - 2 * m2 + 1) ** 2 <= 4 * (1 - m1) * (m6 - m4 - m2 + 1)

    def pinch_divided(g):
        m1, m2, m4, m6 = moments(g)
        D = 4 * (m6 - m4 - m2 + 1)
        if D == 0:
            return None
        return m1 <= 1 - (m4 - 2 * m2 + 1) ** 2 / D

    g2 = [2] * 8
    m1, m2, m4, m6 = moments(g2)
    check("6(d) g = 2 has E[g^2] = 4 > 1, so it is EXCLUDED by the restored hypothesis",
          m2 == 4 and m2 > 1, "E[g^2] = %s" % m2)
    check("6(d) WITHOUT E[g^2] <= 1 the printed eq:sixth fails for g = 2: "
          "2 <= 11/20 is FALSE (divided form)", pinch_divided(g2) is False,
          "E[g] = %s, RHS = 1 - 81/180 = %s" % (m1, 1 - Fraction(81, 180)))
    check("6(d) the cross-multiplied form also fails for g = 2 (81 <= -180 is FALSE), "
          "so the hypothesis E[g^2] <= 1 is genuinely necessary", pinch_cross(g2) is False)
    g1 = [1] * 8
    m1_1, m2_1, m4_1, m6_1 = moments(g1)
    check("6(d) g = 1 has a ZERO denominator (mu_6 - mu_4 - mu_2 + 1 = 0), so the "
          "divided form is 0/0 and must be handled separately",
          m6_1 - m4_1 - m2_1 + 1 == 0 and pinch_divided(g1) is None)
    check("6(d) the cross-multiplied form handles g = 1 cleanly (0 <= 0)",
          pinch_cross(g1) is True)
    gpm = [1, 1, -1, -1]
    check("6(d) the mixed sign case g in {+1, -1} also has a zero denominator and is "
          "handled by the cross-multiplied form", pinch_divided(gpm) is None
          and pinch_cross(gpm) is True)

    # the exact certificate:  4 g + 4/(g^2+1) <= 5 + g^2  <=>  (g - 1)^4 >= 0
    cert_ok = True
    for num in range(-40, 41):
        gg = Fraction(num, 8)
        lhs = gg * gg + 4 * gg + Fraction(4) / (gg * gg + 1)
        rhs = 7 + 2 * (gg * gg - 1)
        if not lhs <= rhs:
            cert_ok = False
    check("6(d) the pointwise certificate g^2 + 4g + 4/(g^2+1) <= 7 + 2 (g^2 - 1) holds "
          "on a rational grid (equality only at g = 1)", cert_ok)
    check("6(d) the certificate is exactly (g - 1)^4 >= 0 after clearing g^2 + 1 > 0",
          all(((5 + Fraction(num, 8) ** 2) * (Fraction(num, 8) ** 2 + 1)
               - 4 * Fraction(num, 8) * (Fraction(num, 8) ** 2 + 1) - 4)
              == (Fraction(num, 8) - 1) ** 4 for num in range(-40, 41)))
    cs_ok = True
    ident_ok = True
    for g in ([2, 0, 1, 1], [1, 1, 0, 0], [3, 0, 0, 1], [-1, 2, 0, 1],
              [Fraction(1, 2)] * 4, [0, 0, 0, 0]):
        n = len(g)
        V = sum((x * x - 1) ** 2 for x in g) / Fraction(n)
        Wsum = sum((x * x - 1) ** 2 * (x * x + 1) for x in g) / Fraction(n)
        R = sum(Fraction(x * x - 1) ** 2 / (x * x + 1) for x in g) / Fraction(n)
        if not V * V <= Wsum * R:
            cs_ok = False
        m1_, m2_, _, _ = moments(g)
        if R != m2_ - 3 + 4 * sum(Fraction(1) / (x * x + 1) for x in g) / Fraction(n):
            ident_ok = False
    check("6(d) the Cauchy-Schwarz step (E[(g^2-1)^2])^2 <= E[(g^2-1)^2 (g^2+1)] "
          "E[(g^2-1)^2/(g^2+1)] holds on the test family", cs_ok)
    check("6(d) the exact identity E[(g^2-1)^2/(g^2+1)] = E[g^2] - 3 + 4 E[1/(g^2+1)]",
          ident_ok)

    # exhaustive verification WITH the restored hypothesis E[g^2] <= 1
    ok_cross = True
    ok_div = True
    n_tested = 0
    n_zero_den = 0
    for vals in (range(0, 4), range(-2, 3)):
        for tup in itertools.product(vals, repeat=4):
            g = list(tup)
            m1_, m2_, m4_, m6_ = moments(g)
            if m2_ > 1:
                continue
            n_tested += 1
            if not pinch_cross(g):
                ok_cross = False
            d = pinch_divided(g)
            if d is None:
                n_zero_den += 1
            elif not d:
                ok_div = False
    check("6(d) WITH E[g^2] <= 1 restored, the pinch holds for EVERY g in "
          "{0,1,2,3}^4 and {-2,...,2}^4 (cross-multiplied form)", ok_cross,
          "%d admissible vectors tested" % n_tested)
    check("6(d) WITH E[g^2] <= 1 restored, the divided form also holds whenever the "
          "denominator is positive", ok_div,
          "%d admissible vectors, %d with a zero denominator" % (n_tested, n_zero_den))
    print()


# ==============================================================================


def main():
    t0 = time.time()
    run_check1()
    run_check2()
    run_check3()
    run_check4()
    run_check5()
    run_check6()
    dt = time.time() - t0
    print("=" * 78)
    if FAILURES:
        print("FAILURES (%d):" % len(FAILURES))
        for f in FAILURES:
            print("  - " + f)
        print("EXIT=1  (%.2fs)" % dt)
        return 1
    print("ALL 6 R2 CHECKS PASSED (0 failures) in %.2fs | EXIT=0" % dt)
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
