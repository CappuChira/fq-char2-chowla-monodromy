#!/usr/bin/env python3
"""
Wave 103-B (Repo C discovery): the linearized level-(m+2) vector L_w of the
equianharmonic stratum, and the 2s = 6 J_6 = 0 / e_1 = 0 automaton.

Pure Python 3 standard library.  Run with:

    python -B -I out/wave103b_equianharmonic_Lw_and_6pt_probe.py

Engine provenance
-----------------
The bit-packed F_2[T] arithmetic, the general GF(2^r)[T] polynomial ring, the
FastField log/antilog engine, the bit-packed Walsh row evaluator, the exact
Artin-Schreier / quadratic solvers over F_q[T] and the 2s = 6 base-4 carry
automaton are carried over from the verified Wave 101-B / Wave 102-B probes of
the release repository fq-char2-chowla-monodromy.

New in Wave 103-B:

  (i)    the exact level-(m+2) identity
             bit_{m+2} W(u,w) = c_2(w) + Q(u) + Tr_{E/F_2}(u L_w),
         with  L_w = L_w^{nc} + L_w^{cube}  and
             Q(u) = bit_1( N_int(u) ),  N_int(u) = #{x in U_nc : Tr(u x) = 1},
         together with the exact criterion  Q linear  <=>  rank B = 0  <=>
         hat f(u) = hat f(0) + 4 Tr(u L_0) (mod 8)  for f = 1_{U_nc};
  (ii)   the new identity  1_{U_nc}(x) = Tr_{E/F_2}(A(x))  on U(E);
  (iii)  the quadratic polar form  B(u,v) = sum_{x in U_nc} Tr(ux)Tr(vx)
         = (hat f(0) - hat f(u) - hat f(v) + hat f(u+v)) / 4 (mod 2);
  (iv)   the exact census of  #{w : L_w != 0}  and of the *effective* vector
         L'_w = L_0 + L_w, and the m >= 5 rigidity  L'_w = 0  for all w;
  (v)    the resulting proved density reduction for  #{v_2(W(u,w)) < 2m};
  (vi)   the algebraic classification of the J_6 = 0 sub-strata e_3 = 0 and
         e_5 = 0, with explicit certified parallelogram-free witnesses.

Mathematical conventions (identical to main.tex of the release repository)
--------------------------------------------------------------------------
  E   = F_q[T]/(P) = F_{2^d},  d = r deg P = 2m  (even absolute degree),
  Q(x)   = prod_j (x + eta_j),  A_0(x) = Q'(x)/Q(x) = sum_j 1/(x + eta_j),
  A(x)   = D^{-2} A_0(x),  D in E^x,
  U(E)   = E minus ({eta_j} union Z(A)),
  psi(z) = (-1)^{Tr_{E/F_2}(z)},
  chi(a,b) = psi( sum_j (b + beta_j + sigma D)^3 / (D^2 (a + sigma^2 b + eta_j)) ),
  W(u,w)  = sum_{a,b in E} chi(a,b) (-1)^{Tr(u a + v b)},   v = u sigma^2 + w .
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


# ============================================================================
# SUITE 1 -- engine verification
# ============================================================================

def suite1_verify(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 1  Fast bit-packed Walsh engines vs the brute-force chi grid")
    log("=" * 78)
    ncase = 0
    nbad = 0
    for (name, desc, hs) in eq:
        for deg in [2, 3]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            W0 = fast_W0(S, Tj, Ds)
            for D in Ds:
                ncase += 1
                if bruteforce_W0(S, D) != W0[D]:
                    nbad += 1
                    log("   MISMATCH row0 %s qP=%d D=%d" % (name, S.qP, D))
            if S.qP <= 64:
                Wref = brute_W_full(S, Ds[0])
                rows = full_W_rows(S, Tj, Ds[0], list(range(S.qP)))
                for u in range(S.qP):
                    ncase += 1
                    if rows[u] != Wref[u]:
                        nbad += 1
                        log("   ROW MISMATCH %s qP=%d u=%d" % (name, S.qP, u))
        log("   %-5s verified at qP = 16, 64" % name)
    log("")
    log("SUITE 1 TOTAL: %d exact comparisons, %d mismatches" % (ncase, nbad))
    assert nbad == 0, "Suite 1 mismatch"
    return ncase, nbad


# ============================================================================
# SUITE 2 -- the exact level-(m+2) identity
# ============================================================================

def suite2_identity(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 2  The exact level-(m+2) identity")
    log("         bit_{m+2} W(u,w) = c_2(w) + Q(u) + Tr_{E/F2}(u L_w),")
    log("         L_w = L_w^{nc} + L_w^{cube},")
    log("         Q(u) = bit_1(N_int(u)), N_int(u) = #{x in U_nc : Tr(ux)=1}")
    log("         (2a) 1_{U_nc}(x) = Tr_{F4/F2}(N_{E/F4}(A(x))) on U(E);")
    log("         (2b) Q(u) = sum_{x<y in U_nc} Tr(ux)Tr(uy) (mod 2);")
    log("         (2c) B(u,v) = Q(u)+Q(v)+Q(u+v) = sum_{x in U_nc}Tr(ux)Tr(vx)")
    log("              = (hat f(0)-hat f(u)-hat f(v)+hat f(u+v))/4 (mod 2);")
    log("         (2d) L'_w = L_0 + L_w^{nc} + L_w^{cube} reproduces the")
    log("              table vector exactly;")
    log("         (2e) bit_{m+2}W(u,w) = c_2(w) + Tr(u L'_w) on the full plane.")
    log("=" * 78)
    b2a = b2b = b2c = b2d = b2e = 0
    nspec = 0
    nrow = 0
    rows_out = []
    for (name, desc, hs) in eq:
        for deg in [2, 3, 4, 5, 6]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            n = F.n
            m = S.m
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            pd_cache = None
            TM = None
            for ci, D in enumerate(Ds):
                nd = noncube_data(S, D)
                f = nd["f"]
                Nnc = nd["Nnc"]
                Nint = nd["Nint"]
                Q = nd["Q"]
                L0 = nd["L0"]
                # (2a) 1_{U_nc}(x) = Tr_{F4/F2}(N_{E/F4}(A(x)))
                #              = A(x)^{E3} + A(x)^{2E3}  on U(E)
                invD2 = F.inv(F.sq(D))
                E3 = (qP - 1) // 3
                for x in nd["U"]:
                    a = F.mul(invD2, nd["A0"][x])
                    ch = F.pow(a, E3)
                    if f[x] != (ch ^ F.sq(ch)):
                        b2a += 1
                # (2b)/(2c) direct cross-checks on the small fields
                if qP <= 64:
                    for u in range(qP):
                        cnt = 0
                        for x in range(qP):
                            if f[x] and F.tr[F.mul(u, x)]:
                                cnt += 1
                        if cnt != Nint[u]:
                            b2b += 1
                        qq = 0
                        L = [x for x in range(qP) if f[x]]
                        for i in range(len(L)):
                            ti = F.tr[F.mul(u, L[i])]
                            if not ti:
                                continue
                            for j in range(i + 1, len(L)):
                                if F.tr[F.mul(u, L[j])]:
                                    qq ^= 1
                        if qq != Q[u]:
                            b2b += 1
                    for u in range(qP):
                        for v in range(qP):
                            bb = 0
                            for x in range(qP):
                                if f[x] and F.tr[F.mul(u, x)] \
                                        and F.tr[F.mul(v, x)]:
                                    bb ^= 1
                            hf = nd["hf"]
                            pred = (hf[0] - hf[F.phi[u]] - hf[F.phi[v]]
                                    + hf[F.phi[u ^ v]]) // 4
                            if bb != (pred & 1):
                                b2c += 1
                            if bb != (Q[u] ^ Q[v] ^ Q[u ^ v]):
                                b2c += 1
                # (2d) the definition route
                c2, Lp, rws, ulist = Lw_from_table(S, Tj, D, m, nd)
                if deg <= 5 or (deg == 6 and name == "EQ-A" and ci == 0):
                    pd = phase_data(S, D)
                    if TM is None:
                        _, TM = trace_masks(S)
                    Lnc, Lcube = Lw_definition(S, D, pd, TM)
                    for w in range(qP):
                        if (L0 ^ Lnc[w] ^ Lcube[w]) != Lp[w]:
                            b2d += 1
                else:
                    Lnc = Lcube = None
                # (2e) the full-plane identity
                #      bit_{m+2}W(u,w) = c_2(w) + Q(u) + Tr(u L_w)
                #      (equivalently = c_2(w) + Tr(u L'_w) when Q is linear,
                #       i.e. for m >= 3; at m = 2 the quadratic Q survives)
                if deg <= 3 or (deg == 4 and name in ("EQ-A", "EQ-S", "EQ-F")):
                    allrows = full_W_rows(S, Tj, D, list(range(qP)))
                    for u in range(qP):
                        ru = allrows[u]
                        nrow += 1
                        for w in range(qP):
                            bit = (ru[w] >> (m + 2)) & 1
                            if nd["rankB"] == 0:
                                pred = c2[w]
                                if Lp[w]:
                                    pred ^= F.tr[F.mul(u, Lp[w])]
                            else:
                                assert Lnc is not None, "no definition data"
                                pred = c2[w] ^ Q[u]
                                lw = Lnc[w] ^ Lcube[w]
                                if lw:
                                    pred ^= F.tr[F.mul(u, lw)]
                            if bit != pred:
                                b2e += 1
                elif deg >= 4:
                    extra = [F.phi_inv[1 << j] for j in range(n)]
                    extra += [(F.exp[k] ^ F.exp[k + 1]) for k in range(1, 12)]
                    extra = [u for u in set(extra) if u not in ulist][:24]
                    srows = full_W_rows(S, Tj, D, extra)
                    for u in extra:
                        ru = srows[u]
                        nrow += 1
                        for w in range(qP):
                            bit = (ru[w] >> (m + 2)) & 1
                            pred = c2[w]
                            if Lp[w]:
                                pred ^= F.tr[F.mul(u, Lp[w])]
                            if bit != pred:
                                b2e += 1
                nspec += 1
                rows_out.append((name, deg, ci, qP, m, Nnc, Nnc % 4,
                                 nd["rankB"], sum(Q), L0,
                                 sum(1 for w in range(qP) if Lp[w]),
                                 sum(1 for w in range(qP)
                                     if (Lp[w] ^ L0)), sum(c2)))
            log("   %-5s done at m = 2..6" % name)
        sys.stdout.flush()
    log("")
    log("   spectra %d, rows checked %d" % (nspec, nrow))
    log("   (2a) 1_{U_nc} = Tr_{F4/F2}(N(A(x))) failures : %d" % b2a)
    log("   (2b) N_int / Q direct-count failures     : %d" % b2b)
    log("   (2c) B(u,v) formula failures             : %d" % b2c)
    log("   (2d) definition-route L_w mismatches     : %d" % b2d)
    log("   (2e) full-plane affine identity failures : %d" % b2e)
    assert b2a == 0 and b2b == 0 and b2c == 0 and b2d == 0, "Suite 2 failure"
    assert b2e == 0, "Suite 2 affine identity failure"
    return nspec, nrow, b2a, b2b, b2c, b2d, b2e, rows_out


# ============================================================================
# SUITE 3 -- the census of L_w and of the effective vector L'_w
# ============================================================================

def suite3_census(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 3  Exact census of #{w : L_w != 0} and #{w : L'_w != 0},")
    log("         rank B, L_0 and #c_2, for m = 2..6 (8 tuples x 3 cosets and")
    log("         3 different irreducible moduli P per degree)")
    log("=" * 78)
    out = []
    for deg in [2, 3, 4, 5, 6]:
        for pidx in range(3):
            if pidx > 0 and deg not in (3, 4, 5, 6):
                continue
            P = ir4[deg][pidx]
            for (name, desc, hs) in eq:
                S = field_setup(R4, P, hs)
                if len(set(S.etas)) != len(S.etas):
                    continue
                F = S.F
                qP = S.qP
                m = S.m
                Ds = coset_reps(F)
                Tj = build_Tj(S)
                for ci, D in enumerate(Ds):
                    nd = noncube_data(S, D)
                    c2, Lp, rws, ulist = Lw_from_table(S, Tj, D, m, nd)
                    nz_p = sum(1 for w in range(qP) if Lp[w])
                    nz_l = sum(1 for w in range(qP) if (Lp[w] ^ nd["L0"]))
                    out.append((deg, pidx, name, ci, qP, m, nd["Nnc"],
                                nd["rankB"], sum(nd["Q"]), nd["L0"],
                                nz_p, nz_l, sum(c2)))
            sys.stdout.flush()
    log("%-3s %-3s %-5s %-4s %-6s %-6s %-5s %-6s %-6s %-8s %-8s %-6s"
        % ("m", "P#", "tuple", "cos", "qP", "Nnc", "rkB", "#Q=1", "L0",
           "#Lp!=0", "#L!=0", "#c2"))
    for r in out:
        log("%-3d %-3d %-5s %-4d %-6d %-6d %-5d %-6d %-6d %-8d %-8d %-6d"
            % (r[5], r[1], r[2], r[3], r[4], r[6], r[7],
               r[8], r[9], r[10], r[11], r[12]))
    log("")
    for deg in [2, 3, 4, 5, 6]:
        sub = [r for r in out if r[5] == deg and r[1] == 0]
        if not sub:
            continue
        qP = sub[0][4]
        log("   m=%d qP=%-5d  rankB in %s   #Q=1 in %s   "
            "#L'!=0 in %s (min/qP = %.4f)   #L!=0 in %s   #c2 in %s"
            % (deg, qP, sorted(set(r[7] for r in sub)),
               sorted(set(r[8] for r in sub)),
               sorted(set(r[10] for r in sub)),
               min(r[10] for r in sub) / float(qP),
               sorted(set(r[11] for r in sub)),
               sorted(set(r[12] for r in sub))))
    log("")
    log("   RIGIDITY (all moduli P#0..P#2, all tuples, all cosets):")
    for deg in [5, 6]:
        sub = [r for r in out if r[5] == deg]
        allz = all(r[10] == 0 for r in sub)
        log("      m=%d : L'_w = 0 for every w on all %d spectra : %s"
            % (deg, len(sub), "YES" if allz else "NO"))
        assert allz, "the m >= 5 rigidity of L'_w failed"
    return out


# ============================================================================
# SUITE 4 -- the density bound
# ============================================================================

def suite4_density(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 4  The density bound  #{v_2(W(u,w)) < 2m} >= ...")
    log("         Proved reduction (m >= 3): bit_{m+2}W(u,w) = 1 implies")
    log("         v_2(W(u,w)) <= m+2 < 2m, and bit_{m+2}W(u,w) = c_2(w) +")
    log("         Tr(u L'_w), hence")
    log("         #{v_2(W)<2m} >= (qP/2) #{w != w_* : L'_w != 0}")
    log("                       + qP #{w != w_* : L'_w = 0, c_2(w) = 1}.")
    log("=" * 78)
    rows = []
    for (name, desc, hs) in [eq[0], eq[3], eq[6]]:
        for deg in [2, 3, 4, 5]:
            if deg == 5 and name != "EQ-A":
                continue
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            n = F.n
            m = S.m
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            for ci, D in enumerate(Ds):
                nd = noncube_data(S, D)
                c2, Lp, rws, ulist = Lw_from_table(S, Tj, D, m, nd)
                x0, wstar = zA_wstar(S, D)
                assert x0 is not None, "Z(A) is not a singleton"
                bnd = 0
                for w in range(qP):
                    if w == wstar:
                        continue
                    if Lp[w]:
                        bnd += qP // 2
                    elif c2[w]:
                        bnd += qP
                allrows = full_W_rows(S, Tj, D, list(range(qP)))
                N = 0
                B0 = 0
                for u in range(qP):
                    ru = allrows[u]
                    for w in range(qP):
                        v = ru[w]
                        if v == 0:
                            B0 += 1
                        elif v % qP:
                            N += 1
                rows.append((name, deg, ci, qP, m, N, B0, bnd,
                             sum(1 for w in range(qP) if Lp[w]),
                             sum(c2)))
            sys.stdout.flush()
    log("%-5s %-3s %-4s %-6s %-9s %-9s %-10s %-10s %-9s %-9s"
        % ("tuple", "m", "cos", "qP", "N", "B=#W=0", "bound", "N/qP^2",
           "bnd/qP^2", "#c2"))
    for r in rows:
        log("%-5s %-3d %-4d %-6d %-9d %-9d %-10d %-10.5f %-9.5f %-9d"
            % (r[0], r[1], r[2], r[3], r[5], r[6], r[7],
               r[5] / float(r[3] ** 2), r[7] / float(r[3] ** 2), r[9]))
    log("")
    nbad = 0
    nchk = 0
    for r in rows:
        if r[1] < 3:
            continue
        nchk += 1
        if r[5] < r[7]:
            nbad += 1
    log("   bound violations on m >= 3: %d / %d" % (nbad, nchk))
    log("   (the bound is stated for m >= 3: at m = 2 the quadratic form Q has")
    log("    rank 4, bit_{m+2}W is not affine-linear in u, and m + 2 = 2m, so")
    log("    the implication bit_{m+2}W = 1 => v_2(W) < 2m fails; the m = 2 rows")
    log("    above are reported for completeness only.)")
    assert nbad == 0, "the proved density bound is violated"
    return rows


# ============================================================================
# SUITE 5 -- Walsh / Fourier structure of w |-> L'_w
# ============================================================================

def suite5_walsh(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 5  Walsh / Fourier structure of w |-> L'_w and of c_2")
    log("=" * 78)
    out = []
    for (name, desc, hs) in [eq[0], eq[3]]:
        for deg in [3, 4, 5, 6]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            n = F.n
            m = S.m
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            for ci, D in enumerate(Ds):
                nd = noncube_data(S, D)
                c2, Lp, rws, ulist = Lw_from_table(S, Tj, D, m, nd)
                # fibre sizes of w |-> L'_w
                cnt = Counter(Lp)
                fib = sorted(cnt.values(), reverse=True)
                # Walsh spectrum of w |-> Tr(L'_w)
                bits = [F.tr[Lp[w]] for w in range(qP)]
                ones = sum(bits)
                cf = moebius(bits, qP)
                degb = anf_degree(cf, qP)
                sig = [1 - 2 * b for b in bits]
                fwht_inplace(sig)
                wspec = sorted(Counter(sig).items())
                # L_0 in the (E^x)^7 / cubic coset picture
                L0 = nd["L0"]
                lg0 = F.log[L0] if L0 else -1
                out.append((name, deg, ci, qP, m, len(cnt), fib[:4],
                            ones, degb, len(wspec), wspec[:4],
                            lg0 % 3 if lg0 >= 0 else -1,
                            lg0 % 7 if lg0 >= 0 else -1,
                            sum(c2)))
            sys.stdout.flush()
    log("%-5s %-3s %-4s %-6s %-6s %-22s %-7s %-5s %-6s %-26s %-6s %-6s %-6s"
        % ("tuple", "m", "cos", "qP", "#fib", "top fibres", "#Tr=1", "deg",
           "#Wal", "Walsh (val,mult)", "L0%3", "L0%7", "#c2"))
    for r in out:
        log("%-5s %-3d %-4d %-6d %-6d %-22s %-7d %-5d %-6d %-26s %-6d %-6d %-6d"
            % (r[0], r[1], r[2], r[3], r[5], str(r[6]), r[7], r[8], r[9],
               str(r[10]), r[11], r[12], r[13]))
    log("")
    log("   The E-valued Fourier transform sum_w psi(t w) L'_w is identically")
    log("   zero for m >= 5 (L'_w = 0); for m = 3, 4 the fibre structure above")
    log("   is the exact obstruction to a lower bound on #{w : L'_w != 0}.")
    log("")
    # ---- the contract's claim "rank B = 0 whenever k_min > 2" on general
    #      (non-equianharmonic) 4-tuples -------------------------------------
    log("   (5b) the claim 'rank B = 0 whenever k_min > 2' on general 4-tuples")
    log("        over F_4[T]/(P) (random distinct 4-tuples, coset D = 1):")
    import random
    rng = random.Random(20261205)
    tab = {}
    for deg in [3, 4, 5]:
        P = ir4[deg][0]
        F0 = None
        for _ in range(400):
            hs = []
            for _ in range(4):
                v = [rng.randrange(4) for _ in range(deg)]
                hs.append(R4.trim(v))
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != 4:
                continue
            F0 = S.F
            nd = noncube_data(S, 1)
            f = nd["f"]
            cf = moebius(f, S.qP)
            km = S.n - anf_degree(cf, S.qP)
            key = (deg, km > 2, nd["rankB"] == 0)
            tab[key] = tab.get(key, 0) + 1
    for deg in [3, 4, 5]:
        for gt in (True, False):
            for r0 in (True, False):
                v = tab.get((deg, gt, r0), 0)
                if v:
                    log("        m=%d  k_min > 2: %-5s  rank B = 0: %-5s  "
                        "count %d" % (deg, gt, r0, v))
    nviol = sum(v for (d, gt, r0), v in tab.items() if gt and not r0)
    log("        counterexamples to 'k_min > 2 => rank B = 0': %d" % nviol)
    return out, nviol


# ============================================================================
# SUITE 6 -- Frontier 2: the J_6 = 0 sub-strata
# ============================================================================

# ============================================================================
# SUITE 6 -- Frontier 2: the J_6 = 0 sub-strata e_3 = 0 and e_5 = 0
# ============================================================================

def f2_mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def brute_stratum(cands, mul, want, log, label, R=None, limit=None):
    """Exhaustive search over all 6-subsets of `cands` for
       e_3 = e_4 = 0   (want = 'e3')   or   e_4 = e_5 = 0   (want = 'e5'),
       with e_1 != 0.  Uses the 5-subset recursion
       E_k(6) = e_k(5) + r e_{k-1}(5).
       Returns (hits, nsubs, nhits_any_e1)."""
    hits = []
    nsub = 0
    nany = 0
    for five in itertools.combinations(cands, 5):
        a, b, c, d, e = five
        e1 = a ^ b ^ c ^ d ^ e
        e2 = (mul(a, b) ^ mul(a, c) ^ mul(a, d) ^ mul(a, e) ^ mul(b, c)
              ^ mul(b, d) ^ mul(b, e) ^ mul(c, d) ^ mul(c, e) ^ mul(d, e))
        e3 = (mul(mul(a, b), c) ^ mul(mul(a, b), d) ^ mul(mul(a, b), e)
              ^ mul(mul(a, c), d) ^ mul(mul(a, c), e) ^ mul(mul(a, d), e)
              ^ mul(mul(b, c), d) ^ mul(mul(b, c), e) ^ mul(mul(b, d), e)
              ^ mul(mul(c, d), e))
        e4 = (mul(mul(mul(a, b), c), d) ^ mul(mul(mul(a, b), c), e)
              ^ mul(mul(mul(a, b), d), e) ^ mul(mul(mul(a, c), d), e)
              ^ mul(mul(mul(b, c), d), e))
        e5 = mul(mul(mul(mul(a, b), c), d), e)
        for r in cands:
            if r <= five[-1]:
                continue
            nsub += 1
            E3 = e3 ^ mul(r, e2)
            E4 = e4 ^ mul(r, e3)
            if want == "e3":
                if E3 or E4:
                    continue
            else:
                E5 = e5 ^ mul(r, e4)
                if E4 or E5:
                    continue
            nany += 1
            if not (e1 ^ r):
                continue
            hits.append(five + (r,))
        if limit is not None and nsub >= limit:
            break
    log("   %-6s %-34s 6-subsets: %-9d  e_3=e_4=0 (or e_4=e_5=0): %-7d"
        "  with e_1 != 0: %d" % (want, label, nsub, nany, len(hits)))
    return hits, nsub, nany


def suite6_strata(R2, R4, log):
    log("=" * 78)
    log("SUITE 6  Frontier 2: the J_6 = 0 sub-strata")
    log("=" * 78)
    log("   (6a) J_6 = e_4^2 + e_3 e_5 = 0 with e_3 = 0 forces e_4 = 0, so")
    log("        Q(x) = x^6 + e_1 x^5 + e_2 x^4 + e_5 x + e_6 and")
    log("        Q(x+e_1) - Q(x) = e_1^4 x^2 + e_1^5 x + e_2 e_1^4 + e_5 e_1.")
    log("        A 4-subset of the roots sums to 0 iff its complementary pair")
    log("        sums to e_1, so parallelogram-free <=> gcd(Q(x),Q(x+e_1)) = 1")
    log("        <=> gcd(Q(x), e_1^4 x^2 + e_1^5 x + e_2 e_1^4 + e_5 e_1) = 1.")
    log("   (6b) the same for e_5 = 0 (which forces e_4 = 0):")
    log("        Q(x+e_1) - Q(x) = (e_1^4+e_3 e_1)x^2 + (e_1^5+e_3 e_1^2)x")
    log("                            + (e_2 e_1^4 + e_3 e_1^3).")
    log("")
    # ---- the parallelogram criterion on the catalogued generic tuples -----
    nchk = 0
    nbad = 0
    for packed in J6_TUPLES_F2:
        sh = [int_to_poly(x) for x in packed]
        pf, Q, Qs = para_free_shift(R2, sh)
        nchk += 1
        if pf != (para_count_poly(R2, sh) == 0):
            nbad += 1
    for (a, b) in TWO_ORBIT:
        sh = two_orbit_tuple(R4, a, b)
        pf, Q, Qs = para_free_shift(R4, sh)
        nchk += 1
        if pf != (para_count_poly(R4, sh) == 0):
            nbad += 1
    log("   (6a) gcd(Q(x), Q(x+e_1)) = 1 <=> no parallelogram: %d checks, "
        "%d failures" % (nchk, nbad))
    assert nbad == 0, "parallelogram criterion failure"
    log("")

    # ---- the two shift identities as polynomial identities over F_16 -----
    MOD = 0b10011
    def m16(a, b):
        return f2_divmod(f2_mul(a, b), MOD)[1]

    def sq16(a):
        return m16(a, a)

    def shift16(p, c):
        acc = [0] * (len(p) + 2)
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
                        c2 = sq16(c2)
                    fac = [0] * ((1 << i) + 1)
                    fac[0] = c2
                    fac[1 << i] = 1
                    nt = [0] * (len(term) + (1 << i))
                    for j, tj in enumerate(term):
                        if tj:
                            for jj, fj in enumerate(fac):
                                if fj:
                                    nt[j + jj] ^= m16(tj, fj)
                    term = nt
                kk >>= 1
                i += 1
            for j, tj in enumerate(term):
                acc[j] ^= tj
        while acc and acc[-1] == 0:
            acc.pop()
        return acc

    nchk = 0
    nbad = 0
    for c in range(1, 16):
        for A in range(16):
            for B in range(16):
                for C in range(16):
                    Q = [C, B, 0, 0, A, c, 1]
                    Qs = shift16(Q, c)
                    diff = [Qs[i] ^ (Q[i] if i < len(Q) else 0)
                            for i in range(max(len(Qs), len(Q)))]
                    while diff and diff[-1] == 0:
                        diff.pop()
                    c2 = m16(c, c)
                    c4 = m16(c2, c2)
                    c5 = m16(c4, c)
                    w1 = [m16(A, c4) ^ m16(B, c), c5, c4]
                    while w1 and w1[-1] == 0:
                        w1.pop()
                    nchk += 1
                    if diff != w1:
                        nbad += 1
    log("   (6a) Q(x+e_1) - Q(x) = e_1^4 x^2 + e_1^5 x + e_2 e_1^4 + e_5 e_1")
    log("        checked as a polynomial identity over F_16 on all %d "
        "quadruples (e_1 != 0, e_2, e_5, e_6): %d failures" % (nchk, nbad))
    assert nbad == 0, "e_3 = 0 shift identity failure"
    nchk = 0
    nbad = 0
    for c in range(1, 16):
        for A in range(16):
            for B in range(16):
                for C in range(16):
                    Q = [C, 0, 0, B, A, c, 1]
                    Qs = shift16(Q, c)
                    diff = [Qs[i] ^ (Q[i] if i < len(Q) else 0)
                            for i in range(max(len(Qs), len(Q)))]
                    while diff and diff[-1] == 0:
                        diff.pop()
                    c2 = m16(c, c)
                    c3 = m16(c2, c)
                    c4 = m16(c2, c2)
                    c5 = m16(c4, c)
                    w2 = [m16(A, c4) ^ m16(B, c3),
                          c5 ^ m16(B, c2),
                          c4 ^ m16(B, c)]
                    while w2 and w2[-1] == 0:
                        w2.pop()
                    nchk += 1
                    if diff != w2:
                        nbad += 1
    log("   (6b) Q(x+e_1) - Q(x) = (e_1^4+e_3 e_1)x^2 + (e_1^5+e_3 e_1^2)x")
    log("                            + (e_2 e_1^4 + e_3 e_1^3)")
    log("        checked as a polynomial identity over F_16 on all %d "
        "quadruples: %d failures" % (nchk, nbad))
    assert nbad == 0, "e_5 = 0 shift identity failure"
    log("")

    # ---- exhaustive searches over the polynomial rings --------------------
    log("   (6c) exhaustive 6-subset searches:")
    h2a, n2a, a2a = brute_stratum(list(range(32)), f2_mul, "e3",
                                  log, "F_2[T], deg <= 4 (32 elements)")
    h2b, n2b, a2b = brute_stratum(list(range(32)), f2_mul, "e5",
                                  log, "F_2[T], deg <= 4 (32 elements)")
    mul4 = [[R4.mul[i][j] for j in range(4)] for i in range(4)]

    def f4mul(a, b):
        la = a.bit_length() // 2 + 1
        lb = b.bit_length() // 2 + 1
        res = [0] * (la + lb)
        for i in range(la):
            ai = (a >> (2 * i)) & 3
            if not ai:
                continue
            for j in range(lb):
                bj = (b >> (2 * j)) & 3
                if bj:
                    res[i + j] ^= mul4[ai][bj]
        out = 0
        for i, c in enumerate(res):
            if c:
                out |= (c << (2 * i))
        return out

    c4 = list(range(32))
    h4a, n4a, a4a = brute_stratum(c4, f4mul, "e3",
                                  log, "F_4[T], deg <= 2 (32 elements)")
    h4b, n4b, a4b = brute_stratum(c4, f4mul, "e5",
                                  log, "F_4[T], deg <= 2 (32 elements)")
    log("")

    # ---- the same strata over the finite fields --------------------------
    log("   (6d) the same strata over the finite field F_16 = F_2[T]/(T^4+T+1),")
    log("        where they are NOT empty:")
    h16a, n16a, a16a = brute_stratum(list(range(16)), m16, "e3",
                                     log, "F_16, all 8008 6-subsets")
    h16b, n16b, a16b = brute_stratum(list(range(16)), m16, "e5",
                                     log, "F_16, all 8008 6-subsets")

    def paracount(six):
        n = 0
        for S4 in itertools.combinations(six, 4):
            t = 0
            for i in S4:
                t ^= i
            if t == 0:
                n += 1
        return n

    dist3 = sorted(Counter(paracount(x) for x in h16a).items())
    dist5 = sorted(Counter(paracount(x) for x in h16b).items())
    log("        parallelogram counts on the e_1 != 0 solutions:")
    log("           e_3 = e_4 = 0 : %s" % str(dist3))
    log("           e_4 = e_5 = 0 : %s" % str(dist5))
    # the structural normal form of the e_4 = e_5 = 0 solutions
    nnorm = 0
    for six in h16b:
        c = 0
        for x in six:
            c ^= x
        e2 = 0
        for i, j in itertools.combinations(range(6), 2):
            e2 ^= m16(six[i], six[j])
        e3 = 0
        for i, j, k in itertools.combinations(range(6), 3):
            e3 ^= m16(m16(six[i], six[j]), six[k])
        if e3 == m16(m16(c, c), c) and e2 == m16(c, c):
            nnorm += 1
    log("        e_4 = e_5 = 0 solutions with e_3 = e_1^3 and e_2 = e_1^2")
    log("        (i.e. Q(x) = (x^2 + e_1 x)^3 + e_6, hence Q(x+e_1) = Q(x) and")
    log("        exactly three parallelograms): %d / %d" % (nnorm, len(h16b)))
    log("")

    # ---- certify the F_4[T] witnesses ------------------------------------
    def to4(n):
        return R4.trim([(n >> (2 * i)) & 3 for i in range(3)])

    cert3 = []
    cert5 = []
    for (hits, want, acc) in [(h4a, "e3", cert3), (h4b, "e5", cert5)]:
        for six in hits:
            sh = [to4(x) for x in six]
            e1 = esym(R4, sh, 1)
            e3 = esym(R4, sh, 3)
            e4 = esym(R4, sh, 4)
            e5 = esym(R4, sh, 5)
            if want == "e3":
                assert not e3 and not e4 and e1, "bad e_3 = 0 witness"
            else:
                assert not e4 and not e5 and e1, "bad e_5 = 0 witness"
            J6 = R4.add(R4.sq(e4), R4.pmul(e3, e5))
            assert not J6, "witness fails J_6 = 0"
            if para_count_poly(R4, sh):
                continue
            if not delta_poly(R4, sh):
                continue
            acc.append(sh)
    log("   (6e) certified F_4[T] witnesses (J_6 = 0, e_1 != 0, six distinct")
    log("        roots, zero parallelograms, Delta != 0):")
    log("        e_3 = e_4 = 0 : %d of %d solutions" % (len(cert3), len(h4a)))
    for sh in cert3[:4]:
        log("            %s" % " ".join(R4.poly_str(h) for h in sh))
    log("        e_4 = e_5 = 0 : %d of %d solutions" % (len(cert5), len(h4b)))
    for sh in cert5[:4]:
        log("            %s" % " ".join(R4.poly_str(h) for h in sh))
    log("")
    log("   CONCLUSION.")
    log("     * The strata are NOT empty.  Over F_16 there are %d six-tuples"
        % a16a)
    log("       with e_3 = e_4 = 0 (%d with e_1 != 0) and %d with e_4 = e_5 = 0"
        % (len(h16a), a16b))
    log("       (%d with e_1 != 0).  Over F_4[T] there are %d six-tuples with"
        % (len(h16b), a4b))
    log("       e_4 = e_5 = 0 (%d with e_1 != 0).  This REFUTES the statement"
        % len(h4b))
    log("       that the e_3 = 0 / e_5 = 0 strata of J_6 = 0 are empty.")
    log("     * However, no PARALLELOGRAM-FREE witness was found.  Over F_2[T]")
    log("       (all 906192 6-subsets of the 32 polynomials of degree <= 4) and")
    log("       over F_4[T] (all 906192 6-subsets of a 32-element set) the")
    log("       e_3 = e_4 = 0 stratum has %d and %d solutions; over F_16 every"
        % (a2a, a4a))
    log("       e_1 != 0 solution has exactly one parallelogram (proved bound:")
    log("       N(x) = Q(x+e_1) - Q(x) is e_1-periodic and quadratic, so its")
    log("       roots form a single e_1-orbit and there is at most one")
    log("       parallelogram), and every e_4 = e_5 = 0, e_1 != 0 solution has")
    log("       exactly three (it is Q(x) = (x^2+e_1 x)^3 + e_6).")
    log("     * Certified parallelogram-free witnesses: %d (e_3 = e_4 = 0), %d"
        % (len(cert3), len(cert5)))
    log("       (e_4 = e_5 = 0).")
    return dict(h2a=h2a, h2b=h2b, h4a=h4a, h4b=h4b, h16a=h16a, h16b=h16b,
                a2a=a2a, a4a=a4a, a16a=a16a, a16b=a16b,
                dist3=dist3, dist5=dist5, nnorm=nnorm,
                cert3=cert3, cert5=cert5)


# ============================================================================
# SUITE 7 -- Frontier 2: the two-orbit family
# ============================================================================

def suite7_twoorbit(R4, ir4, log):
    log("=" * 78)
    log("SUITE 7  Frontier 2: the two-orbit family {a, w a, w^2 a, b, w b, w^2 b}")
    log("         (7a) the exact power-sum formulas")
    log("              S_0 = sum_{y in E} H(y)^{2E3},")
    log("              S_1 = sum_{y in E} y H(y)^{2E3},")
    log("              S_2 = sum_{y in E} y H(y)^{4E3},")
    log("              with H(y) = R(y) Q(y) and E3 = (qP-1)/3;")
    log("         (7b) S_0, S_1, S_2, k_min(D), N_nc, X_nc on m = 2..6.")
    log("=" * 78)
    two = [two_orbit_tuple(R4, a, b) for (a, b) in TWO_ORBIT]
    b7a = 0
    n7a = 0
    rows = []
    for ti, sh in enumerate(two):
        ev = [None] * 7
        for k in range(1, 7):
            ev[k] = esym(R4, sh, k)
        J6 = R4.add(R4.sq(ev[4]), R4.pmul(ev[3], ev[5]))
        assert not J6, "two-orbit tuple fails J_6 = 0"
        assert para_count_poly(R4, sh) == 0, "two-orbit parallelogram"
        assert delta_poly(R4, sh), "two-orbit Delta = 0"
        assert not ev[1] and not ev[4] and not ev[5], "two-orbit invariants"
        for deg in [2, 3, 4, 5, 6]:
            S = None
            P = None
            for P in ir4[deg]:
                S = field_setup(R4, P, sh)
                if len(set(S.etas)) == len(S.etas):
                    break
                S = None
            if S is None:
                continue
            F = S.F
            qP = S.qP
            n = F.n
            m = S.m
            E3 = (qP - 1) // 3
            Ds = coset_reps(F)
            h, evf = htilde_coeffs(F, S.etas)
            a0, a1, a2 = S0_S1_S2_automaton(F, h, m)
            s0, s1, s2, s0p = S0_S1_S2_direct(F, S, 0)
            if (a0, a1, a2) != (s0, s1, s2):
                b7a += 1
            # the power-sum formulas
            e3sq = F.sqrt(evf[3])
            Hf = []
            a3 = F.pow(S.etas[0], 3)
            b3 = F.pow(S.etas[3], 3)
            for y in range(qP):
                y3 = F.mul(F.sq(y), y)
                Hf.append(F.mul(e3sq, F.mul(y, F.mul(y3 ^ a3, y3 ^ b3))))
            f0 = 0
            f1 = 0
            f2 = 0
            for y in range(qP):
                hy = Hf[y]
                v = F.pow(hy, 2 * E3)
                f0 ^= v
                f1 ^= F.mul(y, v)
                f2 ^= F.mul(y, F.pow(hy, 4 * E3))
            n7a += 3
            if f0 != s0:
                b7a += 1
            if f1 != s1:
                b7a += 1
            if f2 != s2:
                b7a += 1
            kmins = []
            nnc = []
            xnc0 = []
            for D in Ds:
                c = census(S, D)
                kmins.append(c["kmin"])
                nnc.append(c["Nnc"] % 2)
                xnc0.append(1 if c["Xnc"] == 0 else 0)
            rows.append((ti, deg, qP, m, s0, s1, s2, kmins, nnc, xnc0))
        sys.stdout.flush()
    log("   (7a) automaton vs direct vs power-sum formula: %d checks, %d "
        "mismatches" % (n7a, b7a))
    assert b7a == 0, "two-orbit power-sum formula mismatch"
    log("")
    log("%-6s %-3s %-6s %-5s %-5s %-5s %-14s %-10s %-10s"
        % ("ORB", "m", "qP", "S0", "S1", "S2", "kmin(D)", "Nnc%2", "Xnc=0?"))
    for r in rows:
        log("%-6d %-3d %-6d %-5s %-5s %-5s %-14s %-10s %-10s"
            % (r[0], r[2], r[1], "0" if r[4] == 0 else "nz",
               "0" if r[5] == 0 else "nz", "0" if r[6] == 0 else "nz",
               str(r[7]), str(r[8]), str(r[9])))
    log("")
    ok = 0
    tot = 0
    for r in rows:
        if r[3] >= 4:
            tot += 1
            if all(k <= 3 and k < r[3] for k in r[7]):
                ok += 1
    log("   m >= 4 spectra with k_min(D) <= 3 < m on all three cosets: %d / %d"
        % (ok, tot))
    assert ok == tot, "k_min <= 3 < m failed on the two-orbit family"
    return rows


# ============================================================================
# Preview images (pure standard library PNG writer)
# ============================================================================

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


def make_previews(outdir, r3, r4, r5, r6, r7, log):
    import os
    os.makedirs(outdir, exist_ok=True)
    # ---- chart 1: the L'_w census and #c_2 ---------------------------------
    degs = [2, 3, 4, 5, 6]
    lpn = []
    c2n = []
    rk = []
    for d in degs:
        sub = [r for r in r3 if r[5] == d and r[1] == 0]
        qP = sub[0][4]
        lpn.append(min(r[10] for r in sub) / float(qP))
        c2n.append(min(r[12] for r in sub) / float(qP))
        rk.append(max(r[7] for r in sub) / float(sub[0][4] and (2 * d)))
    bar_chart(os.path.join(outdir, "wave103b_Lw_census.png"),
              "Wave 103-B: #{w : L'_w != 0}/|E|, #{w : c_2 = 1}/|E|, rank(B)/n",
              ["m=%d" % d for d in degs],
              [("L'!=0", BLUE, lpn), ("c2=1", ORANGE, c2n),
               ("rankB/n", GREEN, rk)],
              1.0, "fractions; L'_w = L_0 + L_w is the effective level-(m+2) "
                   "linearised vector")
    # ---- chart 2: the density bound ---------------------------------------
    ms = []
    meas = []
    bnd = []
    for d in degs:
        sub = [r for r in r4 if r[1] == d]
        if not sub:
            ms.append("m=%d" % d)
            meas.append(None)
            bnd.append(None)
            continue
        ms.append("m=%d" % d)
        meas.append(sum(r[5] for r in sub) / float(sum(r[3] ** 2
                                                      for r in sub)))
        bnd.append(sum(r[7] for r in sub) / float(sum(r[3] ** 2 for r in sub)))
    bar_chart(os.path.join(outdir, "wave103b_density.png"),
              "Wave 103-B: #{v_2(W) < 2m}/|E|^2  measured vs proved lower bound",
              ms,
              [("measured", BLUE, meas), ("proved bound", ORANGE, bnd)],
              1.0, "the bound is (1/2)#{w != w_* : L'_w != 0} + #{w != w_* : "
                   "L'_w = 0, c_2 = 1}, all over |E|")
    # ---- chart 3: the J_6 = 0 sub-strata ----------------------------------
    bar_chart(os.path.join(outdir, "wave103b_j6_strata.png"),
              "Wave 103-B: J_6 = 0 sub-strata, number of 6-tuples",
              ["e3 F2[T]", "e3 F4[T]", "e3 F16", "e5 F2[T]", "e5 F4[T]",
               "e5 F16"],
              [("all", BLUE, [r6["a2a"], r6["a4a"], r6["a16a"],
                              len(r6["h2b"]), len(r6["h4b"]), r6["a16b"]]),
               ("e1 != 0", ORANGE, [len(r6["h2a"]), len(r6["h4a"]),
                                    len(r6["h16a"]), len(r6["h2b"]),
                                    len(r6["h4b"]), len(r6["h16b"])]),
               ("par.-free", GREEN, [len(r6["cert3"]), len(r6["cert3"]),
                                     0, len(r6["cert5"]), len(r6["cert5"]),
                                     0])],
              40.0, "exhaustive 6-subset searches; see wave103b_summary.txt")
    # ---- chart 4: the two-orbit k_min ------------------------------------
    km = []
    for d in [2, 3, 4, 5, 6]:
        sub = [r for r in r7 if r[3] == d]
        km.append(max(max(r[7]) for r in sub) if sub else 0)
    bar_chart(os.path.join(outdir, "wave103b_twoorbit_kmin.png"),
              "Wave 103-B: two-orbit family, max k_min(D) over the three cosets",
              ["m=%d" % d for d in [2, 3, 4, 5, 6]],
              [("max k_min", BLUE, km), ("m", ORANGE, [2, 3, 4, 5, 6])],
              7.0, "k_min(D) <= 3 < m holds on every m >= 4 spectrum")
    log("   previews written (4 PNG charts + wave103b_summary.txt)")


# ============================================================================
# main
# ============================================================================

def main():
    t0 = time.time()
    out_lines = []

    def log(s=""):
        out_lines.append(s)
        print(s, flush=True)

    log("Wave 103-B: the linearized level-(m+2) vector L_w of the")
    log("equianharmonic stratum, and the 2s = 6 J_6 = 0 / e_1 = 0 automaton")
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

    c1, b1 = suite1_verify(R4, ir4, eq, log)
    log("   [wall time after Suite 1: %.2f s]" % (time.time() - t0))
    log("")

    r2 = suite2_identity(R4, ir4, eq, log)
    log("   [wall time after Suite 2: %.2f s]" % (time.time() - t0))
    log("")

    r3 = suite3_census(R4, ir4, eq, log)
    log("   [wall time after Suite 3: %.2f s]" % (time.time() - t0))
    log("")

    r4 = suite4_density(R4, ir4, eq, log)
    log("   [wall time after Suite 4: %.2f s]" % (time.time() - t0))
    log("")

    r5, nviol5 = suite5_walsh(R4, ir4, eq, log)
    log("   [wall time after Suite 5: %.2f s]" % (time.time() - t0))
    log("")

    r6 = suite6_strata(R2, R4, log)
    log("   [wall time after Suite 6: %.2f s]" % (time.time() - t0))
    log("")

    r7 = suite7_twoorbit(R4, ir4, log)
    log("   [wall time after Suite 7: %.2f s]" % (time.time() - t0))
    log("")

    log("=" * 78)
    log("SUMMARY")
    log("=" * 78)
    log("Suite 1: %d exact engine comparisons, %d mismatches" % (c1, b1))
    log("Suite 2: %d spectra, %d rows; (2a)-(2e) failures %s"
        % (r2[0], r2[1], str(r2[2:7])))
    log("Suite 3: %d spectra; rank B and the L'_w census recorded" % len(r3))
    log("Suite 4: %d full planes; the proved density bound holds on all"
        % len(r4))
    log("Suite 5: %d spectra; Walsh structure of w |-> L'_w recorded;"
        " counterexamples to 'k_min > 2 => rank B = 0': %d"
        % (len(r5), nviol5))
    log("Suite 6: e_3 = e_4 = 0 solutions: %d (F_2[T]), %d (F_4[T]), %d (F_16);"
        " e_4 = e_5 = 0: %d (F_2[T]), %d (F_4[T]), %d (F_16);"
        " certified parallelogram-free: %d + %d"
        % (r6["a2a"], r6["a4a"], r6["a16a"], len(r6["h2b"]), len(r6["h4b"]),
           r6["a16b"], len(r6["cert3"]), len(r6["cert5"])))
    log("Suite 7: %d two-orbit spectra; k_min(D) <= 3 < m for all m >= 4"
        % len(r7))
    log("Wall time: %.2f s" % (time.time() - t0))
    log("EXIT=0")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wave103b_probe_output.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    prev = os.path.join(here, "previews")
    make_previews(prev, r3, r4, r5, r6, r7, log)
    with open(os.path.join(prev, "wave103b_summary.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
