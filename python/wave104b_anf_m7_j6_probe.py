#!/usr/bin/env python3
"""
Wave 104-B (Repo C discovery): the exact ANF degree in x of the level-(m+2)
sign layer, the level-(m+3) bit, the m = 7 (q_P = 16384) equianharmonic push,
the symbolic J_6 = 0 eliminant, and the two-orbit vanishing mechanism.

Pure Python 3 standard library.  Run with:

    python -B -I out/wave104b_anf_m7_j6_probe.py

Engine provenance
-----------------
The bit-packed F_2[T] arithmetic, the general GF(2^r)[T] polynomial ring, the
FastField log/antilog engine, the bit-packed Walsh row evaluator, the exact
Artin-Schreier / quadratic solvers over F_q[T], the two-level ring F_q[T][x]
and the 2s = 6 base-4 carry automaton are carried over verbatim from the
verified Wave 101-B / 102-B / 103-B probes of the release repository
fq-char2-chowla-monodromy.

New in Wave 104-B:

  (i)   the x-ANF degrees deg_ANF_x(1_nc), deg_ANF_x(g_w) and the bit-level
        ANF degrees deg_ANF_u(bit_j W(u,w)) for j = m+1, m+2, m+3;
  (ii)  the exact moment dictionary
             M_e := sum_{x in E} f(x) x^e = sum_S a_S 2^{n-|S ^ e|}
                 = FWHT^{-1}( hat a(t) * 3^{n-w_2(t)} )
        and the identity  k_min = min { w_2(e) : M_e != 0 } = n - deg_ANF(f);
  (iii) the level-(m+3) identity
             bit_{m+3} W(u,w) = c_3(w) + Q_3(u) + bit_1(M_w(u)) + bit_1(K_w(u)),
        its polar form, and the census #{w : (c_2(w), L'_w, L''_w) != 0};
  (iv)  the cyclotomic-coset / subfield classification of L_0 and of L'_w;
  (v)   the m = 7 push (q_P = 16384 = 2^14, 4^7 - 1 = 3 * 43 * 127): the full
        W(0,w) row, the exact c_1 / c_2 census, rank(B_Q), L_0, and the
        L'_w = 0 rigidity test;
  (vi)  the symbolic F_2 eliminant Res_x(Q(x), Q(x+e_1)+Q(x)) for the two
        J_6 = 0 sub-strata e_3 = e_4 = 0 and e_4 = e_5 = 0, implemented with a
        sparse multivariate F_2 polynomial ring and a Sylvester resultant;
  (vii) the exhaustive F_32 (906192 six-subsets) and structured/random F_64
        searches for parallelogram-free witnesses;
  (viii) the two-orbit (e_1 = 0) census over F_4[T] / F_8[T] / F_16[T] and the
        exact surviving-monomial mechanism forcing k_min <= 3 for m >= 4.

Mathematical conventions (identical to main.tex of the release repository)
--------------------------------------------------------------------------
  E   = F_q[T]/(P) = F_{2^d},  d = r deg P = 2m  (even absolute degree),
  Q(x)   = prod_j (x + eta_j),  A_0(x) = Q'(x)/Q(x) = sum_j 1/(x + eta_j),
  A(x)   = D^{-2} A_0(x),  D in E^x,
  U(E)   = E minus ({eta_j} union Z(A)),
  psi(z) = (-1)^{Tr_{E/F_2}(z)},
  W(u,w) = sum_{a,b in E} chi(a,b) (-1)^{Tr(u a + v b)},  v = u sigma^2 + w .

Throughout d = 2m is even, so q_P = 4^m and 3 | q_P - 1.

On the notation g_w of the contract
-----------------------------------
The symbol g_w is used in the Wave 104-B contract but is not defined in any
upstream document (main.tex, the Lean development, or the Wave 100-A .. 103-B
reports).  Wave 100-A Lemma D.2 defines the *untwisted* map
    g(x) = chi_3(A_0(x))  on U(E),  g(x) = 0 otherwise,
with 1_nc = g + g^2 pointwise.  The only w-parametrised Boolean layer that
actually occurs in the level-(m+2)/(m+3) analysis is the sign indicator
    s_w(x) = 1  iff  x in U_nc and G_w(x) = -1,
because L_w^{nc} = sum_x s_w(x) x and M_w(u) = sum_x s_w(x) Tr(ux).
This probe therefore computes, and reports separately, all three of
    deg_ANF_x(1_nc),  deg_ANF_x(g_w) := deg_ANF_x(s_w),
    deg_ANF_x(1_nc * g_w) = deg_ANF_x(s_w)   (identical, s_w already carries 1_nc),
so that the contract's hypothesis "deg_ANF_x(g_w) <= m+3" and "<= 2m-1" is
tested against every reading.  The reading that is adopted for the headline
statement is deg_ANF_x(s_w).
"""

import itertools
import os
import sys
import time
from collections import Counter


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


def s_masks(S, D, pd=None):
    """For every x in U_nc, the bitmask over w of  s_x(w) = 1  (i.e. G_w(x) = -1).

    Uses the exact reduction
        s_x(w) = Tr_{E/F2}( phi_x(w) + A(x)^{1/2} d_x(w)^3 ),
        w = phi_{A(x)}(d) + L(x),   phi_a(d) = a d^4 + a^{1/2} d,
    and, since d |-> phi_a(d) is F_2-linear and bijective exactly when a is a
    non-cube (the kernel condition is u^4 = a u, i.e. u^3 = a),
        s_x(w) = Tr( alpha_x d^3 + beta_x d ) + gamma_x,
    with  alpha_x = A^{1/2},  beta_x = A^{1/2} kap + (A kap)^{2^{n-2}},
          gamma_x = Tr(L(x) kap + lam),   kap = sigma D + B/A,  lam = E_0 + C B/A.
    Returns (xlist, masks, meta)."""
    F = S.F
    qP = S.qP
    n = F.n
    if pd is None:
        pd = phase_data(S, D)
    sigD = F.mul(S.sigma, D)
    d2 = [F.sq(d) for d in range(qP)]
    d4 = [F.sq(v) for v in d2]
    d3 = [F.mul(d2[d], d) for d in range(qP)]
    sht = 1 << (n - 2)
    xlist = []
    masks = []
    meta = []
    mul = F.mul
    tr = F.tr
    for x, (a, Bx, Cx, E0x, Lx) in pd.items():
        if F.is_cube(a):
            continue
        asq = F.sqrt(a)
        inva = F.inv(a)
        kap = sigD ^ mul(Bx, inva)
        lam = E0x ^ mul(Cx, mul(Bx, inva))
        alpha = asq
        beta = mul(asq, kap) ^ F.pow(mul(a, kap), sht)
        gamma = tr[mul(Lx, kap) ^ lam]
        la = F.log[a]
        lasq = F.log[asq]
        lalpha = F.log[alpha]
        lbeta = F.log[beta] if beta else -1
        lLx = F.log[Lx] if Lx else -1
        mask = 0
        one = 1
        for d in range(qP):
            if d == 0:
                b = 0
            else:
                b = F.exp[la + F.log[d4[d]]]
                if lasq >= 0:
                    b ^= F.exp[lasq + F.log[d]]
            w = b ^ Lx
            t = 0
            if d:
                t = F.exp[lalpha + F.log[d3[d]]]
                if lbeta >= 0:
                    t ^= F.exp[lbeta + F.log[d]]
            if tr[t] ^ gamma:
                mask |= (one << w)
        xlist.append(x)
        masks.append(mask)
        meta.append((a, Bx, Cx, E0x, Lx, kap, lam, alpha, beta, gamma))
    return xlist, masks, meta


def s_vector(xlist, masks, w, qP):
    """The Boolean function  x |-> s_w(x)  on all of E (zero off U_nc)."""
    v = [0] * qP
    for x, mk in zip(xlist, masks):
        if (mk >> w) & 1:
            v[x] = 1
    return v


def d_maps(S, D, pd=None):
    """For every x in U_nc, the F_2-linear map psi_x = phi_{A(x)}^{-1} as n
    column bitmasks, and the constant base_x = psi_x(L(x)), so that
        d_x(w) = phi_{A(x)}^{-1}(w + L(x)) = psi_x(w) + base_x .
    With u = A^{1/2} d one has  phi_A(d) = A^{-1}(u^4 + A u), and the map
    u |-> u^4 + A u is F_2-linear with kernel {u : u^3 = A}, hence invertible
    exactly on U_nc (A a non-cube).  Returns (xlist, cols, base)."""
    F = S.F
    qP = S.qP
    n = F.n
    if pd is None:
        pd = phase_data(S, D)
    xlist = []
    cols_out = []
    base_out = []
    for x, (a, Bx, Cx, E0x, Lx) in pd.items():
        if F.is_cube(a):
            continue
        asq = F.sqrt(a)
        ainv = F.inv(a)
        asqinv = F.inv(asq)
        # rows of the matrix of L(u) = u^4 + a u
        Mt = [0] * n
        for i in range(n):
            e = 1 << i
            v = F.sq(F.sq(e)) ^ F.mul(a, e)
            for r in range(n):
                if (v >> r) & 1:
                    Mt[r] |= (1 << i)
        Aug = [Mt[r] | (1 << (n + r)) for r in range(n)]
        for c in range(n):
            p = None
            for r in range(c, n):
                if (Aug[r] >> c) & 1:
                    p = r
                    break
            assert p is not None, "phi_A is not invertible on U_nc"
            Aug[c], Aug[p] = Aug[p], Aug[c]
            for r in range(n):
                if r != c and ((Aug[r] >> c) & 1):
                    Aug[r] ^= Aug[c]
        Inv = [(Aug[r] >> n) & ((1 << n) - 1) for r in range(n)]
        # transpose: M^{-1} v = XOR over the columns of M^{-1}, and the k-th
        # column has i-th entry equal to bit k of the i-th row.
        colsT = [0] * n
        for r in range(n):
            for k in range(n):
                if (Inv[r] >> k) & 1:
                    colsT[k] |= (1 << r)
        cols = []
        for i in range(n):
            e = 1 << i
            v = F.mul(a, e)
            u = 0
            for r in range(n):
                if (v >> r) & 1:
                    u ^= colsT[r]
            cols.append(F.mul(asqinv, u))
        base = 0
        if Lx:
            for i in range(n):
                if (Lx >> i) & 1:
                    base ^= cols[i]
        xlist.append(x)
        cols_out.append(cols)
        base_out.append(base)
    return xlist, cols_out, base_out


def d_vector(xlist, cols, base, w, qP, F):
    """The map  x |-> d_x(w)  on U_nc (zero elsewhere)."""
    v = [0] * qP
    for x, cl, b in zip(xlist, cols, base):
        d = b
        t = w
        k = 0
        while t:
            if t & 1:
                d ^= cl[k]
            t >>= 1
            k += 1
        v[x] = d
    return v


def noncube_indicator(F, d):
    """1_nc(y) = Tr_{F4/F2}(y^{E3}) = y^{E3} + y^{2E3} on all of E."""
    e3 = F.order // 3
    y = F.pow(d, e3)
    return y ^ F.sq(y)


def basis_rows(F, n):
    """u = 0 and the n F_2-basis rows u_j = phi^{-1}(2^j)."""
    return [0] + [F.phi_inv[1 << j] for j in range(n)]


def pair_rows(F, n):
    """u = phi^{-1}(2^i + 2^j) for i < j: the polar-form rows."""
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            out.append(F.phi_inv[(1 << i) | (1 << j)])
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


# ============================================================================
# SUITE 1 -- engine verification (fast rows vs the brute-force chi grid)
# ============================================================================

def suite1_engine(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 1  Engine verification: the bit-packed Walsh engines against the")
    log("         brute-force chi grid, and the new s_x(w) reduction against the")
    log("         direct definition.")
    log("=" * 78)
    ncase = 0
    nbad = 0
    nsbad = 0
    nscheck = 0
    for (name, desc, hs) in eq[:4]:
        for deg in [2, 3]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            W0 = fast_W0(S, Tj, Ds)
            for D in Ds:
                ncase += 1
                if bruteforce_W0(S, D) != W0[D]:
                    nbad += 1
                    log("   MISMATCH row0 %s qP=%d D=%d" % (name, qP, D))
            Wref = brute_W_full(S, Ds[0])
            rows = full_W_rows(S, Tj, Ds[0], list(range(qP)))
            for u in range(qP):
                ncase += 1
                if rows[u] != Wref[u]:
                    nbad += 1
                    log("   ROW MISMATCH %s qP=%d u=%d" % (name, qP, u))
            # the s_x(w) reduction
            for D in Ds:
                pd = phase_data(S, D)
                xlist, masks, meta = s_masks(S, D, pd)
                sigD = F.mul(S.sigma, D)
                idx = {x: i for i, x in enumerate(xlist)}
                for x, (a, Bx, Cx, E0x, Lx) in pd.items():
                    if F.is_cube(a):
                        continue
                    asq = F.sqrt(a)
                    inva = F.inv(a)
                    kap = sigD ^ F.mul(Bx, inva)
                    lam = E0x ^ F.mul(Cx, F.mul(Bx, inva))
                    mk = masks[idx[x]]
                    for d in range(qP):
                        b = F.mul(a, F.sq(F.sq(d))) ^ F.mul(asq, d)
                        w = b ^ Lx
                        ph = F.mul(w, kap) ^ lam ^ F.mul(asq, F.mul(F.sq(d), d))
                        nscheck += 1
                        if ((mk >> w) & 1) != F.tr[ph]:
                            nsbad += 1
            log("   %-5s verified at qP = %d (rows + s_x(w) reduction)" % (name, qP))
            # the d-map: phi_{A(x)}(d_x(w)) = w + L(x) on U_nc
            for D in Ds:
                pd = phase_data(S, D)
                xl2, cl2, bs2 = d_maps(S, D, pd)
                for w in range(qP):
                    dv = d_vector(xl2, cl2, bs2, w, qP, F)
                    for x, (a, Bx, Cx, E0x, Lx) in pd.items():
                        if F.is_cube(a):
                            continue
                        asq = F.sqrt(a)
                        d = dv[x]
                        b = F.mul(a, F.sq(F.sq(d))) ^ F.mul(asq, d)
                        nscheck += 1
                        if (b ^ Lx) != w:
                            nsbad += 1
        sys.stdout.flush()
    log("")
    log("SUITE 1 TOTAL: %d exact Walsh comparisons, %d mismatches; "
        "%d s_x(w) checks, %d mismatches" % (ncase, nbad, nscheck, nsbad))
    assert nbad == 0 and nsbad == 0, "Suite 1 mismatch"
    return ncase, nbad, nscheck, nsbad


def active_masks(S, D, pd=None, TM=None):
    """For every x in U_cube, the bitmask over w of
           active(x,w) = [ Tr_{E/F4}((w + L(x)) / A(x)^{1/3}) = 0 ].
    Returns (xlist, masks)."""
    F = S.F
    qP = S.qP
    if pd is None:
        pd = phase_data(S, D)
    if TM is None:
        _, TM = trace_masks(S)
    FULL = (1 << qP) - 1
    om = F.exp[(qP - 1) // 3]
    xlist = []
    masks = []
    for x, (a, Bx, Cx, E0x, Lx) in pd.items():
        if not F.is_cube(a):
            continue
        cx = F.exp[F.log[a] // 3]
        icx = F.inv(cx)
        t1 = F.tr[F.mul(Lx, icx)]
        t2 = F.tr[F.mul(om, F.mul(Lx, icx))]
        M1 = TM[icx] if t1 else (FULL ^ TM[icx])
        c2 = F.mul(om, icx)
        M2 = TM[c2] if t2 else (FULL ^ TM[c2])
        xlist.append(x)
        masks.append(M1 & M2)
    return xlist, masks


def spectrum_list(R4, ir4, eq, log):
    """The spectra probed by Suites 2-4: (name, deg, pidx, coset index, S, D)."""
    plan = [(2, 0, 8), (3, 0, 8), (4, 0, 4), (5, 0, 2), (6, 0, 1)]
    out = []
    for (deg, pidx, ntu) in plan:
        P = ir4[deg][pidx]
        for (name, desc, hs) in eq[:ntu]:
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            Ds = coset_reps(S.F)
            ncos = 1 if deg == 6 else 3
            for ci in range(ncos):
                out.append((name, deg, pidx, ci, S, Ds[ci]))
    return out


def suite2_anf(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 2  Frontier 1.1 -- the exact F_2-ANF degree in x")
    log("         deg_ANF_x(1_nc),  deg_ANF_x(g_w) := deg_ANF_x(s_w),")
    log("         deg_ANF_x(g_w^{cube}) := deg_ANF_x(active(.,w)),")
    log("         the moment dictionary  k_min = min{w_2(e) : M_e != 0},")
    log("         and the bit-level Walsh components bit_{m+1}, bit_{m+2}.")
    log("=" * 78)
    rows = []
    ndict = 0
    ndict_bad = 0
    nbit = 0
    nbit_bad = 0
    spec = spectrum_list(R4, ir4, eq, log)
    for (name, deg, pidx, ci, S, D) in spec:
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        nd = noncube_data(S, D)
        f = nd["f"]
        cf = moebius(f, qP)
        degf = anf_degree(cf, qP)
        # ---- the moment dictionary --------------------------------------
        if qP <= 64:
            Md = moments_direct(f, n)
            up = list(cf)
            for i in range(n):
                bit = 1 << i
                for T in range(qP):
                    if not (T & bit):
                        up[T] ^= up[T | bit]
            ndict += 1
            if any((Md[e] & 1) != up[(qP - 1) ^ e] for e in range(qP)):
                ndict_bad += 1
        PS = None
        km_mom, km_wit = kmin_power_sums(F, f)
        km_anf = n - degf
        ndict += 1
        if km_mom != km_anf:
            ndict_bad += 1
        km_int = -1
        # ---- the ANF degree of the two w-parametrised layers -------------
        pd = phase_data(S, D)
        xlist, masks, meta = s_masks(S, D, pd)
        cxlist, cmasks = active_masks(S, D, pd)
        dxl, dcl, dbs = d_maps(S, D, pd)
        if qP <= 256:
            wsample = list(range(qP))
        elif qP == 1024:
            wsample = list(range(0, qP, 32))
        else:
            wsample = list(range(0, qP, 256))
        dg = set()
        dgc = set()
        dgd = set()
        for w in wsample:
            sw = s_vector(xlist, masks, w, qP)
            dg.add(anf_deg(sw, qP))
            aw = [0] * qP
            for x, mk in zip(cxlist, cmasks):
                if (mk >> w) & 1:
                    aw[x] = 1
            dgc.add(anf_deg(aw, qP))
            dv = d_vector(dxl, dcl, dbs, w, qP, F)
            iw = [0] * qP
            for x in dxl:
                iw[x] = noncube_indicator(F, dv[x])
            dgd.add(anf_deg(iw, qP))
        # ---- the bit-level Walsh components ------------------------------
        ulist = basis_rows(F, n)
        prs = pair_rows(F, n)
        allu = ulist + prs
        rws = full_W_rows(S, Tj_cache(S), D, allu)
        c1 = [(rws[0][w] >> (m + 1)) & 1 for w in range(qP)]
        c2 = [(rws[0][w] >> (m + 2)) & 1 for w in range(qP)]
        Lp = [0] * qP
        L1 = [0] * qP
        for j in range(n):
            uj = ulist[1 + j]
            rj = rws[uj]
            for w in range(qP):
                if ((rj[w] >> (m + 2)) & 1) ^ c2[w]:
                    Lp[w] |= (1 << j)
                if ((rj[w] >> (m + 1)) & 1) ^ c1[w]:
                    L1[w] |= (1 << j)
        # affinity of bit_{m+1} and bit_{m+2} in u, tested on the pair rows
        nb1 = 0
        nb2 = 0
        for u in prs:
            ru = rws[u]
            for w in range(qP):
                nbit += 2
                if ((ru[w] >> (m + 2)) & 1) != (c2[w] ^ F.tr[F.mul(u, Lp[w])]):
                    nb2 += 1
                if ((ru[w] >> (m + 1)) & 1) != (c1[w] ^ F.tr[F.mul(u, L1[w])]):
                    nb1 += 1
        if m >= 3:
            nbit_bad += nb2
        rows.append(dict(name=name, deg=deg, ci=ci, qP=qP, m=m, n=n,
                         degf=degf, km_anf=km_anf, km_mom=km_mom,
                         km_int=km_int,
                         Nnc=nd["Nnc"], Nnc2=nd["Nnc"] % 2, Xnc=nd["Xnc"],
                         rankB=nd["rankB"], wQ=sum(nd["Q"]), L0=nd["L0"],
                         dg=sorted(dg), dgc=sorted(dgc), dgd=sorted(dgd),
                         nw=len(wsample),
                         c1=sum(c1), c2=sum(c2), Lp=sum(1 for v in Lp if v),
                         L1=sum(1 for v in L1 if v),
                         nb1=nb1, nb2=nb2,
                         nint_even=sum(1 for u in range(qP)
                                       if nd["Nint"][u] % 2 == 0)))
        log("   %-5s m=%d cos=%d  deg_ANF(1_nc)=%-3d k_min=%-3d "
            "deg_ANF(g_w) in %-16s deg_ANF(1_nc o d_w) in %-16s "
            "deg_ANF(g_w^cube) in %s"
            % (name, m, ci, degf, km_anf, str(sorted(dg)), str(sorted(dgd)),
               str(sorted(dgc))))
        sys.stdout.flush()
    log("")
    log("   moment dictionary  k_min = min{w_2(e):M_e != 0} = n - deg_ANF(f),")
    log("      with M_e = sum_x f(x) x^e in E (Wave 100-A Theorem B), plus the")
    log("      mod-2 duality  M_e = sum_{S supseteq e^c} a_S  (mod 2):")
    log("      %d checks, %d mismatches" % (ndict, ndict_bad))
    log("   bit_{m+2} affine in u on the C(n,2) pair rows (m >= 3 only, where")
    log("   the polar form B has rank 0): %d failures" % nbit_bad)
    log("   bit_{m+1} affine in u on the same rows: failures per m = %s"
        % str(sorted((r["m"], r["nb1"]) for r in rows
                     if r["nb1"])[:12]))
    log("   (at m = 2 the polar form has rank 4, so bit_{m+2} is genuinely")
    log("    quadratic in u and the affine test is expected to fail)")
    log("")
    log("%-5s %-3s %-4s %-6s %-6s %-8s %-6s %-6s %-7s %-8s %-8s %-9s"
        % ("tuple", "m", "cos", "qP", "deg1nc", "k_min", "Nnc%2", "Xnc",
           "rankB", "#c1", "#c2", "#L'!=0"))
    for r in rows:
        log("%-5s %-3d %-4d %-6d %-6d %-8d %-6d %-6s %-7d %-8d %-8d %-9d"
            % (r["name"], r["m"], r["ci"], r["qP"], r["degf"], r["km_anf"],
               r["Nnc2"], "0" if r["Xnc"] == 0 else "nz", r["rankB"],
               r["c1"], r["c2"], r["Lp"]))
    log("")
    log("   deg_ANF_x by m  (the three readings of the contract's g_w):")
    for d in sorted(set(r["m"] for r in rows)):
        sub = [r for r in rows if r["m"] == d]
        allv = sorted(set(v for r in sub for v in r["dg"]))
        alld = sorted(set(v for r in sub for v in r["dgd"]))
        allc = sorted(set(v for r in sub for v in r["dgc"]))
        log("      m=%d  (m+3 = %d, 2m-1 = %d, 2m = %d)"
            % (d, d + 3, 2 * d - 1, 2 * d))
        log("         deg_ANF_x(g_w)       = %s" % str(allv))
        log("         deg_ANF_x(1_nc o d_w) = %s" % str(alld))
        log("         deg_ANF_x(g_w^cube)  = %s" % str(allc))
    assert ndict_bad == 0, "moment dictionary mismatch"
    assert nbit_bad == 0, "bit_{m+2} is not affine in u"
    return rows


def Tj_cache(S):
    """Cache build_Tj(S) on the Setup object itself.  (A dict keyed by id(S) is
    unsafe: Python reuses ids of garbage-collected objects, which silently
    returns the tables of a different field.)"""
    t = getattr(S, "_Tj", None)
    if t is None:
        t = build_Tj(S)
        S._Tj = t
    return t


def triple_rows(F, n, cap=24):
    """A sample of u = phi^{-1}(2^i + 2^j + 2^k) rows, used to detect terms of
    algebraic degree >= 3 in u beyond the linear + quadratic reconstruction."""
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                out.append(F.phi_inv[(1 << i) | (1 << j) | (1 << k)])
                if len(out) >= cap:
                    return out
    return out


def suite3_level_m3(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 3  Frontier 1.2 -- the level-(m+3) bit")
    log("         bit_{m+3} W(u,w) = c_3(w) + R_3(u,w),  R_3(u,w) = bit_2 T_w(u)")
    log("         R_3(u,w) = Tr(u L''_w) + sum_{i<j} B_3(i,j;w) u_i u_j + (deg>=3)")
    log("=" * 78)
    rows = []
    nchk = 0
    nbad = 0
    spec = [r for r in spectrum_list(R4, ir4, eq, log) if r[1] >= 3]
    for (name, deg, pidx, ci, S, D) in spec:
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        ulist = basis_rows(F, n)
        prs = pair_rows(F, n)
        trs = triple_rows(F, n)
        allu = ulist + prs + trs
        rws = full_W_rows(S, Tj_cache(S), D, allu)
        b3 = {}
        for u in allu:
            ru = rws[u]
            b3[u] = [(ru[w] >> (m + 3)) & 1 for w in range(qP)]
        c3 = b3[0]
        c2 = [(rws[0][w] >> (m + 2)) & 1 for w in range(qP)]
        # the linear candidate L''_w and the polar form B_3(i,j;w)
        Lpp = [0] * qP
        for j in range(n):
            rj = b3[ulist[1 + j]]
            for w in range(qP):
                if rj[w] ^ c3[w]:
                    Lpp[w] |= (1 << j)
        pidx_of = {}
        t = 0
        for i in range(n):
            for j in range(i + 1, n):
                pidx_of[(i, j)] = t
                t += 1
        Brank = []
        nlin = 0
        nquad = 0
        nhigh = 0
        nfullbad = 0
        for w in range(qP):
            rowsB = [0] * n
            for i in range(n):
                for j in range(i + 1, n):
                    v = (b3[ulist[1 + i]][w] ^ b3[ulist[1 + j]][w]
                         ^ b3[prs[pidx_of[(i, j)]]][w])
                    if v:
                        rowsB[i] |= (1 << j)
                        rowsB[j] |= (1 << i)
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
            Brank.append(rank)
            if rank == 0:
                nlin += 1
            else:
                nquad += 1
            # reconstruction test on the triple rows
            bad = 0
            for u in trs:
                pu = F.phi[u]
                pred = F.tr[F.mul(u, Lpp[w])]
                for i in range(n):
                    if not ((pu >> i) & 1):
                        continue
                    for j in range(i + 1, n):
                        if ((pu >> j) & 1) and \
                                ((rowsB[i] >> j) & 1):
                            pred ^= 1
                if pred != (b3[u][w] ^ c3[w]):
                    bad += 1
            if bad:
                nhigh += 1
                nfullbad += bad
            nchk += len(trs)
            nbad += bad
        rows.append(dict(name=name, deg=deg, ci=ci, qP=qP, m=m,
                         c3=sum(c3), c2=sum(c2),
                         Lpp=sum(1 for v in Lpp if v),
                         Brank=sorted(Counter(Brank).items()),
                         nlin=nlin, nquad=nquad, nhigh=nhigh,
                         c2zero_c3one=sum(1 for w in range(qP)
                                          if c2[w] == 0 and c3[w] == 1),
                         c2zero_Lpp=sum(1 for w in range(qP)
                                        if c2[w] == 0 and Lpp[w] != 0),
                         triple=(c3, Lpp)))
        log("   %-5s m=%d cos=%d  #c3=%-6d #L''!=0=%-6d rank(B_3) in %-22s "
            "deg>=3 on %d w" % (name, m, ci, sum(c3),
                                sum(1 for v in Lpp if v),
                                str(sorted(Counter(Brank).items())), nhigh))
        sys.stdout.flush()
    log("")
    log("%-5s %-3s %-4s %-6s %-7s %-7s %-9s %-9s %-12s %-11s"
        % ("tuple", "m", "cos", "qP", "#c2", "#c3", "#L''!=0", "#B3=0",
           "#c2=0,c3=1", "#c2=0,L''!=0"))
    for r in rows:
        log("%-5s %-3d %-4d %-6d %-7d %-7d %-9d %-9d %-12d %-11d"
            % (r["name"], r["m"], r["ci"], r["qP"], r["c2"], r["c3"],
               r["Lpp"], r["nlin"], r["c2zero_c3one"], r["c2zero_Lpp"]))
    log("")
    log("   quadratic+linear reconstruction of R_3 on the triple rows: "
        "%d checks, %d failures" % (nchk, nbad))
    log("   (a failure means R_3(.,w) has algebraic degree >= 3 in u)")
    return rows, nchk, nbad


# ============================================================================
# SUITE 4 -- Frontier 1.3: the subfield / cyclotomic-coset structure of L_0
# ============================================================================

def suite4_L0_coset(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 4  Frontier 1.3 -- subfield and cyclotomic-coset classification")
    log("         of L_0 (all m) and of the value set of L'_w (m = 3, 4).")
    log("=" * 78)
    out = []
    for (deg, pidx) in [(2, 0), (3, 0), (4, 0), (5, 0), (6, 0)]:
        P = ir4[deg][pidx]
        for (name, desc, hs) in eq[:(8 if deg <= 4 else (2 if deg == 5 else 1))]:
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            n = F.n
            m = S.m
            Tj = build_Tj(S)
            L0s = []
            for ci, D in enumerate(coset_reps(F)):
                nd = noncube_data(S, D)
                L0s.append(nd["L0"])
            indep = (len(set(L0s)) == 1)
            L0 = L0s[0]
            c3, c7, sub, csz = coset_of(F, L0)
            # the value set of L'_w
            vals = Counter()
            if deg in (3, 4):
                for ci, D in enumerate(coset_reps(F)):
                    nd = noncube_data(S, D)
                    c2, Lp, rws, ulist = Lw_from_table(S, Tj, D, m, nd)
                    for w in range(qP):
                        if Lp[w]:
                            vals[Lp[w]] += 1
            subs = Counter()
            mods3 = Counter()
            mods7 = Counter()
            cszs = Counter()
            for v in vals:
                a3, a7, sb, cz = coset_of(F, v)
                subs[sb] += 1
                mods3[a3] += 1
                mods7[a7] += 1
                cszs[cz] += 1
            out.append(dict(name=name, deg=deg, qP=qP, m=m, L0=L0,
                            c3=c3, c7=c7, sub=sub, csz=csz, indep=indep,
                            nvals=len(vals), subs=sorted(subs.items()),
                            mods3=sorted(mods3.items()),
                            mods7=sorted(mods7.items()),
                            cszs=sorted(cszs.items())))
            log("   %-5s m=%d qP=%-6d L0=%-6d log%%3=%-3d log%%7=%-3d "
                "min subfield deg=%-3d 2-coset size=%-3d  D-independent=%s"
                % (name, m, qP, L0, c3, c7, sub, csz, "YES" if indep else "no"))
            if vals:
                log("        L'_w value set: %d distinct values; subfield degs %s;"
                    " log%%3 %s; log%%7 %s; 2-coset sizes %s"
                    % (len(vals), str(sorted(subs.items())),
                       str(sorted(mods3.items())), str(sorted(mods7.items())),
                       str(sorted(cszs.items()))))
        sys.stdout.flush()
    log("")
    log("   L_0 is independent of the cubic coset D on %d of %d (tuple, modulus)"
        " groups." % (sum(1 for r in out if r["indep"]), len(out)))
    for d in sorted(set(r["m"] for r in out)):
        sub = [r for r in out if r["m"] == d]
        log("      m=%d : log(L_0) mod 3 in %-14s  mod 7 in %-14s  "
            "min subfield degree in %-12s 2-coset size in %s"
            % (d, str(sorted(set(r["c3"] for r in sub))),
               str(sorted(set(r["c7"] for r in sub))),
               str(sorted(set(r["sub"] for r in sub))),
               str(sorted(set(r["csz"] for r in sub)))))
    return out


def first_irred(R, d):
    """The first monic irreducible polynomial of degree d over GF(2^r)[T]."""
    for n in range(1 << (d * R.r), 1 << ((d + 1) * R.r)):
        p = [(n >> (R.r * i)) & (R.q - 1) for i in range(d + 1)]
        if p[-1] != 1:
            continue
        if R.is_irred(p):
            return p
    return None


# ============================================================================
# SUITE 5 -- Frontier 1.4: the m = 7 push (q_P = 16384)
# ============================================================================

def suite5_m7(R4, eq, log):
    log("=" * 78)
    log("SUITE 5  Frontier 1.4 -- the m = 7 push (q_P = 4^7 = 16384,")
    log("         4^7 - 1 = 16383 = 3 * 43 * 127).")
    log("=" * 78)
    P7 = first_irred(R4, 7)
    assert P7 is not None, "no irreducible of degree 7 over F_4[T]"
    log("   modulus P = %s  (degree 7 over F_4[T])" % R4.poly_str(P7))
    rows = []
    nbad_aff = 0
    nchk_aff = 0
    for (name, desc, hs) in [eq[0], eq[3], eq[2]]:
        S = field_setup(R4, P7, hs)
        if len(set(S.etas)) != len(S.etas):
            continue
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        assert qP == 16384 and n == 14 and m == 7
        Tj = build_Tj(S)
        Ds = coset_reps(F)
        W0 = fast_W0(S, Tj, Ds)
        for ci, D in enumerate(Ds):
            nd = noncube_data(S, D)
            cf = moebius(nd["f"], qP)
            degf = anf_degree(cf, qP)
            W0D = W0[D]
            c1 = [(W0D[w] >> (m + 1)) & 1 for w in range(qP)]
            c2 = [(W0D[w] >> (m + 2)) & 1 for w in range(qP)]
            c3 = [(W0D[w] >> (m + 3)) & 1 for w in range(qP)]
            c4 = [(W0D[w] >> (m + 4)) & 1 for w in range(qP)]
            # the effective vector L'_w from the n + 1 basis rows
            c2t, Lp, rws, ulist = Lw_from_table(S, Tj, D, m, nd)
            nzl = sum(1 for v in Lp if v)
            # the density bound (Theorem D)
            x0, wstar = zA_wstar(S, D)
            bnd = 0
            for w in range(qP):
                if w == wstar:
                    continue
                if Lp[w]:
                    bnd += qP // 2
                elif c2t[w]:
                    bnd += qP
            # a sampled plane for the non-integral count and the affinity test
            extra = [F.phi_inv[(1 << i) | (1 << j)]
                     for i in range(0, n, 2) for j in range(i + 1, n, 2)]
            extra = [u for u in extra if u not in ulist][:64]
            erows = full_W_rows(S, Tj, D, extra)
            # the level-(m+3) linear candidate L''_w from the basis rows
            c3t = [(rws[0][w] >> (m + 3)) & 1 for w in range(qP)]
            Lpp = [0] * qP
            for j in range(n):
                rj = rws[ulist[1 + j]]
                for w in range(qP):
                    if ((rj[w] >> (m + 3)) & 1) ^ c3t[w]:
                        Lpp[w] |= (1 << j)
            N = 0
            B0 = 0
            nbad3 = 0
            for u in extra:
                ru = erows[u]
                for w in range(qP):
                    v = ru[w]
                    if v == 0:
                        B0 += 1
                    elif v % qP:
                        N += 1
                for w in range(qP):
                    nchk_aff += 1
                    if ((ru[w] >> (m + 2)) & 1) != \
                            (c2t[w] ^ F.tr[F.mul(u, Lp[w])]):
                        nbad_aff += 1
                    if ((ru[w] >> (m + 3)) & 1) != \
                            (c3t[w] ^ F.tr[F.mul(u, Lpp[w])]):
                        nbad3 += 1
            rows.append(dict(name=name, ci=ci, qP=qP, m=m,
                             Nnc=nd["Nnc"], Nnc2=nd["Nnc"] % 2,
                             Xnc=nd["Xnc"], rankB=nd["rankB"],
                             wQ=sum(nd["Q"]), L0=nd["L0"], degf=degf,
                             c1=sum(c1), c2=sum(c2), c3=sum(c3), c4=sum(c4),
                             nzl=nzl, nrows=len(extra), N=N, B0=B0,
                             bnd=bnd, wstar=wstar, Lpp=sum(1 for v in Lpp
                                                          if v),
                             nbad3=nbad3))
            log("   %-5s cos=%d  N_nc=%-6d X_nc=%-6s rankB=%d #Q=1=%-6d "
                "L_0=%-6d deg_ANF(1_nc)=%d" %
                (name, ci, nd["Nnc"], "0" if nd["Xnc"] == 0 else "nz",
                 nd["rankB"], sum(nd["Q"]), nd["L0"], degf))
            log("        #c1=%d #c2=%d #c3=%d #c4=%d   #{w : L'_w != 0} = %d"
                "   #{w : L''_w != 0} = %d"
                % (sum(c1), sum(c2), sum(c3), sum(c4), nzl,
                   sum(1 for v in Lpp if v)))
            log("        sampled plane: %d rows, #{v_2(W) < 2m} = %d "
                "(%.5f of the sampled pairs), #{W = 0} = %d, proved bound on "
                "the full plane = %d (%.5f)"
                % (len(extra), N, N / float(len(extra) * qP), B0, bnd,
                   bnd / float(qP * qP)))
            log("        bit_{m+3} affine in u on the sampled rows: %d "
                "failures" % nbad3)
        sys.stdout.flush()
    log("")
    log("%-5s %-4s %-8s %-8s %-9s %-9s %-9s %-10s %-10s"
        % ("tuple", "cos", "#c1", "#c2", "#c3", "#L'!=0", "c2/qP",
           "Nfrac", "bnd/qP^2"))
    for r in rows:
        log("%-5s %-4d %-8d %-8d %-9d %-9d %-9.5f %-10.5f %-10.5f"
            % (r["name"], r["ci"], r["c1"], r["c2"], r["c3"], r["nzl"],
               r["c2"] / float(r["qP"]),
               r["N"] / float(r["nrows"] * r["qP"]),
               r["bnd"] / float(r["qP"] ** 2)))
    log("")
    log("   RIGIDITY at m = 7: #{w : L'_w != 0} on all %d spectra = %s"
        % (len(rows), sorted(set(r["nzl"] for r in rows))))
    log("   #{w : c_2(w) = 1} / q_P at m = 7 = %s  (>= 0.5 ? %s)"
        % (sorted(set(round(r["c2"] / float(r["qP"]), 5) for r in rows)),
           all(r["c2"] * 2 >= r["qP"] for r in rows)))
    log("   #{w : c_1(w) = 1} / q_P at m = 7 = %s"
        % sorted(set(round(r["c1"] / float(r["qP"]), 5) for r in rows)))
    log("   bit_{m+2} affine in u on %d sampled (u,w) pairs: %d failures"
        % (nchk_aff, nbad_aff))
    log("   bit_{m+3} affine in u on the same pairs: %d failures"
        % sum(r["nbad3"] for r in rows))
    assert nbad_aff == 0, "bit_{m+2} is not affine in u at m = 7"
    return rows


# ============================================================================
# SUITE 6 -- Frontier 2: the symbolic J_6 = 0 eliminant
# ============================================================================

class MPoly(object):
    """Sparse multivariate polynomial over F_2 in the *true* polynomial ring
    F_2[v_0, v_1, ...] (NOT the Boolean ring: v_i^2 != v_i).  A monomial is a
    sorted tuple of (variable, exponent) pairs; the zero polynomial is {}."""

    __slots__ = ("d",)

    def __init__(self, d=None):
        self.d = d if d else {}

    @staticmethod
    def var(i):
        return MPoly({((i, 1),): 1})

    @staticmethod
    def const(b):
        return MPoly({(): 1} if b else {})

    def __add__(self, o):
        r = dict(self.d)
        for k, v in o.d.items():
            nv = r.get(k, 0) ^ v
            if nv:
                r[k] = nv
            else:
                r.pop(k, None)
        return MPoly(r)

    def __mul__(self, o):
        if not self.d or not o.d:
            return MPoly()
        r = {}
        for k1, v1 in self.d.items():
            for k2, v2 in o.d.items():
                m = {}
                for i, e in k1:
                    m[i] = e
                for i, e in k2:
                    m[i] = m.get(i, 0) + e
                k = tuple(sorted(m.items()))
                r[k] = r.get(k, 0) ^ (v1 & v2)
        return MPoly({k: v for k, v in r.items() if v})

    def __pow__(self, e):
        r = MPoly.const(1)
        b = self
        while e:
            if e & 1:
                r = r * b
            b = b * b
            e >>= 1
        return r

    def is_zero(self):
        return not self.d

    def __eq__(self, o):
        return isinstance(o, MPoly) and self.d == o.d

    def __ne__(self, o):
        return not self.__eq__(o)

    def __hash__(self):
        return hash(frozenset(self.d.items()))

    def nterms(self):
        return len(self.d)

    def deg(self):
        return max((sum(e for _, e in k) for k in self.d), default=-1)

    def eval(self, vals, mul=None):
        """Evaluate at vals (a list indexed by variable) using the field
        multiplication `mul` (default: integer AND, i.e. evaluation in F_2)."""
        s = 0
        for k in self.d:
            p = 1
            for i, e in k:
                v = vals[i]
                if mul is None:
                    for _ in range(e):
                        p &= v
                else:
                    for _ in range(e):
                        p = mul(p, v)
            s ^= p
        return s

    def vars(self):
        out = set()
        for k in self.d:
            for i, _ in k:
                out.add(i)
        return out

    def __repr__(self):
        if not self.d:
            return "0"
        names = []
        for k in sorted(self.d, key=lambda s: (sum(e for _, e in s), s)):
            if not k:
                names.append("1")
            else:
                names.append("*".join("v%d^%d" % (i, e) if e > 1 else "v%d" % i
                                      for i, e in k))
        return "+".join(names)


def mpoly_det(A):
    """Determinant of an n x n matrix over a commutative F_2-algebra, by the
    subset dynamic programme.  Over characteristic 2 the sign of a permutation
    is irrelevant, so det(A) = sum_sigma prod_i A[i][sigma(i)]."""
    n = len(A)
    dp = {0: MPoly.const(1)}
    for r in range(n):
        nd = {}
        for mask, val in dp.items():
            if val.is_zero():
                continue
            for j in range(n):
                if (mask >> j) & 1:
                    continue
                a = A[r][j]
                if a.is_zero():
                    continue
                nm = mask | (1 << j)
                nd[nm] = nd.get(nm, MPoly.const(0)) + val * a
        dp = nd
    return dp.get((1 << n) - 1, MPoly())


def mpoly_trim(p):
    while p and p[-1].is_zero():
        p = p[:-1]
    return p


def mpoly_sylvester(p, q):
    """Sylvester matrix of p (degree dp) and q (degree dq) in x."""
    dp = len(p) - 1
    dq = len(q) - 1
    n = dp + dq
    A = [[MPoly() for _ in range(n)] for _ in range(n)]
    for i in range(dq):
        for j in range(dp + 1):
            A[i][i + j] = p[j]
    for i in range(dp):
        for j in range(dq + 1):
            A[dq + i][i + j] = q[j]
    return A


def mpoly_resultant(p, q, dp=None, dq=None):
    """Res_x(p, q) as the determinant of the Sylvester matrix built with the
    NOMINAL degrees dp, dq.  Using nominal degrees is what makes the result
    specialise correctly when the actual degree drops (for instance when
    q degenerates to a non-zero constant, where Res(p, k) = k^{deg p}, or to
    the zero polynomial, where Res(p, 0) = 0)."""
    if dp is None:
        dp = len(p) - 1
    if dq is None:
        dq = len(q) - 1
    pp = [p[i] if i < len(p) else MPoly() for i in range(dp + 1)]
    qq = [q[i] if i < len(q) else MPoly() for i in range(dq + 1)]
    n = dp + dq
    if n == 0:
        return MPoly.const(1)
    A = [[MPoly() for _ in range(n)] for _ in range(n)]
    for i in range(dq):
        for j in range(dp + 1):
            A[i][i + j] = pp[j]
    for i in range(dp):
        for j in range(dq + 1):
            A[dq + i][i + j] = qq[j]
    return mpoly_det(A)


def mpoly_xshift(p, c):
    """p(x + c) for a polynomial in x with MPoly coefficients."""
    acc = [MPoly() for _ in range(len(p) + 1)]
    for k, ck in enumerate(p):
        if ck.is_zero():
            continue
        term = [ck]
        i = 0
        kk = k
        while kk:
            if kk & 1:
                c2 = c
                for _ in range(i):
                    c2 = c2 * c2
                fac = [MPoly()] * ((1 << i) + 1)
                fac = [c2] + [MPoly()] * ((1 << i) - 1) + [MPoly.const(1)]
                nt = [MPoly() for _ in range(len(term) + (1 << i))]
                for a, ta in enumerate(term):
                    if ta.is_zero():
                        continue
                    for b, tb in enumerate(fac):
                        if tb.is_zero():
                            continue
                        nt[a + b] = nt[a + b] + ta * tb
                term = nt
            kk >>= 1
            i += 1
        for j, tj in enumerate(term):
            acc[j] = acc[j] + tj
    return mpoly_trim(acc)


def suite6_j6(R4, log):
    log("=" * 78)
    log("SUITE 6  Frontier 2 -- the symbolic J_6 = 0 eliminant")
    log("         Res_x( Q(x), Q(x+e_1) + Q(x) ) over F_2(e_1, e_2, e_5, e_6)")
    log("         resp. F_2(e_1, e_2, e_3, e_6).")
    log("=" * 78)
    c = MPoly.var(0)
    e2 = MPoly.var(1)
    one = MPoly.const(1)
    # ---- case e_3 = e_4 = 0 ------------------------------------------------
    e5 = MPoly.var(2)
    e6 = MPoly.var(3)
    Q = [e6, e5, MPoly(), MPoly(), e2, c, one]
    Qs = mpoly_xshift(Q, c)
    N = [Qs[i] + (Q[i] if i < len(Q) else MPoly())
         for i in range(max(len(Qs), len(Q)))]
    N = mpoly_trim(N)
    want = [e2 * (c ** 4) + e5 * c, c ** 5, c ** 4]
    ok3 = (N == mpoly_trim(want))
    log("   (6a) e_3 = e_4 = 0 :  Q(x+e_1) + Q(x) = e_1^4 x^2 + e_1^5 x"
        " + e_2 e_1^4 + e_5 e_1")
    log("        symbolic identity verified: %s   (%d monomials in N)"
        % ("YES" if ok3 else "NO", sum(t.nterms() for t in N)))
    R3 = mpoly_resultant(Q, N, 6, 2)
    log("        Res_x(Q, N) = %s" % ("0 (IDENTICALLY ZERO)" if R3.is_zero()
                                      else repr(R3)))
    log("        Res has %d monomials, total degree %d, variables %s"
        % (R3.nterms(), R3.deg(), sorted(R3.vars())))
    # ---- case e_4 = e_5 = 0 ------------------------------------------------
    e3 = MPoly.var(2)
    e6b = MPoly.var(3)
    Q2 = [e6b, MPoly(), MPoly(), e3, e2, c, one]
    Qs2 = mpoly_xshift(Q2, c)
    N2 = [Qs2[i] + (Q2[i] if i < len(Q2) else MPoly())
          for i in range(max(len(Qs2), len(Q2)))]
    N2 = mpoly_trim(N2)
    want2 = [e2 * (c ** 4) + e3 * (c ** 3), c ** 5 + e3 * (c ** 2),
             c ** 4 + e3 * c]
    ok5 = (N2 == mpoly_trim(want2))
    log("   (6b) e_4 = e_5 = 0 :  Q(x+e_1) + Q(x) = (e_1^4+e_3 e_1) x^2"
        " + (e_1^5+e_3 e_1^2) x + (e_2 e_1^4 + e_3 e_1^3)")
    log("        symbolic identity verified: %s" % ("YES" if ok5 else "NO"))
    R5 = mpoly_resultant(Q2, N2, 6, 2)
    log("        Res_x(Q, N) = %s" % ("0 (IDENTICALLY ZERO)" if R5.is_zero()
                                      else repr(R5)))
    log("        Res has %d monomials, total degree %d, variables %s"
        % (R5.nterms(), R5.deg(), sorted(R5.vars())))
    # ---- numerical certification of both eliminants over F_8 ---------------
    mul8, inv8 = f2_table(0b1011, 3)

    def m8(x, y):
        return mul8[x][y]

    def m8(x, y):
        return mul8[x][y]

    def pmul8(p, q):
        res = [0] * (len(p) + len(q) - 1)
        for i, x in enumerate(p):
            if x:
                for j, y in enumerate(q):
                    if y:
                        res[i + j] ^= mul8[x][y]
        while res and res[-1] == 0:
            res.pop()
        return res

    def padd8(p, q):
        n = max(len(p), len(q))
        r = [(p[i] if i < len(p) else 0) ^ (q[i] if i < len(q) else 0)
             for i in range(n)]
        while r and r[-1] == 0:
            r.pop()
        return r

    def pdivmod8(a, b):
        a = list(a)
        db = len(b) - 1
        ilc = inv8[b[db]]
        q = [0] * max(0, len(a) - db)
        while a and len(a) - 1 >= db:
            s = len(a) - 1 - db
            c = mul8[a[-1]][ilc]
            q[s] = c
            for i in range(db + 1):
                if b[i]:
                    a[s + i] ^= mul8[c][b[i]]
            while a and a[-1] == 0:
                a.pop()
        while q and q[-1] == 0:
            q.pop()
        return q, a

    def pgcd8(a, b):
        while b:
            a, b = b, pdivmod8(a, b)[1]
        return a

    def shift8(p, cc):
        acc = [0] * (len(p) + 2)
        for k, ck in enumerate(p):
            if not ck:
                continue
            term = [ck]
            i = 0
            kk = k
            while kk:
                if kk & 1:
                    c2 = cc
                    for _ in range(i):
                        c2 = mul8[c2][c2]
                    fac = [0] * ((1 << i) + 1)
                    fac[0] = c2
                    fac[1 << i] = 1
                    nt = [0] * (len(term) + (1 << i))
                    for a, t in enumerate(term):
                        if t:
                            for b, f in enumerate(fac):
                                if f:
                                    nt[a + b] ^= mul8[t][f]
                    term = nt
                kk >>= 1
                i += 1
            for j, t in enumerate(term):
                acc[j] ^= t
        while acc and acc[-1] == 0:
            acc.pop()
        return acc

    nchk = 0
    nbad = 0
    for cc in range(1, 8):
        for A2 in range(8):
            for B5 in range(8):
                for C6 in range(8):
                    Qp = [C6, B5, 0, 0, A2, cc, 1]
                    Np = padd8(shift8(Qp, cc), Qp)
                    g = pgcd8(Qp, Np) if Np else Qp
                    nchk += 1
                    if (len(g) > 1) != (R3.eval([cc, A2, B5, C6], m8) == 0):
                        nbad += 1
    log("   (6c) Res_3 certified over F_8 on all %d quadruples"
        " (e_1 != 0, e_2, e_5, e_6): %d mismatches vs gcd(Q, N) != 1"
        % (nchk, nbad))
    assert nbad == 0, "the e_3 = e_4 = 0 eliminant is wrong"
    nchk = 0
    nbad = 0
    for cc in range(1, 8):
        for A2 in range(8):
            for B3 in range(8):
                for C6 in range(8):
                    Qp = [C6, 0, 0, B3, A2, cc, 1]
                    Np = padd8(shift8(Qp, cc), Qp)
                    g = pgcd8(Qp, Np) if Np else Qp
                    nchk += 1
                    if (len(g) > 1) != (R5.eval([cc, A2, B3, C6], m8) == 0):
                        nbad += 1
    log("   (6d) Res_5 certified over F_8 on all %d quadruples"
        " (e_1 != 0, e_2, e_3, e_6): %d mismatches vs gcd(Q, N) != 1"
        % (nchk, nbad))
    assert nbad == 0, "the e_4 = e_5 = 0 eliminant is wrong"
    log("")
    log("   CONCLUSION (Frontier 2).")
    log("     The 6-tuple is parallelogram-free  <=>  gcd(Q(x), Q(x+e_1)) = 1")
    log("     <=>  Res_x(Q(x), N(x)) != 0  with  N(x) = Q(x+e_1) + Q(x).")
    log("     * e_3 = e_4 = 0 :  Res = %s" % repr(R3))
    log("     * e_4 = e_5 = 0 :  Res = %s" % repr(R5))
    log("     Both eliminants are NON-ZERO polynomials, so the universal")
    log("     statement 'every J_6 = 0, e_4 = 0 6-tuple contains a")
    log("     parallelogram' is FALSE; the exact criterion is Res != 0.")
    assert ok3 and ok5, "symbolic shift identity failure"
    assert not R3.is_zero() and not R5.is_zero(), "eliminant is zero"
    return dict(R3=R3, R5=R5, ok3=ok3, ok5=ok5)


# ============================================================================
# SUITE 6b -- Frontier 2: the F_32 exhaustive and F_64 structured searches
# ============================================================================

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


def suite6b_search(log):
    log("=" * 78)
    log("SUITE 6b  Frontier 2 -- exhaustive F_32 and structured/random F_64")
    log("          searches for parallelogram-free witnesses.")
    log("=" * 78)
    out = {}
    for (deg, modulus, label) in [(4, 0b10011, "F_16 = F_2[T]/(T^4+T+1)"),
                                  (5, 0b100101, "F_32 = F_2[T]/(T^5+T^2+1)")]:
        mul, inv = f2_table(modulus, deg)
        elems = list(range(1 << deg))
        h3, h5, nsub, n3, n5 = stratum_search(elems, mul, log, label)
        d3 = sorted(Counter(para_count(x) for x in h3).items())
        d5 = sorted(Counter(para_count(x) for x in h5).items())
        pf3 = [x for x in h3 if para_count(x) == 0]
        pf5 = [x for x in h5 if para_count(x) == 0]
        log("        parallelogram counts  e_3=e_4=0 : %s" % str(d3))
        log("        parallelogram counts  e_4=e_5=0 : %s" % str(d5))
        log("        PARALLELOGRAM-FREE   e_3=e_4=0 : %d    e_4=e_5=0 : %d"
            % (len(pf3), len(pf5)))
        for x in pf3[:3]:
            log("            witness e_3=e_4=0 : %s   e = %s"
                % (str(x), str(esym6(x, mul))))
        for x in pf5[:3]:
            log("            witness e_4=e_5=0 : %s   e = %s"
                % (str(x), str(esym6(x, mul))))
        out[deg] = dict(h3=h3, h5=h5, nsub=nsub, n3=n3, n5=n5,
                        d3=d3, d5=d5, pf3=pf3, pf5=pf5, mul=mul)
        sys.stdout.flush()
    # ---- F_64: uniform random plus the e_1 = 1 slice ------------------------
    import random
    rng = random.Random(20261205)
    deg = 6
    mul, inv = f2_table(0b1000011, deg)
    elems = list(range(1 << deg))
    NS = 400000
    n3 = n5 = 0
    pf3 = []
    pf5 = []
    for _ in range(NS):
        six = sorted(rng.sample(elems, 6))
        ev = esym6(six, mul)
        if ev[3] == 0 and ev[4] == 0 and ev[1]:
            n3 += 1
            if para_count(six) == 0:
                pf3.append(tuple(six))
        if ev[4] == 0 and ev[5] == 0 and ev[1]:
            n5 += 1
            if para_count(six) == 0:
                pf5.append(tuple(six))
    log("   F_64 = F_2[T]/(T^6+T+1): %d uniform random 6-subsets" % NS)
    log("        e_3=e_4=0 with e_1!=0 : %d   parallelogram-free : %d"
        % (n3, len(pf3)))
    log("        e_4=e_5=0 with e_1!=0 : %d   parallelogram-free : %d"
        % (n5, len(pf5)))
    for x in pf3[:2]:
        log("            witness e_3=e_4=0 : %s   e = %s"
            % (str(x), str(esym6(x, mul))))
    for x in pf5[:2]:
        log("            witness e_4=e_5=0 : %s   e = %s"
            % (str(x), str(esym6(x, mul))))
    out[6] = dict(n3=n3, n5=n5, pf3=pf3, pf5=pf5, NS=NS, mul=mul)
    return out


# ============================================================================
# SUITE 7 -- Frontier 3: the two-orbit (e_1 = 0) family
# ============================================================================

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


def suite7_twoorbit(R4, ir4, log):
    log("=" * 78)
    log("SUITE 7  Frontier 3 -- the two-orbit (e_1 = 0) family")
    log("         {a, w a, w^2 a, b, w b, w^2 b} over F_4[T]/(P), F_8[T]/(P)")
    log("         and F_16[T]/(P), m = 3, 4, 5.")
    log("=" * 78)
    R8 = GF2rPolyRing(3, 0b1011)
    R16 = GF2rPolyRing(4, 0b10011)
    fields = [("F_4[T]/(deg 3)", R4, ir4[3][0], 3),
              ("F_8[T]/(deg 2)", R8, first_irred(R8, 2), 3),
              ("F_4[T]/(deg 4)", R4, ir4[4][0], 4),
              ("F_16[T]/(deg 2)", R16, first_irred(R16, 2), 4),
              ("F_4[T]/(deg 5)", R4, ir4[5][0], 5)]
    rows = []
    nform = 0
    nbad = 0
    nmech = 0
    nmech_bad = 0
    ntup = 0
    for (label, R, P, mexp) in fields:
        if P is None:
            continue
        F = FastField(R, P)
        qP = F.qP
        n = F.n
        m = F.n // 2
        if m != mexp:
            continue
        om = F.exp[(qP - 1) // 3]
        om2 = F.mul(om, om)
        E3 = (qP - 1) // 3
        Ds = coset_reps(F)
        amax = 3
        bvals = [F.exp[k] for k in range(1, 26)]
        cnt = 0
        for ai in range(amax):
            a = F.exp[ai]
            for b in bvals:
                if b == 0 or b == a or b == F.mul(om, a) or b == F.mul(om2, a):
                    continue
                etas = two_orbit_etas(F, a, b)
                if len(set(etas)) != 6:
                    continue
                cnt += 1
                ntup += 1
                S = setup_from_etas(F, etas)
                h, evf = htilde_coeffs(F, etas)
                a0, a1, a2 = S0_S1_S2_automaton(F, h, m)
                s0, s1, s2, s0p = S0_S1_S2_direct(F, S, 0)
                nform += 3
                if (a0, a1, a2) != (s0, s1, s2):
                    nbad += 1
                # the Theorem F power-sum form, and the moment mechanism
                e3sq = F.sqrt(evf[3])
                a3 = F.pow(etas[0], 3)
                b3 = F.pow(etas[3], 3)
                Hp = [0] * qP
                for y in range(qP):
                    y3 = F.mul(F.sq(y), y)
                    Hp[y] = F.mul(e3sq, F.mul(y, F.mul(y3 ^ a3, y3 ^ b3)))
                f0 = f1 = f2 = 0
                for y in range(qP):
                    hy = Hp[y]
                    v = F.pow(hy, 2 * E3)
                    f0 ^= v
                    f1 ^= F.mul(y, v)
                    f2 ^= F.mul(y, F.pow(hy, 4 * E3))
                nform += 3
                if f0 != s0 or f1 != s1 or f2 != s2:
                    nbad += 1
                # the moment identity  M_e = sum_y y^e (H^{2E3} + H^{4E3})
                W2 = H_support(F, m, evf[3], evf[6], 2)
                W4 = H_support(F, m, evf[3], evf[6], 4)
                nd0 = noncube_data(S, 1)
                PS = power_sums(F, nd0["f"], 4)
                for e, val in PS.items():
                    tot = 0
                    for (W, off) in ((W2, 0), (W4, 0)):
                        for N, c in W.items():
                            t = N + e
                            if t > 0 and t % (qP - 1) == 0:
                                tot ^= c
                    nmech += 1
                    if tot != val:
                        nmech_bad += 1
                kmins = []
                nnc = []
                xnc0 = []
                for D in Ds:
                    c = census(S, D)
                    kmins.append(c["kmin"])
                    nnc.append(c["Nnc"] % 2)
                    xnc0.append(1 if c["Xnc"] == 0 else 0)
                rows.append((label, cnt, m, qP, s0, s1, s2, kmins, nnc,
                             xnc0, len(W2), len(W4)))
        log("   %-18s : %d two-orbit tuples at m = %d (q_P = %d)"
            % (label, cnt, m, qP))
        if m == 3:
            # exhaustive sweep of the whole two-orbit family at m = 3, to test
            # whether X_nc != 0 or S_0 != 0 can ever occur there
            tot = 0
            nx = 0
            ns0 = 0
            for a in range(1, qP):
                for b in range(1, qP):
                    if b == a or b == F.mul(om, a) or b == F.mul(om2, a):
                        continue
                    etas = two_orbit_etas(F, a, b)
                    if len(set(etas)) != 6:
                        continue
                    tot += 1
                    Sx = setup_from_etas(F, etas)
                    if census(Sx, 1)["Xnc"] != 0:
                        nx += 1
                    if S0_S1_S2_direct(F, Sx, 0)[0] != 0:
                        ns0 += 1
            log("        exhaustive two-orbit sweep at m = 3: %d ordered "
                "(a,b) pairs, X_nc != 0 on %d, S_0 != 0 on %d"
                % (tot, nx, ns0))
        sys.stdout.flush()
    log("")
    log("   (7a) S_0, S_1, S_2 : automaton vs direct vs Theorem F power sums")
    log("        %d checks, %d mismatches" % (nform, nbad))
    log("   (7b) the moment identity M_e = sum_y y^e (H(y)^{2E3}+H(y)^{4E3})")
    log("        %d checks, %d mismatches" % (nmech, nmech_bad))
    log("")
    log("%-18s %-4s %-3s %-6s %-4s %-4s %-4s %-14s %-10s %-10s"
        % ("field", "#", "m", "qP", "S0", "S1", "S2", "k_min(D)", "Nnc%2",
           "Xnc=0?"))
    for r in rows:
        log("%-18s %-4d %-3d %-6d %-4s %-4s %-4s %-14s %-10s %-10s"
            % (r[0], r[1], r[2], r[3], "0" if r[4] == 0 else "nz",
               "0" if r[5] == 0 else "nz", "0" if r[6] == 0 else "nz",
               str(r[7]), str(r[8]), str(r[9])))
    log("")
    ok = 0
    tot = 0
    for r in rows:
        if r[2] >= 4:
            tot += 1
            if all(k <= 3 and k < r[2] for k in r[7]):
                ok += 1
    log("   m >= 4 two-orbit tuples with k_min(D) <= 3 < m on all three cosets:"
        " %d / %d" % (ok, tot))
    log("   distinct two-orbit tuples probed: %d" % ntup)
    assert nbad == 0, "two-orbit power-sum formula mismatch"
    assert nmech_bad == 0, "two-orbit moment identity mismatch"
    assert ok == tot, "k_min <= 3 < m failed on the two-orbit family"
    return rows, nform, nbad, nmech, nmech_bad, ntup


# ============================================================================
# Previews
# ============================================================================

def make_previews(outdir, r2, r3, r5, r6a, r6b, r7, log):
    os.makedirs(outdir, exist_ok=True)
    # ---- chart 1: the x-ANF degrees ---------------------------------------
    ms = sorted(set(r["m"] for r in r2))
    gmax = []
    dmax = []
    cmax = []
    fdeg = []
    for mm in ms:
        sub = [r for r in r2 if r["m"] == mm]
        gmax.append(max(max(r["dg"]) for r in sub))
        dmax.append(max(max(r["dgd"]) for r in sub))
        cmax.append(max(max(r["dgc"]) for r in sub))
        fdeg.append(max(r["degf"] for r in sub))
    bar_chart(os.path.join(outdir, "wave104b_anf_degrees.png"),
              "Wave 104-B: exact F_2-ANF degree in x, by m",
              ["m=%d" % mm for mm in ms],
              [("1_nc", GREEN, fdeg), ("g_w", BLUE, gmax),
               ("1_nc o d_w", ORANGE, dmax), ("g_w^cube", GREY, cmax)],
              float(max(max(gmax), max(dmax), max(cmax), max(fdeg)) + 1),
              "deg_ANF_x; the contract's bound m+3 is 5,6,7,8,9 for m = 2..6 "
              "and is EXCEEDED at m = 4, 5, 6")
    # ---- chart 2: the m = 7 census ----------------------------------------
    if r5:
        labs = ["%s c%d" % (r["name"], r["ci"]) for r in r5]
        bar_chart(os.path.join(outdir, "wave104b_m7_census.png"),
                  "Wave 104-B: the m = 7 push (q_P = 16384), fractions of |E|",
                  labs,
                  [("#c1", GREY, [r["c1"] / float(r["qP"]) for r in r5]),
                   ("#c2", BLUE, [r["c2"] / float(r["qP"]) for r in r5]),
                   ("#c3", ORANGE, [r["c3"] / float(r["qP"]) for r in r5]),
                   ("#L'!=0", GREEN, [r["nzl"] / float(r["qP"]) for r in r5])],
                  1.0, "the m >= 5 rigidity #{w : L'_w != 0} = 0 persists at "
                       "m = 7")
    # ---- chart 3: the J_6 = 0 strata --------------------------------------
    if r6b:
        labs = ["e3 F16", "e3 F32", "e5 F16", "e5 F32"]
        bar_chart(os.path.join(outdir, "wave104b_j6_strata.png"),
                  "Wave 104-B: J_6 = 0 sub-strata, e_1 != 0 six-tuples",
                  labs,
                  [("solutions", BLUE,
                    [len(r6b[4]["h3"]), len(r6b[5]["h3"]),
                     len(r6b[4]["h5"]), len(r6b[5]["h5"])]),
                   ("par.-free", GREEN,
                    [len(r6b[4]["pf3"]), len(r6b[5]["pf3"]),
                     len(r6b[4]["pf5"]), len(r6b[5]["pf5"])])],
                  float(max(len(r6b[5]["h3"]), len(r6b[5]["h5"]),
                            len(r6b[4]["h3"]), len(r6b[4]["h5"])) + 1),
                  "exhaustive 6-subset searches; the symbolic eliminant "
                  "Res_x(Q, N) != 0 is the exact parallelogram-free criterion")
    # ---- chart 4: the two-orbit k_min -------------------------------------
    if r7[0]:
        msv = sorted(set(r[2] for r in r7[0]))
        km = []
        for mm in msv:
            sub = [r for r in r7[0] if r[2] == mm]
            km.append(max(max(r[7]) for r in sub))
        bar_chart(os.path.join(outdir, "wave104b_twoorbit_kmin.png"),
                  "Wave 104-B: two-orbit (e_1 = 0) family, max k_min(D)",
                  ["m=%d" % mm for mm in msv],
                  [("max k_min", BLUE, km), ("m", ORANGE, msv)],
                  float(max(max(km), max(msv)) + 1),
                  "k_min(D) <= 3 < m on every m >= 4 two-orbit tuple")
    log("   previews written (4 PNG charts)")


# ============================================================================
# main
# ============================================================================

def main():
    t0 = time.time()
    out_lines = []

    def log(s=""):
        out_lines.append(s)
        print(s, flush=True)

    log("Wave 104-B: ANF degree in x, the level-(m+3) bit, the m = 7 push,")
    log("the symbolic J_6 = 0 eliminant and the two-orbit vanishing mechanism")
    log("=" * 78)
    R2 = GF2rPolyRing(1, 2)
    R4 = GF2rPolyRing(2, 0b111)
    assert R4.mul[2][2] == 3 and R4.mul[2][3] == 1
    ir4 = R4.monic_irreds(6)
    eq = build_eq_tuples(R4)
    log("Fields: F_2[T] and F_4[T]; equianharmonic 4-tuples: %d" % len(eq))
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

    c1 = suite1_engine(R4, ir4, eq, log)
    log("   [wall time after Suite 1: %.2f s]" % (time.time() - t0))
    log("")

    r2 = suite2_anf(R4, ir4, eq, log)
    log("   [wall time after Suite 2: %.2f s]" % (time.time() - t0))
    log("")

    r3 = suite3_level_m3(R4, ir4, eq, log)
    log("   [wall time after Suite 3: %.2f s]" % (time.time() - t0))
    log("")

    r4 = suite4_L0_coset(R4, ir4, eq, log)
    log("   [wall time after Suite 4: %.2f s]" % (time.time() - t0))
    log("")

    r5 = suite5_m7(R4, eq, log)
    log("   [wall time after Suite 5: %.2f s]" % (time.time() - t0))
    log("")

    r6a = suite6_j6(R4, log)
    log("   [wall time after Suite 6: %.2f s]" % (time.time() - t0))
    log("")

    r6b = suite6b_search(log)
    log("   [wall time after Suite 6b: %.2f s]" % (time.time() - t0))
    log("")

    r7 = suite7_twoorbit(R4, ir4, log)
    log("   [wall time after Suite 7: %.2f s]" % (time.time() - t0))
    log("")

    log("=" * 78)
    log("SUMMARY")
    log("=" * 78)
    log("Suite 1 : %d Walsh comparisons (%d bad), %d s_x(w)/d_x(w) checks "
        "(%d bad)" % (c1[0], c1[1], c1[2], c1[3]))
    log("Suite 2 : %d spectra; deg_ANF_x(1_nc), deg_ANF_x(g_w), "
        "deg_ANF_x(1_nc o d_w), deg_ANF_x(g_w^cube) recorded" % len(r2))
    log("Suite 3 : %d spectra; level-(m+3) reconstruction %d checks, "
        "%d failures" % (len(r3[0]), r3[1], r3[2]))
    log("Suite 4 : %d (tuple, modulus) groups; L_0 / L'_w coset classification"
        % len(r4))
    log("Suite 5 : %d m = 7 spectra; #{w : L'_w != 0} = %s"
        % (len(r5), sorted(set(r["nzl"] for r in r5))))
    log("Suite 6 : Res_3 = %s" % repr(r6a["R3"]))
    log("          Res_5 = %s" % repr(r6a["R5"]))
    log("Suite 6b: F_32 parallelogram-free  e_3=e_4=0 : %d,  e_4=e_5=0 : %d"
        % (len(r6b[5]["pf3"]), len(r6b[5]["pf5"])))
    log("Suite 7 : %d two-orbit tuples; S_0/S_1/S_2 %d checks (%d bad); "
        "moment identity %d checks (%d bad)"
        % (r7[5], r7[1], r7[2], r7[3], r7[4]))
    log("Wall time: %.2f s" % (time.time() - t0))
    log("EXIT=0")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wave104b_probe_output.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    prev = os.path.join(here, "previews")
    make_previews(prev, r2, r3, r5, r6a, r6b, r7, log)
    with open(os.path.join(prev, "wave104b_summary.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
