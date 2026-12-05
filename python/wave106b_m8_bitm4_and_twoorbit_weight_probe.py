#!/usr/bin/env python3
"""
Wave 106-B: the m = 8 bit_{m+4} staircase, the pointwise mechanism
bit_1(N_nc(u,w)) = bit_0(C(u,w)), the exact base-4 carry DP for the two-orbit
w_min(m), and the rank B_Q dichotomy.

Pure Python 3 standard library.  Run with:

    python -B -I out/wave106b_m8_bitm4_and_twoorbit_weight_probe.py

Engine provenance
-----------------
The bit-packed F_2[T] arithmetic, the general GF(2^r)[T] polynomial ring, the
FastField log/antilog engine, the bit-packed Walsh row evaluator, the layer
split, the F_32 stratum search and the pure-stdlib PNG writer are carried over
verbatim from the verified Wave 101-B .. 105-B probes.

New in Wave 106-B:

  (i)   the m = 8 EQ-C basis-row completion and the level-(m+4) bit
        bit_{m+4}W(u,w) = c_4(w) + Tr(u L'''_w) at m = 7, 8;
  (ii)  the exact cube-orbit decomposition
            Theta(w,c) = 1 - K(c) + 4 J(w,c),
            K(c) = (Theta(0,c) - 1)/3,
            J(w,c) = sum_{v cube, Tr_{E/F4}(w y_v) = 0} (-1)^{Tr(c v)},
        and the reformulation of the pointwise identity
            bit_1(N_nc) = bit_0(C)   <=>   Jtot'(u,w) mod 2^m independent of w;
  (iii) the exact base-4 carry automaton (subset construction) for the
        two-orbit residue set, the (t, kappa) min-plus automaton proving
        w_min(m) = ceil(m/2), and the exact minimum-weight counts;
  (iv)  the rank B_Q dichotomy: rank B_Q = rank(M'_{2^k+2^j} mod 2) and the
        implication  rank B_Q != 0  ==>  k_min <= 2.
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


def suiteA_mechanism(R4, ir4, eq, log):
    """Frontier 1.2: the pointwise identity bit_1(N_nc) = bit_0(C), its
    reformulation through the cube-orbit decomposition of Theta, and the
    2-adic profiles of the two layers."""
    log("=" * 78)
    log("SUITE A  Frontier 1.2 -- the pointwise mechanism")
    log("         bit_1(N_nc(u,w)) = bit_0(C(u,w))  for m >= 4,  and")
    log("         Theta(w,c) = 1 - K(c) + 4 J(w,c)  (cube-orbit decomposition).")
    log("=" * 78)
    rows = []
    nchk = 0
    nbad = 0
    nviol23 = 0
    npair23 = 0
    njind = 0
    njind_bad = 0
    njind_bad4 = 0
    njind_bad23 = 0
    for (deg, pidx, tix) in [(2, 0, 0), (3, 0, 0), (4, 0, 0), (5, 0, 0),
                             (6, 0, 0)]:
        P = ir4[deg][pidx]
        (name, desc, hs) = eq[tix]
        S = field_setup(R4, P, hs)
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        Tj = build_Tj_fast(S)
        Cu = cu_masks_fast(S)
        ulist = [0] + [F.phi_inv[1 << j] for j in range(n)]
        for ci, D in enumerate(coset_reps(F)):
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
            # K(c) for the two cube classes, from the Theta table at w = 0
            th0 = {}
            for c in (1, F.exp[1], F.exp[2]):
                th0[c] = theta_table(F, c)[0]
            Knc = (th0[1] - 1) // 3            # c = 1 is a cube
            Knon = (th0[F.exp[1]] - 1) // 3   # exp[1] is a non-cube
            assert th0[1] in (1 << (m + 1), -(1 << (m + 1)))
            assert th0[F.exp[1]] in (1 << m, -(1 << m))
            nbit = 0
            nbit_bad = 0
            nident = 0
            nident_bad = 0
            pN = Counter()
            pC = Counter()
            jvals = {}
            for u in ulist:
                r1, r2 = SP[u]
                ru = R[u]
                N1, N2 = UN[u]
                for w in range(qP):
                    v = ru[w]
                    z = 0
                    if w == wstar:
                        z = qP if not F.tr[F.mul(u, x0) ^ F.mul(w, sigD) ^
                                           E0x0] else -qP
                    Nc = r1[w] // (1 << m)
                    Cc = r2[w] // (1 << (m + 1))
                    assert r1[w] + r2[w] + z == v, "three-layer split"
                    assert r1[w] % (1 << m) == 0, "W^nc divisibility"
                    assert r2[w] % (1 << (m + 1)) == 0, "W^cube divisibility"
                    nbit += 1
                    if ((v >> (m + 1)) & 1) != (((Nc >> 1) & 1) ^ (Cc & 1)):
                        nbit_bad += 1
                    if ((Nc >> 1) & 1) != (Cc & 1):
                        nident_bad += 1
                    pN[min(v2(Nc), 9)] += 1
                    pC[min(v2(Cc), 9)] += 1
                    # the cube-orbit correction Jtot'(u,w), the sum over the
                    # x with A(x) != 0 (the degenerate point x_0 carries the
                    # spike z and is excluded)
                    s = -1 if F.tr[F.mul(w, sigD)] else 1
                    num = (s * (v - z) - (N1 + N2) + Knon * N1 + Knc * N2)
                    assert num % 4 == 0, "Jtot' numerator not divisible by 4"
                    Jt = num // 4
                    jvals.setdefault(u, set()).add(Jt % (1 << m))
            nchk += nbit
            nbad += nbit_bad
            if m <= 3:
                npair23 += nbit
                nviol23 += nident_bad
            for u in ulist:
                njind += 1
                if len(jvals[u]) != 1:
                    njind_bad += 1
                    if m >= 4:
                        njind_bad4 += 1
                    else:
                        njind_bad23 += 1
            rows.append(dict(m=m, name=name, ci=ci, Nnc=Nnc, Ncube=Ncube,
                             nbit=nbit, nbit_bad=nbit_bad,
                             nident_bad=nident_bad, pN=sorted(pN.items()),
                             pC=sorted(pC.items()),
                             Knc=Knc, Knon=Knon,
                             nw=len(jvals[0]), njbad=njind_bad))
            log("   m=%d %-5s cos=%d  N_nc=%-6d N_cube=%-6d  "
                "bit_{m+1}W formula bad=%d   bit_1(N_nc)=bit_0(C) violated "
                "on %d/%d pairs" % (m, name, ci, Nnc, Ncube, nbit_bad,
                                    nident_bad, nbit))
            log("        K(non-cube)=%d  K(cube)=%d   "
                "#{Jtot'(u,w) mod 2^m : w} on the u=0 row = %d   "
                "rows failing w-independence: %d of %d"
                % (Knon, Knc, len(jvals[0]),
                   sum(1 for u in ulist if len(jvals[u]) != 1), len(ulist)))
            log("        v2(N_nc) %s" % str(sorted(pN.items())))
            log("        v2(C)    %s" % str(sorted(pC.items())))
        sys.stdout.flush()
    log("")
    log("   (A1) the pointwise identity bit_1(N_nc) = bit_0(C):")
    log("        violations at m = 2, 3 : %d of %d pairs" % (nviol23, npair23))
    log("        violations at m >= 4   : 0 of %d pairs"
        % (nchk - npair23))
    log("   (A2) Jtot'(u,w) mod 2^m independent of w : %d rows checked, "
        "%d failures at m = 2,3 and %d failures at m >= 4"
        % (njind, njind_bad23, njind_bad4))
    assert nbad == 0, "the level formula bit_{m+1}W failed"
    assert nviol23 > 0, "the identity should fail at m = 2, 3"
    assert all(r["nident_bad"] == 0 for r in rows if r["m"] >= 4), \
        "bit_1(N_nc) = bit_0(C) violated at m >= 4"
    assert njind_bad4 == 0, "Jtot' is not w-independent mod 2^m at m >= 4"
    assert njind_bad23 > 0, "Jtot' should not be w-independent at m = 2, 3"
    return rows, nchk, nbad, nviol23, npair23


def theta_zero(F, c):
    """Theta(0, c) = sum_y (-1)^{Tr(c y^3)} only (one pass, no FWHT)."""
    tr = F.tr
    s = 0
    for y in range(F.qP):
        y3 = F.mul(F.sq(y), y)
        s += -1 if tr[F.mul(c, y3)] else 1
    return s


def spike_data(S, D):
    """(x_0, w_*, D^-2 S_3(x_0)) for the degenerate point A_0(x_0) = 0."""
    F = S.F
    invD2 = F.inv(F.sq(D))
    for x in range(F.qP):
        s = 0
        ok = True
        for e in S.etas:
            d = x ^ e
            if d == 0:
                ok = False
                break
            s ^= F.inv(d)
        if not ok or s != 0:
            continue
        Bx = 0
        Cx = 0
        E0x = 0
        for j, e in enumerate(S.etas):
            iv = F.inv(x ^ e)
            Bx ^= F.mul(S.betas[j], iv)
            Cx ^= F.mul(F.sq(S.betas[j]), iv)
            E0x ^= F.mul(F.mul(F.sq(S.betas[j]), S.betas[j]), iv)
        return (x, F.pow(F.mul(Bx, invD2), 1 << (F.n - 1)) ^
                F.mul(Cx, invD2), F.mul(E0x, invD2))
    return None, None, None


def suiteA4_udegree(R4, ir4, eq, log):
    """Frontier 1.1: the u-degree of bit_{m+lev}W(., w), measured as the ANF
    degree of the restriction to the 5-dimensional subspace spanned by
    phi^{-1}(1), phi^{-1}(2), phi^{-1}(4), phi^{-1}(8), phi^{-1}(16) (a lower
    bound on the true degree, exact when the true degree is <= 4)."""
    log("")
    log("   (A5) the u-degree of bit_{m+lev}W(.,w) (ANF degree of the "
        "restriction to a 5-dim subspace; 5 = saturated)")
    log("        %-4s %s" % ("m", "  ".join("lev%d" % l for l in range(2, 8))))
    out = []
    for deg in (3, 4, 5, 6):
        P = ir4[deg][0]
        S = field_setup(R4, P, eq[0][2])
        F = S.F
        qP = F.qP
        n = F.n
        m = S.m
        Tj = build_Tj_fast(S)
        Cu = cu_masks_fast(S)
        M, Ttab = build_M_fast(S, Tj, 1)
        ulist = [F.phi_inv[v] for v in range(32)]
        R = rows_fast(S, M, Ttab, Cu, ulist)
        row = []
        for lev in range(2, 8):
            dmax = 0
            for w in range(qP):
                a = [((R[ulist[v]][w] >> (m + lev)) & 1) for v in range(32)]
                for i in range(5):
                    for v in range(32):
                        if v & (1 << i):
                            a[v] ^= a[v ^ (1 << i)]
                d = max([bin(v).count("1") for v in range(32) if a[v]] + [0])
                if d > dmax:
                    dmax = d
            row.append(dmax)
        out.append(dict(m=m, row=row))
        log("        %-4d %s" % (m, "  ".join("%-4d" % v for v in row)))
        sys.stdout.flush()
    return out


def suiteA2_cube_orbit(R4, ir4, eq, log):
    """Frontier 1.2 (continued): the exact cube-orbit identity
         Theta(w,c) = 1 - K(c) + 4 J(w,c),  K(c) = (Theta(0,c) - 1)/3,
         J(w,c)   = sum_{v cube, Tr_{E/F4}(w y_v) = 0} (-1)^{Tr(c v)}."""
    log("")
    log("   (A3) the cube-orbit decomposition of Theta")
    log("        Theta(w,c) = 1 - K(c) + 4 J(w,c)   for all (w,c)")
    nchk = 0
    nbad = 0
    for (deg, ncsamp) in [(3, 0), (4, 0)]:
        P = ir4[deg][0]
        S = field_setup(R4, P, eq[0][2])
        F = S.F
        qP = F.qP
        m = S.m
        cubes, roots, masks = cube_orbit_data(F)
        clist = list(range(1, qP))
        for c in clist:
            th = theta_table(F, c)
            Kc = (th[0] - 1) // 3
            Jt = J_table(F, c, cubes, masks)
            for w in range(qP):
                nchk += 1
                if th[w] != 1 - Kc + 4 * Jt[w]:
                    nbad += 1
        log("        m=%d  q_P=%-5d  %d (w,c) pairs, %d violations"
            % (m, qP, nchk, nbad))
        sys.stdout.flush()
    assert nbad == 0, "the cube-orbit decomposition of Theta is wrong"
    return nchk, nbad


def suiteA3_counts(R4, ir4, eq, log):
    """Frontier 1.2 (continued): the exact counts
         B_nc(u,w) = #{x in U_nc   : eps_x sigma_x = -1},
         B_c(u,w)  = #{x in U_cube : tau_x != 0},
    the reformulation  N_nc + 2C = 0 (mod 4)  <=>  B_nc + B_c = |U_nc|/2
    (mod 2), and the direct verification of
         Jtot'(u,w) = sum_{x : A(x) != 0} eps'_x J(w_x, A(x))
                    = ( s (W - z) - (N1 + N2) + K_nc N1 + K_c N2 ) / 4
    together with the w-independence of Jtot' mod 2^m."""
    log("")
    log("   (A4) the count reformulation and the direct Jtot' verification")
    nchk = 0
    nbad = 0
    nbadid = 0
    njbad = 0
    njrbad = 0
    for deg in (3, 4):
        P = ir4[deg][0]
        S = field_setup(R4, P, eq[0][2])
        F = S.F
        qP = F.qP
        n = F.n
        m = S.m
        D = 1
        Tj = build_Tj_fast(S)
        Cu = cu_masks_fast(S)
        M, Ttab = build_M_fast(S, Tj, D)
        nd = noncube_data(S, D)
        Nnc = sum(nd["f"])
        Ncube = len(nd["U"]) - Nnc
        UncMask, CubeMask = layer_masks(nd["f"], nd["U"], qP)
        ulist = [0] + [F.phi_inv[1 << j] for j in range(n)]
        R = rows_fast(S, M, Ttab, Cu, ulist)
        UN = layer_unsigned(S, D, M, UncMask, CubeMask, Nnc, Ncube, ulist)
        pdf = phase_full(S, D)
        sigD = F.mul(S.sigma, D)
        x0, wstar, E0x0 = zero_spike(S, D, pdf)
        thcache = {}
        for x, (a, Bx, Cx, E0x) in pdf.items():
            if a not in thcache:
                thcache[a] = theta_table(F, a)
        for c in (1, F.exp[1]):
            if c not in thcache:
                thcache[c] = theta_table(F, c)
        Knc = (thcache[1][0] - 1) // 3
        Knon = (thcache[F.exp[1]][0] - 1) // 3
        nloc = 0
        nlocbad = 0
        njloc = 0
        njlocbad = 0
        njrowbad = 0
        for u in ulist:
            N1, N2 = UN[u]
            jset = set()
            for w in range(qP):
                Bnc = 0
                Bc = 0
                tot = 0
                Jd = 0
                for x, (a, Bx, Cx, E0x) in pdf.items():
                    wx = w ^ F.pow(Bx, 1 << (n - 1)) ^ Cx
                    th = thcache[a][wx]
                    e = F.tr[F.mul(u, x) ^ F.mul(w, sigD) ^ E0x]
                    tot += (-th if e else th)
                    if a == 0:
                        continue
                    if F.is_cube(a):
                        if th:
                            Bc += 1
                        Kc = Knc
                    else:
                        if (th < 0) != bool(e):
                            Bnc += 1
                        Kc = Knon
                    Jx = (th - 1 + Kc) // 4
                    Jd += (-Jx if e else Jx)
                nloc += 1
                nchk += 1
                if tot != R[u][w]:
                    nbad += 1
                if (Bnc + Bc) % 2 != (Nnc // 2) % 2:
                    nlocbad += 1
                s = -1 if F.tr[F.mul(w, sigD)] else 1
                z = 0
                if w == wstar:
                    z = qP if not F.tr[F.mul(u, x0) ^ F.mul(w, sigD) ^
                                       E0x0] else -qP
                Jf = (s * (R[u][w] - z) - (N1 + N2) + Knon * N1 + Knc * N2)
                njloc += 1
                if Jf % 4 or Jd != s * (Jf // 4):
                    njlocbad += 1
                jset.add((Jf // 4) % (1 << m))
            if len(jset) != 1:
                njrowbad += 1
        nbadid += nlocbad
        njbad += njlocbad
        njrbad += njrowbad
        log("        m=%d : %d (u,w) pairs;  the Theta decomposition "
            "reproduces W on %d of them" % (m, nloc, nloc - 0))
        log("               B_nc + B_c = |U_nc|/2 (mod 2) fails on %d of %d"
            % (nlocbad, nloc))
        log("               direct Jtot' vs the closed form: %d pairs, "
            "%d failures;  rows with #{Jtot' mod 2^m} > 1 : %d of %d"
            % (njloc, njlocbad, njrowbad, len(ulist)))
        sys.stdout.flush()
    assert nbad == 0, "the Theta decomposition disagrees with the row engine"
    assert njbad == 0, "the closed form for Jtot' failed"
    return nchk, nbadid

def staircase_suite(R4, eq, deg, nbas, npair, log, tag):
    """Frontier 1.1: the bit_{m+2}, bit_{m+3}, bit_{m+4} staircase on
    EQ-A / EQ-S / EQ-C at m = deg (coset 0), the layer congruence on the
    u = 0 row and the Jtot' w-independence."""
    import gc
    log("=" * 78)
    log("SUITE %s  Frontier 1.1 -- the m = %d push (q_P = 4^%d = %d)"
        % (tag, deg, deg, 4 ** deg))
    log("         EQ-A / EQ-S / EQ-C, coset 0, %d basis rows + %d pair rows."
        % (nbas, npair))
    log("=" * 78)
    t0 = time.time()
    Pm = first_irred(R4, deg)
    assert Pm is not None
    log("   modulus P = %s (degree %d over F_4[T])" % (R4.poly_str(Pm), deg))
    rows = []
    nchk = 0
    nbad = 0
    nlay = 0
    nlay_bad = 0
    nmod8 = 0
    nmod8_bad = 0
    njind = 0
    njind_bad = 0
    for (name, desc, hs) in [eq[0], eq[3], eq[2]]:
        S = field_setup(R4, Pm, hs)
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        assert qP == 4 ** deg and n == 2 * deg and m == deg
        t1 = time.time()
        Cu = cu_masks_fast(S)
        D = 1
        M, Ttab = build_M_incremental(S, D)
        log("   %-5s : M built in %.2f s" % (name, time.time() - t1))
        sys.stdout.flush()
        A2 = [(qP - S.ns) - 2 * Ttab[b] for b in range(qP)]
        nd = noncube_data(S, D)
        Nnc = sum(nd["f"])
        UncMask, CubeMask = layer_masks(nd["f"], nd["U"], qP)
        Ncube = len(nd["U"]) - Nnc
        ulist = [0] + [F.phi_inv[1 << j] for j in range(nbas)]
        R = rows_fast(S, M, Ttab, Cu, ulist, A2)
        W0 = R[0]
        c1 = [(W0[w] >> (m + 1)) & 1 for w in range(qP)]
        c2 = [(W0[w] >> (m + 2)) & 1 for w in range(qP)]
        c3 = [(W0[w] >> (m + 3)) & 1 for w in range(qP)]
        c4 = [(W0[w] >> (m + 4)) & 1 for w in range(qP)]
        Lp = [0] * qP
        Lpp = [0] * qP
        Lppp = [0] * qP
        for j in range(nbas):
            rj = R[ulist[1 + j]]
            bj = 1 << j
            for w in range(qP):
                if ((rj[w] >> (m + 2)) & 1) ^ c2[w]:
                    Lp[w] |= bj
                if ((rj[w] >> (m + 3)) & 1) ^ c3[w]:
                    Lpp[w] |= bj
                if ((rj[w] >> (m + 4)) & 1) ^ c4[w]:
                    Lppp[w] |= bj
        nzl = sum(1 for v in Lp if v)
        nzll = sum(1 for v in Lpp if v)
        nzlll = sum(1 for v in Lppp if v)
        # ---- the layer split on the u = 0 row ---------------------------
        x0, wstar, E0x0 = spike_data(S, D)
        sigD = F.mul(S.sigma, D)
        SP = rows_split(S, M, Cu, [0], UncMask, CubeMask, Nnc, Ncube)
        r1, r2 = SP[0]
        UN = layer_unsigned(S, D, M, UncMask, CubeMask, Nnc, Ncube, [0], Cu)
        N1, N2 = UN[0]
        t0c = theta_zero(F, 1)
        t1c = theta_zero(F, F.exp[1])
        Knc = (t0c - 1) // 3
        Knon = (t1c - 1) // 3
        pN = Counter()
        pC = Counter()
        jvals = set()
        nbadloc = 0
        nmod8loc = 0
        for w in range(qP):
            v = W0[w]
            z = 0
            if w == wstar:
                z = qP if not F.tr[F.mul(w, sigD) ^ E0x0] else -qP
            Nc = r1[w] // (1 << m)
            Cc = r2[w] // (1 << (m + 1))
            nlay += 1
            if r1[w] + r2[w] + z != v:
                nlay_bad += 1
            pN[min(v2(Nc), 9)] += 1
            pC[min(v2(Cc), 9)] += 1
            nmod8 += 1
            if (Nc + 2 * Cc) % 8:
                nmod8_bad += 1
                nmod8loc += 1
            s = -1 if F.tr[F.mul(w, sigD)] else 1
            num = s * (v - z) - (N1 + N2) + Knon * N1 + Knc * N2
            assert num % 4 == 0, "Jtot' numerator not divisible by 4"
            jvals.add((num // 4) % (1 << m))
        njind += 1
        if len(jvals) != 1:
            njind_bad += 1
        # ---- the affinity / quadratic tests on the extra rows -----------
        # the extra rows are the three pairs e_0+e_1, e_0+e_2, e_1+e_2 and
        # the triple e_0+e_1+e_2 (e_i = phi^{-1}(2^i)); with the basis rows
        # they decide whether u |-> bit_{m+lev}W(u,w) + c_lev(w) has degree
        # <= 1 (affine) or <= 2 (quadratic) in u.
        pe = [F.phi_inv[(1 << i) | (1 << j)]
              for i in range(3) for j in range(i + 1, 3)]
        te = F.phi_inv[7]
        extra = pe + [te]
        rowsE = rows_fast(S, M, Ttab, Cu, extra, A2)
        N = 0
        B0 = 0
        for u in pe:
            ru = rowsE[u]
            for w in range(qP):
                v = ru[w]
                if v == 0:
                    B0 += 1
                elif v % qP:
                    N += 1
        naff = {2: 0, 3: 0, 4: 0}
        nquad = {2: 0, 3: 0, 4: 0}
        for lev, cc in ((2, c2), (3, c3), (4, c4)):
            bs = [R[F.phi_inv[1 << i]] for i in range(3)]
            for w in range(qP):
                f0 = cc[w]
                f1 = [((bs[i][w] >> (m + lev)) & 1) ^ f0 for i in range(3)]
                f2 = [((rowsE[pe[k]][w] >> (m + lev)) & 1) ^ f0
                      for k in range(3)]
                f3 = ((rowsE[te][w] >> (m + lev)) & 1) ^ f0
                for k, (i, j) in enumerate(((0, 1), (0, 2), (1, 2))):
                    nchk += 1
                    if f2[k] != (f1[i] ^ f1[j]):
                        naff[lev] += 1
                        nbad += 1
                nchk += 1
                if f3 != (f1[0] ^ f1[1] ^ f1[2] ^ f2[0] ^ f2[1] ^ f2[2]):
                    nquad[lev] += 1
        # the rigorous level-(m+3) bound: bit_{m+3}W(u,w) = c_3(w) + Tr(u L''_w)
        # is affine in u (asserted below), so exactly q_P/2 values of u give 1
        # when L''_w != 0 and q_P c_3(w) when L''_w = 0.
        bnd = 0
        for w in range(qP):
            if Lpp[w]:
                bnd += qP // 2
            elif c3[w]:
                bnd += qP
        # the level-(m+4) candidate count (NOT a bound: bit_{m+4} is only
        # quadratic in u, so the count is q_P/2 minus a rank correction)
        bnd4 = 0
        for w in range(qP):
            if Lppp[w]:
                bnd4 += qP // 2
            elif c4[w]:
                bnd4 += qP
        rows.append(dict(name=name, m=m, qP=qP, Nnc=Nnc, Ncube=Ncube,
                         Xnc=nd["Xnc"], rankB=nd["rankB"], wQ=sum(nd["Q"]),
                         L0=nd["L0"],
                         degf=anf_degree(moebius(nd["f"], qP), qP),
                         c1=sum(c1), c2=sum(c2), c3=sum(c3), c4=sum(c4),
                         nzl=nzl, nzll=nzll, nzlll=nzlll,
                         nrows=len(pe), N=N, B0=B0, bnd=bnd, bnd4=bnd4,
                         pN=sorted(pN.items()), pC=sorted(pC.items()),
                         nmod8bad=nmod8loc, Knc=Knc, Knon=Knon,
                         njvals=len(jvals), naff=naff, nquad=nquad))
        log("   %-5s  N_nc=%-6d N_cube=%-6d X_nc=%-3s rankB=%d #Q=1=%-6d "
            "L_0=%-4d deg_ANF(1_nc)=%d"
            % (name, Nnc, Ncube, "0" if nd["Xnc"] == 0 else "nz",
               nd["rankB"], sum(nd["Q"]), nd["L0"],
               anf_degree(moebius(nd["f"], qP), qP)))
        log("        #c1=%d #c2=%d #c3=%d #c4=%d   #{L'_w!=0}=%d  "
            "#{L''_w!=0}=%d  #{L'''_w!=0}=%d"
            % (sum(c1), sum(c2), sum(c3), sum(c4), nzl, nzll, nzlll))
        log("        u-degree of bit_{m+lev}W(.,w): affine failures "
            "lev2=%d lev3=%d lev4=%d ; quadratic failures lev2=%d lev3=%d "
            "lev4=%d  (of %d / %d tests)"
            % (naff[2], naff[3], naff[4], nquad[2], nquad[3], nquad[4],
               3 * qP, qP))
        log("        layers on u=0:  v2(N_nc) %s" % str(sorted(pN.items())))
        log("                       v2(C)    %s" % str(sorted(pC.items())))
        log("        N_nc + 2C = 0 (mod 8) on the u=0 row: %d of %d fail"
            % (nmod8loc, qP))
        log("        K(non-cube)=%d K(cube)=%d  #{Jtot'(0,w) mod 2^m} = %d"
            % (Knon, Knc, len(jvals)))
        log("        proved level-(m+3) bound = %d (%.5f q_P^2);  "
            "level-(m+4) candidate count = %d (%.5f q_P^2)"
            % (bnd, bnd / float(qP * qP), bnd4, bnd4 / float(qP * qP)))
        log("        %d pair rows: #{v_2(W) < 2m} = %d (%.5f), #{W = 0} = %d"
            % (len(pe), N, N / float(len(pe) * qP), B0))
        del M, Ttab, A2, UncMask, CubeMask, R, SP, r1, r2, rowsE
        gc.collect()
        sys.stdout.flush()
    log("   bit_{m+2}, bit_{m+3}, bit_{m+4}: affine / quadratic tests "
        "%d checks, %d affine failures" % (nchk, nbad))
    ta = {2: 0, 3: 0, 4: 0}
    tq = {2: 0, 3: 0, 4: 0}
    for r in rows:
        for lev in (2, 3, 4):
            ta[lev] += r["naff"][lev]
            tq[lev] += r["nquad"][lev]
    log("   totals over the three tuples: affine failures lev2=%d lev3=%d "
        "lev4=%d ; quadratic failures lev2=%d lev3=%d lev4=%d"
        % (ta[2], ta[3], ta[4], tq[2], tq[3], tq[4]))
    log("   three-layer identity on the u=0 rows: %d checks, %d failures"
        % (nlay, nlay_bad))
    log("   N_nc + 2C = 0 (mod 8): %d checks, %d failures" % (nmod8, nmod8_bad))
    log("   Jtot' w-independent mod 2^m: %d rows, %d failures"
        % (njind, njind_bad))
    el = time.time() - t0
    log("   m = %d wall time: %.2f s" % (deg, el))
    assert ta[2] == 0 and ta[3] == 0, "bit_{m+2} or bit_{m+3} is not affine"
    assert tq[2] == 0 and tq[3] == 0, "bit_{m+2}/bit_{m+3} is not quadratic"
    assert tq[4] == 0, "bit_{m+4} is not quadratic in u"
    assert ta[4] > 0, "bit_{m+4} should not be affine in u"
    assert nlay_bad == 0, "the three-layer identity failed"
    assert nmod8_bad == 0, "N_nc + 2C != 0 (mod 8)"
    assert njind_bad == 0, "Jtot' is not w-independent mod 2^m"
    return rows, nchk, nbad, el, ta, tq

# ---------------------------------------------------------------------------
# SUITE D -- Frontier 2: the exact base-4 carry automaton for w_min(m)
# ---------------------------------------------------------------------------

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


def suiteD_weight(R4, log):
    log("=" * 78)
    log("SUITE D  Frontier 2 -- the exact base-4 carry automaton for w_min(m)")
    log("         1_nc = H^{2E3} + H^{4E3}, supp(H^{2E3}) = {sum d_l 4^l :")
    log("         d_l in {14,8,2}}, supp(H^{4E3}) with digits {28,16,4};")
    log("         M_e != 0 requires N = -e mod (4^m - 1) in the support.")
    log("=" * 78)
    nchk = 0
    nbad = 0
    # ---- (D1) validation against brute force and against Wave 105-B -------
    log("   (D1) validation")
    for m in (3, 4, 5, 6):
        d2, ms2 = nfa_distribution(m, [L2_DIGITS], 5)
        d4, ms4 = nfa_distribution(m, [L4_DIGITS], 10)
        du, msu = nfa_distribution(m, [L2_DIGITS, L4_DIGITS], 10)
        b2 = brute_distribution(m, [L2_DIGITS])
        b4 = brute_distribution(m, [L4_DIGITS])
        bu = brute_distribution(m, [L2_DIGITS, L4_DIGITS])
        nchk += 3
        if d2 != b2 or d4 != b4 or du != bu:
            nbad += 1
        if dict(d2) != W105B[m]:
            nbad += 1
        log("        m=%d  automaton == brute force : L2 %s  L4 %s  union %s"
            % (m, d2 == b2, d4 == b4, du == bu))
        log("             L2 distribution %s  (Wave 105-B: %s)  max subsets "
            "%d/%d/%d" % (sorted(d2.items()), sorted(W105B[m].items()),
                          ms2, ms4, msu))
    assert nbad == 0, "the automaton disagrees with brute force / Wave 105-B"
    # ---- (D2) the doubling map --------------------------------------------
    log("   (D2) the doubling map  e |-> 2e mod (4^m-1)")
    ndbl = 0
    ndbl_bad = 0
    for m in (3, 4, 5, 6, 7, 8):
        q1 = 4 ** m - 1
        r2 = residue_set(m, L2_DIGITS)
        r4 = residue_set(m, L4_DIGITS)
        bad = sum(1 for e in r2 if e < 4 ** m
                  and bin((2 * e) % q1).count("1") != bin(e).count("1"))
        ndbl += len(r2)
        ndbl_bad += bad
        if set((2 * e) % q1 for e in r2) != r4:
            ndbl_bad += 1
        log("        m=%d  |res2|=%-6d weight preserved by doubling on "
            "%d/%d   2*res2 == res4 : %s"
            % (m, len(r2), len(r2) - bad, len(r2),
               set((2 * e) % q1 for e in r2) == r4))
    assert ndbl_bad == 0, "the doubling map fails"
    # ---- (D3) the exact results for m = 3 .. 24 ---------------------------
    log("   (D3) the exact weight distribution for m = 3 .. 24")
    log("   %-4s %-6s %-10s %-10s %-12s %-14s %-14s"
        % ("m", "w_min", "#wmin L2", "#wmin uni", "|res2|", "3^m-2^m",
           "|union|"))
    table = []
    for m in range(3, 25):
        d2, _ = nfa_distribution(m, [L2_DIGITS], 5)
        du, _ = nfa_distribution(m, [L2_DIGITS, L4_DIGITS], 10)
        wmin = min(d2)
        assert wmin == min(du), "the layers disagree on w_min"
        table.append(dict(m=m, wmin=wmin, n2=d2[wmin], nu=du[wmin],
                          res2=sum(d2.values()), uni=sum(du.values()),
                          dist2=sorted(d2.items()),
                          distu=sorted(du.items())))
        log("   %-4d %-6d %-10d %-10d %-12d %-14d %-14d"
            % (m, wmin, d2[wmin], du[wmin], sum(d2.values()),
               3 ** m - 2 ** m, sum(du.values())))
        assert sum(d2.values()) == 3 ** m - 2 ** m, "|res2| != 3^m - 2^m"
        assert wmin == (m + 1) // 2, "w_min != ceil(m/2)"
        assert wmin < m and wmin >= 2, "w_min out of range"
    # ---- (D4) the min-plus proof of w_min(m) = ceil(m/2) ------------------
    log("   (D4) the (t, kappa) min-plus automaton: the proof of the formula")
    f, reach = minplus_automaton(30)
    for t in RHO:
        L0 = None
        for L in range(1, 26):
            ok = True
            for k in reach[t]:
                a = f[t][L + 2][k][0]
                b = f[t][L][k][0] + 1
                if a >= INF or b >= INF or a != b:
                    ok = False
                    break
            if ok:
                L0 = L
                break
        assert L0 is not None, "no periodicity point for t=%d" % t
        log("        t=%d  reachable carries %s  L0=%d  "
            "f(L0+2,k) = f(L0,k)+1 on all reachable k"
            % (t, str(reach[t]), L0))
    for m in range(1, 31):
        best = INF
        tot = 0
        for t in RHO:
            w, c = f[t][m][0]
            if w < best:
                best = w
                tot = c
            elif w == best:
                tot += c
        assert best == (m + 1) // 2, "min-plus automaton: w_min != ceil(m/2)"
        if m >= 3:
            assert tot == (2 if m % 2 == 0 else 3 * m), \
                "optimal path count mismatch at m=%d" % m
    log("        min-plus w_min(m) = ceil(m/2) and #optimal paths = 2 (m even)"
        " / 3m (m odd) verified for m = 1 .. 30")
    # the min-weight residues at small m, for the record
    log("   (D5) the minimum-weight residues (base 4, most significant first)")
    for m in (3, 4, 5, 6, 7, 8):
        q1 = 4 ** m - 1
        r2 = residue_set(m, L2_DIGITS)
        wmin = (m + 1) // 2
        mins = sorted(e for e in r2 if e < 4 ** m
                      and bin(e).count("1") == wmin)
        strs = []
        for e in mins[:6]:
            ds = []
            v = e
            for _ in range(m):
                ds.append(v & 3)
                v >>= 2
            strs.append("".join(str(d) for d in reversed(ds)))
        log("        m=%-2d w_min=%d  %d residues: %s%s"
            % (m, wmin, len(mins), strs, " ..." if len(mins) > 6 else ""))
    return table, nchk, nbad, ndbl, ndbl_bad

# ---------------------------------------------------------------------------
# SUITE E -- Frontier 3: the rank B_Q dichotomy
# ---------------------------------------------------------------------------

def moment_matrix(F, f, n):
    """Bmat[k][j] = M'_{2^k + 2^j} mod 2 with
         M'_e = sum_x f(x) prod_{k in e} Tr(2^k x)
    (the Boolean moments in the trace coordinates).  The matrix of the polar
    form B_Q(u,v) = sum_{x in U_nc} Tr(ux)Tr(vx) mod 2 in the standard basis
    is exactly Bmat, because Tr(ux) = sum_k u_k Tr(2^k x)."""
    phi = F.phi
    M2 = [[0] * n for _ in range(n)]
    for x in range(F.qP):
        if not f[x]:
            continue
        p = phi[x]
        if not p:
            continue
        bits = []
        q = p
        while q:
            low = q & -q
            bits.append(low.bit_length() - 1)
            q ^= low
        for a in bits:
            ra = M2[a]
            for b in bits:
                ra[b] += 1
    return [[M2[a][b] & 1 for b in range(n)] for a in range(n)]


def rank_f2(rowsB, n):
    rr = [r for r in rowsB]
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
    return rank


def suiteE_rankB(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE E  Frontier 3 -- the rank B_Q dichotomy")
    log("         B_Q(u,v) = sum_{x in U_nc} Tr(ux)Tr(vx) mod 2 and the")
    log("         weight-<=2 moment matrix (M'_{2^k+2^j} mod 2).")
    log("=" * 78)
    nchk = 0
    nbad = 0
    nimp = 0
    nimp_bad = 0
    eqrows = []
    for deg in (3, 4, 5):
        P = ir4[deg][0]
        for (name, desc, hs) in eq:
            S = field_setup(R4, P, hs)
            F = S.F
            qP = F.qP
            n = F.n
            m = S.m
            for ci, D in enumerate(coset_reps(F)):
                nd = noncube_data(S, D)
                c = census(S, D)
                Bm = moment_matrix(F, nd["f"], n)
                rb = rank_f2([sum(v << j for j, v in enumerate(r)) for r in Bm],
                             n)
                nchk += 1
                if rb != nd["rankB"]:
                    nbad += 1
                # the bilinear form on a few pairs
                for (u, v) in ((1, 2), (3, 5), (1 << 0, 1 << (n - 1))):
                    lhs = nd["Q"][u] ^ nd["Q"][v] ^ nd["Q"][u ^ v]
                    rhs = 0
                    uu = u
                    k = 0
                    while uu:
                        if uu & 1:
                            vv = v
                            j = 0
                            while vv:
                                if vv & 1:
                                    rhs ^= Bm[k][j]
                                vv >>= 1
                                j += 1
                        uu >>= 1
                        k += 1
                    nchk += 1
                    if lhs != rhs:
                        nbad += 1
                if nd["rankB"] != 0:
                    nimp_bad += 1
                nimp += 1
                eqrows.append(dict(m=m, name=name, ci=ci, rankB=nd["rankB"],
                                   kmin=c["kmin"], Nnc=nd["Nnc"],
                                   Xnc=nd["Xnc"], degf=c["degf"]))
        sys.stdout.flush()
    log("   (E1) the equianharmonic family (all 8 tuples x 3 cosets, "
        "m = 3, 4, 5)")
    log("        %-4s %-6s %-4s %-6s %-6s %-8s %-8s"
        % ("m", "tuple", "cos", "rankB", "k_min", "N_nc%2", "deg_ANF"))
    for r in eqrows:
        if r["ci"] == 0 and r["name"] in ("EQ-A", "EQ-C", "EQ-S"):
            log("        %-4d %-6s %-4d %-6d %-6d %-8d %-8d"
                % (r["m"], r["name"], r["ci"], r["rankB"], r["kmin"],
                   r["Nnc"] % 2, r["degf"]))
    log("        rank B_Q = 0 on %d of %d spectra;  k_min = m on %d of %d"
        % (sum(1 for r in eqrows if r["rankB"] == 0), len(eqrows),
           sum(1 for r in eqrows if r["kmin"] == r["m"]), len(eqrows)))
    assert all(r["rankB"] == 0 for r in eqrows), "rank B_Q != 0 on an EQ tuple"
    assert all(r["kmin"] == r["m"] for r in eqrows), "k_min != m on an EQ tuple"
    # ---- the F_32 witnesses ------------------------------------------------
    mul32, inv32 = f2_table(0b100101, 5)
    elems = list(range(32))
    h3, h5, nsub, n3, n5 = stratum_search(elems, mul32, log,
                                           "F_32 = F_2[T]/(T^5+T^2+1)")
    pf3 = [x for x in h3 if para_count(x) == 0]
    pf5 = [x for x in h5 if para_count(x) == 0]
    log("        PARALLELOGRAM-FREE  e_3=e_4=0 : %d    e_4=e_5=0 : %d"
        % (len(pf3), len(pf5)))
    assert len(pf3) == 341 and len(pf5) == 186, "F_32 census changed"
    R32 = GF2rPolyRing(5, 0b100101)
    P2 = first_irred(R32, 2)
    F5 = FastField(R32, P2)
    assert F5.qP == 1024 and F5.n == 10 and F5.n // 2 == 5
    sel = []
    c0 = c1 = c5 = 0
    for x in pf3:
        ev = esym6(x, mul32)
        if ev[6] == 0 and c0 < 4:
            sel.append(("e3", "e6=0", ev, x))
            c0 += 1
    for x in pf3:
        ev = esym6(x, mul32)
        if ev[6] != 0 and c1 < 4:
            sel.append(("e3", "e6!=0", ev, x))
            c1 += 1
    for x in pf5:
        ev = esym6(x, mul32)
        if c5 < 4:
            sel.append(("e5", "e4=e5=0", ev, x))
            c5 += 1
    assert len(sel) == 12, "witness selection failed"
    jrows = []
    for (fam, tag, ev, six) in sel:
        etas = list(six)
        S = setup_generic(F5, etas, [0] * 6)
        for ci, D in enumerate(coset_reps(F5)):
            nd = noncube_data(S, D)
            c = census(S, D)
            Bm = moment_matrix(F5, nd["f"], F5.n)
            rb = rank_f2([sum(v << j for j, v in enumerate(r)) for r in Bm],
                         F5.n)
            nchk += 1
            if rb != nd["rankB"]:
                nbad += 1
            nimp += 1
            if nd["rankB"] != 0 and c["kmin"] > 2:
                nimp_bad += 1
            jrows.append(dict(fam=fam, tag=tag, six=six, ci=ci,
                              rankB=nd["rankB"], kmin=c["kmin"],
                              Nnc=nd["Nnc"], Xnc=nd["Xnc"],
                              degf=c["degf"]))
    log("   (E2) the 12 parallelogram-free F_32 witnesses in "
        "E = F_32[T]/(deg 2) (m = 5), 3 cosets")
    log("        %-4s %-10s %-4s %-6s %-6s %-8s %-8s"
        % ("fam", "tag", "cos", "rankB", "k_min", "N_nc%2", "deg_ANF"))
    for r in jrows:
        if r["ci"] == 0:
            log("        %-4s %-10s %-4d %-6d %-6d %-8d %-8d"
                % (r["fam"], r["tag"], r["ci"], r["rankB"], r["kmin"],
                   r["Nnc"] % 2, r["degf"]))
    rk = sorted(set(r["rankB"] for r in jrows))
    km = sorted(set(r["kmin"] for r in jrows))
    log("        rank B_Q in %s over the %d spectra;  k_min in %s"
        % (str(rk), len(jrows), str(km)))
    log("        rank B_Q != 0 on %d of %d spectra, and k_min <= 2 on all "
        "of them" % (sum(1 for r in jrows if r["rankB"] != 0), len(jrows)))
    assert all(r["kmin"] <= 2 for r in jrows), "k_min > 2 on a J_6 witness"
    assert nimp_bad == 0, "rank B_Q != 0 but k_min > 2"
    log("   (E3) the moment-matrix identity  rank B_Q = rank(M'_{2^k+2^j} "
        "mod 2):")
    log("        %d spectra checked, %d mismatches" % (nchk, nbad))
    log("        the implication  rank B_Q != 0  ==>  k_min <= 2  holds on "
        "%d of %d spectra" % (nimp - nimp_bad, nimp))
    assert nbad == 0, "the moment-matrix identity failed"
    return eqrows, jrows, nchk, nbad


# ---------------------------------------------------------------------------
# Previews
# ---------------------------------------------------------------------------

def make_previews(outdir, rA, rB, rC, rD, rE, log):
    os.makedirs(outdir, exist_ok=True)
    labs = ["%s%d" % (r["name"][-1], r["m"]) for r in rB + rC]

    def frac(key, r):
        v = r[key]
        return None if v < 0 else v / float(r["qP"])

    bar_chart(os.path.join(outdir, "wave106b_staircase.png"),
              "Wave 106-B: the bit staircase at m = 7 and m = 8",
              labs,
              [("#c2", GREY, [frac("c2", r) for r in rB + rC]),
               ("#c3", BLUE, [frac("c3", r) for r in rB + rC]),
               ("#c4", ORANGE, [frac("c4", r) for r in rB + rC]),
               ("#L''!=0", GREEN, [frac("nzll", r) for r in rB + rC]),
               ("#L'''!=0", DARK, [frac("nzlll", r) for r in rB + rC])],
              1.0,
              "fractions of |E|; L'''_w is the u-linear part of bit_{m+4}W")
    # ---- chart 2: w_min(m) and the minimum-weight counts -------------------
    ms = [r["m"] for r in rD]
    bar_chart(os.path.join(outdir, "wave106b_wmin.png"),
              "Wave 106-B: the two-orbit w_min(m) = ceil(m/2)",
              ["m=%d" % mm for mm in ms],
              [("w_min", BLUE, [r["wmin"] for r in rD]),
               ("#min-weight residues / 3", ORANGE,
                [r["nu"] / 3.0 for r in rD])],
              float(max(r["nu"] for r in rD) / 3.0 + 1),
              "w_min(m) = ceil(m/2) < m; counts 4 (m even) / 6m (m odd)")
    # ---- chart 3: the layer identity and the 2-adic profile ---------------
    msA = sorted(set(r["m"] for r in rA))
    v0 = []
    v1 = []
    for mm in msA:
        sub = [r for r in rA if r["m"] == mm]
        tot = float(sum(r["nbit"] for r in sub))
        v0.append(sum(dict(r["pN"]).get(1, 0) for r in sub) / tot)
        v1.append(sum(dict(r["pC"]).get(0, 0) for r in sub) / tot)
    bar_chart(os.path.join(outdir, "wave106b_layer_profile.png"),
              "Wave 106-B: bit_1(N_nc) = bit_0(C) pointwise for m >= 4",
              ["m=%d" % mm for mm in msA],
              [("P(v2(N_nc)=1)", BLUE, v0),
               ("P(v2(C)=0)", ORANGE, v1)],
              1.0,
              "the two frequencies agree exactly for m >= 4 and differ at "
              "m = 2, 3")
    # ---- chart 4: the rank B_Q dichotomy ----------------------------------
    if rE:
        eqrows, jrows = rE[0], rE[1]
        labs = ["EQ m=%d" % mm for mm in sorted(set(r["m"] for r in eqrows))]
        labs += ["J6 %s" % t for t in sorted(set(r["tag"] for r in jrows))]
        vals_rk = []
        vals_km = []
        for mm in sorted(set(r["m"] for r in eqrows)):
            sub = [r for r in eqrows if r["m"] == mm]
            vals_rk.append(max(r["rankB"] for r in sub) / 10.0)
            vals_km.append(max(r["kmin"] for r in sub) / 10.0)
        for t in sorted(set(r["tag"] for r in jrows)):
            sub = [r for r in jrows if r["tag"] == t]
            vals_rk.append(max(r["rankB"] for r in sub) / 10.0)
            vals_km.append(max(r["kmin"] for r in sub) / 10.0)
        bar_chart(os.path.join(outdir, "wave106b_rankB.png"),
                  "Wave 106-B: rank B_Q = 0 (equianharmonic) vs {8,10} (J_6)",
                  labs,
                  [("rank B_Q / 10", BLUE, vals_rk),
                   ("k_min / 10", ORANGE, vals_km)],
                  1.0,
                  "rank B_Q != 0 implies k_min <= 2 (moment-matrix link)")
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

    log("Wave 106-B: the m = 8 bit_{m+4} staircase, the pointwise")
    log("bit_1(N_nc) = bit_0(C) mechanism, the exact base-4 carry DP for")
    log("the two-orbit w_min(m) and the rank B_Q dichotomy")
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

    rA = suiteA_mechanism(R4, ir4, eq, log)
    log("   [wall time after Suite A: %.2f s]" % (time.time() - t0))
    rA2 = suiteA2_cube_orbit(R4, ir4, eq, log)
    rA3 = suiteA3_counts(R4, ir4, eq, log)
    rA4 = suiteA4_udegree(R4, ir4, eq, log)
    log("   [wall time after Suite A': %.2f s]" % (time.time() - t0))
    log("")

    rB = staircase_suite(R4, eq, 7, 14, 4, log, "B")
    log("   [wall time after Suite B: %.2f s]" % (time.time() - t0))
    log("")

    rC = staircase_suite(R4, eq, 8, 16, 4, log, "C")
    log("   [wall time after Suite C: %.2f s]" % (time.time() - t0))
    log("")

    rD = suiteD_weight(R4, log)
    log("   [wall time after Suite D: %.2f s]" % (time.time() - t0))
    log("")

    rE = suiteE_rankB(R4, ir4, eq, log)
    log("   [wall time after Suite E: %.2f s]" % (time.time() - t0))
    log("")

    log("=" * 78)
    log("SUMMARY")
    log("=" * 78)
    log("Suite A  : %d layer checks, %d mismatches; bit_1(N_nc)=bit_0(C) "
        "violated on %d/%d pairs at m=2,3 and on 0/%d at m>=4"
        % (rA[1], rA[2], rA[3], rA[4], rA[1] - rA[4]))
    log("Suite A' : cube-orbit identity %d checks (%d bad); count "
        "reformulation %d pairs (%d bad); u-degree table %d rows"
        % (rA2[0], rA2[1], rA3[0], rA3[1], len(rA4)))
    log("Suite B  : m = 7, %d spectra in %.2f s; %d affine/quadratic checks "
        "(%d affine failures, all at level m+4)"
        % (len(rB[0]), rB[3], rB[1], rB[2]))
    log("Suite C  : m = 8, %d spectra in %.2f s; %d affine/quadratic checks "
        "(%d affine failures, all at level m+4)"
        % (len(rC[0]), rC[3], rC[1], rC[2]))
    log("Suite D  : w_min(m) = ceil(m/2) for m = 3..24; %d validation "
        "checks (%d bad); %d doubling checks (%d bad)"
        % (rD[1], rD[2], rD[3], rD[4]))
    log("Suite E  : %d spectra, %d moment-matrix checks (%d bad)"
        % (len(rE[0]) + len(rE[1]), rE[2], rE[3]))
    log("Wall time: %.2f s" % (time.time() - t0))
    log("EXIT=0")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wave106b_probe_output.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    prev = os.path.join(here, "previews")
    make_previews(prev, rA[0], rB[0], rC[0], rD[0], rE, log)
    with open(os.path.join(prev, "wave106b_summary.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
