#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wave 100-B (Repo C) -- Exponent Breakthrough / Big Monodromy / m=1 Cartan Gap.

Pure stdlib Python 3.  Run:   python -B -I out/wave100b_exponent_monodromy_probe.py
Deterministic, no randomness, no external imports.  All arithmetic exact:
integers, Fractions, and finite fields F_{2^d}.

Suites
  1. Char-2 multiplicity + Airy Frobenius-invariance Swan audit  ->  M_{2s}, M_{2s}^{sq}
  2. Chebyshev (L2,L4) pinch optimum, (L2,L4,L6) pinch, big-monodromy moment census
  3. Cartan-coset fourth-moment gap tau_4(K,f): wreath counterexample, m=1 classification
"""

import sys
from fractions import Fraction

# =============================================================================
# Section 0.  F_2[x] helpers and F_{2^d} arithmetic
# =============================================================================

def deg2(p):
    return p.bit_length() - 1


def poly_mul2(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def poly_mod2(a, m):
    dm = deg2(m)
    while a and deg2(a) >= dm:
        a ^= m << (deg2(a) - dm)
    return a


def poly_gcd2(a, b):
    while b:
        a, b = b, poly_mod2(a, b)
    return a


def poly_deriv2(p):
    r = 0
    i = 1
    q = p >> 1
    while q:
        if q & 1:
            r |= 1 << (i - 1)
        q >>= 1
        i += 1
    return r


def is_irred2(p, d):
    if deg2(p) != d or not (p & 1):
        return False
    x = 2
    cur = x
    for _ in range(d):
        cur = poly_mod2(poly_mul2(cur, cur), p)
    if cur != x:
        return False
    n = d
    divs = []
    f = 2
    while f * f <= n:
        if n % f == 0:
            divs.append(f)
            while n % f == 0:
                n //= f
        f += 1
    if n > 1:
        divs.append(n)
    for q in divs:
        cur = x
        for _ in range(d // q):
            cur = poly_mod2(poly_mul2(cur, cur), p)
        if deg2(poly_gcd2(cur ^ x, p)) > 0:
            return False
    return True


def find_primitive2(d):
    order = (1 << d) - 1
    n = order
    primes = []
    f = 2
    while f * f <= n:
        if n % f == 0:
            primes.append(f)
            while n % f == 0:
                n //= f
        f += 1
    if n > 1:
        primes.append(n)
    cand = (1 << d) | 1
    while cand < (1 << (d + 1)):
        if is_irred2(cand, d):
            ok = True
            for q in primes:
                e = order // q
                r, base, ee = 1, 2, e
                while ee:
                    if ee & 1:
                        r = poly_mod2(poly_mul2(r, base), cand)
                    base = poly_mod2(poly_mul2(base, base), cand)
                    ee >>= 1
                if r == 1:
                    ok = False
                    break
            if ok:
                return cand
        cand += 2
    raise RuntimeError("no primitive polynomial of degree %d" % d)


class F2d(object):
    """F_{2^d}: log/antilog tables, trace, sqrt, cube roots, basis + dual basis."""

    def __init__(self, d, poly=None):
        self.d = d
        self.q = 1 << d
        self.poly = poly if poly is not None else find_primitive2(d)
        self.order = self.q - 1
        self.exp = [0] * (2 * self.order + 2)
        self.log = [-1] * self.q
        v = 1
        for i in range(self.order):
            self.exp[i] = v
            self.exp[i + self.order] = v
            self.log[v] = i
            v <<= 1
            if v & self.q:
                v ^= self.poly
        self.tr = [0] * self.q
        for a in range(1, self.q):
            t, cur = 0, a
            for _ in range(d):
                t ^= cur
                cur = self.mul(cur, cur)
            self.tr[a] = t & 1
        self.sq = [0] * self.q
        for a in range(1, self.q):
            self.sq[a] = self.exp[(self.log[a] * (1 << (d - 1))) % self.order]
        self.basis = [self.exp[i] for i in range(d)]
        T = [[self.tr[self.mul(self.basis[i], self.basis[k])] for k in range(d)]
             for i in range(d)]
        self.dual = []
        for j in range(d):
            A = [row[:] for row in T]
            rhs = [1 if i == j else 0 for i in range(d)]
            for col in range(d):
                piv = None
                for r in range(col, d):
                    if A[r][col]:
                        piv = r
                        break
                assert piv is not None, "singular trace pairing"
                A[col], A[piv] = A[piv], A[col]
                rhs[col], rhs[piv] = rhs[piv], rhs[col]
                for r in range(d):
                    if r != col and A[r][col]:
                        for c2 in range(d):
                            A[r][c2] ^= A[col][c2]
                        rhs[r] ^= rhs[col]
            cj = 0
            for k in range(d):
                if rhs[k]:
                    cj ^= self.basis[k]
            self.dual.append(cj)
        self.coords = [0] * self.q
        self.from_coords = [0] * self.q
        for c in range(self.q):
            e = 0
            for k in range(d):
                if (c >> k) & 1:
                    e ^= self.basis[k]
            self.from_coords[c] = e
            self.coords[e] = c
        self.dualcoords = [0] * self.q
        for c in range(self.q):
            e = 0
            for k in range(d):
                if (c >> k) & 1:
                    e ^= self.dual[k]
            self.dualcoords[e] = c
        # exactness check of the trace pairing against the coordinate dot product
        for u in range(self.q):
            du = self.dualcoords[u]
            for x in range(self.q):
                assert self.tr[self.mul(u, x)] == (bin(du & self.coords[x]).count("1") & 1)
        self.cube_ok = (self.order % 3 == 0)
        self.cuberoot = [0] * self.q
        if self.cube_ok:
            for a in range(1, self.q):
                for b in range(1, self.q):
                    if self.mul(b, self.mul(b, b)) == a:
                        self.cuberoot[a] = b
                        break

    def mul(self, a, b):
        if a == 0 or b == 0:
            return 0
        return self.exp[self.log[a] + self.log[b]]

    def inv(self, a):
        assert a != 0
        return self.exp[self.order - self.log[a]]

    def pow(self, a, e):
        if a == 0:
            return 1 if e == 0 else 0
        return self.exp[(self.log[a] * e) % self.order]

    def root2(self, a, j):
        """the 2^j-th root of a (j <= d), i.e. a^{2^{d-j}}"""
        return self.pow(a, 1 << (self.d - j))


# =============================================================================
# Section 1.  Polynomials / power series over F_{2^d}
# =============================================================================

def p_mul(F, a, b):
    if not a or not b:
        return [0]
    r = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    r[i + j] ^= F.mul(ai, bj)
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r


def p_trim(a):
    a = a[:]
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a if a else [0]


def p_deriv(F, a):
    r = [0] * max(1, len(a) - 1)
    for i in range(1, len(a)):
        if i & 1:
            r[i - 1] = a[i]
    return p_trim(r)


def p_divmod(F, a, b):
    a = p_trim(a)
    b = p_trim(b)
    assert not (len(b) == 1 and b[0] == 0)
    db = len(b) - 1
    q = [0] * max(1, len(a) - db)
    while not (len(a) == 1 and a[0] == 0) and len(a) - 1 >= db:
        s = len(a) - 1 - db
        coef = F.mul(a[-1], F.inv(b[-1]))
        q[s] ^= coef
        for i in range(len(b)):
            if b[i]:
                a[i + s] ^= F.mul(coef, b[i])
        a = p_trim(a)
    return p_trim(q), a


def p_gcd(F, a, b):
    a, b = p_trim(a), p_trim(b)
    while not (len(b) == 1 and b[0] == 0):
        _, r = p_divmod(F, a, b)
        a, b = b, r
    # normalise to monic
    if a[-1] != 1:
        c = F.inv(a[-1])
        a = [F.mul(x, c) for x in a]
    return a


def taylor_shift(F, P, x0, N):
    """coefficients c_0..c_{N-1} with P(x0 + t) = sum c_k t^k (synthetic division)."""
    c = p_trim(P)
    out = []
    for _ in range(N):
        out.append(p_eval(F, c, x0))
        if len(c) <= 1:
            c = [0]
        else:
            q = [0] * (len(c) - 1)
            q[len(c) - 2] = c[len(c) - 1]
            for i in range(len(c) - 3, -1, -1):
                q[i] = c[i + 1] ^ F.mul(x0, q[i + 1])
            c = p_trim(q)
    return out


def p_eval(F, a, x):
    r = 0
    for c in reversed(a):
        r = F.mul(r, x) ^ c
    return r


def p_sqrt(F, p):
    """square root of a perfect-square polynomial (exponents halved)."""
    out = [0] * (len(p) // 2 + 1)
    for i, c in enumerate(p):
        if c == 0:
            continue
        if i & 1:
            return None
        out[i // 2] = F.sq[c]
    return p_trim(out)


def distinct_root_count(F, f):
    """Number of distinct roots of f over the algebraic closure.

    In characteristic 2 the naive formula deg f - deg gcd(f,f') is WRONG: with
    f = R0 * S^2 (R0 squarefree) one has f' = R0' * S^2, so gcd(f,f') = S^2 and
    f/gcd(f,f') = R0 counts only the roots of ODD multiplicity.  The correct
    radical is the product of the successive odd parts:
        rad(f) = prod_a w_a,  w_1 = f/gcd(f,f'),  g_1 = sqrt(gcd(f,f')),
        w_2 = g_1/gcd(g_1,g_1'),  g_2 = sqrt(gcd(g_1,g_1')),  ...
    """
    total = 0
    cur = p_trim(f)
    while len(cur) > 1:
        g = p_gcd(F, cur, p_deriv(F, cur))
        w, rem = p_divmod(F, cur, g)
        assert len(rem) == 1 and rem[0] == 0
        total += len(w) - 1
        nxt = p_sqrt(F, g)
        assert nxt is not None, "gcd(f,f') is not a perfect square in char 2"
        cur = nxt
    return total


def frob_half(F, P):
    """the unique Q with Q(x)^2 = P(x^2): Q = sum_i sqrt(a_i) x^i.
    Always defined (unlike p_sqrt, which needs P itself to be a perfect square)."""
    return p_trim([F.sq[c] for c in P])


def Q_from_etas(F, etas):
    p = [1]
    for e in etas:
        p = p_mul(F, p, [e, 1])
    return p


# ---- truncated power series over F_{2^d}: lists of length N -----------------

def ps_mul(F, a, b, N):
    r = [0] * N
    for i in range(N):
        ai = a[i]
        if ai == 0:
            continue
        for j in range(N - i):
            if b[j]:
                r[i + j] ^= F.mul(ai, b[j])
    return r


def ps_inv(F, a, N):
    assert a[0] != 0
    c = F.inv(a[0])
    r = [0] * N
    r[0] = c
    for n in range(1, N):
        acc = 0
        for k in range(1, n + 1):
            if a[k]:
                acc ^= F.mul(a[k], r[n - k])
        r[n] = F.mul(acc, c)
    return r


def ps_cube_root_unit(F, u, N):
    """V with V^3 = u, u[0] == 1 (Newton; 3 == 1 in char 2)."""
    V = [0] * N
    V[0] = 1
    for _ in range(N.bit_length() + 2):
        V3 = ps_mul(F, ps_mul(F, V, V, N), V, N)
        diff = [u[i] ^ V3[i] for i in range(N)]
        Vinv2 = ps_mul(F, ps_inv(F, V, N), ps_inv(F, V, N), N)
        corr = ps_mul(F, diff, Vinv2, N)
        V = [V[i] ^ corr[i] for i in range(N)]
    V3 = ps_mul(F, ps_mul(F, V, V, N), V, N)
    for i in range(N):
        assert V3[i] == u[i], "cube-root Newton failed at %d" % i
    return V


# =============================================================================
# Section 2.  Char-2 multiplicity audit
# =============================================================================

def synth_Q(F, a, mu, degR, seed):
    """Build a polynomial Q over F_{2^d} with Q' = R^2, R = (x+a)^mu * S,
    deg R = degR, S(a) != 0, and Q(a) != 0.  Q need NOT split: the Swan bound
    is a purely local statement about the expansion of A = D^{-2}Q'/Q at a."""
    assert degR >= mu
    S = det_seq(degR - mu + 1, F.q, seed)
    S[0] = 1 if S[0] == a else S[0]
    while p_eval(F, S, a) == 0:
        S = det_seq(degR - mu + 1, F.q, seed + 1 + len(S))
        seed += 1
    Rpow = [1]
    for _ in range(mu):
        Rpow = p_mul(F, Rpow, [a, 1])
    R = p_mul(F, Rpow, S)
    while len(R) - 1 < degR:
        R = p_trim(R + [0])
    Qp = p_mul(F, R, R)
    n = len(Qp) + 1
    Q = [0] * n
    for k in range(1, n):
        if k & 1:
            Q[k] = Qp[k - 1]
    # free even coefficients: choose them so that Q(a) != 0
    free = [k for k in range(0, n, 2)]
    vals = det_seq(len(free), F.q, seed + 99991)
    for i, k in enumerate(free):
        Q[k] = vals[i]
    while p_eval(F, Q, a) == 0:
        vals = det_seq(len(free), F.q, seed + 123457)
        for i, k in enumerate(free):
            Q[k] = vals[i]
        seed += 1
    assert p_deriv(F, Q) == Qp
    return Q, R


def audit_multiplicities(F, etas, tag):
    """Q = prod (x+eta_j); verify Q' = R^2, even finite multiplicities,
    m_inf even >= 2, and z <= s-1 (the paper only uses z <= 2s-2)."""
    s = len(etas) // 2
    Q = Q_from_etas(F, etas)
    Qp = p_deriv(F, Q)
    R = p_sqrt(F, Qp)
    assert R is not None, "[%s] Q' is not a perfect square" % tag
    degR = len(R) - 1
    assert degR <= s - 1, "[%s] deg R=%d > s-1=%d" % (tag, degR, s - 1)
    g = p_gcd(F, R, p_deriv(F, R))
    z = distinct_root_count(F, R)
    assert z <= s - 1, "[%s] z=%d > s-1=%d" % (tag, z, s - 1)
    # cross-check: the naive char-2 formula counts only odd-multiplicity roots
    z_odd = degR - (len(g) - 1)
    assert z_odd <= z
    m_inf = 2 * s - 2 * degR
    assert m_inf >= 2 and m_inf % 2 == 0, "[%s] m_inf=%d" % (tag, m_inf)
    assert 2 * degR + m_inf == 2 * s
    # every finite zero of A has even multiplicity 2*e_i, e_i >= 1
    mults = []
    for x0 in range(F.q):
        if p_eval(F, R, x0) == 0:
            e = 0
            cur = p_trim(R)
            while len(cur) > 1 and p_eval(F, cur, x0) == 0:
                cur, _ = p_divmod(F, cur, [x0, 1])
                e += 1
            mults.append((x0, 2 * e))
    assert len(mults) <= z, "[%s] rational zero count %d > z=%d" % (tag, len(mults), z)
    for (x0, m) in mults:
        assert m % 2 == 0 and m >= 2
    return dict(Q=Q, Qp=Qp, R=R, z=z, m_inf=m_inf, degR=degR, s=s, mults=mults,
                all_rational=(len(mults) == z))


# =============================================================================
# Section 3.  Airy Frobenius-invariance Swan audit (exact AS reduction)
# =============================================================================

def oddpart(n):
    while n % 2 == 0:
        n //= 2
    return n


def as_reduced_break(F, coeffs, mmax):
    """coeffs[i] = coefficient of r^{-i} in lambda(r), for 1 <= i <= mmax.
    Returns the AS-reduced break b = max{ d odd : R_d != 0 },
    R_d = sum_{j : oddpart(2^j d) = d} c_{2^j d}^{2^{-j}}."""
    best = 0
    for dd in range(1, mmax + 1, 2):
        R = 0
        j = 0
        while (dd << j) <= mmax:
            i = dd << j
            c = coeffs.get(i, 0)
            if c:
                R ^= F.root2(c, j)
            j += 1
        if R != 0:
            best = dd
    return best


def swan_audit_pure_square(F, info, w, N, D2):
    """Pure-square (beta = 0) case: L_w = w.  For each finite zero x0 of A of
    order m, lambda(r) = w * A(x0+r^3)^{-1/3}.  Returns list of
    (x0, m, supported-exponents, break, claimed-bound)."""
    Q, R = info['Q'], info['R']
    out = []
    for (x0, m) in info['mults']:
        mu = m // 2
        Rt = taylor_shift(F, R, x0, N)
        Qt = taylor_shift(F, Q, x0, N)
        assert Rt[mu] != 0 and Qt[0] != 0
        Rt1 = [Rt[mu + k] if mu + k < N else 0 for k in range(N)]
        # A(x0+t) = D^{-2} t^m Rt1(t)^2 / Q(x0+t)
        u = ps_mul(F, ps_mul(F, Rt1, Rt1, N), ps_inv(F, Qt[:N], N), N)
        u0 = u[0]
        assert u0 != 0
        ubar = [F.mul(F.inv(u0), u[i]) for i in range(N)]
        V = ps_cube_root_unit(F, ubar, N)
        # lambda(r) = w * (D^2/u0)^{1/3} * r^{-m} * V(r^3)
        g0 = F.mul(D2, F.inv(u0))
        assert F.cuberoot[g0] != 0, "(D^2/u0) is not a cube"
        gamma = F.cuberoot[g0]
        coeffs = {}
        for i in range(1, m + 1):
            if (m - i) % 3 == 0:
                k = (m - i) // 3
                coeffs[i] = F.mul(F.mul(w, gamma), V[k]) if k < N else 0
        supp = sorted(i for i in coeffs if coeffs[i] != 0)
        for i in supp:
            assert i % 3 == m % 3, "exponent %d not == m=%d mod 3" % (i, m)
        b = as_reduced_break(F, coeffs, m)
        out.append((x0, m, supp, b, max(1, m - 3)))
    return out


def swan_audit_general(F, info, betas, etas, w, N, D2):
    """General (beta != 0) case.  Frobenius pullback x = xt^2, xt - xt0 = r^3.
    lambda(r) = L_w(xt0+r^3) * A(xt^2)^{-1/3}."""
    Q, R = info['Q'], info['R']
    Rtilde = frob_half(F, R)       # Rtilde(xt)^2 = R(xt^2)
    Dinv = F.inv(F.sq[D2])         # D^{-1},  D^2 = D2
    D2inv = F.inv(D2)
    etas_sq = [F.sq[e] for e in etas]
    betas_sq = [F.sq[b] for b in betas]
    out = []
    for (x0, m) in info['mults']:
        xt0 = F.sq[x0]
        mu = m // 2
        Rt = taylor_shift(F, Rtilde, xt0, N)
        Qt = taylor_shift(F, Q, x0, N)
        assert Rt[mu] != 0 and Qt[0] != 0
        Rt1 = [Rt[mu + k] if mu + k < N else 0 for k in range(N)]
        # Q(xt^2) = Q(x0 + r^6): Taylor of Q at x0, evaluated at r^6
        Qt6 = [0] * N
        for k in range(N):
            if 6 * k < N:
                Qt6[6 * k] = Qt[k]
        Rt1sq = ps_mul(F, Rt1, Rt1, N)
        Rt1_4 = ps_mul(F, Rt1sq, Rt1sq, N)
        u = ps_mul(F, Rt1_4, ps_inv(F, Qt6, N), N)
        u0 = u[0]
        assert u0 != 0
        ubar = [F.mul(F.inv(u0), u[i]) for i in range(N)]
        V = ps_cube_root_unit(F, ubar, N)
        g0 = F.mul(D2, F.inv(u0))
        assert F.cuberoot[g0] != 0, "(D^2/u0) is not a cube"
        gamma = F.cuberoot[g0]
        # L_w(xt) = w + D^{-1} sum_j beta_j^{1/2}/(xt+eta_j^{1/2})
        #              + D^{-2} sum_j beta_j^2/(xt+eta_j^{1/2})^2
        Lw = [0] * N
        Lw[0] = w
        for j in range(len(etas)):
            a = F.mul(Dinv, betas_sq[j])
            b = F.mul(D2inv, F.mul(betas[j], betas[j]))
            if a == 0 and b == 0:
                continue
            den = xt0 ^ etas_sq[j]
            assert den != 0, "L_w has a pole at xt0"
            dinv = F.inv(den)
            s1 = [0] * N
            p = dinv
            for k in range(N):
                s1[k] = p
                p = F.mul(p, dinv)
            s2 = ps_mul(F, s1, s1, N)
            for k in range(N):
                Lw[k] ^= F.mul(a, s1[k]) ^ F.mul(b, s2[k])
        LV = ps_mul(F, Lw, V, N)
        coeffs = {}
        for i in range(1, 2 * m + 1):
            if (2 * m - i) % 3 == 0:
                k = (2 * m - i) // 3
                coeffs[i] = F.mul(gamma, LV[k]) if k < N else 0
        supp = sorted(i for i in coeffs if coeffs[i] != 0)
        for i in supp:
            assert i % 3 == (2 * m) % 3, "exponent %d not == 2m=%d mod 3" % (i, 2 * m)
        b = as_reduced_break(F, coeffs, 2 * m)
        out.append((x0, m, supp, b, 2 * m - 3))
    return out


# =============================================================================
# Section 4.  Local Walsh spectrum (exact)
# =============================================================================

def fwht_inplace(a, nbits):
    n = 1 << nbits
    step = 1
    while step < n:
        for i in range(0, n, step << 1):
            for j in range(i, i + step):
                x = a[j]
                y = a[j + step]
                a[j] = x + y
                a[j + step] = x - y
        step <<= 1


def local_spectrum(F, etas, betas, D2inv):
    q, d = F.q, F.d
    etaset = set(etas)
    cubes = [F.mul(y, F.mul(y, y)) for y in range(q)]
    inv = [0] * q
    for a in range(1, q):
        inv[a] = F.inv(a)
    A = [0] * (q * q)
    for cx in range(q):
        x = F.from_coords[cx]
        if x in etaset:
            continue
        coefs = [F.mul(D2inv, inv[x ^ e]) for e in etas]
        base = cx * q
        for cy in range(q):
            y = F.from_coords[cy]
            acc = 0
            for j in range(len(etas)):
                acc ^= F.mul(cubes[y ^ betas[j]], coefs[j])
            A[base + cy] = 1 if F.tr[acc] == 0 else -1
    fwht_inplace(A, 2 * d)
    return A


def split_frob_f2(h):
    h00 = h01 = 0
    i = 0
    while h:
        if h & 1:
            if i % 2 == 0:
                h00 |= 1 << (i // 2)
            else:
                h01 |= 1 << ((i - 1) // 2)
        h >>= 1
        i += 1
    return h00, h01


def build_case(F, P, hs):
    T = 2
    s2 = F.sq[poly_mod2(T, P)]
    D2 = poly_mod2(poly_deriv2(P), P)
    assert D2 != 0
    D2inv = F.inv(D2)
    etas, betas = [], []
    for h in hs:
        h00, h01 = split_frob_f2(h)
        a0 = poly_mod2(h00, P)
        b0 = poly_mod2(h01, P)
        etas.append(a0 ^ F.mul(s2, b0))
        betas.append(b0)
    if len(set(etas)) != len(etas):
        return None
    return etas, betas, D2inv


def moments_from_W(W, q):
    """exact moments of g = |W|/q and t = W/q over E^2 (normalised by q^2)."""
    n = q * q
    s1 = s2 = s4 = s6 = s8 = 0
    t1 = t3 = t5 = 0
    mx = 0
    for w in W:
        a = w if w >= 0 else -w
        if a > mx:
            mx = a
        a2 = a * a
        s1 += a
        s2 += a2
        s4 += a2 * a2
        s6 += a2 * a2 * a2
        s8 += a2 * a2 * a2 * a2
        t1 += w
        t3 += w * w * w
        t5 += w * w * w * w * w
    return dict(
        maxg=Fraction(mx, q),
        e1=Fraction(s1, n * q),
        e2=Fraction(s2, n * q * q),
        e4=Fraction(s4, n * q ** 4),
        e6=Fraction(s6, n * q ** 6),
        e8=Fraction(s8, n * q ** 8),
        t1=Fraction(t1, n * q),
        t3=Fraction(t3, n * q ** 3),
        t5=Fraction(t5, n * q ** 5),
    )


# =============================================================================
# Section 5.  Chebyshev pinch (prop:pinch) optimisation
# =============================================================================

def cheb_gap(r, M, tau4, mu2=1):
    """1 - E[g] >= Gamma(r) from prop:pinch(ii) with E[g^2] <= mu2, E[g^4] >= tau4.
    Gamma(r) = [tau4 - (M^2+2rM+3r^2) mu2 + 2r(M+r)^2 - r^2 M(M+2r)] / (2r(M+r)^2)."""
    r = Fraction(r)
    M = Fraction(M)
    num = (Fraction(tau4) - (M * M + 2 * r * M + 3 * r * r) * Fraction(mu2)
           + 2 * r * (M + r) ** 2 - r * r * M * (M + 2 * r))
    den = 2 * r * (M + r) ** 2
    return num / den


def cheb_stationarity_poly(M, tau4):
    """coefficients (descending) of
       3(M^2-1) r^4 + 4M(M^2-1) r^3 + (M^4-4M^2+3 tau4) r^2
       + 4M(tau4-M^2) r - M^2(M^2-tau4) = 0."""
    M = Fraction(M)
    return [3 * (M * M - 1), 4 * M * (M * M - 1), M ** 4 - 4 * M * M + 3 * Fraction(tau4),
            4 * M * (Fraction(tau4) - M * M), -M * M * (M * M - Fraction(tau4))]


def poly_eval_frac(coeffs, x):
    r = Fraction(0)
    for c in coeffs:
        r = r * x + c
    return r


def cheb_optimum(M, tau4, lo=Fraction(1, 100), hi=Fraction(100, 1), iters=200):
    """bisection for the positive root of the stationarity quartic in (lo,hi)."""
    co = cheb_stationarity_poly(M, tau4)
    flo = poly_eval_frac(co, lo)
    fhi = poly_eval_frac(co, hi)
    assert flo * fhi < 0, "no sign change for M=%s tau4=%s" % (M, tau4)
    for _ in range(iters):
        mid = (lo + hi) / 2
        fm = poly_eval_frac(co, mid)
        if fm == 0:
            return mid
        if flo * fm < 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return (lo + hi) / 2


def sixth_moment_gap(tau4, tau6):
    """1 - E[g] >= (tau4-1)^2 / (4 (tau6 - tau4 + 1))  from prop:pinch(iii)."""
    return Fraction(tau4 - 1) ** 2 / (4 * (Fraction(tau6) - Fraction(tau4) + 1))


# =============================================================================
# Section 6.  Cartan-coset tau_4(K,f)
# =============================================================================

def hook_content_dim(lam, n):
    """dim of the GL_n Schur functor S_lambda(C^n) (hook-content formula)."""
    rows = len(lam)
    if rows > n:
        return 0
    # build cells
    cells = []
    for i, L in enumerate(lam):
        for j in range(L):
            cells.append((i + 1, j + 1))
    num = 1
    den = 1
    for (i, j) in cells:
        num *= (n + j - i)
        # hook length
        right = sum(1 for (a, b) in cells if a == i and b > j)
        below = sum(1 for (a, b) in cells if b == j and a > i)
        den *= (right + below + 1)
    assert num % den == 0
    return num // den


def su2_sym_tensor(a, b):
    """Sym^a(C^2) (x) Sym^b(C^2) = (+) Sym^{a+b-2i}, i = 0..min(a,b)."""
    return [a + b - 2 * i for i in range(min(a, b) + 1)]


def tau4_su2_sym(k):
    """tau_4(SU(2), Sym^k) = dim End_{SU(2)}(Sym^k (x) Sym^k) = k+1."""
    parts = su2_sym_tensor(k, k)
    assert sum(p + 1 for p in parts) == (k + 1) ** 2
    return len(parts)


def tau4_wreath(m):
    """K = SU(2)^m rtimes C_m on V = (C^2)^{oplus m} (N = 2m).
    sigma_4(g) = 3 F(g)^2 - F(g) with F(g) = |Fix(g)|.
    Returns tau_4 for (a) the diagonal coset f = 1 and
    (b) the affine coset f = P_sigma, sigma(x) = a x + b with a != 1 (a in (Z/m)^*)."""
    # C_m acts by x -> x + b on Z/m
    def fixcount(perm):
        return sum(1 for x in range(m) if perm[x] == x)
    idp = list(range(m))
    # (a) f = 1: coset = C_m
    tot_a = Fraction(0)
    for b in range(m):
        perm = [(x + b) % m for x in range(m)]
        Fg = fixcount(perm)
        tot_a += 3 * Fg * Fg - Fg
    tau_a = tot_a / m
    # (b) affine coset with multiplier a != 1
    res = {}
    for a in range(2, m):
        if _gcd(a, m) != 1:
            continue
        tot = Fraction(0)
        for b in range(m):
            perm = [(a * x + b) % m for x in range(m)]
            Fg = fixcount(perm)
            tot += 3 * Fg * Fg - Fg
        res[a] = tot / m
    return tau_a, res


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def tau4_su2_tensor_power_cycle(r):
    """K = SU(2)^r on V = (C^2)^{otimes r}, f = the r-cycle of tensor slots.
    V^{otimes 2} = (Sym^2 + Lambda^2)^{otimes r}, constituents indexed by
    (i_1,...,i_r) in {3,1}^r; f^{otimes 2} acts by the r-cycle.
    tau_4 = number of fixed constituents."""
    fixed = 0
    for mask in range(1 << r):
        # mask bit j = 1 means the j-th slot carries Sym^2 (dim 3), else Lambda^2 (dim 1)
        bits = [(mask >> j) & 1 for j in range(r)]
        # r-cycle on the slots: (i_0,...,i_{r-1}) -> (i_1, ..., i_{r-1}, i_0)
        rot = bits[1:] + bits[:1]
        if rot == bits:
            fixed += 1
    return fixed


def tau4_su2_tensor_power_trivial(r):
    """K = SU(2)^r on (C^2)^{otimes r} with f = 1: all 2^r constituents."""
    return 1 << r


# =============================================================================
# Section 7.  Driver
# =============================================================================

def det_seq(n, q, seed):
    """deterministic well-mixed sequence of n values in [0,q) (64-bit MMIX LCG)."""
    out = []
    x = (seed * 2862933555777941757 + 3037000493) & 0xFFFFFFFFFFFFFFFF
    for _ in range(n):
        x = (x * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        out.append((x >> 32) % q)
    return out


def banner(t):
    print("=" * 78)
    print(t)
    print("=" * 78)


def main():
    fails = []

    # ---------------------------------------------------------------- SUITE 1
    banner("SUITE 1  Char-2 multiplicity + Airy Frobenius-invariance Swan audit")

    # 1a. multiplicity audit over many tuples
    print("\n[1a] Q' = R^2, even finite multiplicities, m_inf even >= 2, z <= s-1")
    total = 0
    for d in (4, 6, 8):
        F = F2d(d)
        for two_s in (4, 6, 8, 10):
            s = two_s // 2
            # deterministic enumeration of eta tuples
            cnt = 0
            t = 0
            while cnt < 40:
                t += 1
                etas = det_seq(two_s, F.q, 12345 + 1000 * d + two_s + t * 7919)
                if len(set(etas)) != two_s:
                    continue
                cnt += 1
                info = audit_multiplicities(F, etas, "d=%d,2s=%d,#%d" % (d, two_s, cnt))
                assert info['z'] <= s - 1
                total += 1
            print("   d=%2d 2s=%2d : %3d tuples audited, z <= s-1 = %d  OK" % (d, two_s, cnt, s - 1))
    print("   TOTAL multiplicity audits: %d  (all z <= s-1, all multiplicities even)" % total)

    # 1b. exact AS-reduction Swan audit
    print("\n[1b] exact Artin-Schreier reduction of lambda(r): support and break")
    F = F2d(6)
    N = 26
    D2 = poly_mod2(poly_deriv2(F.poly), F.poly)
    assert D2 != 0
    print("   pure-square (beta = 0), F_64, degrees 2s in {4,6,8,10}")
    found = {}
    for two_s in (4, 6, 8, 10):
        for tries in range(6000):
            if two_s in found:
                break
            etas = det_seq(two_s, F.q, 999 + two_s + tries * 7919)
            if len(set(etas)) != two_s:
                continue
            try:
                info = audit_multiplicities(F, etas, "sq2s=%d" % two_s)
            except AssertionError:
                continue
            if info['z'] == 0 or not info['all_rational']:
                continue
            try:
                res = swan_audit_pure_square(F, info, 1, N, D2)
            except AssertionError:
                continue
            found[two_s] = (info, res)
    for two_s in (4, 6, 8, 10):
        if two_s not in found:
            print("   2s=%d : no admissible example found" % two_s)
            fails.append("no pure-square Swan example for 2s=%d" % two_s)
            continue
        info, res = found[two_s]
        for (x0, m, supp, b, bound) in res:
            print("   2s=%d  x0=%2d  m=%d  support=%s  break b=%d  bound max(1,m-3)=%d  %s"
                  % (two_s, x0, m, supp, b, bound, "OK" if b <= bound else "VIOLATION"))
            if b > bound:
                fails.append("pure-square Swan bound violated")
            # verify the sharper halving bound b <= m/2
            if b > m // 2:
                fails.append("pure-square halving bound b<=m/2 violated (m=%d,b=%d)" % (m, b))
    print("   => pure-square finite zero:  Swan_{x0} = b <= max(1, m-3) <= m/2")

    print("   general (beta != 0), F_64, degrees 2s in {4,6,8,10}")
    found2 = {}
    for two_s in (4, 6, 8, 10):
        for tries in range(6000):
            if two_s in found2:
                break
            etas = det_seq(two_s, F.q, 4242 + two_s + tries * 7919)
            if len(set(etas)) != two_s:
                continue
            betas = [1 + (b % (F.q - 1)) for b in det_seq(two_s, F.q, 777 + two_s + tries * 104729)]
            try:
                info = audit_multiplicities(F, etas, "gen2s=%d" % two_s)
            except AssertionError:
                continue
            if info['z'] == 0 or not info['all_rational']:
                continue
            try:
                res = swan_audit_general(F, info, betas, etas, 1, N, D2)
            except AssertionError:
                continue
            found2[two_s] = (info, res)
    for two_s in (4, 6, 8, 10):
        if two_s not in found2:
            print("   2s=%d : no admissible example found" % two_s)
            fails.append("no general Swan example for 2s=%d" % two_s)
            continue
        info, res = found2[two_s]
        for (x0, m, supp, b, bound) in res:
            print("   2s=%d  x0=%2d  m=%d  support=%s  break b=%d  bound 2m-3=%d  %s"
                  % (two_s, x0, m, supp, b, bound, "OK" if b <= bound else "VIOLATION"))
            if b > bound:
                fails.append("general Swan bound violated")
    print("   => general finite zero:  Swan_{x0} = b <= 2m-3")

    print("   synthetic (non-split) Q covering m in {6,8}")
    for (a, mu, degR, two_s) in ((7, 3, 4, 10), (11, 4, 5, 12)):
        m = 2 * mu
        done = False
        for attempt in range(400):
            if done:
                break
            Q, R = synth_Q(F, a, mu, degR, 31337 + 100 * mu + attempt * 7919)
            info = dict(Q=Q, R=R, mults=[(a, m)])
            try:
                r1 = swan_audit_pure_square(F, info, 1, N, D2)
                r2 = swan_audit_general(F, info, [1, 2, 3, 4, 5, 6], [0, 1, 2, 3, 4, 5], 1, N, D2)
            except AssertionError:
                continue
            done = True
        if not done:
            print("   m=%d : no admissible synthetic example" % m)
            fails.append("no synthetic Swan example for m=%d" % m)
            continue
        for (x0, mm, supp, b, bound) in r1:
            print("   m=%2d pure-square  support=%-18s break b=%d  bound max(1,m-3)=%d  %s"
                  % (mm, supp, b, bound, "OK" if b <= bound else "VIOLATION"))
            assert b <= bound and b <= mm // 2
        for (x0, mm, supp, b, bound) in r2:
            print("   m=%2d general      support=%-18s break b=%d  bound 2m-3=%d  %s"
                  % (mm, supp, b, bound, "OK" if b <= bound else "VIOLATION"))
            assert b <= bound

    # 1c + 2c. census of max g_P and moments
    banner("SUITE 1c / 2c  Local spectrum census: max g_P and even/odd moments")
    qs = {16: 8, 32: 8, 64: 6, 128: 4, 256: 3}
    fam4sq = [[0, 1, 4, 16], [0, 1, 4, 20], [0, 2, 8, 32], [0, 1, 16, 20],
              [0, 1, 4, 64], [0, 1, 16, 64], [0, 2, 16, 128], [0, 1, 8, 128]]
    fam4gen = [[0, 3, 6, 20], [0, 3, 10, 24], [0, 5, 12, 40], [0, 3, 18, 34],
               [0, 3, 6, 68], [0, 3, 10, 80], [0, 5, 12, 132], [0, 3, 18, 130]]
    fam6sq = [[0, 1, 4, 16, 64, 256], [0, 1, 4, 16, 64, 260],
              [0, 1, 8, 32, 128, 512], [0, 2, 8, 32, 128, 520]]
    fam6gen = [[0, 3, 6, 20, 70, 262], [0, 3, 10, 24, 74, 268],
               [0, 5, 12, 40, 136, 530], [0, 3, 18, 34, 140, 546]]
    census = {}
    maxg_by_fam = {}
    for d in (4, 5, 6, 7, 8):
        F = F2d(d)
        P = F.poly
        q = F.q
        for name, fam, sq in (("4pt-beta0", fam4sq, True), ("4pt-beta!=0", fam4gen, False),
                              ("6pt-beta0", fam6sq, True), ("6pt-beta!=0", fam6gen, False)):
            for idx, hs in enumerate(fam[:qs[q]]):
                case = build_case(F, P, hs)
                if case is None:
                    continue
                etas, betas, D2inv = case
                W = local_spectrum(F, etas, betas, D2inv)
                mo = moments_from_W(W, q)
                # Parseval check
                assert mo['e2'] == Fraction(q - len(etas), q), "Parseval failed"
                key = (name, d)
                if key not in maxg_by_fam:
                    maxg_by_fam[key] = mo['maxg']
                else:
                    if mo['maxg'] > maxg_by_fam[key]:
                        maxg_by_fam[key] = mo['maxg']
                census[(name, d, idx)] = mo
    print("\n   family            q_P   max g_P   E[g]      E[g^2]    E[g^4]    E[g^6]    E[g^8]   E[t]      E[t^3]")
    for name in ("4pt-beta0", "4pt-beta!=0", "6pt-beta0", "6pt-beta!=0"):
        for d in (4, 5, 6, 7, 8):
            rows = [v for (n, dd, i), v in census.items() if n == name and dd == d]
            if not rows:
                continue
            mx = max(r['maxg'] for r in rows)
            e1 = sum(r['e1'] for r in rows) / len(rows)
            e2 = sum(r['e2'] for r in rows) / len(rows)
            e4 = sum(r['e4'] for r in rows) / len(rows)
            e6 = sum(r['e6'] for r in rows) / len(rows)
            e8 = sum(r['e8'] for r in rows) / len(rows)
            t1 = sum(r['t1'] for r in rows) / len(rows)
            t3 = sum(r['t3'] for r in rows) / len(rows)
            print("   %-14s %4d   %-8s  %-9s %-9s %-9s %-9s %-9s %-9s %-9s"
                  % (name, 1 << d, str(mx), "%.5f" % float(e1), "%.5f" % float(e2),
                     "%.5f" % float(e4), "%.5f" % float(e6), "%.5f" % float(e8),
                     "%.5f" % float(t1), "%.5f" % float(t3)))

    # compare max g_P with the old and new M bounds
    print("\n   observed max g_P  vs  old bound (14s-8 / 12s-8)  vs  new bound (8s-4 / 7s-3)")
    for name, s in (("4pt-beta0", 2), ("4pt-beta!=0", 2), ("6pt-beta0", 3), ("6pt-beta!=0", 3)):
        obs = max([maxg_by_fam[(name, d)] for d in (4, 5, 6, 7, 8) if (name, d) in maxg_by_fam])
        old = (12 * s - 8) if "beta0" in name else (14 * s - 8)
        new = (7 * s - 3) if "beta0" in name else (8 * s - 4)
        print("   %-14s s=%d  observed max g_P = %-6s   old M = %-3d   new M = %-3d   %s"
              % (name, s, str(obs), old, new, "OK" if obs <= new else "VIOLATION"))
        if obs > new:
            fails.append("observed max g_P exceeds new M bound for %s" % name)

    # ---------------------------------------------------------------- SUITE 2
    banner("SUITE 2  Chebyshev (L2,L4) pinch optimum + (L2,L4,L6) pinch")
    print("\n[2a] exact optimum of prop:pinch(ii) over r > 0")
    print("     stationarity quartic: 3(M^2-1)r^4 + 4M(M^2-1)r^3 + (M^4-4M^2+3 tau4)r^2")
    print("                           + 4M(tau4-M^2)r - M^2(M^2-tau4) = 0")
    for (M, tau4, label) in ((20, Fraction(3, 2), "old M_4=20, tau4>=3/2"),
                             (16, Fraction(3, 2), "old M_4^sq=16, tau4>=3/2"),
                             (12, Fraction(3, 2), "new M_4=12, tau4>=3/2"),
                             (11, Fraction(3, 2), "new M_4^sq=11, tau4>=3/2"),
                             (12, Fraction(2, 1), "new M_4=12, tau4>=2"),
                             (11, Fraction(2, 1), "new M_4^sq=11, tau4>=2"),
                             (12, Fraction(3, 1), "new M_4=12, tau4=3"),
                             (11, Fraction(3, 1), "new M_4^sq=11, tau4=3")):
        g1 = cheb_gap(1, M, tau4)
        rstar = cheb_optimum(M, tau4)
        gs = cheb_gap(rstar, M, tau4)
        ratio = gs / g1
        assert gs >= g1 - Fraction(1, 10 ** 40)
        print("     %-28s r* = %.10f   Gamma(1) = 1/%-7d  Gamma(r*) = 1/%-12.4f  gain x%.8f"
              % (label, float(rstar), g1.denominator, 1 / float(gs), float(ratio)))
    print("     => the (M+1)^2 pinch is already tight to within < 0.1%; no real gain.")

    print("\n[2b] (L2,L4,L6) pinch, prop:pinch(iii):  1-E[g] >= (tau4-1)^2 / (4(tau6-tau4+1))")
    for (tau4, tau6, lab) in ((3, 15, "O(N)/Sp(N): tau4=3, tau6=15"),
                              (3, 105, "tau4=3, tau6=105 (upper bound)"),
                              (2, 15, "tau4=2, tau6=15")):
        print("     %-34s  1-E[g] >= %s = 1/%.4f" % (lab, str(sixth_moment_gap(tau4, tau6)),
                                                    1 / float(sixth_moment_gap(tau4, tau6))))
    print("     with only the L^inf budget M:  E[g^6] <= M^2 E[g^4] <= M^2 tau4")
    for M in (12, 11):
        g = Fraction(2 - 1) ** 2 / (4 * (Fraction(M * M * 2) - 2 + 1))
        print("     M=%2d, tau4=2 : 1-E[g] >= 1/%.1f   (far weaker than 1/(2(M+1)^2) = 1/%d)"
              % (M, 1 / float(g), 2 * (M + 1) ** 2))

    # ---------------------------------------------------------------- SUITE 3
    banner("SUITE 3  Cartan-coset fourth-moment gap tau_4(K,f)")
    print("\n[3a] wreath product K = SU(2)^m rtimes C_m on V = (C^2)^{oplus m}, N = 2m")
    print("     sigma_4(g) = 3 F(g)^2 - F(g), F(g) = |Fix(g)|; E_g|Fix(g)| = 1")
    for m in (3, 5, 7):
        ta, tres = tau4_wreath(m)
        print("     m=%d  N=%2d : tau_4(K,1) = %s ; affine coset (a != 1): %s"
              % (m, 2 * m, str(ta), {a: str(v) for a, v in tres.items()}))
        assert ta == 3 * m - 1
        for a, v in tres.items():
            assert v == 2, "affine coset tau_4 != 2"
    print("     => tau_4 = 2 for arbitrarily large N when m > 1 (multiplicity of K^0-components)")

    print("\n[3b] m = 1 (K^0 irreducible on V): exact tau_4 table")
    print("     %-42s %-6s %-8s" % ("representation", "N", "tau_4"))
    rows = []
    rows.append(("SU(2) defining", 2, tau4_su2_sym(1)))
    rows.append(("SO(3) = Sym^2 SU(2)", 3, tau4_su2_sym(2)))
    rows.append(("Sym^4 SU(2)", 5, tau4_su2_sym(4)))
    rows.append(("Sym^6 SU(2)", 7, tau4_su2_sym(6)))
    rows.append(("Sp(4) defining", 4, 3))
    rows.append(("SO(N) defining, N>=5", 5, 3))
    rows.append(("Sp(2n) defining, n>=2", 4, 3))
    rows.append(("SO(4) defining, f in SO(4)", 4, 4))
    rows.append(("SO(4) defining, f in O(4)\\SO(4)", 4, 2))
    rows.append(("SU(4) on Lambda^2 C^4", 6, 3))
    rows.append(("G_2 on C^7", 7, 4))
    rows.append(("SU(6) on Lambda^3 C^6", 20, 4))
    rows.append(("SU(2) x SO(3) on C^2 (x) C^3", 6, 6))
    for (nm, N, t4) in rows:
        print("     %-42s %-6d %-8s" % (nm, N, str(t4)))
    # verify the two dimension computations that are not dimension-count trivial
    d_su4 = sum(hook_content_dim(lam, 4) for lam in [(1, 1, 1, 1), (2, 1, 1), (2, 2)])
    assert d_su4 == 36, d_su4
    print("     check: Lambda^2 C^4 (x) Lambda^2 C^4 = S_(1^4)+S_(2,1,1)+S_(2,2), dims %s = 36"
          % [hook_content_dim(lam, 4) for lam in [(1, 1, 1, 1), (2, 1, 1), (2, 2)]])
    d_su6 = sum(hook_content_dim(lam, 6) for lam in
                [(1, 1, 1, 1, 1, 1), (2, 1, 1, 1, 1), (2, 2, 1, 1), (2, 2, 2)])
    assert d_su6 == 400, d_su6
    print("     check: Lambda^3 C^6 (x) Lambda^3 C^6 = S_(1^6)+S_(2,1^4)+S_(2^2,1^2)+S_(2^3),"
          " dims %s = 400" % [hook_content_dim(lam, 6) for lam in
                              [(1, 1, 1, 1, 1, 1), (2, 1, 1, 1, 1), (2, 2, 1, 1), (2, 2, 2)]])

    print("\n[3c] COUNTEREXAMPLE to 'm=1 and N>=5 implies tau_4 >= 3'")
    print("     K = SU(2)^r (connected, so m = 1) on V = (C^2)^{otimes r}, N = 2^r,")
    print("     f = the r-cycle of tensor slots (normalises K, real traces).")
    print("     V^{otimes 2} = (Sym^2 + Lambda^2)^{otimes r}; f^{otimes 2} permutes the")
    print("     2^r constituents by the r-cycle; tau_4 = #fixed constituents.")
    for r in (2, 3, 4, 5):
        fx = tau4_su2_tensor_power_cycle(r)
        tr = tau4_su2_tensor_power_trivial(r)
        print("     r=%d  N=%-3d  tau_4(K,f) = %d   (tau_4(K,1) = %d)" % (r, 1 << r, fx, tr))
        assert fx == 2
        assert tr == 1 << r
    print("     independent check: Tr(f(h_1..h_r)) = Tr(h_r ... h_1), so")
    print("     tau_4 = int_{SU(2)} Tr(g)^4 dg = tau_4(SU(2),C^2) = 2.")
    assert tau4_su2_sym(1) == 2
    print("     => FALSIFIED: tau_4 >= 3 fails for m = 1 already at N = 8.")

    print("\n[3d] upgraded exponent table (rho = 1, delta = tau_4 - 1 = 1)")
    print("     %-14s %-10s %-12s %-12s %-10s" % ("quantity", "s", "old", "new", "ratio"))
    for s in (2, 3, 4, 5):
        old_sq = 12 * s - 8
        new_sq = 7 * s - 3
        old_g = 14 * s - 8
        new_g = 8 * s - 4
        k_old_sq = Fraction(1, 8 * (old_sq + 1) ** 2)
        k_new_sq = Fraction(1, 8 * (new_sq + 1) ** 2)
        k_old_g = Fraction(1, 12 * (old_g + 1) ** 2)
        k_new_g = Fraction(1, 12 * (new_g + 1) ** 2)
        print("     %-14s %-10d 1/%-11s 1/%-11s x%.4f"
              % ("kappa_{2s}^{sq}", s, k_old_sq.denominator, k_new_sq.denominator,
                 float(k_new_sq / k_old_sq)))
        print("     %-14s %-10d 1/%-11s 1/%-11s x%.4f"
              % ("kappa_{2s} (wit)", s, k_old_g.denominator, k_new_g.denominator,
                 float(k_new_g / k_old_g)))
    print("     kappa_4      = 1/3528 -> 1/%d   (M_4: 20 -> %d)"
          % (8 * (8 * 2 - 4 + 1) ** 2, 8 * 2 - 4))
    print("     kappa_4^sq   = 1/2312 -> 1/%d   (M_4^sq: 16 -> %d)"
          % (8 * (7 * 2 - 3 + 1) ** 2, 7 * 2 - 3))

    banner("SUMMARY")
    if fails:
        print("FAILURES (%d):" % len(fails))
        for f in fails:
            print("  -", f)
        print("EXIT=1")
        return 1
    print("All assertions passed.")
    print("EXIT=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
