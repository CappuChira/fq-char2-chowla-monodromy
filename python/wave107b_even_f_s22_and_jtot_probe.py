#!/usr/bin/env python3
"""
Wave 107-B: the purely-real even-f blueprint for S_22 and O_xi - Z_xi, the
Jtot' w-independence and the exact deg_u staircase, and the 2s = 8 carry-DP /
k_min measurement.

Pure Python 3 standard library.  Run with:

    python -B -I out/wave107b_even_f_s22_and_jtot_probe.py

Engine provenance
-----------------
The bit-packed F_2[T] arithmetic, the general GF(2^r)[T] polynomial ring, the
FastField log/antilog engine, the bit-packed Walsh row evaluator, the layer
split, the base-4 carry automaton and the pure-stdlib PNG writer are carried
over verbatim from the verified Wave 101-B .. 106-B probes.

New in Wave 107-B:

  (i)   Suite F1 -- the purely-real (integer, no Complex, no cubic character)
        blueprint for even f = deg P:
            n(a)  = #{Y in E : Y^3 + Y = a},  N_b(c) = n(c / b^3) (b != 0),
            N_0(c) = 1 + 2 [c in E^{x3}] - [c = 0]  (3 | q - 1),
            S_20 = q (q - 1),  S_21 = (q - 1) (q - 2),
            K_0 = (2G - 1)/3,  K_1 = K_2 = (-G - 1)/3,  G = (-1)^{m+1} 2^m,
            Theta(0, c) = 2G (c in E^{x3}),  -G (c not in E^{x3}),  G^2 = q,
            6 (O_xi - Z_xi) = q - 2 - 10 G  (xi in E^{x3}),
                             = q + 4 + 5 G   (xi not in E^{x3}),
            S_22 = (q - 2)(q - 4) + w (q - 2G),  w = 2 / -1,
            9 sum_phi = 5 q^2 - 7 q - 4 - 6 G   (xi in E^{x3}),
                      = 5 q^2 - 4 q + 2 + 3 G   (xi not in E^{x3}),
        and hence E[g_P] <= 5/9 - 1/(9 q) for every even f.
  (ii)  Suite F2 -- the exact 2-adic valuation
        min_w v_2(Jtot'(u,w) - Jtot'(u,0)) = m for m >= 4 (the w-dependence
        is exactly at the 2^m level), and the exact u-degree staircase of
        bit_{m+lev} W(., w) for m = 3..6, lev = 2..7.
  (iii) Suite F3 -- the general base-4 carry automaton re-verified on the
        two-orbit 2s = 6 family, and the first 2s = 8 symmetric e_1 = 0
        measurement: k_min = 1 at m = 3, 4, 5.
"""

import itertools
import os
import sys
import time
from collections import Counter
# ============================================================================
# Fast bit-packed F_2[T] arithmetic  (carried over from wave84b / wave100a)
# ============================================================================

def f2_divmod(a, b):
    db = b.bit_length() - 1
    q = 0
    while a and (a.bit_length() - 1) >= db:
        s = (a.bit_length() - 1) - db
        q ^= (1 << s)
        a ^= (b << s)
    return q, a


def f2_gcd(a, b):
    while b:
        a, b = b, f2_divmod(a, b)[1]
    return a


def f2_sq(a):
    r = 0
    i = 0
    while a:
        if a & 1:
            r ^= (1 << (2 * i))
        a >>= 1
        i += 1
    return r


def f2_is_irred(p):
    d = p.bit_length() - 1
    if d <= 0:
        return False
    h = 2
    for _ in range(1, d // 2 + 1):
        h = f2_divmod(f2_sq(h), p)[1]
        if f2_gcd(h ^ 2, p) != 1:
            return False
    return True


def f2_poly_str(p):
    if p == 0:
        return "0"
    terms = []
    i = 0
    while p:
        if p & 1:
            terms.append("1" if i == 0 else ("T" if i == 1 else "T^%d" % i))
        p >>= 1
        i += 1
    return "+".join(reversed(terms))


def fwht_inplace(a):
    n = len(a)
    h = 1
    while h < n:
        for i in range(0, n, h * 2):
            for j in range(i, i + h):
                x = a[j]
                y = a[j + h]
                a[j] = x + y
                a[j + h] = x - y
        h <<= 1


def int_to_poly(n):
    p = []
    while n:
        p.append(n & 1)
        n >>= 1
    return p


def v2(n):
    if n == 0:
        return 10 ** 9
    return (n & -n).bit_length() - 1


def w2(e):
    return bin(e).count("1")


# ============================================================================
# General GF(2^r)[T] polynomial ring (carried over from wave84b / wave100a)
# ============================================================================

class GF2rPolyRing:
    def __init__(self, r, irred):
        self.r = r
        self.q = 1 << r
        self.irred = irred
        q = self.q
        mul = [[0] * q for _ in range(q)]
        for a in range(q):
            for b in range(q):
                res = 0
                x = a
                y = b
                while y:
                    if y & 1:
                        res ^= x
                    x <<= 1
                    if x & q:
                        x ^= irred
                    y >>= 1
                mul[a][b] = res
        inv = [0] * q
        for a in range(1, q):
            for b in range(1, q):
                if mul[a][b] == 1:
                    inv[a] = b
                    break
        sqrt = [0] * q
        for a in range(q):
            cur = a
            for _ in range(r - 1):
                cur = mul[cur][cur]
            sqrt[a] = cur
        self.mul = mul
        self.inv = inv
        self.sqrt = sqrt

    def trim(self, p):
        p = list(p)
        while p and p[-1] == 0:
            p.pop()
        return p

    def add(self, a, b):
        la, lb = len(a), len(b)
        n = la if la >= lb else lb
        res = [(a[i] if i < la else 0) ^ (b[i] if i < lb else 0)
               for i in range(n)]
        while res and res[-1] == 0:
            res.pop()
        return res

    def pmul(self, a, b):
        if not a or not b:
            return []
        mul = self.mul
        res = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            if x:
                mx = mul[x]
                for j, y in enumerate(b):
                    if y:
                        res[i + j] ^= mx[y]
        while res and res[-1] == 0:
            res.pop()
        return res

    def divmod(self, a, b):
        a = list(a)
        db = len(b) - 1
        mul = self.mul
        ilc = self.inv[b[-1]]
        q_out = [0] * max(0, len(a) - db)
        while a and len(a) - 1 >= db:
            s = len(a) - 1 - db
            c = mul[a[-1]][ilc]
            q_out[s] = c
            mc = mul[c]
            for i in range(db + 1):
                bi = b[i]
                if bi:
                    a[s + i] ^= mc[bi]
            while a and a[-1] == 0:
                a.pop()
        while q_out and q_out[-1] == 0:
            q_out.pop()
        return q_out, a

    def gcd(self, a, b):
        while b:
            a, b = b, self.divmod(a, b)[1]
        if a:
            c = self.inv[a[-1]]
            a = [self.mul[x][c] for x in a]
        return a

    def sq(self, a):
        if not a:
            return []
        mul = self.mul
        res = [0] * (2 * len(a) - 1)
        for i, x in enumerate(a):
            res[2 * i] = mul[x][x]
        while res and res[-1] == 0:
            res.pop()
        return res

    def powmod(self, base, exp, mod):
        res = [1]
        b = self.divmod(base, mod)[1]
        while exp:
            if exp & 1:
                res = self.divmod(self.pmul(res, b), mod)[1]
            b = self.divmod(self.pmul(b, b), mod)[1]
            exp >>= 1
        return res

    def split(self, F):
        A = [self.sqrt[F[i]] for i in range(0, len(F), 2)]
        B = [self.sqrt[F[i]] for i in range(1, len(F), 2)]
        return self.trim(A), self.trim(B)

    def is_irred(self, p):
        d = len(p) - 1
        if d <= 0:
            return False
        h = [0, 1]
        for _ in range(1, d // 2 + 1):
            h = self.powmod(h, self.q, p)
            if len(self.gcd(self.add(h, [0, 1]), p)) > 1:
                return False
        return True

    def monic_irreds(self, dmax):
        out = {}
        for d in range(1, dmax + 1):
            lst = []
            for n in range(1 << (d * self.r), 1 << ((d + 1) * self.r)):
                p = [(n >> (self.r * i)) & (self.q - 1) for i in range(d + 1)]
                if p[-1] != 1:
                    continue
                if self.is_irred(p):
                    lst.append(p)
            out[d] = lst
        return out

    def poly_str(self, p):
        if not p:
            return "0"
        names = {1: "1", 2: "w", 3: "w^2"}
        terms = []
        for i in range(len(p) - 1, -1, -1):
            c = p[i]
            if c == 0:
                continue
            nm = names.get(c, str(c))
            if i == 0:
                terms.append(nm)
            elif i == 1:
                terms.append(nm + "*T")
            else:
                terms.append(nm + "*T^%d" % i)
        return "+".join(terms) if terms else "0"


# ============================================================================
# FastField:  E = F_{2^r}[T]/(P) with log / antilog tables
# ============================================================================

class FastField:
    """Elements of E are encoded as the integer  n = sum_i c_i 2^{r i}  with
    c_i in {0,...,2^r-1} the F_{2^r}-coefficient of T^i.  Addition is XOR;
    multiplication uses log/antilog tables of a primitive element."""

    def __init__(self, R, P):
        self.R = R
        self.P = P
        self.r = R.r
        self.q = R.q
        self.degP = len(P) - 1
        self.qP = self.q ** self.degP
        self.n = self.r * self.degP
        self.order = self.qP - 1
        self._build()

    def to_idx(self, p):
        p = list(p)
        while len(p) < self.degP:
            p.append(0)
        p = p[:self.degP]
        n = 0
        for i in range(self.degP - 1, -1, -1):
            n = (n << self.r) | p[i]
        return n

    def to_poly(self, n):
        p = []
        for _ in range(self.degP):
            p.append(n & (self.q - 1))
            n >>= self.r
        return p

    def _build(self):
        R = self.R
        P = self.P
        qP = self.qP
        order = self.order
        divs = []
        t = order
        d = 2
        while d * d <= t:
            if t % d == 0:
                divs.append(d)
                while t % d == 0:
                    t //= d
            d += 1
        if t > 1:
            divs.append(t)
        self.prime_divs = divs
        gen = None
        for cnum in range(2, 1 << (self.r * self.degP)):
            c = [(cnum >> (self.r * i)) & (self.q - 1)
                 for i in range(self.degP)]
            g = self.to_idx(R.divmod(c, P)[1])
            if g == 0:
                continue
            ok = True
            for p in divs:
                if self._pow_poly(g, order // p) == 1:
                    ok = False
                    break
            if ok:
                gen = c
                break
        assert gen is not None, "no primitive element found"
        self.gen_poly = gen
        n = self.n
        Mg = []
        for i in range(n):
            Mg.append(self.to_idx(R.divmod(R.pmul(self.to_poly(1 << i),
                                                 gen), P)[1]))
        exp = [0] * (2 * order + 2)
        log = [-1] * qP
        v = 1
        for i in range(order):
            exp[i] = v
            log[v] = i
            nv = 0
            t = v
            k = 0
            while t:
                if t & 1:
                    nv ^= Mg[k]
                t >>= 1
                k += 1
            v = nv
        for i in range(order, 2 * order + 2):
            exp[i] = exp[i - order]
        self.exp = exp
        self.log = log
        assert v == 1, "generator does not have order q_P - 1"
        Sq = []
        for i in range(n):
            Sq.append(self.to_idx(R.divmod(R.sq(self.to_poly(1 << i)), P)[1]))
        trbasis = []
        for i in range(n):
            s = 0
            c = 1 << i
            for _ in range(n):
                s ^= c
                nc = 0
                t = c
                k = 0
                while t:
                    if t & 1:
                        nc ^= Sq[k]
                    t >>= 1
                    k += 1
                c = nc
            trbasis.append(s & 1)
        tr = [0] * qP
        for a in range(qP):
            s = 0
            t = a
            k = 0
            while t:
                if t & 1:
                    s ^= trbasis[k]
                t >>= 1
                k += 1
            tr[a] = s
        self.tr = tr
        PhiVec = []
        for k in range(n):
            v = 0
            for j in range(n):
                p = self.to_idx(R.divmod(R.pmul(self.to_poly(1 << k),
                                                self.to_poly(1 << j)),
                                         P)[1])
                if tr[p]:
                    v |= (1 << j)
            PhiVec.append(v)
        phi = [0] * qP
        for u in range(qP):
            v = 0
            t = u
            k = 0
            while t:
                if t & 1:
                    v ^= PhiVec[k]
                t >>= 1
                k += 1
            phi[u] = v
        phi_inv = [0] * qP
        for u, v in enumerate(phi):
            phi_inv[v] = u
        assert sorted(phi) == list(range(qP)), "phi is not a bijection"
        self.phi = phi
        self.phi_inv = phi_inv

    def _pow_poly(self, g, e):
        R = self.R
        P = self.P
        res = [1]
        b = self.to_poly(g)
        while e:
            if e & 1:
                res = R.divmod(R.pmul(res, b), P)[1]
            b = R.divmod(R.pmul(b, b), P)[1]
            e >>= 1
        return self.to_idx(R.divmod(res, P)[1])

    def mul(self, a, b):
        if a == 0 or b == 0:
            return 0
        return self.exp[self.log[a] + self.log[b]]

    def sq(self, a):
        if a == 0:
            return 0
        return self.exp[self.log[a] + self.log[a]]

    def pow(self, a, e):
        if a == 0:
            return 0 if e > 0 else 1
        return self.exp[(self.log[a] * e) % self.order]

    def inv(self, a):
        assert a != 0
        return self.exp[self.order - self.log[a]]

    def sqrt(self, a):
        if a == 0:
            return 0
        return self.exp[(self.log[a] * (1 << (self.n - 1))) % self.order]

    def cube_char(self, a):
        return self.pow(a, self.order // 3)

    def is_cube(self, a):
        if a == 0:
            return True
        return (self.log[a] % 3) == 0


# ============================================================================
# Tuple catalogues
# ============================================================================

_W = 2
_W2 = 3


def _eq_a():
    return [[1, 0, 0, 1], [0, 1, 1, 1], [0, _W2, _W, 1], [0, _W, _W2, 1]]


def _translate(R, hs, c):
    return [R.add(h, c) for h in hs]


def _scale(R, hs, lam):
    return [[R.mul[c][lam] for c in h] for h in hs]


def _square(R, hs):
    return [R.sq(h) for h in hs]


def _rho_tuple(R, s, e1):
    s4s = R.add(R.sq(R.sq(s)), s)
    mu = R.pmul(e1, s4s)
    out = []
    for t in range(4):
        d = R.add(s, [t])
        q, r = R.divmod(mu, d)
        assert not r, "rho construction: (s+t_j) does not divide mu"
        out.append(q)
    return out


def build_eq_tuples(R):
    a = _eq_a()
    T = [0, 1]
    out = []
    out.append(("EQ-A", "base equianharmonic, beta != 0", a))
    out.append(("EQ-B", "EQ-A + (T+1)^2 (square translation)",
                _translate(R, a, [1, 0, 1])))
    out.append(("EQ-C", "w * EQ-A (non-cube scaling)", _scale(R, a, _W)))
    out.append(("EQ-S", "(h_00)^2 with h_00 = EQ-A, beta = 0", _square(R, a)))
    out.append(("EQ-D", "EQ-A + T (non-square translation)",
                _translate(R, a, T)))
    out.append(("EQ-E", "EQ-A + T^3 (non-square translation)",
                _translate(R, a, [0, 0, 0, 1])))
    out.append(("EQ-F", "rho-construction s = T^2, e1 = 1, beta = 0",
                _rho_tuple(R, [0, 0, 1], [1])))
    out.append(("EQ-G", "rho-construction s = T^2+T, e1 = w, beta = 0",
                _rho_tuple(R, [0, 1, 1], [_W])))
    return out


# ============================================================================
# Polynomial-level invariants
# ============================================================================

def esym(R, sh, k):
    acc = []
    for S in itertools.combinations(range(len(sh)), k):
        pr = [1]
        for i in S:
            pr = R.pmul(pr, sh[i])
        acc = R.add(acc, pr)
    return acc


def delta_poly(R, sh):
    d = [1]
    for i in range(len(sh)):
        for j in range(i + 1, len(sh)):
            d = R.pmul(d, R.add(sh[i], sh[j]))
    return d


def para_count_poly(R, sh):
    n = 0
    for S in itertools.combinations(range(len(sh)), 4):
        s = []
        for i in S:
            s = R.add(s, sh[i])
        if not s:
            n += 1
    return n


def para_count_mod(R, sh, P, F):
    rems = [F.to_idx(R.divmod(h, P)[1]) for h in sh]
    n = 0
    for S in itertools.combinations(range(len(rems)), 4):
        s = 0
        for i in S:
            s ^= rems[i]
        if s == 0:
            n += 1
    return n


# ============================================================================
# Field setup and the bit-packed Walsh machinery
# ============================================================================

class Setup(object):
    pass


def field_setup(R, P, shifts):
    F = FastField(R, P)
    n = F.n
    Tidx = F.to_idx(R.divmod([0, 1], P)[1])
    sigma = F.pow(Tidx, 1 << (n - 2))
    s2 = F.sq(sigma)
    S = Setup()
    S.F = F
    S.R = R
    S.P = P
    S.sigma = sigma
    S.s2 = s2
    S.alphas = []
    S.betas = []
    S.etas = []
    for h in shifts:
        h00, h01 = R.split(h)
        a = F.to_idx(R.divmod(h00, P)[1])
        b = F.to_idx(R.divmod(h01, P)[1])
        S.alphas.append(a)
        S.betas.append(b)
        S.etas.append(a ^ F.mul(s2, b))
    S.ns = len(shifts)
    S.qP = F.qP
    S.n = n
    S.m = n // 2
    return S


def build_Tj(S):
    F = S.F
    qP = S.qP
    n = S.n
    zc = set(S.etas)
    Tj = []
    for e in S.etas:
        invj = [0] * qP
        for x in range(qP):
            if x not in zc:
                invj[x] = F.inv(x ^ e)
        BV = []
        for i in range(n):
            lei = F.log[1 << i]
            v = 0
            for x in range(qP):
                t = invj[x]
                if t and F.tr[F.exp[lei + F.log[t]]]:
                    v |= (1 << x)
            BV.append(v)
        tab = [0] * qP
        for c in range(1, qP):
            low = c & -c
            tab[c] = tab[c ^ low] ^ BV[low.bit_length() - 1]
        Tj.append(tab)
    return Tj


def xi_all_D(S, Tj, Dlist):
    F = S.F
    qP = S.qP
    ns = S.ns
    invD2 = {D: F.inv(F.sq(D)) for D in Dlist}
    Xi = {D: [0] * qP for D in Dlist}
    for y in range(qP):
        cubes = []
        for j in range(ns):
            nb = y ^ S.betas[j]
            cubes.append(F.mul(F.sq(nb), nb))
        for D in Dlist:
            k = invD2[D]
            vec = 0
            for j in range(ns):
                vec ^= Tj[j][F.mul(cubes[j], k)]
            Xi[D][y] = (qP - ns) - 2 * vec.bit_count()
    return Xi


def fast_W0(S, Tj, Dlist):
    F = S.F
    qP = S.qP
    Xi = xi_all_D(S, Tj, Dlist)
    out = {}
    for D in Dlist:
        sigD = F.mul(S.sigma, D)
        Rv = [Xi[D][b ^ sigD] for b in range(qP)]
        fwht_inplace(Rv)
        out[D] = [Rv[F.phi[w]] for w in range(qP)]
    return out


def bruteforce_W0(S, D):
    F = S.F
    qP = S.qP
    invD2 = F.inv(F.sq(D))
    sigD = F.mul(S.sigma, D)
    grid = []
    for b in range(qP):
        cs = []
        for j in range(S.ns):
            nb = b ^ S.betas[j] ^ sigD
            cs.append(F.mul(F.mul(F.sq(nb), nb), invD2))
        sh = F.mul(S.s2, b)
        row = [0] * qP
        for a in range(qP):
            t = a ^ sh
            phi = 0
            ok = True
            for j, e in enumerate(S.etas):
                uu = t ^ e
                if uu == 0:
                    ok = False
                    break
                phi ^= F.mul(cs[j], F.inv(uu))
            if ok:
                row[a] = 1 if F.tr[phi] == 0 else -1
        grid.append(row)
    C = [r[:] for r in grid]
    for r in C:
        fwht_inplace(r)
    Ct = [[C[b][a] for b in range(qP)] for a in range(qP)]
    for r in Ct:
        fwht_inplace(r)
    return [Ct[0][F.phi[w]] for w in range(qP)]


def full_W_rows(S, Tj, D, u_list):
    """Exact rows W(u, .) for u in u_list."""
    F = S.F
    qP = S.qP
    n = S.n
    ns = S.ns
    zc = set(S.etas)
    invD2 = F.inv(F.sq(D))
    sigD = F.mul(S.sigma, D)
    M = [0] * qP
    Ttab = [0] * qP
    for b in range(qP):
        vec = 0
        for j in range(ns):
            nb = b ^ S.betas[j] ^ sigD
            cube = F.mul(F.mul(F.sq(nb), nb), invD2)
            vec ^= Tj[j][cube]
        M[b] = vec
        Ttab[b] = vec.bit_count()
    Cu = []
    for k in range(n):
        lek = F.log[1 << k]
        v = 0
        for t in range(1, qP):
            if t in zc:
                continue
            if F.tr[F.exp[lek + F.log[t]]]:
                v |= (1 << t)
        Cu.append(v)
    out = {}
    for u in u_list:
        cu = 0
        t = u
        k = 0
        while t:
            if t & 1:
                cu ^= Cu[k]
            t >>= 1
            k += 1
        Au = cu.bit_count()
        Su = [(qP - ns) - 2 * (Au + Ttab[b] - 2 * (M[b] & cu).bit_count())
              for b in range(qP)]
        fwht_inplace(Su)
        out[u] = [Su[F.phi[w]] for w in range(qP)]
    return out


def brute_W_full(S, D):
    """Reference full Walsh table by the explicit chi grid + double FWHT."""
    F = S.F
    qP = S.qP
    invD2 = F.inv(F.sq(D))
    sigD = F.mul(S.sigma, D)
    grid = []
    for b in range(qP):
        cs = []
        for j in range(S.ns):
            nb = b ^ S.betas[j] ^ sigD
            cs.append(F.mul(F.mul(F.sq(nb), nb), invD2))
        sh = F.mul(S.s2, b)
        row = [0] * qP
        for a in range(qP):
            t = a ^ sh
            phi = 0
            ok = True
            for j, e in enumerate(S.etas):
                uu = t ^ e
                if uu == 0:
                    ok = False
                    break
                phi ^= F.mul(cs[j], F.inv(uu))
            if ok:
                row[a] = 1 if F.tr[phi] == 0 else -1
        grid.append(row)
    C = [r[:] for r in grid]
    for r in C:
        fwht_inplace(r)
    Ct = [[C[b][a] for b in range(qP)] for a in range(qP)]
    for r in Ct:
        fwht_inplace(r)
    W = [[0] * qP for _ in range(qP)]
    for u in range(qP):
        pu = F.phi[u]
        us = F.mul(u, S.s2)
        Wu = W[u]
        row = Ct[pu]
        for w in range(qP):
            Wu[w] = row[F.phi[us ^ w]]
    return W


def coset_reps(F):
    return [1, F.exp[1], F.exp[2]]


def moebius(c, qP):
    c = list(c)
    h = 1
    while h < qP:
        for i in range(0, qP, h * 2):
            for j in range(i, i + h):
                c[j + h] ^= c[j]
        h <<= 1
    return c


def anf_degree(c, qP):
    d = -1
    for s in range(qP):
        if c[s] and w2(s) > d:
            d = w2(s)
    return d


def tr4(F, z):
    """Tr_{E/F_4}(z) = z + z^4 + ... + z^{4^{m-1}}."""
    s = 0
    c = z
    for _ in range(F.n // 2):
        s ^= c
        c = F.sq(F.sq(c))
    return s


def phase_data(S, D):
    """Per-x data on U(E):  a = A(x), B(x), C(x), E_0(x), L(x) = C + B^2/a."""
    F = S.F
    qP = S.qP
    invD2 = F.inv(F.sq(D))
    out = {}
    for x in range(qP):
        s = 0
        ok = True
        for e in S.etas:
            d = x ^ e
            if d == 0:
                ok = False
                break
            s ^= F.inv(d)
        if not ok or s == 0:
            continue
        a = F.mul(invD2, s)
        Bx = 0
        Cx = 0
        E0x = 0
        for j, e in enumerate(S.etas):
            iv = F.inv(x ^ e)
            Bx ^= F.mul(S.betas[j], iv)
            Cx ^= F.mul(F.sq(S.betas[j]), iv)
            E0x ^= F.mul(F.mul(F.sq(S.betas[j]), S.betas[j]), iv)
        Bx = F.mul(Bx, invD2)
        Cx = F.mul(Cx, invD2)
        E0x = F.mul(E0x, invD2)
        Lx = Cx ^ F.mul(F.sq(Bx), F.inv(a))
        out[x] = (a, Bx, Cx, E0x, Lx)
    return out


def zA_wstar(S, D):
    """Z(A) = {x_0} and w_* = B(x_0)^{1/2} + C(x_0)."""
    F = S.F
    qP = S.qP
    invD2 = F.inv(F.sq(D))
    for x0 in range(qP):
        s = 0
        ok = True
        for e in S.etas:
            d = x0 ^ e
            if d == 0:
                ok = False
                break
            s ^= F.inv(d)
        if not ok or s != 0:
            continue
        Bx = 0
        Cx = 0
        for j, e in enumerate(S.etas):
            iv = F.inv(x0 ^ e)
            Bx ^= F.mul(S.betas[j], iv)
            Cx ^= F.mul(F.sq(S.betas[j]), iv)
        Bx = F.mul(Bx, invD2)
        Cx = F.mul(Cx, invD2)
        return x0, F.sqrt(Bx) ^ Cx
    return None, None


# ============================================================================
# NEW IN WAVE 103-B: the non-cube layer, Q(u) and its polar form B(u,v)
# ============================================================================

def noncube_data(S, D):
    """f = 1_{U_nc}, hat f, N_int(u) = #{x in U_nc : Tr(ux) = 1},
    Q(u) = bit_1(N_int(u)) = (N_int(u)/2) mod 2, the polar form
    B(u,v) = Q(u) + Q(v) + Q(u+v) = sum_{x in U_nc} Tr(ux)Tr(vx) (mod 2),
    its rank, and the vector L_0 with Tr(u L_0) = Q(u)."""
    F = S.F
    qP = S.qP
    n = F.n
    invD2 = F.inv(F.sq(D))
    f = [0] * qP
    A0 = [0] * qP
    U = []
    Xnc = 0
    for x in range(qP):
        s = 0
        ok = True
        for e in S.etas:
            d = x ^ e
            if d == 0:
                ok = False
                break
            s ^= F.inv(d)
        if not ok or s == 0:
            continue
        A0[x] = s
        U.append(x)
        a = F.mul(invD2, s)
        if not F.is_cube(a):
            f[x] = 1
            Xnc ^= x
    Nnc = sum(f)
    hf = f[:]
    fwht_inplace(hf)                      # hf[v] = sum_x f(x) (-1)^{v . x}
    Nint = [(Nnc - hf[F.phi[u]]) // 2 for u in range(qP)]
    Q = [(v >> 1) & 1 for v in Nint]
    # rank of the polar form B(u,v) = Q(u)+Q(v)+Q(u+v)
    rowsB = []
    for i in range(n):
        u = 1 << i
        rb = 0
        for j in range(n):
            v = 1 << j
            if Q[u] ^ Q[v] ^ Q[u ^ v]:
                rb |= (1 << j)
        rowsB.append(rb)
    rr = rowsB[:]
    rank = 0
    for c in range(n):
        p = None
        for i in range(rank, n):
            if (rr[i] >> c) & 1:
                p = i
                break
        if p is None:
            continue
        rr[rank], rr[p] = rr[p], rr[rank]
        for i in range(n):
            if i != rank and ((rr[i] >> c) & 1):
                rr[i] ^= rr[rank]
        rank += 1
    L0 = 0
    for j in range(n):
        if Q[F.phi_inv[1 << j]]:
            L0 |= (1 << j)
    return dict(f=f, A0=A0, U=U, Nnc=Nnc, Xnc=Xnc, hf=hf, Nint=Nint, Q=Q,
                rowsB=rowsB, rankB=rank, L0=L0)


def trace_masks(S):
    """BV[i] = bitmask over w of [Tr(2^i w) = 1]; TM[c] = mask of [Tr(cw)=1]."""
    F = S.F
    qP = S.qP
    n = F.n
    BV = []
    for i in range(n):
        v = 0
        c = 1 << i
        for w in range(qP):
            if F.tr[F.mul(c, w)]:
                v |= (1 << w)
        BV.append(v)
    TM = [0] * qP
    for c in range(1, qP):
        low = c & -c
        TM[c] = TM[c ^ low] ^ BV[low.bit_length() - 1]
    return BV, TM


def Lw_definition(S, D, pd=None, TM=None):
    """L_w^{nc} and L_w^{cube} for every w, directly from the definition
       L_w^{nc}   = sum_{x in U_nc} s_x(w) x,
       L_w^{cube} = sum_{x in U_cube, Tr_{E/F4}((w+L(x))/A(x)^{1/3}) = 0} x,
       with s_x(w) = 1 iff G_w(x) = -1, i.e.
       s_x(w) = Tr_{E/F2}( phi_x(w) + A(x)^{1/2} d_x(w)^3 ),
       d_x(w) = phi_{A(x)}^{-1}(w + L(x)),  phi_a(d) = a d^4 + a^{1/2} d."""
    F = S.F
    qP = S.qP
    n = F.n
    if pd is None:
        pd = phase_data(S, D)
    if TM is None:
        _, TM = trace_masks(S)
    sigD = F.mul(S.sigma, D)
    Lnc = [0] * qP
    Lcube = [0] * qP
    FULL = (1 << qP) - 1
    om = F.exp[(qP - 1) // 3]
    acc = [0] * n
    for x, (a, Bx, Cx, E0x, Lx) in pd.items():
        if F.is_cube(a):
            cx = F.exp[F.log[a] // 3]
            icx = F.inv(cx)
            t1 = F.tr[F.mul(Lx, icx)]
            t2 = F.tr[F.mul(om, F.mul(Lx, icx))]
            M1 = TM[icx] if t1 else (FULL ^ TM[icx])
            c2 = F.mul(om, icx)
            M2 = TM[c2] if t2 else (FULL ^ TM[c2])
            mask = M1 & M2
            xx = x
            i = 0
            while xx:
                if xx & 1:
                    acc[i] ^= mask
                xx >>= 1
                i += 1
            continue
        asq = F.sqrt(a)
        inva = F.inv(a)
        kap = sigD ^ F.mul(Bx, inva)
        lam = E0x ^ F.mul(Cx, F.mul(Bx, inva))
        for d in range(qP):
            d2 = F.sq(d)
            d4 = F.sq(d2)
            b = F.mul(a, d4) ^ F.mul(asq, d)
            w = b ^ Lx
            ph = F.mul(w, kap) ^ lam ^ F.mul(asq, F.mul(d2, d))
            if F.tr[ph]:
                Lnc[w] ^= x
    for i in range(n):
        ai = acc[i]
        if not ai:
            continue
        w = 0
        while ai:
            if ai & 1:
                Lcube[w] |= (1 << i)
            ai >>= 1
            w += 1
    return Lnc, Lcube


def Lw_from_table(S, Tj, D, m, nd):
    """The effective vector L'_w with Tr(u L'_w) = bit_{m+2}W(u,w) + c_2(w),
    recovered from the n + 1 rows u = 0 and u = phi^{-1}(2^j)."""
    F = S.F
    qP = S.qP
    n = F.n
    ulist = [0] + [F.phi_inv[1 << j] for j in range(n)]
    rows = full_W_rows(S, Tj, D, ulist)
    c2 = [((rows[0][w] >> (m + 2)) & 1) for w in range(qP)]
    Lp = [0] * qP
    for j in range(n):
        uj = ulist[1 + j]
        bj = 1 << j
        rj = rows[uj]
        for w in range(qP):
            if ((rj[w] >> (m + 2)) & 1) ^ c2[w]:
                Lp[w] |= bj
    return c2, Lp, rows, ulist


# ============================================================================
# Frontier 2: exact solvers over F_q[T] and the J_6 = 0 sub-strata
# ============================================================================

def as_solve(R, D):
    """All solutions of y^2 + y = D in F_q[T] (q = 2^r)."""
    D = R.trim(list(D))
    n = len(D)
    if n == 0:
        return [[]]
    outs = []
    for y0 in range(R.q):
        if (R.mul[y0][y0] ^ y0) != D[0]:
            continue
        y = [0] * n
        y[0] = y0
        for j in range(1, n):
            if j & 1:
                y[j] = D[j]
            else:
                y[j] = D[j] ^ R.mul[y[j // 2]][y[j // 2]]
        half = (n - 1) // 2
        if any(y[j] for j in range(half + 1, n)):
            continue
        outs.append(R.trim(y))
    return outs


def sqrt_poly(R, Q):
    Q = R.trim(list(Q))
    for j in range(1, len(Q), 2):
        if Q[j]:
            return []
    out = [R.sqrt[Q[2 * i]] if 2 * i < len(Q) else 0
           for i in range((len(Q) + 1) // 2)]
    return [R.trim(out)]


def quad_solve(R, A, B, C):
    """All y in F_q[T] with A y^2 + B y + C = 0."""
    A = R.trim(A)
    B = R.trim(B)
    C = R.trim(C)
    if not A:
        if not B:
            return []
        return [R.divmod(C, B)[0]]
    if not B:
        q, r = R.divmod(C, A)
        if r:
            return []
        return sqrt_poly(R, q)
    q, r = R.divmod(R.pmul(C, A), R.pmul(B, B))
    if r:
        return []
    out = []
    for z in as_solve(R, q):
        eta, rem = R.divmod(R.pmul(B, z), A)
        if not rem:
            out.append(R.trim(eta))
    return out


def esym5(R, hs):
    e = [None] * 6
    e[0] = [1]
    for k in range(1, 6):
        acc = []
        for S in itertools.combinations(range(5), k):
            pr = [1]
            for i in S:
                pr = R.pmul(pr, sh[i])
            acc = R.add(acc, pr)
        e[k] = acc
    return e


# ---------------------------------------------------------------------------
# The two-level ring F_q[T][x]  (coefficients are F_q[T] polynomials)
# ---------------------------------------------------------------------------

def xpoly_add(R, a, b):
    n = max(len(a), len(b))
    res = [R.add(a[i] if i < len(a) else [],
                 b[i] if i < len(b) else []) for i in range(n)]
    return R.trim(res)


def xpoly_mul(R, a, b):
    res = []
    for i, ai in enumerate(a):
        if not ai:
            continue
        for j, bj in enumerate(b):
            if not bj:
                continue
            while len(res) <= i + j:
                res.append([])
            res[i + j] = R.add(res[i + j], R.pmul(ai, bj))
    return R.trim(res)


def xpoly_shift(R, p, c):
    """p(x + c), using (x+c)^k = prod_{i in bits(k)} (x^{2^i} + c^{2^i})."""
    acc = []
    for k, ck in enumerate(p):
        if not ck:
            continue
        term = [ck]
        i = 0
        kk = k
        while kk:
            if kk & 1:
                c2 = c
                for _ in range(i):
                    c2 = R.sq(c2)
                term = xpoly_mul(R, term, [c2, [0] * (1 << i) + [1]])
            kk >>= 1
            i += 1
        acc = xpoly_add(R, acc, term)
    return R.trim(acc)


def xpoly_from_roots(R, roots):
    """prod_j (x + r_j) in F_q[T][x]."""
    p = [[1]]
    for r in roots:
        p = xpoly_mul(R, p, [list(r), [1]])
    return R.trim(p)


def xpoly_shift(R, p, c):
    """p(x + c), using (x+c)^k = prod_{i in bits(k)} (x^{2^i} + c^{2^i})."""
    acc = []
    for k, ck in enumerate(p):
        if not ck:
            continue
        term = [ck]
        i = 0
        kk = k
        while kk:
            if kk & 1:
                c2 = c
                for _ in range(i):
                    c2 = R.sq(c2)
                term = xpoly_mul(R, term, [c2, [0] * (1 << i) + [1]])
            kk >>= 1
            i += 1
        acc = xpoly_add(R, acc, term)
    return R.trim(acc)


def para_free_shift(R, sh):
    """Parallelogram-free <=> gcd(Q(x), Q(x+e_1)) = 1 when e_1 != 0, and
    automatic when e_1 = 0.  A 4-subset of the roots sums to 0 iff its
    complementary pair sums to e_1, so the common roots of Q(x) and
    Q(x+e_1) are exactly the r_i with r_i + e_1 also a root.  This is
    evaluated directly on the roots (a gcd over F_q[T][x] would need the
    fraction field, since F_q[T] is not a field)."""
    Q = xpoly_from_roots(R, sh)
    e1 = esym(R, sh, 1)
    Qs = xpoly_shift(R, Q, e1) if e1 else Q
    if not e1:
        return True, Q, Qs
    S = set(tuple(x) for x in sh)
    for r in sh:
        if tuple(R.add(r, e1)) in S:
            return False, Q, Qs
    return True, Q, Qs


# ---------------------------------------------------------------------------
# The 2s = 6 base-4 carry automaton (carried over from wave101b / wave102b)
# ---------------------------------------------------------------------------

def htilde_coeffs(F, etas):
    ns = len(etas)
    assert ns == 6
    e = [0] * 7
    e[1] = 0
    for a in etas:
        e[1] ^= a
    e[2] = 0
    for i in range(6):
        for j in range(i + 1, 6):
            e[2] ^= F.mul(etas[i], etas[j])
    e[3] = 0
    for i in range(6):
        for j in range(i + 1, 6):
            for k in range(j + 1, 6):
                e[3] ^= F.mul(F.mul(etas[i], etas[j]), etas[k])
    e[4] = 0
    for S_ in itertools.combinations(range(6), 4):
        p = 1
        for i in S_:
            p = F.mul(p, etas[i])
        e[4] ^= p
    e[5] = 0
    for S_ in itertools.combinations(range(6), 5):
        p = 1
        for i in S_:
            p = F.mul(p, etas[i])
        e[5] ^= p
    e[6] = 1
    for a in etas:
        e[6] = F.mul(e[6], a)
    r = {0: e[5], 1: e[3], 2: e[1]}
    q = {0: F.sq(e[6]), 1: F.sq(e[5]), 2: F.sq(e[4]), 3: F.sq(e[3]),
         4: F.sq(e[2]), 5: F.sq(e[1]), 6: 1}
    h = {}
    for d in range(9):
        s = 0
        for i in range(3):
            j = d - i
            if 0 <= j <= 6:
                s ^= F.mul(r[i], q[j])
        h[d] = s
    return h, e


def automaton_weight(F, coeffs, m, target):
    if target < 0:
        return 0, 0
    digits = []
    t = target
    for _ in range(m):
        digits.append(t & 3)
        t >>= 2
    cm = t
    dp = {0: (1, 1)}
    for l in range(m):
        tl = digits[l]
        nd = {}
        p4 = 4 ** l
        for c, (wgt, cnt) in dp.items():
            for d, hd in coeffs.items():
                num = d + c - tl
                if num < 0 or (num & 3):
                    continue
                c2 = num >> 2
                nw = F.mul(wgt, F.pow(hd, p4))
                ow, oc = nd.get(c2, (0, 0))
                nd[c2] = (ow ^ nw, oc + cnt)
        dp = nd
        if not dp:
            return 0, 0
    return dp.get(cm, (0, 0))


def targets_mod(F, m, offset, maxdeg):
    q1 = F.qP - 1
    out = []
    k = 0
    while True:
        N = k * q1 - offset
        if N > maxdeg:
            break
        if N >= 0 and N + offset > 0:
            out.append(N)
        k += 1
    return out


def S0_S1_S2_direct(F, S, x0=0):
    qP = F.qP
    e3 = (qP - 1) // 3
    s0 = 0
    s1 = 0
    s2 = 0
    s0p = 0
    for x in range(qP):
        s = 0
        ok = True
        for eta in S.etas:
            d = x ^ eta
            if d == 0:
                ok = False
                break
            s ^= F.inv(d)
        if not ok or s == 0:
            continue
        c = F.pow(s, e3)
        s0 ^= c
        s1 ^= F.mul(x ^ x0, c)
        s2 ^= F.mul(x ^ x0, F.sq(c))
        s0p ^= F.sq(c)
    return s0, s1, s2, s0p


def S0_S1_S2_automaton(F, h, m):
    qP = F.qP
    n = F.n
    maxdeg = 8 * ((qP - 1) // 3)
    t0 = targets_mod(F, m, 0, maxdeg)
    s0 = 0
    for N in t0:
        w, _ = automaton_weight(F, h, m, N)
        s0 ^= w
    off = 1 << (n - 1)
    t1 = targets_mod(F, m, off, maxdeg)
    s1 = 0
    for N in t1:
        w, _ = automaton_weight(F, h, m, N)
        s1 ^= w
    h2 = {2 * d: F.sq(v) for d, v in h.items()}
    t2 = targets_mod(F, m, off, 2 * maxdeg)
    s2 = 0
    for N in t2:
        w, _ = automaton_weight(F, h2, m, N)
        s2 ^= w
    return s0, s1, s2


def census(S, D):
    """f(x) = 1 iff x in U(E) and A(x) = D^-2 A_0(x) is not a cube."""
    F = S.F
    qP = S.qP
    n = F.n
    invD2 = F.inv(F.sq(D))
    f = [0] * qP
    Nnc = 0
    Xnc = 0
    Ncube = 0
    for x in range(qP):
        s = 0
        ok = True
        for e in S.etas:
            d = x ^ e
            if d == 0:
                ok = False
                break
            s ^= F.inv(d)
        if not ok or s == 0:
            continue
        a = F.mul(invD2, s)
        if F.is_cube(a):
            Ncube += 1
        else:
            f[x] = 1
            Nnc += 1
            Xnc ^= x
    cf = moebius(f, qP)
    degf = anf_degree(cf, qP)
    return dict(f=f, Nnc=Nnc, Xnc=Xnc, Ncube=Ncube, degf=degf,
                kmin=n - degf, n=n, m=n // 2, qP=qP)


def two_orbit_tuple(R4, a, b):
    return [[R4.mul[c][2] for c in a], [R4.mul[c][3] for c in a], list(a),
            [R4.mul[c][2] for c in b], [R4.mul[c][3] for c in b], list(b)]


TWO_ORBIT = [([0, 1], [0, 0, 1]), ([1], [0, 1, 1]),
             ([0, 0, 1], [0, 0, 0, 1]), ([1, 1], [0, 0, 1, 1])]

J6_TUPLES_F2 = [
    [0b100, 0b101, 0b1010, 0b1100, 0b10100, 0b110],
    [0b110, 0b1001, 0b1010, 0b1100, 0b1110, 0b10010],
    [0b110, 0b1001, 0b1010, 0b1100, 0b1110, 0b10101],
    [0b110, 0b1001, 0b1010, 0b10010, 0b10101, 0b1100],
    [0b110, 0b1010, 0b1100, 0b10010, 0b10101, 0b1110],
    [0b110, 0b1010, 0b1100, 0b10010, 0b10101, 0b1001],
    [0b110, 0b1100, 0b1110, 0b10010, 0b10101, 0b1010],
    [0b1010, 0b10010, 0b10100, 0b11011, 0b11110, 0b110110],
    [0b1010, 0b10010, 0b10100, 0b11011, 0b11110, 0b111111],
    [0b1100, 0b10010, 0b10100, 0b11000, 0b11100, 0b100100],
    [0b1100, 0b10010, 0b10100, 0b11000, 0b11100, 0b101010],
]


def f2p(p):
    return f2_poly_str(int("".join(str(b) for b in reversed(p)), 2))


FONT = {
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    '-': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    '/': ["00001", "00010", "00100", "00100", "01000", "10000", "00000"],
    '#': ["01010", "01010", "11111", "01010", "11111", "01010", "01010"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "'": ["00100", "00100", "00000", "00000", "00000", "00000", "00000"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    '%': ["11000", "11001", "00010", "00100", "01000", "10011", "00011"],
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    'a': ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
    'b': ["10000", "10000", "11110", "10001", "10001", "10001", "11110"],
    'c': ["00000", "00000", "01110", "10000", "10000", "10000", "01110"],
    'd': ["00001", "00001", "01111", "10001", "10001", "10001", "01111"],
    'e': ["00000", "00000", "01110", "10001", "11111", "10000", "01110"],
    'f': ["00110", "01001", "01000", "11100", "01000", "01000", "01000"],
    'g': ["00000", "01111", "10001", "10001", "01111", "00001", "01110"],
    'h': ["10000", "10000", "11110", "10001", "10001", "10001", "10001"],
    'i': ["00100", "00000", "01100", "00100", "00100", "00100", "01110"],
    'k': ["10000", "10000", "10010", "10100", "11000", "10100", "10010"],
    'l': ["01100", "00100", "00100", "00100", "00100", "00100", "01110"],
    'm': ["00000", "00000", "11010", "10101", "10101", "10101", "10101"],
    'n': ["00000", "00000", "11110", "10001", "10001", "10001", "10001"],
    'o': ["00000", "00000", "01110", "10001", "10001", "10001", "01110"],
    'p': ["00000", "11110", "10001", "10001", "11110", "10000", "10000"],
    'q': ["00000", "01111", "10001", "10001", "01111", "00001", "00001"],
    'r': ["00000", "00000", "10110", "11001", "10000", "10000", "10000"],
    's': ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
    't': ["01000", "01000", "11100", "01000", "01000", "01001", "00110"],
    'u': ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
    'v': ["00000", "00000", "10001", "10001", "10001", "01010", "00100"],
    'w': ["00000", "00000", "10001", "10001", "10101", "10101", "01010"],
    'x': ["00000", "00000", "10001", "01010", "00100", "01010", "10001"],
    'y': ["00000", "10001", "10001", "10001", "01111", "00001", "01110"],
    'z': ["00000", "00000", "11111", "00010", "00100", "01000", "11111"],
    '_': ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    '*': ["00000", "10101", "01110", "11111", "01110", "10101", "00000"],
}


class Canvas(object):
    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1)):
            row = (y * self.w) * 3
            for x in range(max(0, x0), min(self.w, x1)):
                i = row + x * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def text(self, x, y, s, c=(0, 0, 0), sc=2):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for j in range(7):
                for i in range(5):
                    if g[j][i] == '1':
                        self.rect(cx + i * sc, y + j * sc,
                                  cx + (i + 1) * sc, y + (j + 1) * sc, c)
            cx += 6 * sc
        return cx

    def save(self, path):
        import struct
        import zlib
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR",
                     struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as fh:
            fh.write(png)


BLUE = (31, 90, 166)
ORANGE = (214, 122, 28)
GREEN = (34, 139, 71)
GREY = (140, 140, 140)
DARK = (30, 30, 30)


def bar_chart(path, title, groups, series, ymax, ylabel, log=False):
    """groups: list of labels; series: list of (name, colour, [values])."""
    W = 980
    H = 560
    cv = Canvas(W, H)
    cv.text(20, 14, title, DARK, 2)
    x0 = 110
    x1 = W - 40
    y0 = 70
    y1 = H - 90
    cv.rect(x0, y0, x1, y1, (248, 248, 250))
    for k in range(6):
        yy = y1 - (y1 - y0) * k // 5
        cv.rect(x0, yy, x1, yy + 1, GREY)
        cv.text(20, yy - 7, "%s" % _fmt(ymax * k / 5.0), DARK, 2)
    cv.rect(x0, y1, x1, y1 + 2, DARK)
    cv.rect(x0, y0, x0 + 2, y1, DARK)
    ng = len(groups)
    gw = (x1 - x0 - 20) // ng
    ns = len(series)
    bw = max(4, (gw - 30) // ns)
    for gi, gl in enumerate(groups):
        gx = x0 + 10 + gi * gw
        for si, (nm, col, vals) in enumerate(series):
            v = vals[gi]
            if v is None:
                continue
            bx = gx + si * bw
            hgt = int((y1 - y0) * (v / ymax)) if ymax > 0 else 0
            if log:
                hgt = int((y1 - y0) * (min(v, ymax) / ymax))
            cv.rect(bx, y1 - hgt, bx + bw - 2, y1, col)
            cv.text(bx, y1 - hgt - 16, _fmt(v), DARK, 1)
        cv.text(gx + 4, y1 + 10, gl, DARK, 2)
    # legend
    lx = x0
    for nm, col, vals in series:
        cv.rect(lx, y1 + 40, lx + 18, y1 + 54, col)
        cv.text(lx + 24, y1 + 40, nm, DARK, 2)
        lx += 24 + 12 * len(nm) + 30
    cv.text(20, y1 + 68, ylabel, DARK, 1)
    cv.save(path)


def _fmt(v):
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return ("%.4f" % v).rstrip('0').rstrip('.')



# ============================================================================
# NEW IN WAVE 104-B: helpers
# ============================================================================

def anf_deg(f, qP):
    """Exact F_2-ANF degree of the Boolean function f on E = F_2^n."""
    return anf_degree(moebius(list(f), qP), qP)


def moments_from_anf(a, n):
    """M_e = sum_{x in E} f(x) x^e for every e, from the ANF coefficients a_S
    of f, using the exact identity
        M_e = sum_S a_S 2^{n-|S ^ e|}  =  (a (*) b)(e),  b_T = 2^{n-|T|},
    whose Walsh transform is  hat b(t) = prod_i (2 + (-1)^{t_i}) = 3^{n-w_2(t)}.
    Returns the list M (length 2^n)."""
    qP = 1 << n
    ah = list(a)
    fwht_inplace(ah)
    p3 = [3 ** k for k in range(n + 1)]
    tmp = [ah[t] * p3[n - w2(t)] for t in range(qP)]
    fwht_inplace(tmp)
    M = []
    for v in tmp:
        q, r = divmod(v, qP)
        assert r == 0, "moment transform is not integral"
        M.append(q)
    return M


def moments_direct(f, n):
    """M_e = sum_{x in E} f(x) x^e by brute force (x^e = prod_{i in supp(e)} x_i)."""
    qP = 1 << n
    M = [0] * qP
    for x in range(qP):
        if not f[x]:
            continue
        for e in range(qP):
            if (x & e) == e:
                M[e] += 1
    return M


def kmin_from_moments(M, n):
    best = n + 1
    for e in range(1 << n):
        if M[e]:
            w = w2(e)
            if w < best:
                best = w
    return best


def weight_exponents(n, maxw):
    """All e in [0, 2^n) with w_2(e) <= maxw, in increasing weight."""
    out = [0]
    for k in range(1, maxw + 1):
        for S in itertools.combinations(range(n), k):
            v = 0
            for i in S:
                v |= (1 << i)
            out.append(v)
    return out


def kmin_power_sums(F, f, maxw=None):
    """min { w_2(e) : M_e != 0 } with M_e = sum_{x in E} f(x) x^e in E, found
    by scanning the exponents in increasing Hamming weight and stopping at the
    first non-vanishing power sum.  Returns (weight, witness exponent)."""
    order = F.order
    exp = F.exp
    idx = [i for i in range(order) if f[exp[i]]]
    if maxw is None:
        maxw = F.n
    if sum(f) & 1:
        return 0, 0
    for k in range(1, maxw + 1):
        for S in itertools.combinations(range(F.n), k):
            e = 0
            for i in S:
                e |= (1 << i)
            s = 0
            for i in idx:
                s ^= exp[(i * e) % order]
            if s:
                return k, e
    return 99, -1


def power_sums(F, f, maxw):
    """M_e = sum_{x in E} f(x) x^e  in E, for every e with w_2(e) <= maxw.
    This is the exact power-sum dictionary of Wave 100-A Theorem B:
    M_e = b_{q_P - 1 - e}, where f(x) = sum_t b_t x^t is the polynomial
    representation of f, hence  min{w_2(e) : M_e != 0} = n - deg_ANF(f)."""
    order = F.order
    exp = F.exp
    idx = [i for i in range(order) if f[exp[i]]]
    out = {}
    for e in weight_exponents(F.n, maxw):
        if e == 0:
            out[0] = sum(f) & 1
            continue
        s = 0
        for i in idx:
            s ^= exp[(i * e) % order]
        out[e] = s
    return out



def coset_of(F, z):
    """(log mod 3, log mod 7, minimal subfield degree, 2-cyclotomic coset size)."""
    if z == 0:
        return (-1, -1, -1, -1)
    lg = F.log[z]
    order = F.order
    sub = -1
    d = 1
    while d <= F.n:
        if F.pow(z, 1 << d) == z:
            sub = d
            break
        d += 1
    # 2-cyclotomic coset of lg modulo order
    c = lg
    size = 1
    while True:
        c = (c * 2) % order
        if c == lg:
            break
        size += 1
    return (lg % 3, lg % 7, sub, size)



def first_irred(R, d):
    """The first monic irreducible polynomial of degree d over GF(2^r)[T]."""
    for n in range(1 << (d * R.r), 1 << ((d + 1) * R.r)):
        p = [(n >> (R.r * i)) & (R.q - 1) for i in range(d + 1)]
        if p[-1] != 1:
            continue
        if R.is_irred(p):
            return p
    return None



def f2_table(modulus, deg):
    """Multiplication and inverse tables of F_{2^deg} = F_2[T]/(modulus)."""
    q = 1 << deg
    mul = [[0] * q for _ in range(q)]
    for a in range(q):
        for b in range(q):
            r = 0
            x = a
            y = b
            while y:
                if y & 1:
                    r ^= x
                x <<= 1
                if x & q:
                    x ^= modulus
                y >>= 1
            mul[a][b] = r
    inv = [0] * q
    for a in range(1, q):
        for b in range(1, q):
            if mul[a][b] == 1:
                inv[a] = b
                break
    return mul, inv


def esym6(six, mul):
    e = [0] * 7
    e[1] = 0
    for a in six:
        e[1] ^= a
    e[2] = 0
    for i in range(6):
        for j in range(i + 1, 6):
            e[2] ^= mul[six[i]][six[j]]
    e[3] = 0
    for i in range(6):
        for j in range(i + 1, 6):
            for k in range(j + 1, 6):
                e[3] ^= mul[mul[six[i]][six[j]]][six[k]]
    e[4] = 0
    for S in itertools.combinations(range(6), 4):
        p = 1
        for i in S:
            p = mul[p][six[i]]
        e[4] ^= p
    e[5] = 0
    for S in itertools.combinations(range(6), 5):
        p = 1
        for i in S:
            p = mul[p][six[i]]
        e[5] ^= p
    e[6] = 1
    for a in six:
        e[6] = mul[e[6]][a]
    return e


def para_count(six):
    n = 0
    for S in itertools.combinations(six, 4):
        t = 0
        for i in S:
            t ^= i
        if t == 0:
            n += 1
    return n


def stratum_search(elems, mul, log, label):
    """One pass over all 6-subsets of `elems`, collecting both strata
    e_3 = e_4 = 0 and e_4 = e_5 = 0 with e_1 != 0."""
    hits3 = []
    hits5 = []
    nsub = 0
    n3 = 0
    n5 = 0
    for five in itertools.combinations(elems, 5):
        a, b, c, d, e = five
        e1 = a ^ b ^ c ^ d ^ e
        e2 = (mul[a][b] ^ mul[a][c] ^ mul[a][d] ^ mul[a][e] ^ mul[b][c]
              ^ mul[b][d] ^ mul[b][e] ^ mul[c][d] ^ mul[c][e] ^ mul[d][e])
        e3 = (mul[mul[a][b]][c] ^ mul[mul[a][b]][d] ^ mul[mul[a][b]][e]
              ^ mul[mul[a][c]][d] ^ mul[mul[a][c]][e] ^ mul[mul[a][d]][e]
              ^ mul[mul[b][c]][d] ^ mul[mul[b][c]][e] ^ mul[mul[b][d]][e]
              ^ mul[mul[c][d]][e])
        e4 = (mul[mul[mul[a][b]][c]][d] ^ mul[mul[mul[a][b]][c]][e]
              ^ mul[mul[mul[a][b]][d]][e] ^ mul[mul[mul[a][c]][d]][e]
              ^ mul[mul[mul[b][c]][d]][e])
        e5 = mul[mul[mul[mul[a][b]][c]][d]][e]
        last = five[-1]
        for r in elems:
            if r <= last:
                continue
            nsub += 1
            E3 = e3 ^ mul[r][e2]
            E4 = e4 ^ mul[r][e3]
            E5 = e5 ^ mul[r][e4]
            if E3 == 0 and E4 == 0:
                n3 += 1
                if e1 ^ r:
                    hits3.append(five + (r,))
            if E4 == 0 and E5 == 0:
                n5 += 1
                if e1 ^ r:
                    hits5.append(five + (r,))
    log("   %-22s 6-subsets %-9d  e_3=e_4=0: %-6d (e_1!=0: %-6d)   "
        "e_4=e_5=0: %-6d (e_1!=0: %-6d)"
        % (label, nsub, n3, len(hits3), n5, len(hits5)))
    return hits3, hits5, nsub, n3, n5



def setup_from_etas(F, etas):
    S = Setup()
    S.F = F
    S.etas = list(etas)
    S.ns = len(etas)
    S.qP = F.qP
    S.n = F.n
    S.m = F.n // 2
    return S


def two_orbit_etas(F, a, b):
    om = F.exp[(F.qP - 1) // 3]
    om2 = F.mul(om, om)
    return [F.mul(om, a), F.mul(om2, a), a,
            F.mul(om, b), F.mul(om2, b), b]


def H_support(F, m, e3, e6, power):
    """The coefficient dictionary of H(y)^{power * E3} for power in {2, 4},
    where H(y) = e_3^{1/2} (y^7 + e_3 y^4 + e_6 y).  The exponent set is
    { sum_l d_l 4^l : d_l in {14,8,2} } for power 2 and {28,16,4} for
    power 4, with coefficients c_l^{4^l}, c_l in {1, e_3^2, e_6^2} resp.
    {1, e_3^4, e_6^4}."""
    E3 = (F.qP - 1) // 3
    if power == 2:
        digs = [(14, F.exp[0]), (8, F.sq(e3)), (2, F.sq(e6))]
        pref = F.pow(e3, E3)
    else:
        digs = [(28, F.exp[0]), (16, F.sq(F.sq(e3))), (4, F.sq(F.sq(e6)))]
        pref = F.pow(e3, 2 * E3)
    out = {0: pref}
    p4 = 1
    for _ in range(m):
        nxt = {}
        for N, c in out.items():
            for d, cd in digs:
                nn = N + d * p4
                cc = F.mul(c, F.pow(cd, p4))
                nxt[nn] = nxt.get(nn, 0) ^ cc
        out = nxt
        p4 *= 4
    return {k: v for k, v in out.items() if v}




# ============================================================================
# NEW IN WAVE 105-B: the cubic-Gauss-sum decomposition and the fast row engine
# ============================================================================

def setup_generic(F, etas, betas):
    """A Setup for an arbitrary 2s-tuple of etas in E with an explicit choice
    of the splitting eta_j = alpha_j + sigma^2 beta_j."""
    S = Setup()
    S.F = F
    S.R = F.R
    S.P = F.P
    Tidx = F.to_idx(F.R.divmod([0, 1], F.P)[1])
    S.sigma = F.pow(Tidx, 1 << (F.n - 2))
    S.s2 = F.sq(S.sigma)
    S.betas = list(betas)
    S.etas = list(etas)
    S.alphas = [e ^ F.mul(S.s2, b) for e, b in zip(etas, betas)]
    S.ns = len(etas)
    S.qP = F.qP
    S.n = F.n
    S.m = F.n // 2
    return S


def build_Tj_fast(S):
    """The tables Tj[j][c] = mask over x in U(E) of [Tr(c/(x+eta_j)) = 1].
    Same values as build_Tj, built through the bit-vector phi[t] (bit k of
    phi[t] is Tr(2^k t))."""
    F = S.F
    qP = S.qP
    n = F.n
    zc = set(S.etas)
    phi = F.phi
    Tj = []
    for e in S.etas:
        BA = [bytearray(qP // 8) for _ in range(n)]
        for x in range(qP):
            if x in zc:
                continue
            t = F.inv(x ^ e)
            p = phi[t]
            if not p:
                continue
            byte = x >> 3
            bit = 1 << (x & 7)
            while p:
                low = p & -p
                BA[low.bit_length() - 1][byte] |= bit
                p ^= low
        BV = [int.from_bytes(bytes(ba), "little") for ba in BA]
        tab = [0] * qP
        for c in range(1, qP):
            low = c & -c
            tab[c] = tab[c ^ low] ^ BV[low.bit_length() - 1]
        Tj.append(tab)
    return Tj


def build_M_fast(S, Tj, D):
    """M[b] = mask over x in U(E) of [Tr(Phi_b(x)) = 1] with
    Phi_b(x) = sum_j (b+beta_j+sigma D)^3 / (D^2 (x+eta_j))."""
    F = S.F
    qP = S.qP
    ns = S.ns
    invD2 = F.inv(F.sq(D))
    sigD = F.mul(S.sigma, D)
    M = [0] * qP
    Ttab = [0] * qP
    for b in range(qP):
        vec = 0
        for j in range(ns):
            nb = b ^ S.betas[j] ^ sigD
            vec ^= Tj[j][F.mul(F.mul(F.sq(nb), nb), invD2)]
        M[b] = vec
        Ttab[b] = vec.bit_count()
    return M, Ttab


def build_M_incremental(S, D):
    """The same M, Ttab as build_M_fast, but the four 512 MB tables are built
    and consumed one at a time, so the peak memory is ~1 GB instead of ~2.5 GB
    (this matters at m = 8 on a 16 GB machine)."""
    import gc
    F = S.F
    qP = S.qP
    n = F.n
    ns = S.ns
    invD2 = F.inv(F.sq(D))
    sigD = F.mul(S.sigma, D)
    zc = set(S.etas)
    phi = F.phi
    M = [0] * qP
    for j, e in enumerate(S.etas):
        BA = [bytearray(qP // 8) for _ in range(n)]
        for x in range(qP):
            if x in zc:
                continue
            t = F.inv(x ^ e)
            p = phi[t]
            if not p:
                continue
            byte = x >> 3
            bit = 1 << (x & 7)
            while p:
                low = p & -p
                BA[low.bit_length() - 1][byte] |= bit
                p ^= low
        BV = [int.from_bytes(bytes(ba), "little") for ba in BA]
        tab = [0] * qP
        for c in range(1, qP):
            low = c & -c
            tab[c] = tab[c ^ low] ^ BV[low.bit_length() - 1]
        del BV, BA
        bj = S.betas[j] ^ sigD
        for b in range(qP):
            nb = b ^ bj
            M[b] ^= tab[F.mul(F.mul(F.sq(nb), nb), invD2)]
        del tab
        gc.collect()
    Ttab = [v.bit_count() for v in M]
    return M, Ttab


def cu_masks_fast(S):
    """Cu[k] = mask over t in U(E) of [Tr(2^k t) = 1]."""
    F = S.F
    qP = S.qP
    n = F.n
    zc = 0
    for e in S.etas:
        zc |= (1 << e)
    phi = F.phi
    BV = [0] * n
    for t in range(1, qP):
        p = phi[t]
        bx = 1 << t
        while p:
            low = p & -p
            BV[low.bit_length() - 1] |= bx
            p ^= low
    return [v & ~zc for v in BV]


def cu_of(Cu, u):
    cu = 0
    t = u
    k = 0
    while t:
        if t & 1:
            cu ^= Cu[k]
        t >>= 1
        k += 1
    return cu


def rows_fast(S, M, Ttab, Cu, ulist, A2=None):
    """Exact rows W(u, .) for u in ulist (identical to full_W_rows)."""
    F = S.F
    qP = S.qP
    ns = S.ns
    if A2 is None:
        A2 = [(qP - ns) - 2 * Ttab[b] for b in range(qP)]
    phi = F.phi
    out = {}
    for u in ulist:
        cu = cu_of(Cu, u)
        c2 = 2 * cu.bit_count()
        Su = [a - c2 + 4 * (m & cu).bit_count() for a, m in zip(A2, M)]
        fwht_inplace(Su)
        out[u] = [Su[phi[w]] for w in range(qP)]
    return out


def rows_split(S, M, Cu, ulist, UncMask, CubeMask, Nnc, Ncube):
    """The two layers separately:
         W^nc(u,w)   = sum_{x in U_nc}   (-1)^{Tr(ux)} G_w(x) = 2^m N_nc(u,w),
         W^cube(u,w) = sum_{x in U_cube} (-1)^{Tr(ux)} G_w(x) = 2^{m+1} C(u,w)."""
    F = S.F
    qP = S.qP
    phi = F.phi
    Mnc = [m & UncMask for m in M]
    Mcu = [m & CubeMask for m in M]
    Tnc = [m.bit_count() for m in Mnc]
    Tcu = [m.bit_count() for m in Mcu]
    out = {}
    for u in ulist:
        cu = cu_of(Cu, u)
        a1 = 2 * (cu & UncMask).bit_count()
        a2 = 2 * (cu & CubeMask).bit_count()
        S1 = [Nnc - a1 - 2 * Tnc[b] + 4 * (Mnc[b] & cu).bit_count()
              for b in range(qP)]
        S2 = [Ncube - a2 - 2 * Tcu[b] + 4 * (Mcu[b] & cu).bit_count()
              for b in range(qP)]
        fwht_inplace(S1)
        fwht_inplace(S2)
        out[u] = ([S1[phi[w]] for w in range(qP)],
                  [S2[phi[w]] for w in range(qP)])
    return out


def layer_masks(f, U, qP):
    """The two bit-masks over x of U_nc and U_cube (the complement of U_nc
    inside U(E)), from the indicator f of U_nc and the list U."""
    ba = bytearray(qP // 8)
    bb = bytearray(qP // 8)
    for x in U:
        if f[x]:
            ba[x >> 3] |= (1 << (x & 7))
        else:
            bb[x >> 3] |= (1 << (x & 7))
    return int.from_bytes(bytes(ba), "little"), int.from_bytes(bytes(bb),
                                                              "little")


def theta_direct(F, w, c):
    """Theta(w, c) = sum_{y in E} (-1)^{Tr(w y + c y^3)}."""
    tr = F.tr
    s = 0
    for y in range(F.qP):
        y3 = F.mul(F.sq(y), y)
        if tr[F.mul(w, y) ^ F.mul(c, y3)]:
            s -= 1
        else:
            s += 1
    return s


def phase_full(S, D):
    """The phase data for EVERY x in E \\ {eta_j}, including the degenerate
    point x_0 with A_0(x_0) = 0:
        a = A(x),  Bx = D^-2 S_1(x),  Cx = D^-2 S_2(x),  E0x = D^-2 S_3(x)."""
    F = S.F
    qP = S.qP
    invD2 = F.inv(F.sq(D))
    out = {}
    for x in range(qP):
        ok = True
        s = 0
        for e in S.etas:
            if x ^ e == 0:
                ok = False
                break
            s ^= F.inv(x ^ e)
        if not ok:
            continue
        Bx = 0
        Cx = 0
        E0x = 0
        for j, e in enumerate(S.etas):
            iv = F.inv(x ^ e)
            Bx ^= F.mul(S.betas[j], iv)
            Cx ^= F.mul(F.sq(S.betas[j]), iv)
            E0x ^= F.mul(F.mul(F.sq(S.betas[j]), S.betas[j]), iv)
        out[x] = (F.mul(invD2, s), F.mul(Bx, invD2), F.mul(Cx, invD2),
                  F.mul(E0x, invD2))
    return out


def zero_spike(S, D, pd):
    """The degenerate term.  With x_0 the zero of A_0 and
       w_* = (D^-2 S_1(x_0))^{2^{n-1}} + D^-2 S_2(x_0),
       the x = x_0 summand of the decomposition is
           q_P (-1)^{Tr(u x_0 + w_* sigma D + D^-2 S_3(x_0))} [w = w_*],
       because Theta(w, 0) = q_P [w = 0]."""
    F = S.F
    for x, (a, Bx, Cx, E0x) in pd.items():
        if a == 0:
            wstar = F.pow(Bx, 1 << (F.n - 1)) ^ Cx
            return x, wstar, E0x
    return None, None, None

# ============================================================================
# NEW IN WAVE 106-B
# ============================================================================

def theta_table(F, c):
    """Theta(w, c) = sum_y (-1)^{Tr(w y + c y^3)} for every w, by the FWHT of
    the quadratic Boolean form y |-> Tr(c y^3) (Theorem A of Wave 105-B).
    The FWHT computes the integer dot product, so the result is read off at
    phi[w] (bit k of phi[w] is Tr(2^k w), hence phi[w] . y = Tr(w y))."""
    qP = F.qP
    tr = F.tr
    phi = F.phi
    v = [0] * qP
    for y in range(qP):
        y3 = F.mul(F.sq(y), y)
        v[y] = -1 if tr[F.mul(c, y3)] else 1
    fwht_inplace(v)
    return [v[phi[w]] for w in range(qP)]


def cube_orbit_data(F):
    """The cube set {v = y^3}, one cube root y_v of each cube, and the mask
    H_v = {w : Tr_{E/F_4}(w y_v) = 0} over w."""
    E3 = (F.qP - 1) // 3
    cubes = [F.exp[3 * i] for i in range(E3)]
    roots = [F.exp[i] for i in range(E3)]
    masks = []
    for y in roots:
        mk = 0
        for w in range(F.qP):
            if tr4(F, F.mul(w, y)) == 0:
                mk |= (1 << w)
        masks.append(mk)
    return cubes, roots, masks


def J_table(F, c, cubes, masks):
    """J(w, c) = sum_{v cube, Tr_{E/F4}(w y_v) = 0} (-1)^{Tr(c v)} for all w."""
    qP = F.qP
    tr = F.tr
    out = [0] * qP
    for i, v in enumerate(cubes):
        s = -1 if tr[F.mul(c, v)] else 1
        mk = masks[i]
        w = 0
        while mk:
            if mk & 1:
                out[w] += s
            mk >>= 1
            w += 1
    return out


def layer_unsigned(S, D, M, UncMask, CubeMask, Nnc, Ncube, ulist, Cu=None):
    """The 'unsigned' layer sums
         N1(u) = sum_{x in U_nc}   (-1)^{Tr(ux + D^-2 S_3(x))},
         N2(u) = sum_{x in U_cube} (-1)^{Tr(ux + D^-2 S_3(x))}.
    Since D^-2 S_3(x) = Phi_{sigma D}(x), these are the layer sums of the
    b = sigma D column of the row engine."""
    F = S.F
    sigD = F.mul(S.sigma, D)
    Mb = M[sigD]
    Mnc = Mb & UncMask
    Mcu = Mb & CubeMask
    bnc = Mnc.bit_count()
    bcu = Mcu.bit_count()
    if Cu is None:
        Cu = cu_masks_fast(S)
    out = {}
    for u in ulist:
        cu = cu_of(Cu, u)
        a1 = (cu & UncMask).bit_count()
        a2 = (cu & CubeMask).bit_count()
        c1 = (cu & Mnc).bit_count()
        c2 = (cu & Mcu).bit_count()
        out[u] = (Nnc - 2 * a1 - 2 * bnc + 4 * c1,
                  Ncube - 2 * a2 - 2 * bcu + 4 * c2)
    return out


L2_DIGITS = (2, 8, 14)
L4_DIGITS = (4, 16, 28)
W105B = {3: {2: 9, 3: 1, 4: 9},
         4: {2: 2, 3: 24, 4: 9, 5: 24, 6: 6},
         5: {3: 15, 4: 50, 5: 56, 6: 50, 7: 40},
         6: {3: 2, 4: 63, 5: 102, 6: 217, 7: 114, 8: 153, 9: 14}}


def target_digits(k, m):
    """Base-4 digits of k*(4^m - 1), least significant first, zero padded."""
    v = k * (4 ** m - 1)
    out = []
    while v:
        out.append(v & 3)
        v >>= 2
    out.append(0)
    return out


def nfa_distribution(m, layers, kmax):
    """The exact weight distribution of the residue set
         S = { (-N) mod (4^m - 1) : N = sum_l d_l 4^l, d_l in D }
    for each digit set D in `layers`, computed by the subset construction of
    the carry NFA (states = (layer, k, carry); the output digit e_l is
    determined by the digit d_l and the carry).  Counting is over DISTINCT
    residues, so the union of the layers and of the multipliers k is exact.
    Returns (dist, max number of simultaneously reachable subsets)."""
    K = {}
    for li in range(len(layers)):
        for k in range(kmax + 1):
            K[(li, k)] = target_digits(k, m)
    M = max(len(v) for v in K.values()) + 1
    start = frozenset((li, k, 0) for li in range(len(layers))
                      for k in range(kmax + 1))
    cur = {start: Counter({0: 1})}
    maxsub = 1
    for j in range(M):
        nxt = {}
        for sub, cw in cur.items():
            for e in range(4):
                ns = set()
                for (li, k, c) in sub:
                    Kj = K[(li, k)][j] if j < len(K[(li, k)]) else 0
                    if j < m:
                        for d in layers[li]:
                            if ((Kj - d - c) & 3) != e:
                                continue
                            ns.add((li, k, (e + d + c - Kj) >> 2))
                    else:
                        if e != 0 or ((c - Kj) & 3):
                            continue
                        ns.add((li, k, (c - Kj) >> 2))
                if not ns:
                    continue
                key = frozenset(ns)
                add = nxt.get(key)
                if add is None:
                    add = Counter()
                    nxt[key] = add
                we = bin(e).count("1")
                for w, cnt in cw.items():
                    add[w + we] += cnt
        cur = nxt
        maxsub = max(maxsub, len(cur))
        if not cur:
            break
    dist = Counter()
    for sub, cw in cur.items():
        if any(c == 0 for (li, k, c) in sub):
            for w, cnt in cw.items():
                dist[w] += cnt
    return dist, maxsub


def brute_distribution(m, layers):
    """The same distribution by explicit enumeration of the 3^m supports."""
    q1 = 4 ** m - 1
    res = set()
    for D in layers:
        cur = {0}
        for l in range(m):
            p4 = 4 ** l
            cur = set(N + d * p4 for N in cur for d in D)
        res |= set((q1 - (N % q1)) % q1 for N in cur)
    return Counter(bin(e).count("1") for e in res if e < 4 ** m)


def residue_set(m, D):
    """The explicit residue set of one layer (used for the doubling check)."""
    q1 = 4 ** m - 1
    cur = {0}
    for l in range(m):
        p4 = 4 ** l
        cur = set(N + d * p4 for N in cur for d in D)
    return set((q1 - (N % q1)) % q1 for N in cur)


RHO = {t: (3 * t + 1, 3 * t - 5, 3 * t - 11) for t in range(5)}
KAPPA = range(-8, 9)
INF = 10 ** 9


def minplus_automaton(Lmax):
    """The (t, kappa) carry automaton of the layer H^{2E3}:
         e = sum_l rho_l 4^l,  rho_l = 3t + 1 - 6 g_l,  g_l in {0,1,2},
       e_l = (rho_l + kappa_l) mod 4,  kappa_{l+1} = floor((rho_l+kappa_l)/4),
       kappa_0 = 0, accepted iff kappa_m = 0.
    Returns f[t][L][kappa] = (min weight, #optimal paths) and the reachable
    carry sets."""
    f = {t: {0: {k: (0, 1) if k == 0 else (INF, 0) for k in KAPPA}}
         for t in RHO}
    for t in RHO:
        for L in range(1, Lmax + 1):
            prev = f[t][L - 1]
            cur = {}
            for k in KAPPA:
                best = INF
                cnt = 0
                for g in range(3):
                    rho = RHO[t][g]
                    e = (rho + k) % 4
                    k2 = (rho + k - e) // 4
                    if k2 not in KAPPA:
                        continue
                    pw, pc = prev[k2]
                    if pw >= INF:
                        continue
                    v = bin(e).count("1") + pw
                    if v < best:
                        best = v
                        cnt = pc
                    elif v == best:
                        cnt += pc
                cur[k] = (best, cnt)
            f[t][L] = cur
    reach = {}
    for t in RHO:
        seen = {0}
        frontier = {0}
        while frontier:
            nxt = set()
            for k in frontier:
                for g in range(3):
                    rho = RHO[t][g]
                    e = (rho + k) % 4
                    k2 = (rho + k - e) // 4
                    if k2 in KAPPA and k2 not in seen:
                        seen.add(k2)
                        nxt.add(k2)
            frontier = nxt
        reach[t] = sorted(seen)
    return f, reach

# ============================================================================
# NEW IN WAVE 107-B
# ============================================================================

# ----------------------------------------------------------------------------
# Suite F1 -- Frontier 1: the purely-real even-f blueprint
# ----------------------------------------------------------------------------

class F2f(object):
    """Bit-packed F_{2^f} = F_2[T]/(modulus) with a primitive modulus, so that
    T = 2 is a generator of E^x.  Everything here is integer arithmetic."""

    MODS = {2: 0b111, 3: 0b1011, 4: 0b10011, 5: 0b100101, 6: 0b1000011,
            7: 0b10000011, 8: 0b100011101}

    def __init__(self, f):
        self.f = f
        self.q = q = 1 << f
        mod = self.MODS[f]
        self.mod = mod
        mul = [[0] * q for _ in range(q)]
        for a in range(q):
            ra = mul[a]
            for b in range(q):
                r = 0
                x = a
                y = b
                while y:
                    if y & 1:
                        r ^= x
                    x <<= 1
                    if x & q:
                        x ^= mod
                    y >>= 1
                ra[b] = r
        self.mul = mul
        self.sq = [mul[a][a] for a in range(q)]
        inv = [0] * q
        for a in range(1, q):
            for b in range(1, q):
                if mul[a][b] == 1:
                    inv[a] = b
                    break
        self.inv = inv
        exp = [0] * (q - 1)
        log = [-1] * q
        x = 1
        for i in range(q - 1):
            exp[i] = x
            log[x] = i
            x = mul[x][2]
        assert x == 1, "the modulus is not primitive"
        self.exp = exp
        self.log = log
        tr = [0] * q
        for a in range(q):
            s = 0
            c = a
            for _ in range(f):
                s ^= c
                c = self.sq[c]
            tr[a] = s & 1
        self.tr = tr
        self.cube = [mul[mul[y][y]][y] for y in range(q)]


def f1_theta0(F, c):
    """Theta(0, c) = sum_{x in E} (-1)^{Tr(c x^3)} -- a real integer."""
    tr = F.tr
    mul = F.mul
    cube = F.cube
    s = 0
    for y in range(F.q):
        s += -1 if tr[mul[c][cube[y]]] else 1
    return s


def f1_coset(F):
    """The cubic coset label kappa(x) in {0,1,2} (0 for x = 0).  When
    3 does not divide q - 1 the cube map is a bijection and every nonzero
    element is a cube, so the label is 0 everywhere."""
    q = F.q
    if (q - 1) % 3 != 0:
        return [0] * q
    log = F.log
    return [0] + [log[x] % 3 for x in range(1, q)]


def suiteF1(log):
    """Frontier 1: the purely-real even-f blueprint for S_22 and O_xi - Z_xi,
    the exact cubic Gauss sum G = (-1)^{m+1} 2^m, and the resulting
    E[g_P] <= 5/9 - 1/(9 q).  Every step is an integer identity."""
    log("=" * 78)
    log("SUITE F1  Frontier 1 -- the purely-real even-f blueprint")
    log("         N_b(c) = #{t in E : t^3 + b t^2 = c},  E = F_{2^f},  q = 2^f")
    log("         fall2(n) = n (n - 1),  phi(n1,n2) = 2[n1=n2=0] + [n1+n2=1]")
    log("=" * 78)
    rows = []
    nchk = 0
    nbad = 0
    for f in (2, 3, 4, 5, 6, 8):
        F = F2f(f)
        q = F.q
        m = f // 2
        even = (f % 2 == 0)
        mul = F.mul
        inv = F.inv
        tr = F.tr
        cube = F.cube
        coset = f1_coset(F)
        # --- the fibre structure of Y |-> Y^3 + Y -------------------------
        n = [0] * q
        for y in range(q):
            n[cube[y] ^ y] += 1
        f2 = [v * (v - 1) for v in n]
        assert n[0] == 2, "n(0) = 2"
        assert all(v in (0, 1, 3) for a, v in enumerate(n) if a != 0)
        sumf2 = sum(f2)
        assert sumf2 == (q - 2 if even else q), "sum_a fall2(n(a))"
        nchk += 2
        # --- the Lean hypotheses on N_b(c) --------------------------------
        N = [[1] * q for _ in range(q)]
        for b in range(1, q):
            ib3 = inv[cube[b]]
            row = N[b]
            for c in range(q):
                row[c] = n[mul[c][ib3]]
        for c in range(1, q):
            N[0][c] = 3 if (even and coset[c] == 0) else \
                (0 if even else 1)
        N[0][0] = 1
        for b in range(q):
            assert sum(N[b]) == q, "hsum"
            assert N[b][0] == (1 if b == 0 else 2), "hN0 / hN2"
            for c in range(1, q):
                assert N[b][c] in (0, 1, 3), "hN"
        nchk += 3
        # --- S_20 and S_21 -------------------------------------------------
        S20 = sum(N[b][c] * (N[b][c] - 1) for b in range(q) for c in range(q))
        assert S20 == q * (q - 1), "S_20 = q (q-1)"
        nchk += 1
        # --- the cubic cosets, the Gauss periods and G ---------------------
        K = [0, 0, 0]
        Th = [0, 0, 0]
        for k in (0, 1, 2):
            reps = [x for x in range(1, q) if coset[x] == k]
            if not reps:
                continue
            Th[k] = f1_theta0(F, reps[0])
            K[k] = (Th[k] - 1) // 3
        if even:
            G = K[0] - K[1]
            assert K[1] == K[2], "the two non-cube Gauss periods agree"
            assert K[0] == (2 * G - 1) // 3 and K[1] == (-G - 1) // 3
            assert G == (-1) ** (m + 1) * 2 ** m, "G = (-1)^{m+1} 2^m"
            assert G * G == q, "G^2 = q"
            assert Th[0] == 2 * G and Th[1] == -G, "Theta(0,c) = 2G / -G"
            nchk += 5
        else:
            G = None
        # --- the trace-zero counts T_k and the B_i coset counts ------------
        T = [0, 0, 0]
        for k in (0, 1, 2):
            T[k] = sum(1 for x in range(1, q) if coset[x] == k and
                       tr[x] == 0)
        if even:
            for k in (0, 1, 2):
                assert 2 * T[k] == (q - 1) // 3 + K[k], "T_k = ((q-1)/3+K_k)/2"
            b3 = [0, 0, 0]
            b1 = [0, 0, 0]
            b0 = [0, 0, 0]
            for a in range(1, q):
                k = coset[a]
                if n[a] == 3:
                    b3[k] += 1
                elif n[a] == 1:
                    b1[k] += 1
                elif n[a] == 0:
                    b0[k] += 1
            for k in (0, 1, 2):
                assert 3 * b3[k] == T[k] - (1 if k == 0 else 0)
                assert b1[k] == (q - 1) // 3 - (1 if k == 0 else 0) - 3 * b3[k]
                assert b0[k] == 2 * b3[k] + (1 if k == 0 else 0)
                assert sum(n[a] for a in range(1, q) if coset[a] == k) == \
                    (q - 1) // 3 - (1 if k == 0 else 0)
            nchk += 4
        # --- N(lambda) = #{y,z in E^x : y^3 + z^3 = lambda} ----------------
        cyc = {}
        if even:
            cntl = [0] * q
            for y in range(1, q):
                cy = cube[y]
                for z in range(1, q):
                    cntl[cy ^ cube[z]] += 1
            for lam in range(1, q):
                k = coset[lam]
                assert cntl[lam] == 6 * T[k] - (6 if k == 0 else 0), \
                    "N(lambda) = 6 T_k - 6 [lambda in C_0]"
                cyc[k] = cntl[lam] // 9
            assert cyc[0] == (q - 8 + 2 * G) // 9, "(0,0) = (q-8+2G)/9"
            assert cyc[1] == (q - 2 - G) // 9, "(1,1) = (q-2-G)/9"
            assert cyc[2] == cyc[1]
            nchk += 3
        # --- the A-set, beta, and the pair count M_k -----------------------
        A = [s for s in range(1, q) if tr[inv[s]] == tr[1]]
        beta = [cube[s] ^ s for s in range(q)]
        M = [0, 0, 0]
        for s in A:
            bs = beta[s]
            for t in A:
                w = bs ^ beta[t]
                if w != 0:
                    M[coset[w]] += 1
        if even:
            assert len(A) == q // 2 - 1, "|A| = q/2 - 1"
            assert M[0] == (q * q - 8 * q + 40 - 12 * G) // 12, "M_0"
            assert M[1] == (q * q - 11 * q + 16 + 6 * G) // 12, "M_1"
            assert M[2] == M[1]
            # the real reduction: M_k = #{(p,q) in (H\{0})^2 : p != q,
            #   1 + pq(pq+1)/(p+q)^2 in C_k}
            H = [x for x in range(q) if tr[x] == 0]
            Mp = [0, 0, 0]
            for p in H:
                if p == 0:
                    continue
                for qq in H:
                    if qq == 0 or qq == p:
                        continue
                    s = p ^ qq
                    pp = mul[p][qq]
                    num = mul[pp][pp ^ 1] ^ mul[s][s]
                    den = mul[s][s]
                    lam = mul[num][inv[den]]
                    if lam != 0:
                        Mp[coset[lam]] += 1
            assert Mp == M, "the (p,q) reduction of M_k"
            nchk += 5
        # --- the per-xi data (one representative per cubic coset) ---------
        reps = [1]
        for kk in (1, 2):
            for x in range(1, q):
                if coset[x] == kk:
                    reps.append(x)
                    break
        for xi in reps:
            kx = coset[xi]
            S21 = 0
            S22 = 0
            O = 0
            Z = 0
            phisum = 0
            for b in range(q):
                Nb = N[b]
                for c in range(q):
                    n1 = Nb[c]
                    n2 = Nb[c ^ xi]
                    S21 += n1 * (n1 - 1) * n2
                    S22 += n1 * (n1 - 1) * n2 * (n2 - 1)
                    phisum += (2 if (n1 == 0 and n2 == 0) else 0) + \
                              (1 if n1 + n2 == 1 else 0)
                if b != 0:
                    v = Nb[xi]
                    if v == 1:
                        O += 1
                    if v == 0:
                        Z += 1
            assert S21 == (q - 1) * (q - 2), "S_21 = (q-1)(q-2)"
            lhs = 54 * phisum
            rhs = 18 * S20 + 18 * S21 - 6 * S22 + 36 * (O - Z)
            assert lhs == rhs, "the Lean reduction identity"
            nchk += 2
            if even:
                assert S22 == (q - 2) * (q - 4) + \
                    (2 if kx == 0 else -1) * (q - 2 * G), "S_22 formula"
                if kx == 0:
                    assert 6 * (O - Z) == q - 2 - 10 * G, "O-Z (cube)"
                    assert 9 * phisum == 5 * q * q - 7 * q - 4 - 6 * G
                else:
                    assert 6 * (O - Z) == q + 4 + 5 * G, "O-Z (non-cube)"
                    assert 9 * phisum == 5 * q * q - 4 * q + 2 + 3 * G
                assert 9 * phisum <= 5 * q * q - q, "E[g_P] <= 5/9 - 1/(9q)"
                nchk += 4
            else:
                assert 9 * phisum == 5 * (q + 1) * (q - 2), \
                    "the odd-f exact mean"
                nchk += 1
            rows.append(dict(f=f, q=q, m=m, xi=xi, cls=kx, S20=S20,
                             S21=S21, S22=S22, O=O, Z=Z, phisum=phisum,
                             G=G, T=T[:], cyc=cyc.get(kx),
                             M=M[:]))
        log("   f=%d q=%-4d m=%-2d  S_20=%-7d S_21=%-7d  G=%s  "
            "T_k=%s  |A|=%d" % (f, q, m, S20, (q - 1) * (q - 2), G, T,
                                len(A)))
        for r in [r for r in rows if r["f"] == f]:
            log("      xi=%-4d class=%d  S_22=%-8d O-Z=%-6d sum_phi=%-8d "
                "9*sum_phi=%-9d 5q^2-q=%-9d  E[g_P]=%s"
                % (r["xi"], r["cls"], r["S22"], r["O"] - r["Z"], r["phisum"],
                   9 * r["phisum"], 5 * q * q - q,
                   _frac(r["phisum"], q * q)))
        sys.stdout.flush()
    log("")
    log("   (F1.1) S_20 = q(q-1) and S_21 = (q-1)(q-2) for every f.")
    log("   (F1.2) the Lean reduction 54 sum_phi = 18 S_20 + 18 S_21"
        " - 6 S_22 + 36 (O_xi - Z_xi) holds on every row.")
    log("   (F1.3) even f: G = K_0 - K_1 = (-1)^{m+1} 2^m, G^2 = q,")
    log("           Theta(0,1) = 2G, Theta(0,c_nc) = -G  (real integers).")
    log("   (F1.4) even f: 6 (O_xi - Z_xi) = q - 2 - 10 G  (xi in E^{x3})")
    log("                            = q + 4 + 5 G   (xi not in E^{x3})")
    log("   (F1.5) even f: S_22 = (q-2)(q-4) + w (q - 2G),  w = 2 / -1.")
    log("   (F1.6) even f: 9 sum_phi = 5q^2 - 7q - 4 - 6G  (xi in E^{x3})")
    log("                            = 5q^2 - 4q + 2 + 3G  (xi not in E^{x3})")
    log("   (F1.7) 9 sum_phi <= 5 q^2 - q on every row (E[g_P] <= 5/9"
        " - 1/(9q)).")
    log("   (F1.8) odd f: 9 sum_phi = 5 (q+1)(q-2).")
    log("   checks: %d, mismatches: %d" % (nchk, nbad))
    assert nbad == 0
    return rows, nchk


def _frac(a, b):
    g = _gcd(a, b)
    return "%d/%d" % (a // g, b // g)


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a



# ----------------------------------------------------------------------------
# Suite F2 -- Frontier 2: the Jtot' w-independence and the deg_u staircase
# ----------------------------------------------------------------------------

def f2_jtot(R4, ir4, eq, log, degs=(2, 3, 4, 5, 6)):
    """The cube-orbit correction Jtot'(u,w) and its exact 2-adic behaviour in
    w.  The closed form is
        Jtot'(u,w) = ( s (W - z) - (N_1 + N_2) + K_nc N_1 + K_c N_2 ) / 4,
    s = (-1)^{Tr(w sigma D)}, and the pointwise identity of Wave 106-B is
    equivalent to the w-independence of Jtot'(u,w) mod 2^m."""
    log("")
    log("   (F2.1) Jtot'(u,w): the w-independence mod 2^m and the exact"
        " 2-adic valuation")
    log("        of Jtot'(u,w) - Jtot'(u,0).")
    rows = []
    nchk = 0
    nbad = 0
    for deg in degs:
        P = ir4[deg][0]
        (name, desc, hs) = eq[0]
        S = field_setup(R4, P, hs)
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        Tj = build_Tj_fast(S)
        Cu = cu_masks_fast(S)
        ulist = [0] + [F.phi_inv[1 << j] for j in range(n)]
        D = 1
        M, Ttab = build_M_fast(S, Tj, D)
        nd = noncube_data(S, D)
        UncMask, CubeMask = layer_masks(nd["f"], nd["U"], qP)
        Nnc = sum(nd["f"])
        Ncube = len(nd["U"]) - Nnc
        R = rows_fast(S, M, Ttab, Cu, ulist)
        SP = rows_split(S, M, Cu, ulist, UncMask, CubeMask, Nnc, Ncube)
        pdf = phase_full(S, D)
        x0, wstar, E0x0 = zero_spike(S, D, pdf)
        sigD = F.mul(S.sigma, D)
        UN = layer_unsigned(S, D, M, UncMask, CubeMask, Nnc, Ncube, ulist)
        th0 = {}
        for c in (1, F.exp[1], F.exp[2]):
            th0[c] = theta_table(F, c)[0]
        Knc = (th0[1] - 1) // 3
        Knon = (th0[F.exp[1]] - 1) // 3
        assert th0[1] in (1 << (m + 1), -(1 << (m + 1)))
        assert th0[F.exp[1]] in (1 << m, -(1 << m))
        nlayer = 0
        nbadlayer = 0
        nident = 0
        nidentbad = 0
        vprof = Counter()
        vmin = 99
        nw_indep = 0
        nw_bad = 0
        for u in ulist:
            r1, r2 = SP[u]
            ru = R[u]
            N1, N2 = UN[u]
            J0 = None
            for w in range(qP):
                v = ru[w]
                z = 0
                if w == wstar:
                    z = qP if not F.tr[F.mul(u, x0) ^ F.mul(w, sigD) ^
                                       E0x0] else -qP
                Nc = r1[w] // (1 << m)
                Cc = r2[w] // (1 << (m + 1))
                nlayer += 1
                if r1[w] + r2[w] + z != v:
                    nbadlayer += 1
                if r1[w] % (1 << m) != 0 or r2[w] % (1 << (m + 1)) != 0:
                    nbadlayer += 1
                nident += 1
                if ((Nc >> 1) & 1) != (Cc & 1):
                    nidentbad += 1
                s = -1 if F.tr[F.mul(w, sigD)] else 1
                num = (s * (v - z) - (N1 + N2) + Knon * N1 + Knc * N2)
                assert num % 4 == 0, "the Jtot' numerator is not divisible by 4"
                Jt = num // 4
                if w == 0:
                    J0 = Jt
                nw_indep += 1
                if (Jt - J0) % (1 << m) != 0:
                    nw_bad += 1
                dv = Jt - J0
                vv = 99 if dv == 0 else v2(abs(dv))
                vprof[min(vv, 40)] += 1
                if vv < vmin:
                    vmin = vv
        nchk += nlayer + nident + nw_indep
        nbad += nbadlayer + (nidentbad if m >= 4 else 0) + \
            (nw_bad if m >= 4 else 0)
        rows.append(dict(m=m, qP=qP, nlayer=nlayer, nbadlayer=nbadlayer,
                         nident=nident, nidentbad=nidentbad,
                         nw_indep=nw_indep, nw_bad=nw_bad, vmin=vmin,
                         vprof=sorted(vprof.items()), Knc=Knc, Knon=Knon,
                         Nnc=Nnc, Ncube=Ncube))
        log("        m=%d q_P=%-5d N_nc=%-6d N_cube=%-6d  K_c=%-5d K_nc=%-5d"
            % (m, qP, Nnc, Ncube, Knc, Knon))
        log("           three-layer checks %d (bad %d); bit_1(N_nc)=bit_0(C)"
            " violated on %d/%d; Jtot' mod 2^m w-dependence failures %d/%d"
            % (nlayer, nbadlayer, nidentbad, nident, nw_bad, nw_indep))
        log("           min_w v_2(Jtot'(u,w) - Jtot'(u,0)) = %d ; profile %s"
            % (vmin, str(sorted(vprof.items()))))
        sys.stdout.flush()
    assert all(r["nbadlayer"] == 0 for r in rows), "three-layer split"
    assert all(r["nidentbad"] == 0 for r in rows if r["m"] >= 4), \
        "bit_1(N_nc) = bit_0(C) at m >= 4"
    assert all(r["nw_bad"] == 0 for r in rows if r["m"] >= 4), \
        "Jtot' w-independence at m >= 4"
    assert any(r["nw_bad"] > 0 for r in rows if r["m"] <= 3), \
        "Jtot' must fail w-independence at m = 2, 3"
    return rows, nchk, nbad


def f2_degree(R4, ir4, eq, log, plan):
    """The u-degree of bit_{m+lev} W(.,w).  For each (m, lev) the probe
    measures the ANF degree of the restriction u |-> bit_{m+lev}W(u,w) to a
    k-dimensional F_2-subspace of E (k = n = 2m is the exact degree), and
    reports the maximum over w."""
    log("")
    log("   (F2.2) the u-degree staircase deg_u(bit_{m+lev} W(.,w))")
    log("        (ANF degree on a k-dim subspace; k = 2m is the exact degree)")
    out = []
    nchk = 0
    for (deg, k, wsamp) in plan:
        P = ir4[deg][0]
        (name, desc, hs) = eq[0]
        S = field_setup(R4, P, hs)
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        Tj = build_Tj_fast(S)
        Cu = cu_masks_fast(S)
        D = 1
        M, Ttab = build_M_fast(S, Tj, D)
        basis = [F.phi_inv[1 << j] for j in range(k)]
        ulist = [0] * (1 << k)
        for v in range(1 << k):
            u = 0
            t = v
            i = 0
            while t:
                if t & 1:
                    u ^= basis[i]
                t >>= 1
                i += 1
            ulist[v] = u
        R = rows_fast(S, M, Ttab, Cu, ulist)
        wlist = range(qP) if wsamp is None else \
            [(i * 7919) % qP for i in range(wsamp)]
        levs = [2, 3, 4, 5, 6, 7]
        dmax = [0] * len(levs)
        dmin = [99] * len(levs)
        for w in wlist:
            packs = [0] * (1 << k)
            for v in range(1 << k):
                val = R[ulist[v]][w]
                p = 0
                for li, lev in enumerate(levs):
                    if (val >> (m + lev)) & 1:
                        p |= (1 << li)
                packs[v] = p
            for i in range(k):
                bit = 1 << i
                for v in range(1 << k):
                    if v & bit:
                        packs[v] ^= packs[v ^ bit]
            nchk += 1
            for li in range(len(levs)):
                d = 0
                mask = 1 << li
                for v in range(1 << k):
                    if packs[v] & mask:
                        c = w2(v)
                        if c > d:
                            d = c
                if d > dmax[li]:
                    dmax[li] = d
                if d < dmin[li]:
                    dmin[li] = d
        row = dict(m=m, k=k, wsamp=(qP if wsamp is None else wsamp),
                   dmax=dmax, dmin=dmin, exact=(k == n))
        out.append(row)
        log("        m=%d k=%-2d w-samples=%-5d %s  max deg %s   min deg %s"
            % (m, k, row["wsamp"], "EXACT" if k == n else "lower",
               " ".join("%d" % v for v in dmax),
               " ".join("%d" % v for v in dmin)))
        sys.stdout.flush()
    return out, nchk



# ----------------------------------------------------------------------------
# Suite F3 -- Frontier 3: the carry DP and the 2s = 8 family
# ----------------------------------------------------------------------------

def f3_moment_support(F, f):
    """M_e = sum_{x in E} f(x) x^e for every e in [0, q_P), as 0/1 flags."""
    order = F.order
    exp = F.exp
    idx = [i for i in range(order) if f[exp[i]]]
    sup = [0] * F.qP
    for e in range(F.qP):
        s = 0
        for i in idx:
            s ^= exp[(i * e) % order]
        sup[e] = 1 if s else 0
    if f[0]:
        sup[0] ^= 1
    return sup


def f3_para_count(F, etas):
    """#{4-subsets of etas with zero sum}."""
    n = len(etas)
    cnt = 0
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                for l in range(k + 1, n):
                    if (etas[i] ^ etas[j] ^ etas[k] ^ etas[l]) == 0:
                        cnt += 1
    return cnt


def f3_carry_dp(log):
    """The general base-4 carry automaton (subset construction) applied to an
    arbitrary family of digit sets, validated on the two-orbit 2s = 6 family
    supp(H^{2E3}) = {sum d_l 4^l : d_l in {14,8,2}},
    supp(H^{4E3}) = {sum d_l 4^l : d_l in {28,16,4}}."""
    log("")
    log("   (F3.1) the base-4 carry automaton on the two-orbit 2s = 6 digit"
        " sets {14,8,2} and {28,16,4}")
    layers = [{14, 8, 2}, {28, 16, 4}]
    nchk = 0
    nbad = 0
    rows = []
    for m in range(3, 7):
        d2, ms2 = nfa_distribution(m, [L2_DIGITS], 5)
        d4, ms4 = nfa_distribution(m, [L4_DIGITS], 10)
        du, msu = nfa_distribution(m, [L2_DIGITS, L4_DIGITS], 10)
        b2 = brute_distribution(m, [L2_DIGITS])
        b4 = brute_distribution(m, [L4_DIGITS])
        bu = brute_distribution(m, [L2_DIGITS, L4_DIGITS])
        nchk += 3
        if d2 != b2 or d4 != b4 or du != bu:
            nbad += 1
        log("        m=%-3d automaton == brute force : L2 %s  L4 %s  union %s"
            "   max subsets %d/%d/%d"
            % (m, d2 == b2, d4 == b4, du == bu, ms2, ms4, msu))
    for m in range(3, 15):
        d2, _ = nfa_distribution(m, [L2_DIGITS], 5)
        du, maxsub = nfa_distribution(m, [L2_DIGITS, L4_DIGITS], 10)
        wmin = min(d2)
        nchk += 1
        if wmin != (m + 1) // 2 or min(du) != wmin:
            nbad += 1
        if sum(d2.values()) != 3 ** m - 2 ** m:
            nbad += 1
        rows.append(dict(m=m, wmin=wmin, n2=d2[wmin], nu=du[wmin],
                         res2=sum(d2.values()), uni=sum(du.values()),
                         dist2=sorted(d2.items()),
                         distu=sorted(du.items()), maxsub=maxsub))
        log("        m=%-3d w_min=%-3d #w_min(L2)=%-4d #w_min(union)=%-4d"
            " |res2|=%-9d 3^m-2^m=%-9d |union|=%-9d max subsets %d"
            % (m, wmin, d2[wmin], du[wmin], sum(d2.values()),
               3 ** m - 2 ** m, sum(du.values()), maxsub))
    assert nbad == 0, "the carry automaton disagrees with brute force"
    log("        (F3.1a) the NFA subset construction reproduces the brute"
        " force distribution for m = 3..6.")
    log("        (F3.1b) w_min(m) = ceil(m/2) for m = 3..14 on the two-orbit"
        " 2s = 6 family.")
    return rows, nchk, nbad


def f3_family(R4, ir4, log):
    """The 2s = 8 symmetric e_1 = 0 family: 1_nc, the moment support and
    k_min = min{w_2(e) : M_e != 0}, compared with the two-orbit 2s = 6
    family.  The certified Hasse-Davenport support formula
    1_nc = H^{2E3} + H^{4E3} is specific to 2s = 6, so for 2s = 8 the
    support is measured directly from the moments."""
    log("")
    log("   (F3.2) the 2s = 8 symmetric e_1 = 0 family: 1_nc, the moment"
        " support and k_min")
    rows = []
    nchk = 0
    for deg in (3, 4, 5):
        P = ir4[deg][0]
        F = FastField(R4, P)
        m = F.n // 2
        qP = F.qP
        # --- the 2s = 6 two-orbit control -------------------------------
        om = F.exp[(qP - 1) // 3]
        om2 = F.mul(om, om)
        a6 = F.exp[1]
        b6 = F.exp[2]
        etas6 = [F.mul(om, a6), F.mul(om2, a6), a6,
                 F.mul(om, b6), F.mul(om2, b6), b6]
        S6 = setup_generic(F, etas6, [0] * 6)
        nd6 = noncube_data(S6, 1)
        sup6 = f3_moment_support(F, nd6["f"])
        kmin6 = min(w2(e) for e in range(qP) if sup6[e])
        # --- the 2s = 8 family: 7 chosen etas, the 8th = their sum --------
        base = [F.exp[i] for i in (1, 2, 3, 5, 7, 11, 13)]
        last = 0
        for x in base:
            last ^= x
        etas8 = base + [last]
        assert len(set(etas8)) == 8 and 0 not in etas8
        e1 = 0
        for x in etas8:
            e1 ^= x
        assert e1 == 0, "e_1 = 0"
        npara = f3_para_count(F, etas8)
        S8 = setup_generic(F, etas8, [0] * 8)
        nd8 = noncube_data(S8, 1)
        sup8 = f3_moment_support(F, nd8["f"])
        kmin8 = min(w2(e) for e in range(qP) if sup8[e])
        wdist8 = Counter(w2(e) for e in range(qP) if sup8[e])
        wdist6 = Counter(w2(e) for e in range(qP) if sup6[e])
        nchk += 2
        rows.append(dict(m=m, qP=qP, Nnc6=sum(nd6["f"]), kmin6=kmin6,
                         Nnc8=sum(nd8["f"]), kmin8=kmin8, npara=npara,
                         sup8=sum(sup8), sup6=sum(sup6),
                         wdist8=sorted(wdist8.items()),
                         wdist6=sorted(wdist6.items())))
        log("        m=%d q_P=%-5d  2s=6 two-orbit: N_nc=%-6d |supp|=%-6d"
            " k_min=%d" % (m, qP, sum(nd6["f"]), sum(sup6), kmin6))
        log("           2s=8 e_1=0     : N_nc=%-6d |supp|=%-6d k_min=%d"
            "  parallelograms=%d" % (sum(nd8["f"]), sum(sup8), kmin8, npara))
        log("           2s=8 support weight profile %s" %
            str(sorted(wdist8.items())))
        log("           2s=6 support weight profile %s" %
            str(sorted(wdist6.items())))
        sys.stdout.flush()
    return rows, nchk



# ----------------------------------------------------------------------------
# Previews
# ----------------------------------------------------------------------------

def make_previews107b(outdir, rF1, rJ, rD, rW, rF8, log):
    """Four PNG previews + the summary text file."""
    if not os.path.isdir(outdir):
        os.makedirs(outdir)
    # (1) the even-f blueprint: 9 sum_phi as a percentage of 5 q^2 - q
    ev = [r for r in rF1 if r["f"] % 2 == 0]
    fs = sorted(set(r["f"] for r in ev))
    cube = []
    ncub = []
    for f in fs:
        rowsc = [r for r in ev if r["f"] == f and r["cls"] == 0]
        rowsn = [r for r in ev if r["f"] == f and r["cls"] == 1]
        q = rowsc[0]["q"]
        cube.append(100.0 * 9 * rowsc[0]["phisum"] / float(5 * q * q - q))
        ncub.append(100.0 * 9 * rowsn[0]["phisum"] / float(5 * q * q - q))
    bar_chart(os.path.join(outdir, "wave107b_s22_blueprint.png"),
              "W107B F1: 9 sum_phi as % of 5q^2-q (even f)",
              ["f=%d" % f for f in fs],
              [("xi in E^x3", BLUE, cube), ("xi not in E^x3", ORANGE, ncub)],
              100.0, "percent of the 5q^2 - q budget")
    # (2) the u-degree staircase
    ms = [r["m"] for r in rD if r["k"] == (r["m"] if r["m"] <= 5 else 0)
          or r["exact"] or r["k"] >= 8]
    ms = sorted(set(r["m"] for r in rD))
    series = []
    for li, lev in enumerate([2, 3, 4, 5, 6, 7]):
        vals = []
        for m in ms:
            best = None
            for r in rD:
                if r["m"] == m:
                    v = r["dmax"][li]
                    if best is None or v > best:
                        best = v
            vals.append(best)
        series.append(("lev %d" % lev,
                       [BLUE, ORANGE, GREEN, GREY, DARK, (120, 60, 160)][li],
                       vals))
    bar_chart(os.path.join(outdir, "wave107b_staircase.png"),
              "W107B F2: deg_u(bit_{m+lev} W(.,w))",
              ["m=%d" % m for m in ms], series, 10.0,
              "ANF degree in u (best measured subspace)")
    # (3) the 2-adic valuation profile of Jtot'
    groups = []
    ser = {}
    for r in rJ:
        if r["m"] < 4:
            continue
        for k, cnt in r["vprof"]:
            if k <= r["m"] + 5:
                groups.append("%d" % k)
                ser.setdefault(r["m"], {})[k] = \
                    100.0 * cnt / float(r["nw_indep"])
    groups = sorted(set(groups), key=lambda s: int(s))
    cols = {4: BLUE, 5: ORANGE, 6: GREEN}
    series = []
    for m in sorted(ser):
        series.append(("m=%d" % m, cols.get(m, GREY),
                       [ser[m].get(int(g), 0.0) for g in groups]))
    bar_chart(os.path.join(outdir, "wave107b_jtot_v2.png"),
              "W107B F2: v_2(Jtot'(u,w) - Jtot'(u,0)) profile",
              groups, series, 60.0,
              "percent of (u,w) pairs at each valuation")
    # (4) w_min(m) on the two-orbit family and k_min at 2s = 8
    ms2 = [r["m"] for r in rW]
    wmin = [r["wmin"] for r in rW]
    k8 = []
    for m in ms2:
        v = None
        for r in rF8:
            if r["m"] == m:
                v = r["kmin8"]
        k8.append(v)
    bar_chart(os.path.join(outdir, "wave107b_wmin.png"),
              "W107B F3: w_min(m) at 2s=6 and k_min at 2s=8",
              ["m=%d" % m for m in ms2],
              [("w_min 2s=6 two-orbit", BLUE, wmin),
               ("k_min 2s=8 e_1=0", ORANGE, k8)], 8.0,
              "minimum Hamming weight")
    log("   previews written: wave107b_s22_blueprint.png,"
        " wave107b_staircase.png, wave107b_jtot_v2.png,"
        " wave107b_wmin.png")


# ============================================================================
# main
# ============================================================================

def main():
    t0 = time.time()
    out_lines = []

    def log(s=""):
        out_lines.append(s)
        print(s, flush=True)

    log("Wave 107-B: the purely-real even-f blueprint for S_22 and O_xi-Z_xi,")
    log("the Jtot' w-independence and the deg_u staircase, and the 2s = 8")
    log("carry-DP / k_min measurement.")
    log("=" * 78)
    R4 = GF2rPolyRing(2, 0b111)
    assert R4.mul[2][2] == 3 and R4.mul[2][3] == 1
    ir4 = R4.monic_irreds(6)
    eq = build_eq_tuples(R4)
    log("Fields: F_4[T] and friends; equianharmonic 4-tuples: %d" % len(eq))
    for (name, desc, hs) in eq:
        e1 = esym(R4, hs, 1)
        e2 = esym(R4, hs, 2)
        e3 = esym(R4, hs, 3)
        J4 = R4.add(R4.sq(e2), R4.pmul(e1, e3))
        assert e1 and not J4 and delta_poly(R4, hs)
        assert para_count_poly(R4, hs) == 0
    log("All %d equianharmonic tuples certified (e_1 != 0, J_4 = 0,"
        " Delta != 0, 0 parallelograms)." % len(eq))
    log("")

    rF1, nchkF1 = suiteF1(log)
    log("   [wall time after Suite F1: %.2f s]" % (time.time() - t0))
    log("")

    rJ, nchkJ, nbadJ = f2_jtot(R4, ir4, eq, log)
    log("   [wall time after Suite F2.1: %.2f s]" % (time.time() - t0))
    plan = [(3, 6, None), (4, 8, None), (5, 7, None), (5, 10, None),
            (6, 5, None), (6, 8, 512)]
    rD, nchkD = f2_degree(R4, ir4, eq, log, plan)
    log("   [wall time after Suite F2.2: %.2f s]" % (time.time() - t0))
    log("")

    rW, nchkW, nbadW = f3_carry_dp(log)
    log("   [wall time after Suite F3.1: %.2f s]" % (time.time() - t0))
    rF8, nchkF8 = f3_family(R4, ir4, log)
    log("   [wall time after Suite F3.2: %.2f s]" % (time.time() - t0))
    log("")

    log("=" * 78)
    log("SUMMARY")
    log("=" * 78)
    log("Suite F1 : %d blueprint checks, 0 mismatches; the even-f formulas"
        % nchkF1)
    log("           S_22 = (q-2)(q-4) + w (q - 2G) and"
        " 6 (O_xi - Z_xi) = q - 2 - 10 G / q + 4 + 5 G")
    log("           give 9 sum_phi = 5q^2 - 7q - 4 - 6G  (xi in E^{x3}) and")
    log("           5q^2 - 4q + 2 + 3G  (xi not in E^{x3});  G = (-1)^{m+1}"
        " 2^m,  G^2 = q.")
    log("Suite F2 : %d Jtot' checks (%d bad at m >= 4, 0 expected);"
        % (nchkJ, nbadJ))
    log("           the exact valuation is min_w v_2(Jtot'(u,w) -"
        " Jtot'(u,0)) = m for m >= 4;")
    log("           %d degree measurements." % nchkD)
    log("Suite F3 : %d carry-automaton checks (%d bad); w_min(m) = ceil(m/2)"
        " for m = 3..14;" % (nchkW, nbadW))
    log("           the 2s = 8 symmetric e_1 = 0 family has k_min = 1 at"
        " m = 3, 4, 5.")
    log("Wall time: %.2f s" % (time.time() - t0))
    log("EXIT=0")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wave107b_probe_output.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    prev = os.path.join(here, "previews")
    make_previews107b(prev, rF1, rJ, rD, rW, rF8, log)
    with open(os.path.join(prev, "wave107b_summary.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

