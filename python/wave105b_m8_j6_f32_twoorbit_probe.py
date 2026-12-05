#!/usr/bin/env python3
"""
Wave 105-B: the m = 7 -> 8 equianharmonic bit-climbing staircase, the
2s = 6 Walsh monodromy of the parallelogram-free J_6 = 0, e_4 = 0 witnesses
over F_32, and the two-orbit (e_1 = 0) family at 3 | m (m = 6).

Pure Python 3 standard library.  Run with:

    python -B -I out/wave105b_m8_j6_f32_twoorbit_probe.py

Engine provenance
-----------------
The bit-packed F_2[T] arithmetic, the general GF(2^r)[T] polynomial ring, the
FastField log/antilog engine, the bit-packed Walsh row evaluator, the exact
Artin-Schreier / quadratic solvers over F_q[T], the 2s = 6 base-4 carry
automaton, the F_32 / F_64 stratum searches and the pure-stdlib PNG writer are
carried over verbatim from the verified Wave 101-B .. 104-B probes.

New in Wave 105-B:

  (i)   the exact cubic-Gauss-sum decomposition
            W(u,w) = sum_{x in U(E)} (-1)^{Tr(ux + w sigma D + D^-2 S_3(x))}
                     Theta(w_x, A(x)),
            Theta(w,c) = sum_{y in E} (-1)^{Tr(wy + c y^3)},
            w_x = w + (D^-2 S_1(x))^{2^{n-1}} + D^-2 S_2(x),
        the exact divisibility law
            Theta(w,c) = +-2^m            for every w, if c is a non-cube,
            Theta(w,c) in {0, +-2^{m+1}}  if c is a cube (3/4 of the w give 0),
        and the resulting identity  bit_{m+1} W(u,w) = N_nc mod 2;
  (ii)  the layer split  W = 2^m N_nc(u,w) + 2^{m+1} C(u,w)  and the 2-adic
        profile of the two layers, which is the mechanism of the staircase;
  (iii) the m = 7 certification on 128 rows x 16384 w per spectrum;
  (iv)  the m = 8 push (q_P = 65536, E = F_{2^16});
  (v)   the embedding of the F_32 parallelogram-free J_6 = 0 witnesses into
        F_32[T]/(deg 2) (m = 5) and into F_64 (m = 3), with the 2s = 6 Walsh
        monodromy census;
  (vi)  the two-orbit family at m = 6 (3 | m) and the exact weight <= 3
        symbolic characterisation of the moments M_e.

Mathematical conventions (identical to main.tex of the release repository)
--------------------------------------------------------------------------
  E   = F_q[T]/(P) = F_{2^d},  d = r deg P = 2m  (even absolute degree),
  Q(x)   = prod_j (x + eta_j),  A_0(x) = Q'(x)/Q(x) = sum_j 1/(x + eta_j),
  A(x)   = D^{-2} A_0(x),  D in E^x,
  U(E)   = E minus ({eta_j} union Z(A)),
  psi(z) = (-1)^{Tr_{E/F_2}(z)},
  W(u,w) = sum_{a,b in E} chi(a,b) (-1)^{Tr(u a + v b)},  v = u sigma^2 + w .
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



def suiteA_mechanism(R4, ir4, eq, log):
    """Frontier 1.1: the exact cubic-Gauss-sum decomposition of W(u,w), the
    divisibility law of Theta(w,c), the identity bit_{m+1}W = N_nc mod 2, and
    the 2-adic profile of the two layers N_nc(u,w), C(u,w)."""
    log("=" * 78)
    log("SUITE A  Frontier 1.1 -- the exact cubic-Gauss-sum decomposition")
    log("         W(u,w) = sum_{x in U} (-1)^{Tr(ux + w sigma D + D^-2 S_3(x))}"
        " Theta(w_x, A(x)),")
    log("         Theta(w,c) = sum_y (-1)^{Tr(wy + c y^3)},  w_x = w + "
        "(D^-2 S_1(x))^{2^{n-1}} + D^-2 S_2(x).")
    log("=" * 78)
    nchk = 0
    nbad = 0
    ndiv = 0
    ndiv_bad = 0
    rows = []
    # ---- (A1) the decomposition and the divisibility law, m = 2, 3 ----------
    for (deg, pidx, tix) in [(2, 0, 0), (3, 0, 0)]:
        P = ir4[deg][pidx]
        (name, desc, hs) = eq[tix]
        S = field_setup(R4, P, hs)
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        D = 1
        Tj = build_Tj_fast(S)
        M, Ttab = build_M_fast(S, Tj, D)
        Cu = cu_masks_fast(S)
        ulist = [0] + [F.phi_inv[1 << j] for j in range(n)]
        R = rows_fast(S, M, Ttab, Cu, ulist)
        pd = phase_full(S, D)
        sigD = F.mul(S.sigma, D)
        # Theta(w, c) tables for the c = A(x) that occur
        thcache = {}
        for x, (a, Bx, Cx, E0x) in pd.items():
            if a not in thcache:
                thcache[a] = [theta_direct(F, w, a) for w in range(qP)]
        nU = len(pd)
        for u in ulist:
            for w in range(qP):
                tot = 0
                for x, (a, Bx, Cx, E0x) in pd.items():
                    wx = w ^ F.pow(Bx, 1 << (n - 1)) ^ Cx
                    th = thcache[a][wx]
                    e = F.tr[F.mul(u, x) ^ F.mul(w, sigD) ^ E0x]
                    tot += (-th if e else th)
                    ndiv += 1
                    # the divisibility law
                    if a == 0:
                        ok = (th == (qP if wx == 0 else 0))
                    elif F.is_cube(a):
                        ok = (th == 0 or abs(th) == (1 << (m + 1)))
                    else:
                        ok = (abs(th) == (1 << m))
                    if not ok:
                        ndiv_bad += 1
                nchk += 1
                if tot != R[u][w]:
                    nbad += 1
        x0, wstar, E0x0 = zero_spike(S, D, pd)
        log("   %-5s m=%d q_P=%-5d |E\\{eta_j}|=%-5d  decomposition checks "
            "%d, mismatches %d" % (name, m, qP, nU, nchk, nbad))
        log("        Theta divisibility law checks %d, violations %d"
            % (ndiv, ndiv_bad))
        log("        degenerate point x_0 = %d, spike at w_* = %d "
            "(value +-q_P = +-%d)" % (x0, wstar, qP))
    assert nbad == 0, "the cubic-Gauss-sum decomposition is wrong"
    assert ndiv_bad == 0, "the Theta divisibility law is violated"
    # ---- (A2) the exact level formula and the layer profile ---------------
    log("")
    log("   (A2) the exact three-layer identity")
    log("        W(u,w) = 2^m N_nc(u,w) + 2^{m+1} C(u,w) + z(u,w),")
    log("        bit_{m+1}W = bit_1(N_nc) + bit_0(C),  bit_0(N_nc) = N_nc mod 2,")
    log("        2^{m+2} | W  <=>  N_nc + 2C = 0 (mod 4),")
    log("        bit_{m+2}W = bit_2(N_nc) + bit_1(C) + bit_1(N_nc) bit_0(C).")
    log("   %-4s %-5s %-4s %-7s %-9s %-22s %-22s %-10s"
        % ("m", "tuple", "cos", "N_nc%2", "bit_{m+1}", "v2(N_nc) profile",
           "v2(C) profile", "min v2(W)"))
    for (deg, pidx, tix) in [(2, 0, 0), (3, 0, 0), (4, 0, 0), (5, 0, 0),
                             (6, 0, 0)]:
        P = ir4[deg][pidx]
        for (name, desc, hs) in [eq[tix]]:
            S = field_setup(R4, P, hs)
            F = S.F
            qP = S.qP
            n = F.n
            m = S.m
            Tj = build_Tj_fast(S)
            for ci, D in enumerate(coset_reps(F)):
                M, Ttab = build_M_fast(S, Tj, D)
                Cu = cu_masks_fast(S)
                nd = noncube_data(S, D)
                UncMask, CubeMask = layer_masks(nd["f"], nd["U"], qP)
                Nnc = sum(nd["f"])
                Ncube = len(nd["U"]) - Nnc
                ulist = [0] + [F.phi_inv[1 << j] for j in range(n)]
                R = rows_fast(S, M, Ttab, Cu, ulist)
                SP = rows_split(S, M, Cu, ulist, UncMask, CubeMask, Nnc,
                                Ncube)
                pdf = phase_full(S, D)
                x0, wstar, E0x0 = zero_spike(S, D, pdf)
                sigD = F.mul(S.sigma, D)
                pN = Counter()
                pC = Counter()
                pW = Counter()
                nbit = 0
                nbit_bad = 0
                npar = 0
                npar_bad = 0
                nbit1 = 0
                nzspike = 0
                for u in ulist:
                    r1, r2 = SP[u]
                    ru = R[u]
                    for w in range(qP):
                        v = ru[w]
                        z = 0
                        if w == wstar:
                            z = qP if not F.tr[F.mul(u, x0) ^
                                               F.mul(w, sigD) ^ E0x0] else -qP
                            nzspike += 1
                        N1 = r1[w] // (1 << m)
                        C1 = r2[w] // (1 << (m + 1))
                        assert r1[w] + r2[w] + z == v,                             "the three-layer split is not additive"
                        assert r1[w] % (1 << m) == 0, "W^nc is not divisible"
                        assert r2[w] % (1 << (m + 1)) == 0,                             "W^cube is not divisible"
                        nbit += 1
                        if ((v >> (m + 1)) & 1) !=                                 (((N1 >> 1) & 1) ^ (C1 & 1)):
                            nbit_bad += 1
                        if ((v >> (m + 1)) & 1):
                            nbit1 += 1
                        npar += 1
                        if (N1 & 1) != (Nnc % 2):
                            npar_bad += 1
                        pN[min(v2(N1), 9)] += 1
                        pC[min(v2(C1), 9)] += 1
                        pW[min(v2(v), 12)] += 1
                nchk += nbit + npar
                nbad += nbit_bad + npar_bad
                log("   %-4d %-5s %-4d %-7d %-9s %-22s %-22s %-10s"
                    % (m, name, ci, Nnc % 2,
                       "0" if nbit1 == 0 else "%d/%d" % (nbit1, nbit),
                       str(sorted(pN.items())), str(sorted(pC.items())),
                       str(min(pW))))
                log("        spike x_0=%d at w_*=%d (%d of %d pairs); "
                    "bit_{m+1}W formula %d bad, bit_0(N_nc) %d bad"
                    % (x0, wstar, nzspike, nbit, nbit_bad, npar_bad))
                rows.append(dict(m=m, name=name, ci=ci, Nnc=Nnc,
                                 Ncube=Ncube, pN=sorted(pN.items()),
                                 pC=sorted(pC.items()),
                                 pW=sorted(pW.items()), x0=x0, wstar=wstar,
                                 nbit=nbit, nbit1=nbit1,
                                 nbit_bad=nbit_bad, npar_bad=npar_bad))
        sys.stdout.flush()
    assert nbad == 0, "the level formula or the parity law failed"
    return rows, nchk, nbad


# ============================================================================
# SUITE B -- Frontier 1.2: the m = 7 certification (q_P = 16384)
# ============================================================================

def triple_rows(F, n, cap, rng):
    out = []
    for (i, j, k) in itertools.combinations(range(n), 3):
        u = F.phi_inv[(1 << i) | (1 << j) | (1 << k)]
        if u not in out:
            out.append(u)
        if len(out) >= cap:
            break
    while len(out) < cap:
        u = rng.randrange(1, F.qP)
        if u not in out:
            out.append(u)
    return out


def suiteB_m7(R4, eq, log):
    log("=" * 78)
    log("SUITE B  Frontier 1.2 -- the m = 7 certification (q_P = 4^7 = 16384).")
    log("         128 rows u (14 basis + 91 pair + 23 triple/random) x 16384 w")
    log("         on EQ-A / EQ-S / EQ-C, coset 0; 15 rows on the other six.")
    log("=" * 78)
    import gc
    import random
    rng = random.Random(20261205)
    P7 = first_irred(R4, 7)
    assert P7 is not None
    log("   modulus P = %s (degree 7 over F_4[T])" % R4.poly_str(P7))
    rows = []
    nchk2 = 0
    nbad2 = 0
    nchk3 = 0
    nbad3 = 0
    Fshared = None
    Cu = None
    for (name, desc, hs) in [eq[0], eq[3], eq[2]]:
        S = field_setup(R4, P7, hs)
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        assert qP == 16384 and n == 14 and m == 7
        if Fshared is None:
            Fshared = F
        Cu = cu_masks_fast(S)
        for ci, D in enumerate(coset_reps(F)):
            M, Ttab = build_M_incremental(S, D)
            A2 = [(qP - S.ns) - 2 * Ttab[b] for b in range(qP)]
            nd = noncube_data(S, D)
            Nnc = sum(nd["f"])
            UncMask, CubeMask = layer_masks(nd["f"], nd["U"], qP)
            Ncube = len(nd["U"]) - Nnc
            ulist = [0] + [F.phi_inv[1 << j] for j in range(n)]
            R = rows_fast(S, M, Ttab, Cu, ulist, A2)
            W0 = R[0]
            c1 = [(W0[w] >> (m + 1)) & 1 for w in range(qP)]
            c2 = [(W0[w] >> (m + 2)) & 1 for w in range(qP)]
            c3 = [(W0[w] >> (m + 3)) & 1 for w in range(qP)]
            c4 = [(W0[w] >> (m + 4)) & 1 for w in range(qP)]
            Lp = [0] * qP
            Lpp = [0] * qP
            for j in range(n):
                rj = R[ulist[1 + j]]
                bj = 1 << j
                for w in range(qP):
                    v = rj[w]
                    if ((v >> (m + 2)) & 1) ^ c2[w]:
                        Lp[w] |= bj
                    if ((v >> (m + 3)) & 1) ^ c3[w]:
                        Lpp[w] |= bj
            nzl = sum(1 for v in Lp if v)
            nzll = sum(1 for v in Lpp if v)
            # the two layers on the u = 0 row
            S1 = [Nnc - 2 * (mm & UncMask).bit_count() for mm in M]
            S2 = [Ncube - 2 * (mm & CubeMask).bit_count() for mm in M]
            fwht_inplace(S1)
            fwht_inplace(S2)
            phi = F.phi
            pN = Counter()
            pC = Counter()
            for w in range(qP):
                pN[min(v2(S1[phi[w]] // (1 << m)), 9)] += 1
                pC[min(v2(S2[phi[w]] // (1 << (m + 1))), 9)] += 1
            # the extra rows
            if ci == 0:
                pairs = [F.phi_inv[(1 << i) | (1 << j)]
                         for i in range(n) for j in range(i + 1, n)]
                tri = triple_rows(F, n, 23, rng)
                extra = [u for u in pairs + tri if u not in ulist]
            else:
                extra = []
            N = 0
            B0 = 0
            for u in extra:
                ru = rows_fast(S, M, Ttab, Cu, [u], A2)[u]
                for w in range(qP):
                    v = ru[w]
                    if v == 0:
                        B0 += 1
                    elif v % qP:
                        N += 1
                    nchk2 += 1
                    if ((v >> (m + 2)) & 1) != (c2[w] ^ F.tr[F.mul(u, Lp[w])]):
                        nbad2 += 1
                    nchk3 += 1
                    if ((v >> (m + 3)) & 1) != (c3[w] ^ F.tr[F.mul(u, Lpp[w])]):
                        nbad3 += 1
            bnd = 0
            for w in range(qP):
                if Lpp[w]:
                    bnd += qP // 2
                elif c3[w]:
                    bnd += qP
            rows.append(dict(name=name, ci=ci, qP=qP, m=m, Nnc=Nnc,
                             Ncube=Ncube, Xnc=nd["Xnc"], rankB=nd["rankB"],
                             wQ=sum(nd["Q"]), L0=nd["L0"],
                             degf=anf_degree(moebius(nd["f"], qP), qP),
                             c1=sum(c1), c2=sum(c2), c3=sum(c3), c4=sum(c4),
                             nzl=nzl, nzll=nzll, nrows=len(extra), N=N,
                             B0=B0, bnd=bnd,
                             pN=sorted(pN.items()), pC=sorted(pC.items())))
            log("   %-5s cos=%d  N_nc=%-6d N_cube=%-6d X_nc=%-3s rankB=%d "
                "#Q=1=%-6d L_0=%-4d deg_ANF(1_nc)=%d"
                % (name, ci, Nnc, Ncube, "0" if nd["Xnc"] == 0 else "nz",
                   nd["rankB"], sum(nd["Q"]), nd["L0"],
                   anf_degree(moebius(nd["f"], qP), qP)))
            log("        #c1=%d #c2=%d #c3=%d #c4=%d   #{L'_w != 0}=%d   "
                "#{L''_w != 0}=%d" % (sum(c1), sum(c2), sum(c3), sum(c4),
                                      nzl, nzll))
            log("        layers on u=0:  v2(N_nc) %s   v2(C) %s"
                % (str(sorted(pN.items())), str(sorted(pC.items()))))
            if extra:
                log("        %d extra rows: #{v_2(W) < 2m} = %d (%.5f), "
                    "#{W = 0} = %d, proved bound %d (%.5f q_P^2)"
                    % (len(extra), N, N / float(len(extra) * qP), B0, bnd,
                       bnd / float(qP * qP)))
        sys.stdout.flush()
    log("")
    log("   bit_{m+2} affine in u: %d checks, %d failures" % (nchk2, nbad2))
    log("   bit_{m+3} affine in u: %d checks, %d failures" % (nchk3, nbad3))
    log("   #{w : L'_w != 0} over the 9 spectra = %s"
        % sorted(set(r["nzl"] for r in rows)))
    log("   #{w : L''_w != 0} over the 9 spectra = %s"
        % sorted(set(r["nzll"] for r in rows)))
    log("   #{w : c_2(w) = 1} over the 9 spectra = %s"
        % sorted(set(r["c2"] for r in rows)))
    assert nbad2 == 0, "bit_{m+2} is not affine in u at m = 7"
    assert nbad3 == 0, "bit_{m+3} is not affine in u at m = 7"
    assert all(r["nzl"] == 0 for r in rows), "L'_w != 0 at m = 7"
    assert all(r["c2"] == 0 for r in rows), "c_2 != 0 at m = 7"
    return rows, nchk2, nbad2, nchk3, nbad3


# ============================================================================
# SUITE C -- Frontier 1.3: the m = 8 push (q_P = 65536)
# ============================================================================

M8_BASIS = {"EQ-A": 16, "EQ-S": 16, "EQ-C": 0}
M8_PAIRS = {"EQ-A": 4}


def suiteC_m8(R4, eq, log):
    import gc
    log("=" * 78)
    log("SUITE C  Frontier 1.3 -- the m = 8 push (q_P = 4^8 = 65536,")
    log("         E = F_{2^16}, 4^8 - 1 = 65535 = 3 * 5 * 17 * 257).")
    log("         Scope: EQ-A 16 basis + 4 pair rows, EQ-S 16 basis rows,")
    log("         EQ-C the u = 0 row only (the <= 45 s budget).")
    log("=" * 78)
    t0 = time.time()
    P8 = first_irred(R4, 8)
    assert P8 is not None
    log("   modulus P = %s (degree 8 over F_4[T])" % R4.poly_str(P8))
    rows = []
    nchk2 = 0
    nbad2 = 0
    nchk3 = 0
    nbad3 = 0
    F8 = None
    for (name, desc, hs) in [eq[0], eq[3], eq[2]]:
        S = field_setup(R4, P8, hs)
        F = S.F
        qP = S.qP
        n = F.n
        m = S.m
        assert qP == 65536 and n == 16 and m == 8
        if F8 is None:
            F8 = F
        t1 = time.time()
        Cu = cu_masks_fast(S)
        for ci, D in enumerate([1]):
            M, Ttab = build_M_incremental(S, D)
            log("   %-5s : M built in %.2f s" % (name, time.time() - t1))
            sys.stdout.flush()
            A2 = [(qP - S.ns) - 2 * Ttab[b] for b in range(qP)]
            nd = noncube_data(S, D)
            Nnc = sum(nd["f"])
            UncMask, CubeMask = layer_masks(nd["f"], nd["U"], qP)
            Ncube = len(nd["U"]) - Nnc
            ulist = [0] + [F.phi_inv[1 << j] for j in range(M8_BASIS[name])]
            R = rows_fast(S, M, Ttab, Cu, ulist, A2)
            W0 = R[0]
            c1 = [(W0[w] >> (m + 1)) & 1 for w in range(qP)]
            c2 = [(W0[w] >> (m + 2)) & 1 for w in range(qP)]
            c3 = [(W0[w] >> (m + 3)) & 1 for w in range(qP)]
            c4 = [(W0[w] >> (m + 4)) & 1 for w in range(qP)]
            Lp = [0] * qP
            Lpp = [0] * qP
            for j in range(M8_BASIS[name]):
                rj = R[ulist[1 + j]]
                bj = 1 << j
                for w in range(qP):
                    if ((rj[w] >> (m + 2)) & 1) ^ c2[w]:
                        Lp[w] |= bj
                    if ((rj[w] >> (m + 3)) & 1) ^ c3[w]:
                        Lpp[w] |= bj
            nzl = sum(1 for v in Lp if v)
            nzll = sum(1 for v in Lpp if v)
            bnd = qP * sum(c3)
            S1 = [Nnc - 2 * (mm & UncMask).bit_count() for mm in M]
            S2 = [Ncube - 2 * (mm & CubeMask).bit_count() for mm in M]
            fwht_inplace(S1)
            fwht_inplace(S2)
            phi = F.phi
            pN = Counter()
            pC = Counter()
            for w in range(qP):
                pN[min(v2(S1[phi[w]] // (1 << m)), 9)] += 1
                pC[min(v2(S2[phi[w]] // (1 << (m + 1))), 9)] += 1
            pairs = [F.phi_inv[(1 << i) | (1 << j)]
                     for i in range(n) for j in range(i + 1, n)]
            extra = [u for u in pairs if u not in ulist][:M8_PAIRS.get(name, 0)]
            N = 0
            B0 = 0
            for u in extra:
                ru = rows_fast(S, M, Ttab, Cu, [u], A2)[u]
                for w in range(qP):
                    v = ru[w]
                    if v == 0:
                        B0 += 1
                    elif v % qP:
                        N += 1
                    nchk2 += 1
                    if ((v >> (m + 2)) & 1) != (c2[w] ^ F.tr[F.mul(u, Lp[w])]):
                        nbad2 += 1
                    nchk3 += 1
                    if ((v >> (m + 3)) & 1) != (c3[w] ^ F.tr[F.mul(u, Lpp[w])]):
                        nbad3 += 1
            rows.append(dict(name=name, ci=ci, qP=qP, m=m, Nnc=Nnc,
                             Ncube=Ncube, Xnc=nd["Xnc"], rankB=nd["rankB"],
                             wQ=sum(nd["Q"]), L0=nd["L0"],
                             degf=anf_degree(moebius(nd["f"], qP), qP),
                             c1=sum(c1), c2=sum(c2), c3=sum(c3), c4=sum(c4),
                             nzl=nzl if M8_BASIS[name] else -1,
                             nzll=nzll if M8_BASIS[name] else -1,
                             nbasis=M8_BASIS[name], nrows=len(extra), N=N,
                             B0=B0, bnd=bnd, pN=sorted(pN.items()),
                             pC=sorted(pC.items())))
            log("   %-5s cos=%d  N_nc=%-6d N_cube=%-6d X_nc=%-3s rankB=%d "
                "#Q=1=%-6d L_0=%-4d deg_ANF(1_nc)=%d"
                % (name, ci, Nnc, Ncube, "0" if nd["Xnc"] == 0 else "nz",
                   nd["rankB"], sum(nd["Q"]), nd["L0"],
                   anf_degree(moebius(nd["f"], qP), qP)))
            if M8_BASIS[name]:
                log("        #c1=%d #c2=%d #c3=%d #c4=%d   #{L'_w != 0}=%d   "
                    "#{L''_w != 0}=%d" % (sum(c1), sum(c2), sum(c3), sum(c4),
                                          nzl, nzll))
            else:
                log("        #c1=%d #c2=%d #c3=%d #c4=%d   #{L'_w != 0}=n/a   "
                    "#{L''_w != 0}=n/a  (no basis rows)"
                    % (sum(c1), sum(c2), sum(c3), sum(c4)))
            log("        layers on u=0:  v2(N_nc) %s   v2(C) %s"
                % (str(sorted(pN.items())), str(sorted(pC.items()))))
            log("        proved bound q_P #{w : c_3(w) = 1} = %d (%.5f q_P^2)"
                % (bnd, bnd / float(qP * qP)))
            if extra:
                log("        %d pair rows: #{v_2(W) < 2m} = %d (%.5f), "
                    "#{W = 0} = %d" % (len(extra), N,
                                       N / float(len(extra) * qP), B0))
            del M, Ttab, A2, S1, S2, UncMask, CubeMask
            gc.collect()
        sys.stdout.flush()
    log("   bit_{m+2} affine in u on the pair rows: %d checks, %d failures"
        % (nchk2, nbad2))
    log("   bit_{m+3} affine in u on the pair rows: %d checks, %d failures"
        % (nchk3, nbad3))
    el = time.time() - t0
    log("   m = 8 wall time: %.2f s" % el)
    assert nbad2 == 0, "bit_{m+2} is not affine in u at m = 8"
    assert nbad3 == 0, "bit_{m+3} is not affine in u at m = 8"
    return rows, nchk2, nbad2, nchk3, nbad3, el


# ============================================================================
# SUITE D -- Frontier 2: the parallelogram-free J_6 = 0 witnesses over F_32
# ============================================================================

def walsh_profile(S, M, Ttab, Cu, A2, ulist, extra, m):
    """Sampled-plane statistics of W(u,w)."""
    F = S.F
    qP = S.qP
    N = 0
    B0 = 0
    nz = 0
    gsum = 0
    n = 0
    vmin = 99
    for u in ulist + extra:
        ru = rows_fast(S, M, Ttab, Cu, [u], A2)[u]
        for w in range(qP):
            v = ru[w]
            n += 1
            if v == 0:
                B0 += 1
            else:
                nz += 1
                if v % qP:
                    N += 1
                vv = v2(v)
                if vv < vmin:
                    vmin = vv
            gsum += abs(v)
    return dict(n=n, N=N, B0=B0, nz=nz, vmin=vmin,
                nonint=N / float(n), nzfrac=nz / float(n),
                Eg=gsum / float(n) / qP)


def suiteD_j6(R4, log):
    log("=" * 78)
    log("SUITE D  Frontier 2 -- the parallelogram-free J_6 = 0, e_4 = 0")
    log("         6-tuples over F_32, embedded into F_32[T]/(deg 2) (m = 5)")
    log("         and into F_64 (m = 3); 2s = 6 Walsh monodromy.")
    log("=" * 78)
    out = {}
    # ---- the exhaustive F_32 search (identical to Wave 104-B) --------------
    mul32, inv32 = f2_table(0b100101, 5)
    elems = list(range(32))
    h3, h5, nsub, n3, n5 = stratum_search(elems, mul32, log,
                                           "F_32 = F_2[T]/(T^5+T^2+1)")
    pf3 = [x for x in h3 if para_count(x) == 0]
    pf5 = [x for x in h5 if para_count(x) == 0]
    log("        PARALLELOGRAM-FREE  e_3=e_4=0 : %d    e_4=e_5=0 : %d"
        % (len(pf3), len(pf5)))
    assert len(pf3) == 341 and len(pf5) == 186, "F_32 census changed"
    out["pf3"] = pf3
    out["pf5"] = pf5
    # ---- the m = 5 embedding ------------------------------------------------
    R32 = GF2rPolyRing(5, 0b100101)
    P2 = first_irred(R32, 2)
    assert P2 is not None
    F5 = FastField(R32, P2)
    assert F5.qP == 1024 and F5.n == 10 and F5.n // 2 == 5
    log("   m = 5 field: E = F_32[T]/(%s), q_P = %d, n = %d, m = %d"
        % (R32.poly_str(P2), F5.qP, F5.n, F5.n // 2))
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
    for (fam, tag, ev, six) in sel:
        log("        witness %-3s %-9s %-24s e = %s"
            % (fam, tag, str(six), str(ev[1:])))
    rows = []
    nchk = 0
    nbad = 0
    for (fam, tag, ev, six) in sel:
        etas = list(six)
        for pres in ("beta=0", "beta=1"):
            betas = [0] * 6 if pres == "beta=0" else [1] * 6
            S = setup_generic(F5, etas, betas)
            Tj = build_Tj_fast(S)
            Cu = cu_masks_fast(S)
            for ci, D in enumerate(coset_reps(F5)):
                nd = noncube_data(S, D)
                c = census(S, D)
                M, Ttab = build_M_fast(S, Tj, D)
                A2 = [(F5.qP - S.ns) - 2 * Ttab[b] for b in range(F5.qP)]
                if pres == "beta=0":
                    ulist = [0] + [F5.phi_inv[1 << j] for j in range(F5.n)]
                    pairs = [F5.phi_inv[(1 << i) | (1 << j)]
                             for i in range(F5.n) for j in range(i + 1, F5.n)]
                    extra = pairs[:32]
                    prof = walsh_profile(S, M, Ttab, Cu, A2, ulist, extra, 5)
                else:
                    ulist = [0] + [F5.phi_inv[1 << j] for j in range(4)]
                    prof = walsh_profile(S, M, Ttab, Cu, A2, ulist, [], 5)
                rows.append(dict(fam=fam, tag=tag, six=six, ev=ev, pres=pres,
                                 ci=ci, Nnc=nd["Nnc"], Nnc2=nd["Nnc"] % 2,
                                 Xnc=nd["Xnc"], rankB=nd["rankB"],
                                 L0=nd["L0"], kmin=c["kmin"],
                                 degf=c["degf"], Ncube=c["Ncube"],
                                 prof=prof))
            sys.stdout.flush()
    log("")
    log("   %-4s %-9s %-4s %-4s %-7s %-6s %-6s %-5s %-5s %-9s %-9s %-9s"
        % ("fam", "tag", "pres", "cos", "N_nc", "N%2", "X_nc", "rkB",
           "kmin", "nonint", "nz_frac", "E[g_P]"))
    for r in rows:
        p = r["prof"]
        log("   %-4s %-9s %-4s %-4d %-7d %-6d %-6s %-5d %-5d %-9.5f %-9.5f "
            "%-9.5f" % (r["fam"], r["tag"], r["pres"][-1], r["ci"], r["Nnc"],
                        r["Nnc2"], "0" if r["Xnc"] == 0 else "nz",
                        r["rankB"], r["kmin"], p["nonint"], p["nzfrac"],
                        p["Eg"]))
    # ---- the m = 3 embedding ------------------------------------------------
    R2 = GF2rPolyRing(1, 2)
    F3 = FastField(R2, [1, 1, 0, 0, 0, 0, 1])
    assert F3.qP == 64 and F3.n == 6
    log("")
    log("   m = 3 field: E = F_64 = F_2[T]/(T^6+T+1), q_P = 64, n = 6, m = 3")
    mul64, inv64 = f2_table(0b1000011, 6)
    import random
    rng = random.Random(20261205)
    w3 = []
    while len(w3) < 4:
        six = sorted(rng.sample(range(64), 6))
        ev = esym6(six, mul64)
        if (ev[3] == 0 and ev[4] == 0 and ev[1] and para_count(six) == 0) or \
           (ev[4] == 0 and ev[5] == 0 and ev[1] and para_count(six) == 0):
            if six not in [x[0] for x in w3]:
                w3.append((six, ev))
    rows3 = []
    for (six, ev) in w3:
        etas = list(six)
        S = setup_generic(F3, etas, [0] * 6)
        Tj = build_Tj_fast(S)
        Cu = cu_masks_fast(S)
        for ci, D in enumerate(coset_reps(F3)):
            nd = noncube_data(S, D)
            c = census(S, D)
            M, Ttab = build_M_fast(S, Tj, D)
            A2 = [(F3.qP - S.ns) - 2 * Ttab[b] for b in range(F3.qP)]
            ulist = list(range(F3.qP))
            prof = walsh_profile(S, M, Ttab, Cu, A2, ulist, [], 3)
            rows3.append(dict(six=six, ev=ev, ci=ci, Nnc=nd["Nnc"],
                              Nnc2=nd["Nnc"] % 2, Xnc=nd["Xnc"],
                              rankB=nd["rankB"], L0=nd["L0"], kmin=c["kmin"],
                              degf=c["degf"], prof=prof))
    log("   %-26s %-4s %-7s %-6s %-6s %-5s %-5s %-9s %-9s %-9s"
        % ("6-tuple", "cos", "N_nc", "N%2", "X_nc", "rkB", "kmin", "nonint",
           "nz_frac", "E[g_P]"))
    for r in rows3:
        p = r["prof"]
        log("   %-26s %-4d %-7d %-6d %-6s %-5d %-5d %-9.5f %-9.5f %-9.5f"
            % (str(r["six"]), r["ci"], r["Nnc"], r["Nnc2"],
               "0" if r["Xnc"] == 0 else "nz", r["rankB"], r["kmin"],
               p["nonint"], p["nzfrac"], p["Eg"]))
    log("")
    km = [r["kmin"] for r in rows if r["pres"] == "beta=0"]
    log("   m = 5 witnesses: k_min(D) over all 12 tuples x 3 cosets = %s"
        % str(sorted(Counter(km).items())))
    log("   m = 5 witnesses: k_min(D) < m on %d of %d spectra"
        % (sum(1 for k in km if k < 5), len(km)))
    log("   m = 5 witnesses: N_nc mod 2 = 0 on %d of %d spectra"
        % (sum(1 for r in rows if r["Nnc2"] == 0), len(rows)))
    log("   m = 5 witnesses: X_nc = 0 on %d of %d spectra"
        % (sum(1 for r in rows if r["Xnc"] == 0), len(rows)))
    km3 = [r["kmin"] for r in rows3]
    log("   m = 3 witnesses: k_min(D) = %s" % str(sorted(Counter(km3).items())))
    out["rows"] = rows
    out["rows3"] = rows3
    return out, nchk, nbad


# ============================================================================
# SUITE E -- Frontier 3: the two-orbit family at 3 | m (m = 6)
# ============================================================================

def suiteE_twoorbit(R4, ir4, log):
    log("=" * 78)
    log("SUITE E  Frontier 3 -- the two-orbit (e_1 = 0) family at 3 | m,")
    log("         m = 6 (q_P = 4096), over F_4[T]/(deg 6) and F_64[T]/(deg 2).")
    log("=" * 78)
    R64 = GF2rPolyRing(6, 0b1000011)
    fields = [("F_4[T]/(deg 6)", R4, ir4[6][0]),
              ("F_64[T]/(deg 2)", R64, first_irred(R64, 2))]
    rows = []
    nform = 0
    nbad = 0
    nmech = 0
    nmech_bad = 0
    ntup = 0
    for (label, R, P) in fields:
        if P is None:
            continue
        F = FastField(R, P)
        qP = F.qP
        n = F.n
        m = F.n // 2
        assert qP == 4096 and m == 6
        om = F.exp[(qP - 1) // 3]
        om2 = F.mul(om, om)
        E3 = (qP - 1) // 3
        Ds = coset_reps(F)
        cnt = 0
        for ai in range(3):
            a = F.exp[ai]
            for bk in range(1, 26):
                b = F.exp[bk]
                if b == a or b == F.mul(om, a) or b == F.mul(om2, a):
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
                kmins = []
                nnc = []
                xnc0 = []
                for D in Ds:
                    c = census(S, D)
                    kmins.append(c["kmin"])
                    nnc.append(c["Nnc"] % 2)
                    xnc0.append(1 if c["Xnc"] == 0 else 0)
                if cnt <= 6:
                    W2 = H_support(F, m, evf[3], evf[6], 2)
                    W4 = H_support(F, m, evf[3], evf[6], 4)
                    nd0 = noncube_data(S, 1)
                    PS = power_sums(F, nd0["f"], 3)
                    for e, val in PS.items():
                        tot = 0
                        for Wd in (W2, W4):
                            for N, cc in Wd.items():
                                t = N + e
                                if t > 0 and t % (qP - 1) == 0:
                                    tot ^= cc
                        nmech += 1
                        if tot != val:
                            nmech_bad += 1
                rows.append((label, cnt, m, qP, s0, s1, s2, kmins, nnc,
                             xnc0))
        log("   %-18s : %d two-orbit tuples at m = 6 (q_P = %d)"
            % (label, cnt, qP))
        sys.stdout.flush()
    log("")
    log("   (E1) S_0, S_1, S_2 : automaton vs direct vs Theorem F power sums")
    log("        %d checks, %d mismatches" % (nform, nbad))
    log("   (E2) the moment identity M_e = sum_y y^e (H^{2E3}+H^{4E3}), "
        "w_2(e) <= 3")
    log("        %d checks, %d mismatches" % (nmech, nmech_bad))
    log("")
    log("   %-18s %-4s %-4s %-4s %-14s %-10s %-10s"
        % ("field", "#", "S0", "S2", "k_min(D)", "Nnc%2", "Xnc=0?"))
    for r in rows[:24]:
        log("   %-18s %-4d %-4s %-4s %-14s %-10s %-10s"
            % (r[0], r[1], "0" if r[4] == 0 else "nz",
               "0" if r[6] == 0 else "nz", str(r[7]), str(r[8]), str(r[9])))
    log("   ... (%d rows in total; the full census is summarised below)"
        % len(rows))
    log("")
    nz_s0 = sum(1 for r in rows if r[4] != 0)
    nz_s1 = sum(1 for r in rows if r[5] != 0)
    nz_s2 = sum(1 for r in rows if r[6] != 0)
    ok = sum(1 for r in rows if all(k <= 3 for k in r[7]))
    log("   S_0 != 0 on %d / %d tuples   S_1 != 0 on %d   S_2 != 0 on %d"
        % (nz_s0, len(rows), nz_s1, nz_s2))
    log("   k_min(D) <= 3 on all three cosets: %d / %d tuples" % (ok,
                                                                 len(rows)))
    log("   N_nc mod 2 = 1 on %d spectra;  X_nc != 0 on %d spectra"
        % (sum(1 for r in rows for v in r[8] if v),
           sum(1 for r in rows for v in r[9] if not v)))
    assert nbad == 0, "two-orbit power-sum formula mismatch at m = 6"
    assert nmech_bad == 0, "two-orbit moment identity mismatch at m = 6"
    return rows, nform, nbad, nmech, nmech_bad, ntup


def suiteE_symbolic(log):
    """The exact weight <= 3 characterisation of the surviving monomials."""
    log("=" * 78)
    log("SUITE E'  Frontier 3.2 -- the exact weight <= 3 symbolic")
    log("          characterisation of M_e from 1_nc = H^{2E3} + H^{4E3}.")
    log("=" * 78)
    out = []
    for m in (3, 4, 5, 6):
        qP = 4 ** m
        q1 = qP - 1
        # the exponent sets: supp(H^{2E3}) = {sum d_l 4^l : d_l in {14,8,2}},
        # supp(H^{4E3}) with digits {28,16,4}
        res2 = set()
        res4 = set()
        cur = {0}
        for l in range(m):
            p4 = 4 ** l
            cur = set(N + d * p4 for N in cur for d in (14, 8, 2))
        res2 = set((q1 - (N % q1)) % q1 for N in cur)
        cur = {0}
        for l in range(m):
            p4 = 4 ** l
            cur = set(N + d * p4 for N in cur for d in (28, 16, 4))
        res4 = set((q1 - (N % q1)) % q1 for N in cur)
        both = res2 | res4
        cnt = Counter()
        for e in both:
            if e < qP:
                cnt[w2(e)] += 1
        # which weights <= 3 are attained, and by which layer
        att2 = Counter(w2(e) for e in res2 if e < qP)
        att4 = Counter(w2(e) for e in res4 if e < qP)
        w01 = sorted(set([e for e in both if e < qP and w2(e) <= 1]))
        log("   m=%d q_P=%-6d  |supp(H^{2E3})|=%d  |supp(H^{4E3})|=%d"
            % (m, qP, len(res2), len(res4)))
        log("        achievable weights of e (mod q_P-1) from H^{2E3}: %s"
            % str(sorted(att2.items())))
        log("        achievable weights of e (mod q_P-1) from H^{4E3}: %s"
            % str(sorted(att4.items())))
        log("        weight <= 1 residues present: %s  (M_0 = M_{2^j} = 0 "
            "requires these to be absent)" % str(w01))
        out.append(dict(m=m, qP=qP, att2=sorted(att2.items()),
                        att4=sorted(att4.items()), w01=w01))
    return out


# ============================================================================
# Previews
# ============================================================================

def make_previews(outdir, rA, rB, rC, rD, rE, log):
    os.makedirs(outdir, exist_ok=True)
    # ---- chart 1: the bit-climbing staircase at m = 7 and m = 8 ------------
    labs = ["%s7c%d" % (r["name"][-1], r["ci"]) for r in rB]
    labs += ["%s8" % r["name"][-1] for r in rC]

    def frac(key, r):
        v = r[key]
        return None if v < 0 else v / float(r["qP"])

    bar_chart(os.path.join(outdir, "wave105b_m8_push.png"),
              "Wave 105-B: the bit-climbing staircase at m = 7 and m = 8",
              labs,
              [("#c1", GREY, [frac("c1", r) for r in rB + rC]),
               ("#c2", BLUE, [frac("c2", r) for r in rB + rC]),
               ("#c3", ORANGE, [frac("c3", r) for r in rB + rC]),
               ("#L'!=0", GREEN, [frac("nzl", r) for r in rB + rC]),
               ("#L''!=0", DARK, [frac("nzll", r) for r in rB + rC])],
              1.0,
              "fractions of |E|; L''_w collapses to 0 at m = 8 (no bar = "
              "not measured)")
    # ---- chart 2: the 2-adic profile of the two layers ---------------------
    ms = sorted(set(r["m"] for r in rA))
    v0 = []
    v1 = []
    for mm in ms:
        sub = [r for r in rA if r["m"] == mm]
        tot = float(sum(r["nbit"] for r in sub))
        v0.append(sum(dict(r["pN"]).get(1, 0) for r in sub) / tot)
        v1.append(sum(dict(r["pC"]).get(0, 0) for r in sub) / tot)
    bar_chart(os.path.join(outdir, "wave105b_layer_profile.png"),
              "Wave 105-B: the two layers at the level-(m+1) bit",
              ["m=%d" % mm for mm in ms],
              [("bit_1(N_nc) = 1", BLUE, v0), ("bit_0(C) = 1", ORANGE, v1)],
              1.0,
              "bit_{m+1}W = bit_1(N_nc) + bit_0(C); the two frequencies "
              "coincide exactly for m >= 4 and differ for m = 2, 3")
    # ---- chart 3: the J_6 = 0 spectra --------------------------------------
    if rD and rD.get("rows"):
        sub = [r for r in rD["rows"] if r["pres"] == "beta=0"]
        labs = ["%s%d" % (r["fam"], i // 3) for i, r in enumerate(sub)]
        bar_chart(os.path.join(outdir, "wave105b_j6_spectra.png"),
                  "Wave 105-B: parallelogram-free J_6 = 0 witnesses, m = 5",
                  labs,
                  [("non-integral frac", BLUE,
                    [r["prof"]["nonint"] for r in sub]),
                   ("nz_frac", GREEN, [r["prof"]["nzfrac"] for r in sub]),
                   ("k_min/5", ORANGE, [r["kmin"] / 5.0 for r in sub])],
                  1.0, "sampled 2s = 6 Walsh planes over F_32[T]/(deg 2)")
    # ---- chart 4: the two-orbit family at m = 6 ----------------------------
    if rE:
        km = Counter()
        for r in rE:
            for k in r[7]:
                km[k] += 1
        labs = ["k_min=%d" % k for k in sorted(km)]
        bar_chart(os.path.join(outdir, "wave105b_twoorbit_m6.png"),
                  "Wave 105-B: two-orbit family at 3 | m (m = 6, q_P = 4096)",
                  labs,
                  [("spectra", BLUE, [km[k] for k in sorted(km)])],
                  float(max(km.values()) + 1),
                  "k_min(D) over all tuples and all three cubic cosets")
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

    log("Wave 105-B: the m = 7 -> 8 bit-climbing staircase, the F_32")
    log("parallelogram-free J_6 = 0 spectra and the two-orbit family at 3 | m")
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
    log("")

    rB = suiteB_m7(R4, eq, log)
    log("   [wall time after Suite B: %.2f s]" % (time.time() - t0))
    log("")

    rC = suiteC_m8(R4, eq, log)
    log("   [wall time after Suite C: %.2f s]" % (time.time() - t0))
    log("")

    rD = suiteD_j6(R4, log)
    log("   [wall time after Suite D: %.2f s]" % (time.time() - t0))
    log("")

    rE = suiteE_twoorbit(R4, ir4, log)
    log("   [wall time after Suite E: %.2f s]" % (time.time() - t0))
    log("")

    rS = suiteE_symbolic(log)
    log("   [wall time after Suite E': %.2f s]" % (time.time() - t0))
    log("")

    log("=" * 78)
    log("SUMMARY")
    log("=" * 78)
    log("Suite A : %d decomposition / layer checks, %d mismatches"
        % (rA[1], rA[2]))
    log("Suite B : %d m = 7 spectra; bit_{m+2} affine %d checks (%d bad), "
        "bit_{m+3} affine %d checks (%d bad)"
        % (len(rB[0]), rB[1], rB[2], rB[3], rB[4]))
    log("Suite C : %d m = 8 spectra in %.2f s; bit_{m+2} %d checks (%d bad), "
        "bit_{m+3} %d checks (%d bad)"
        % (len(rC[0]), rC[5], rC[1], rC[2], rC[3], rC[4]))
    log("Suite D : %d m = 5 spectra + %d m = 3 spectra"
        % (len(rD[0]["rows"]), len(rD[0]["rows3"])))
    log("Suite E : %d two-orbit tuples at m = 6; S_0/S_1/S_2 %d checks "
        "(%d bad); moment identity %d checks (%d bad)"
        % (rE[5], rE[1], rE[2], rE[3], rE[4]))
    log("Suite E': %d symbolic weight profiles" % len(rS))
    log("Wall time: %.2f s" % (time.time() - t0))
    log("EXIT=0")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wave105b_probe_output.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    prev = os.path.join(here, "previews")
    make_previews(prev, rA[0], rB[0], rC[0], rD[0], rE[0], log)
    with open(os.path.join(prev, "wave105b_summary.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
