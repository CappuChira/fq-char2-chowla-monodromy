#!/usr/bin/env python3
"""
Wave 101-B (Repo C discovery): Equianharmonic c(w) up to q_P = 4096 and the
structural 2s = 6 base-4 automaton.

Pure Python 3 standard library.  Run with:

    python -B -I out/wave101b_equianharmonic_and_6pt_probe.py

Engine provenance
-----------------
The bit-packed F_2[T] arithmetic and the general GF(2^r)[T] polynomial ring are
carried over from the verified Wave 84-B / Wave 100-A probes of the release
repository fq-char2-chowla-monodromy.  Everything else is new in Wave 101-B:

  (i)   FastField: E = F_{2^r}[T]/(P) with log/antilog tables, so that the
        O(q_P^2) multiplication table of the earlier probes is replaced by O(1)
        multiplication.  This is what makes q_P = 4096 reachable.
  (ii)  The bit-packed exact evaluator of the whole row {W(0,w) : w in E} in
        O(q_P * n * 2s) big-integer XOR operations (see Theorem W0 below).
  (iii) The equianharmonic census at m = 2,3,4,5,6 (q_P = 16 ... 4096).
  (iv)  The 2s = 6 base-4 carry automaton and its census.

Mathematical conventions (identical to main.tex of the release repository)
--------------------------------------------------------------------------
  E   = F_q[T]/(P) = F_{2^d},  d = r deg P = 2m  (even absolute degree),
  Q(x)   = prod_j (x + eta_j),  A_0(x) = Q'(x)/Q(x) = sum_j 1/(x + eta_j),
  A(x)   = D^{-2} A_0(x),  D in E^x,
  U(E)   = E minus ({eta_j} union Z(A)),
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


def f2_powmod(base, exp, mod):
    res = 1
    b = f2_divmod(base, mod)[1]
    while exp:
        if exp & 1:
            res = f2_divmod(f2_mul(res, b), mod)[1]
        b = f2_divmod(f2_sq(b), mod)[1]
        exp >>= 1
    return res


def f2_is_irred(p):
    d = f2_deg(p)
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
        tr = [0] * q
        for a in range(q):
            s = 0
            cur = a
            for _ in range(r):
                s ^= cur
                cur = mul[cur][cur]
            tr[a] = s
        sqrt = [0] * q
        for a in range(q):
            cur = a
            for _ in range(r - 1):
                cur = mul[cur][cur]
            sqrt[a] = cur
        self.mul = mul
        self.inv = inv
        self.tr = tr
        self.sqrt = sqrt

    def trim(self, p):
        p = list(p)
        while p and p[-1] == 0:
            p.pop()
        return p

    def add(self, a, b):
        la, lb = len(a), len(b)
        n = la if la >= lb else lb
        res = [(a[i] if i < la else 0) ^ (b[i] if i < lb else 0) for i in range(n)]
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

    def deriv(self, a):
        res = [a[i] if (i & 1) else 0 for i in range(1, len(a))]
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
    """Elements of E are encoded exactly as in the Wave 84-B / 100-A probes:
    the integer  n = sum_i c_i 2^{r i}  with  c_i in {0,...,2^r-1}  the
    F_{2^r}-coefficient of T^i (0 <= i < degP).  Addition is XOR.
    Multiplication uses log/antilog tables of a primitive element, so it is
    O(1) instead of the O(q_P) table lookup of the earlier probes."""

    def __init__(self, R, P, verbose=False):
        self.R = R
        self.P = P
        self.r = R.r
        self.q = R.q
        self.degP = len(P) - 1
        self.qP = self.q ** self.degP
        self.n = self.r * self.degP
        self.order = self.qP - 1
        self._build()

    # -- encoding -----------------------------------------------------------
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

    # -- construction -------------------------------------------------------
    def _build(self):
        R = self.R
        P = self.P
        qP = self.qP
        order = self.order
        # prime divisors of q_P - 1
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
        # search for a primitive element
        cand = [[0, 1], [1, 1], [0, 1, 1], [1, 0, 1], [0, 0, 1, 1], [1, 1, 1],
                [0, 1, 0, 1], [1, 1, 0, 1]]
        gen = None
        for c in cand:
            if len(c) > self.degP + 1:
                continue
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
        # antilog / log tables, built in O(q_P * n) by using the F_2-linearity
        # of "multiply by the generator g".
        n = self.n
        gidx = self.to_idx(R.divmod(gen, P)[1])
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
        # trace table  Tr_{E/F_2}, by F_2-linearity
        Sq = []
        for i in range(n):
            Sq.append(self.to_idx(R.divmod(R.sq(self.to_poly(1 << i)),
                                           P)[1]))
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
        # trace-pairing permutation phi(u) with Tr(u x) = phi(u) . x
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
        """g^e using the polynomial ring (only used for the primitivity test)."""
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

    # -- arithmetic ---------------------------------------------------------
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
        """chi_3(a) = a^((q_P-1)/3) in F_4 (embedded in E)."""
        return self.pow(a, self.order // 3)

    def is_cube(self, a):
        if a == 0:
            return True
        return (self.log[a] % 3) == 0

    def mul_table(self):
        """Full multiplication table (only for small q_P, used by the
        brute-force reference engine)."""
        qP = self.qP
        t = [[0] * qP for _ in range(qP)]
        for a in range(qP):
            ra = t[a]
            if a == 0:
                continue
            la = self.log[a]
            for b in range(qP):
                if b:
                    ra[b] = self.exp[la + self.log[b]]
        return t


#!/usr/bin/env python3
"""Wave 101-B suites (development copy; the deliverable is the concatenation
of probe_core.py and this file)."""

import itertools
import os
import sys
import time
from collections import Counter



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
    """Equianharmonic 4-tuple from the normal form of Proposition D.1:
       rho_j = e1 * (s^4 + s) / (s + t_j),  t_j in F_4.
       Then prod_j (y + rho_j) = y^4 + e1 y^3 + mu^3 e1 with mu = e1 (s^4+s),
       so e_1(rho) = e1 != 0 and J_4(rho) = 0."""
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
    """Equianharmonic 4-tuples over F_4[T] (e_1 != 0, J_4 = 0)."""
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


F2_TUPLES = [
    ("4pt-A", "4pt (0,1,T,T^2)      beta!=0", [0, 1, 2, 4]),
    ("4pt-B", "4pt (0,1,T^2,T^4)    beta=0 ", [0, 1, 4, 16]),
    ("6pt-A", "6pt (0,1,T,T^2,T^3,T^4)   beta!=0", [0, 1, 2, 4, 8, 16]),
    ("6pt-B", "6pt (0,1,T^2,T^4,T^6,T^8) beta=0 ", [0, 1, 4, 16, 64, 256]),
    ("6pt-C", "6pt (0,1,T,T^2,T^4,T^5)   beta!=0", [0, 1, 2, 4, 16, 32]),
    ("6pt-D", "6pt (0,1,T,T^3,T^4,T^5)   beta!=0", [0, 1, 2, 8, 16, 32]),
    ("6pt-E", "6pt (0,1,T^2,T^2+1,T^4,T^4+1) beta=0", [0, 1, 4, 5, 16, 17]),
    ("6pt-F", "6pt (1,T,T^2,T^3,T^4,T^5)  beta!=0", [1, 2, 4, 8, 16, 32]),
    ("6pt-G", "6pt (1,T,T^2,T^3,T^4,T^6)  beta!=0", [1, 2, 4, 8, 16, 64]),
]


def f4_tuple(*coeffs):
    return [list(c) for c in coeffs]


F4_TUPLES = [
    ("4F4-a", "4pt (0,1,T,T^2)   beta!=0", f4_tuple([], [1], [0, 1], [0, 0, 1])),
    ("4F4-b", "4pt (0,1,T^2,T^4) beta=0 ",
     f4_tuple([], [1], [0, 0, 1], [0, 0, 0, 0, 1])),
    ("6F4-a", "6pt (0,1,T,T^2,T^3,T^4) beta!=0",
     f4_tuple([], [1], [0, 1], [0, 0, 1], [0, 0, 0, 1], [0, 0, 0, 0, 1])),
    ("6F4-b", "6pt (0,1,T^2,T^4,T^6,T^8) beta=0",
     f4_tuple([], [1], [0, 0, 1], [0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 0, 1],
              [0, 0, 0, 0, 0, 0, 0, 0, 1])),
]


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
    """F = F_{2^r}[T]/(P) with log/antilog tables, sigma^4 = T, and the
    Frobenius splitting h_j = h_{00,j}^2 + T h_{01,j}^2 giving
    eta_j = alpha_j + sigma^2 beta_j."""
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
    S.beta_zero = all(b == 0 for b in S.betas)
    return S


def build_Tj(S):
    """Tj[j][c] is the qP-bit integer whose bit x is Tr(c / (x + eta_j));
    the bits at x in {eta_i} are forced to 0 (those x are excluded from the
    sum).  Built from the n F_2-basis vectors by XOR, so it costs
    O(2s * n * qP) table lookups plus O(2s * qP) big-integer XORs."""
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
    """Xi(y) = sum_{x notin {eta_j}} psi( D^-2 sum_j (y+beta_j)^3/(x+eta_j) )
    for every y and every D in Dlist, by bit packing."""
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
    """{D : [W(0,w)]_{w in E}} -- the exact row u = 0 of the Walsh table."""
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
    """Reference evaluation of the row u = 0 by the explicit chi grid and a
    double FWHT.  O(qP^2)."""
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
    """Exact rows W(u, .) for u in u_list, via
       W(u,w) = sum_b psi(w b) S_u(b),  S_u(b) = (qP-2s) - 2 N_u(b),
       N_u(b) = #{t notin {eta} : Tr(u t) != Tr(F_b(t))}
              = A_u + T(b) - 2 popcount(M[b] & c_u)."""
    F = S.F
    qP = S.qP
    n = S.n
    ns = S.ns
    zc = set(S.etas)
    invD2 = F.inv(F.sq(D))
    sigD = F.mul(S.sigma, D)
    # M[b] = bit-vector over t of Tr(F_b(t))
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
    # c_u basis vectors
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


# ============================================================================
# The non-cube indicator census (O(q_P))
# ============================================================================

def census(S, D):
    """f(x) = 1 iff x in U(E) and A(x) = D^-2 A_0(x) is not a cube.
    Returns N_nc, X_nc, |U|, deg_ANF(f), k_min = n - deg_ANF(f), and the
    list of A_0 values."""
    F = S.F
    qP = S.qP
    n = S.n
    invD2 = F.inv(F.sq(D))
    f = [0] * qP
    A0 = [0] * qP
    U = []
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
        if not ok:
            continue
        A0[x] = s
        if s == 0:
            continue
        U.append(x)
        a = F.mul(invD2, s)
        if F.is_cube(a):
            Ncube += 1
        else:
            f[x] = 1
            Nnc += 1
            Xnc ^= x
    cf = moebius(f, qP)
    degf = anf_degree(cf, qP)
    return dict(f=f, A0=A0, U=U, Nnc=Nnc, Xnc=Xnc, Ncube=Ncube,
                degf=degf, kmin=n - degf, n=n, m=n // 2, qP=qP)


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


# ============================================================================
# Boolean-function diagnostics for the 2-adic level bits
# ============================================================================

def bit_anf_and_walsh(F, bits):
    """bits: list of 0/1 over E.  Returns (#ones, deg_ANF, Walsh spectrum as a
    sorted list of (value, multiplicity), and the number of distinct Walsh
    values)."""
    qP = F.qP
    n = F.n
    c = moebius(bits, qP)
    deg = anf_degree(c, qP)
    sig = [1 - 2 * b for b in bits]
    fwht_inplace(sig)
    cnt = Counter(sig)
    return sum(bits), deg, sorted(cnt.items()), len(cnt)


def level_bit(row, lev):
    mod = 1 << (lev + 1)
    return [((v % mod) >> lev) & 1 for v in row]


# ============================================================================
# The 2s = 6 base-4 carry automaton
# ============================================================================


def htilde_coeffs(F, etas):
    """Coefficients h_0..h_8 of  Htilde(z) = Rtilde(z) Qtilde(z)  where
       Q(x) = prod_j (x + eta_j) = x^6 + e_1 x^5 + ... + e_6,
       Q'(x) = e_1 x^4 + e_3 x^2 + e_5 = R(x)^2,
       Rtilde(z) = e_1 z^2 + e_3 z + e_5,
       Qtilde(z) = z^6 + e_1^2 z^5 + e_2^2 z^4 + e_3^2 z^3 + e_4^2 z^2
                   + e_5^2 z + e_6^2,
       H(y) = R(y) Q(y),  H(y)^2 = Htilde(y^2).
    Returns (coeffs dict d -> h_d, e_1..e_6)."""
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


def htilde_coeffs_4(F, etas):
    """The 2s = 4 analogue, in the shifted normal form of main.tex Prop. 5.3:
       Q(y + x_0) = y^4 + e_1 y^3 + e2t y^2 + e4t,  H(y) = y Q(y+x_0),
       Htilde(z) = z^5 + e_1^2 z^4 + e2t^2 z^3 + e4t^2 z."""
    e1 = 0
    for a in etas:
        e1 ^= a
    e2 = 0
    for i in range(4):
        for j in range(i + 1, 4):
            e2 ^= F.mul(etas[i], etas[j])
    e3 = 0
    for i in range(4):
        for j in range(i + 1, 4):
            for k in range(j + 1, 4):
                e3 ^= F.mul(F.mul(etas[i], etas[j]), etas[k])
    e4 = 1
    for a in etas:
        e4 = F.mul(e4, a)
    x0sq = F.mul(e3, F.inv(e1))
    x0 = F.sqrt(x0sq)
    Qx0 = 1
    for a in etas:
        Qx0 = F.mul(Qx0, x0 ^ a)
    e2t = e2 ^ F.mul(e1, x0)
    e4t = Qx0
    h = {1: F.sq(e4t), 3: F.sq(e2t), 4: F.sq(e1), 5: 1}
    return h, e1, e2t, e4t, x0


def automaton_weight(F, coeffs, m, target):
    """Sum over all (d_0,...,d_{m-1}) in supp(coeffs)^m with
       sum_l d_l 4^l == target of prod_l h_{d_l}^{4^l}.
       Exact carry automaton: state = carry c in {0,1,2},
       transition d + c = t_l + 4 c'  with t_l the base-4 digit of target.
       Returns (weight in E, number of paths)."""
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
    """All N with 0 <= N <= maxdeg, N + offset > 0 and (q-1) | (N + offset)."""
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
    """Direct evaluation over U(E) of
       S_0  = sum_{x in U} A_0(x)^((q-1)/3),
       S_1  = sum_{x in U} (x + x0) A_0(x)^((q-1)/3),
       S_2  = sum_{x in U} (x + x0) A_0(x)^(2(q-1)/3),
       S_0' = sum_{x in U} A_0(x)^(2(q-1)/3)."""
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
    """The same three sums from the base-4 carry automaton."""
    qP = F.qP
    order = qP - 1
    n = F.n
    maxdeg = 8 * (order // 3)
    # S_0 = sum_{z in E} Ptilde(z),  Ptilde = prod_l Htilde(z)^{4^l}
    t0 = targets_mod(F, m, 0, maxdeg)
    s0 = 0
    npath0 = 0
    for N in t0:
        w, c = automaton_weight(F, h, m, N)
        s0 ^= w
        npath0 += c
    # S_1 = sum_z z^{2^{n-1}} Ptilde(z)
    off = 1 << (n - 1)
    t1 = targets_mod(F, m, off, maxdeg)
    s1 = 0
    npath1 = 0
    for N in t1:
        w, c = automaton_weight(F, h, m, N)
        s1 ^= w
        npath1 += c
    # S_2 = sum_z z^{2^{n-1}} Ptilde(z)^2 : digit set 2*supp(Htilde), coeffs h_d^2
    h2 = {2 * d: F.sq(v) for d, v in h.items()}
    t2 = targets_mod(F, m, off, 2 * maxdeg)
    s2 = 0
    npath2 = 0
    for N in t2:
        w, c = automaton_weight(F, h2, m, N)
        s2 ^= w
        npath2 += c
    return s0, s1, s2, (t0, npath0), (t1, npath1), (t2, npath2)


# ============================================================================
# The exact closed form for c(w)  (Theorem C of the report)
# ============================================================================

import itertools
import os
import sys
import time
from collections import Counter


def phase_data(S, D):
    """Per-x data on U(E):  a = A(x), B(x), C(x), E_0(x), L(x) = C + B^2/a,
    and the phase  phi_x(w) = w sigma D + E_0(x) + (C(x)+w) B(x)/a."""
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


def tr4(F, z):
    """Tr_{E/F_4}(z) = z + z^4 + ... + z^{4^{m-1}}."""
    s = 0
    c = z
    for _ in range(F.n // 2):
        s ^= c
        c = F.sq(F.sq(c))
    return s


def c_formula(S, D):
    """c(w) = W(0,w)/2^{m+1} mod 2
           = N_nc/2
             + sum_{x in U, A(x) not a cube} Tr_{E/F_2}( phi_x(w) + A(x)^(1/2) d_x(w)^3 )
             + #{x in U : A(x) a cube, Tr_{E/F_4}( (w + L(x)) / A(x)^(1/3) ) = 0}
             (mod 2),
    where d_x(w) = phi_{A(x)}^{-1}(w + L(x)),  phi_a(d) = a d^4 + a^(1/2) d,
    and phi_x(w) = w sigma D + E_0(x) + (C(x) + w) B(x) / A(x).
    The non-cube part is evaluated by depositing over (x, d); the cube part is
    the exact support of S_3(a, .) for a cube, namely
    S_3(c^3, b) != 0  <=>  Tr_{E/F_4}(b/c) = 0."""
    F = S.F
    qP = S.qP
    pd = phase_data(S, D)
    sigD = F.mul(S.sigma, D)
    acc = [0] * qP
    cube = [0] * qP
    Nnc = 0
    for x, (a, Bx, Cx, E0x, Lx) in pd.items():
        if F.is_cube(a):
            cx = F.exp[F.log[a] // 3]
            icx = F.inv(cx)
            for w in range(qP):
                if tr4(F, F.mul(w ^ Lx, icx)) == 0:
                    cube[w] ^= 1
            continue
        Nnc += 1
        asq = F.sqrt(a)
        inva = F.inv(a)
        for d in range(qP):
            d2 = F.sq(d)
            d4 = F.sq(d2)
            b = F.mul(a, d4) ^ F.mul(asq, d)
            w = b ^ Lx
            ph = F.mul(w, sigD) ^ E0x ^ F.mul(Cx ^ w, F.mul(Bx, inva))
            ph ^= F.mul(asq, F.mul(d2, d))
            acc[w] ^= F.tr[ph]
    half = (Nnc // 2) & 1
    return [((acc[w] ^ cube[w]) ^ half) & 1 for w in range(qP)]


# ============================================================================
# Suites
# ============================================================================

def coset_reps(F):
    return [1, F.exp[1], F.exp[2]]


def suite0_setup(log):
    log("=" * 78)
    log("SUITE 0  Fields, cubic coset representatives, tuple certification")
    log("=" * 78)
    R2 = GF2rPolyRing(1, 2)
    R4 = GF2rPolyRing(2, 0b111)
    assert R4.mul[2][2] == 3 and R4.mul[2][3] == 1
    assert R2.mul[1][1] == 1
    ir2 = R2.monic_irreds(12)
    ir4 = R4.monic_irreds(6)
    log("F_2[T]: #irreducibles deg 4/6/8/10/12 = %d/%d/%d/%d/%d"
        % (len(ir2[4]), len(ir2[6]), len(ir2[8]), len(ir2[10]), len(ir2[12])))
    log("F_4[T]: #irreducibles deg 2/3/4/5/6 = %d/%d/%d/%d/%d"
        % (len(ir4[2]), len(ir4[3]), len(ir4[4]), len(ir4[5]), len(ir4[6])))
    log("")
    log("-- cubic coset representatives: the naive choice D in {1,2,3} does NOT")
    log("   always cover the three cosets of E^x/(E^x)^3; the correct")
    log("   representatives are {1, g, g^2} with g the primitive element. --")
    log("%-4s %-6s %-4s %-3s %-22s %-22s"
        % ("base", "qP", "m", "r", "logs mod 3 of {1,2,3}", "logs mod 3 of {1,g,g^2}"))
    for (R, ir, degs, base) in [(R4, ir4, [2, 3, 4, 5, 6], "F_4"),
                                (R2, ir2, [4, 6, 8, 10, 12], "F_2")]:
        for deg in degs:
            F = FastField(R, ir[deg][0])
            naive = [F.log[d] % 3 for d in [1, 2, 3]]
            good = [F.log[d] % 3 for d in coset_reps(F)]
            log("%-4s %-6d %-4d %-3d %-22s %-22s"
                % (base, F.qP, F.n // 2, F.r, str(naive), str(good)))
            assert sorted(good) == [0, 1, 2], "coset representatives fail"
    log("")
    log("-- equianharmonic 4-tuples over F_4[T]: polynomial-level certification --")
    eq = build_eq_tuples(R4)
    for (name, desc, hs) in eq:
        e1 = esym(R4, hs, 1)
        e2 = esym(R4, hs, 2)
        e3 = esym(R4, hs, 3)
        J4 = R4.add(R4.sq(e2), R4.pmul(e1, e3))
        Del = delta_poly(R4, hs)
        pc = para_count_poly(R4, hs)
        log("   %-5s e1=%-10s J4=%-6s Delta=%-8s para(poly)=%d  %s"
            % (name, R4.poly_str(e1), R4.poly_str(J4),
               "nonzero" if Del else "ZERO", pc, desc))
        assert e1, "e1(h) = 0"
        assert not J4, "J4(h) != 0"
        assert Del, "Delta(h) = 0"
        assert pc == 0, "polynomial parallelogram present"
    log("")
    return R2, R4, ir2, ir4, eq


def suite1_verify(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 1  Fast bit-packed W(0,w) evaluator vs the brute-force chi grid")
    log("=" * 78)
    ncase = 0
    nbad = 0
    for (name, desc, hs) in eq:
        for deg in [2, 3, 4]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            W0 = fast_W0(S, Tj, Ds)
            for D in Ds:
                ref = bruteforce_W0(S, D)
                ncase += 1
                if ref != W0[D]:
                    nbad += 1
                    log("   MISMATCH %s qP=%d D=%d" % (name, S.qP, D))
            # also verify the full-row engine against the brute-force table
            if S.qP <= 64:
                Wref = brute_W_full(S, Ds[0])
                rows = full_W_rows(S, Tj, Ds[0], list(range(S.qP)))
                for u in range(S.qP):
                    ncase += 1
                    if rows[u] != Wref[u]:
                        nbad += 1
                        log("   ROW MISMATCH %s qP=%d u=%d" % (name, S.qP, u))
        log("   %-5s verified at qP = 16, 64, 256" % name)
    log("")
    log("SUITE 1 TOTAL: %d exact row comparisons, %d mismatches" % (ncase, nbad))
    assert nbad == 0, "Suite 1 mismatch"
    return ncase, nbad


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


def suite2_equianharmonic(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 2  Equianharmonic stratum J4 = 0, e1 != 0: the u = 0 row up to")
    log("         q_P = 4096 (m = 6), all three cubic cosets of D")
    log("=" * 78)
    rows = []
    nbad_obstruction = 0
    nbad_normalform = 0
    for (name, desc, hs) in eq:
        for deg in [2, 3, 4, 5, 6]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                log("   %-5s degP=%d qP=%-5d SKIP (P | Delta(h))"
                    % (name, deg, S.qP))
                continue
            F = S.F
            qP = S.qP
            m = S.m
            n = S.n
            Ds = coset_reps(F)
            # reduced invariants of eta
            e1e = 0
            for e in S.etas:
                e1e ^= e
            e2e = 0
            for i in range(4):
                for j in range(i + 1, 4):
                    e2e ^= F.mul(S.etas[i], S.etas[j])
            e3e = 0
            for i in range(4):
                for j in range(i + 1, 4):
                    for k in range(j + 1, 4):
                        e3e ^= F.mul(F.mul(S.etas[i], S.etas[j]), S.etas[k])
            J4e = F.mul(e2e, e2e) ^ F.mul(e1e, e3e)
            assert e1e != 0 and J4e == 0, "not equianharmonic mod P"
            # normal form: e4t / e1 must be a cube
            x0 = F.sqrt(F.mul(e3e, F.inv(e1e)))
            Qx0 = 1
            for e in S.etas:
                Qx0 = F.mul(Qx0, x0 ^ e)
            ratio = F.mul(Qx0, F.inv(e1e))
            nf_ok = F.is_cube(ratio)
            if not nf_ok:
                nbad_normalform += 1
            pcm = para_count_mod(R4, hs, P, F)
            Tj = build_Tj(S)
            W0 = fast_W0(S, Tj, Ds)
            for ci, D in enumerate(Ds):
                c = census(S, D)
                r = W0[D]
                mod1 = 1 << (m + 2)
                mod2 = 1 << (m + 3)
                mod3 = 1 << (m + 4)
                c1 = [((v % mod1) >> (m + 1)) & 1 for v in r]
                c2 = [((v % mod2) >> (m + 2)) & 1 for v in r]
                c3 = [((v % mod3) >> (m + 3)) & 1 for v in r]
                nz = [v for v in r if v != 0]
                mv = min(v2(v) for v in nz) if nz else None
                hist = Counter(v2(v) for v in nz)
                ni = sum(1 for v in r if v % qP != 0)
                ones1, deg1, wal1, nw1 = bit_anf_and_walsh(F, c1)
                ones2, deg2, wal2, nw2 = bit_anf_and_walsh(F, c2)
                ones3, deg3, wal3, nw3 = bit_anf_and_walsh(F, c3)
                rows.append(dict(name=name, deg=deg, qP=qP, m=m, coset=ci,
                                 D=D, pcm=pcm, nf_ok=nf_ok,
                                 degf=c["degf"], kmin=c["kmin"],
                                 Nnc=c["Nnc"], Ncube=c["Ncube"],
                                 minv2=mv, hist=dict(sorted(hist.items())),
                                 nonint=ni, ones1=ones1, deg1=deg1,
                                 wal1=wal1, ones2=ones2, deg2=deg2,
                                 wal2=wal2, ones3=ones3, deg3=deg3))
                if c["degf"] != m:
                    nbad_obstruction += 1
    log("%-5s %-5s %-3s %-3s %-5s %-6s %-7s %-5s %-6s %-6s %-7s %-7s %-7s"
        % ("tuple", "qP", "m", "cos", "paraM", "degANF", "kmin", "minv2",
           "#c1", "#c2", "#c3", "degANF1", "degANF2"))
    for r in rows:
        log("%-5s %-5d %-3d %-3d %-5d %-6d %-7d %-5s %-6d %-6d %-7d %-7d %-7d"
            % (r["name"], r["qP"], r["m"], r["coset"], r["pcm"], r["degf"],
               r["kmin"], r["minv2"], r["ones1"], r["ones2"], r["ones3"],
               r["deg1"], r["deg2"]))
    log("")
    log("-- v_2 histogram of the row u = 0 and the Walsh spectrum of the level bits --")
    for r in rows:
        log("   %-5s qP=%-5d m=%d cos=%d  v2-hist=%s  nonint=%d/%d"
            % (r["name"], r["qP"], r["m"], r["coset"], r["hist"],
               r["nonint"], r["qP"]))
        log("        level m+1 : #1=%-5d deg_ANF=%-3d  Walsh=%s"
            % (r["ones1"], r["deg1"], r["wal1"]))
        log("        level m+2 : #1=%-5d deg_ANF=%-3d  Walsh=%s"
            % (r["ones2"], r["deg2"], r["wal2"]))
    log("")
    log("SUITE 2: equianharmonic normal-form failures (e4t/e1 not a cube): %d"
        % nbad_normalform)
    log("SUITE 2: deg_ANF(1_nc) != m failures: %d" % nbad_obstruction)
    assert nbad_normalform == 0, "equianharmonic normal form failed"
    assert nbad_obstruction == 0, "Theorem D (deg_ANF = m) violated"
    return rows


def suite3_cformula(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 3  The exact closed form for c(w) (Theorem C) vs the direct")
    log("         2-adic bit of W(0,w)")
    log("=" * 78)
    ncase = 0
    nbad = 0
    for (name, desc, hs) in eq:
        for deg in [2, 3, 4]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            m = S.m
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            W0 = fast_W0(S, Tj, Ds)
            for D in Ds:
                r = W0[D]
                mod1 = 1 << (m + 2)
                direct = [((v % mod1) >> (m + 1)) & 1 for v in r]
                form = c_formula(S, D)
                ncase += 1
                if direct != form:
                    nbad += 1
                    log("   MISMATCH %s qP=%d D=%d" % (name, qP, D))
        log("   %-5s verified at qP = 16, 64, 256" % name)
    log("")
    log("SUITE 3 TOTAL: %d (tuple, prime, coset) configurations, %d mismatches"
        % (ncase, nbad))
    assert nbad == 0, "Suite 3 closed-form mismatch"
    return ncase, nbad


def suite4_fulltable(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 4  The full Walsh table: u-dependence at the higher 2-adic")
    log("         levels and the two-dimensional non-integrality fraction")
    log("=" * 78)
    out = []
    for (name, desc, hs) in [eq[0], eq[3]]:
        for deg in [2, 3, 4]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            m = S.m
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            for ci, D in enumerate(Ds):
                rows = full_W_rows(S, Tj, D, list(range(qP)))
                res = {}
                for lev in [m + 1, m + 2, m + 3]:
                    mod = 1 << (lev + 1)
                    indep = True
                    for w in range(qP):
                        r0 = rows[0][w] % mod
                        for u in range(1, qP):
                            if rows[u][w] % mod != r0:
                                indep = False
                                break
                        if not indep:
                            break
                    per_w = [sum(1 for u in range(qP) if v2(rows[u][w]) <= lev)
                             for w in range(qP)]
                    res[lev] = (indep, min(per_w), max(per_w))
                tot = sum(1 for u in range(qP) for w in range(qP)
                          if v2(rows[u][w]) < 2 * m)
                minv = min(v2(rows[u][w]) for u in range(qP) for w in range(qP)
                           if rows[u][w] != 0)
                out.append((name, qP, m, ci, tot, minv, res))
                log("   %-5s qP=%-4d m=%d cos=%d  min v2(W)=%d  "
                    "non-integral %d/%d = %.4f"
                    % (name, qP, m, ci, minv, tot, qP * qP,
                       tot / float(qP * qP)))
                for lev in [m + 1, m + 2, m + 3]:
                    indep, lo, hi = res[lev]
                    log("        level m+%d : u-independent=%-5s  "
                        "#{u : v2(W(u,w)) <= m+%d} per w in [%d, %d]"
                        % (lev - m, indep, lev - m, lo, hi))
    log("")
    log("-- sampled two-dimensional non-integrality fraction at q_P = 1024, 4096 --")
    log("   (exact over all w, sampled over 32 pseudo-random values of u;")
    log("    the u = 0 row is exact and is reported in Suite 2)")
    import random
    rng = random.Random(20261205)
    for (name, desc, hs) in [eq[0]]:
        for deg in [5, 6]:
            P = ir4[deg][0]
            S = field_setup(R4, P, hs)
            if len(set(S.etas)) != len(S.etas):
                continue
            F = S.F
            qP = S.qP
            m = S.m
            Ds = coset_reps(F)
            Tj = build_Tj(S)
            for ci, D in enumerate(Ds):
                us = [0] + [rng.randrange(1, qP) for _ in range(31)]
                rows = full_W_rows(S, Tj, D, us)
                tot = 0
                cnt = 0
                for u in us:
                    for w in range(qP):
                        cnt += 1
                        if v2(rows[u][w]) < 2 * m:
                            tot += 1
                log("   %-5s qP=%-5d m=%d cos=%d  sampled non-integral %d/%d = %.4f"
                    % (name, qP, m, ci, tot, cnt, tot / float(cnt)))
    log("")
    return out


def suite5_six(R2, R4, ir2, ir4, log):
    log("=" * 78)
    log("SUITE 5  The 2s = 6 base-4 carry automaton and the 6-point census")
    log("=" * 78)
    cases = []
    for (name, desc, hs) in [("4F4-a", "", F4_TUPLES[0][2]),
                             ("4F4-b", "", F4_TUPLES[1][2])]:
        for deg in [2, 3, 4, 5, 6]:
            cases.append((R4, ir4[deg][0], name, hs, 4))
    for (name, desc, hs) in [("6F4-a", "", F4_TUPLES[2][2]),
                             ("6F4-b", "", F4_TUPLES[3][2])]:
        for deg in [2, 3, 4, 5, 6]:
            cases.append((R4, ir4[deg][0], name, hs, 6))
    for (name, desc, packed) in [("6pt-A", "", F2_TUPLES[2][2]),
                                 ("6pt-B", "", F2_TUPLES[3][2]),
                                 ("6pt-C", "", F2_TUPLES[4][2]),
                                 ("6pt-D", "", F2_TUPLES[5][2]),
                                 ("6pt-E", "", F2_TUPLES[6][2]),
                                 ("6pt-F", "", F2_TUPLES[7][2]),
                                 ("6pt-G", "", F2_TUPLES[8][2])]:
        for deg in [4, 6, 8, 10, 12]:
            cases.append((R2, ir2[deg][0], name,
                          [int_to_poly(x) for x in packed], 6))
    rows = []
    nbad_auto = 0
    nbad_nnc = 0
    nbad_xnc = 0
    for (R, P, name, hs, ns) in cases:
        S = field_setup(R, P, hs)
        if len(set(S.etas)) != len(S.etas):
            log("   %-6s qP=%-5d SKIP (P | Delta(h))" % (name, S.qP))
            continue
        F = S.F
        qP = S.qP
        m = S.m
        n = F.n
        pcm = para_count_mod(R, hs, P, F)
        pcp = para_count_poly(R, hs)
        Ds = coset_reps(F)
        e3 = (qP - 1) // 3
        if ns == 6:
            h, e = htilde_coeffs(F, S.etas)
            x0 = 0
            f1 = 1
            f2 = 1
        else:
            h, e1v, e2t, e4t, x0 = htilde_coeffs_4(F, S.etas)
            f1 = F.pow(e1v, e3)
            f2 = F.pow(e1v, 2 * e3)
        s0, s1, s2, s0p = S0_S1_S2_direct(F, S, x0)
        a0, a1, a2, p0, p1, p2 = S0_S1_S2_automaton(F, h, m)
        a0 = F.mul(f1, a0)
        a1 = F.mul(f1, a1)
        a2 = F.mul(f2, a2)
        if (a0, a1, a2) != (s0, s1, s2):
            nbad_auto += 1
            log("   AUTOMATON MISMATCH %s qP=%d" % (name, qP))
        supp = sorted(d for d, v in h.items() if v)
        kmins = []
        degs = []
        nnc = []
        xnc0 = []
        for D in Ds:
            c = census(S, D)
            kmins.append(c["kmin"])
            degs.append(c["degf"])
            nnc.append(c["Nnc"] % 2)
            xnc0.append(1 if c["Xnc"] == 0 else 0)
            # N_nc mod 2 = Tr_{F4/F2}( chi_3(D)^{-2} S_0 )
            cd = F.cube_char(D)
            t = F.mul(F.inv(F.sq(cd)), s0)
            trF4 = t ^ F.sq(t)
            if trF4 != (c["Nnc"] % 2):
                nbad_nnc += 1
                log("   N_nc MISMATCH %s qP=%d D=%d" % (name, qP, D))
            # X_nc = chi_3(D)^{-2} (S_1 - x0 S_0)
            #       + chi_3(D)^{-4} (S_2 - x0 S_0')
            pred = (F.mul(F.inv(F.sq(cd)), s1 ^ F.mul(x0, s0))
                    ^ F.mul(F.inv(F.sq(F.sq(cd))), s2 ^ F.mul(x0, s0p)))
            if pred != c["Xnc"]:
                nbad_xnc += 1
                log("   X_nc MISMATCH %s qP=%d D=%d" % (name, qP, D))
        rows.append(dict(name=name, qP=qP, m=m, ns=ns, pcp=pcp, pcm=pcm,
                         supp=supp, s0=s0, s1=s1, s2=s2,
                         paths=(p0[1], p1[1], p2[1]),
                         targets=(len(p0[0]), len(p1[0]), len(p2[0])),
                         kmins=kmins, degs=degs, nnc=nnc, xnc0=xnc0))
    log("%-6s %-5s %-3s %-3s %-5s %-6s %-26s %-9s %-12s %-14s %-14s %-10s"
        % ("tuple", "qP", "m", "2s", "paraP", "paraM", "supp(Htilde)",
           "S0", "paths S0/S1/S2", "kmin(D)", "degANF(D)", "Nnc%2"))
    for r in rows:
        log("%-6s %-5d %-3d %-3d %-5d %-6d %-26s %-9s %-12s %-14s %-14s %-10s"
            % (r["name"], r["qP"], r["m"], r["ns"], r["pcp"], r["pcm"],
               str(r["supp"]), "0" if r["s0"] == 0 else "nz",
               "%d/%d/%d" % r["paths"], str(r["kmins"]), str(r["degs"]),
               str(r["nnc"])))
    log("")
    log("-- D-coverage: does k_min(D) < m hold for all three cubic cosets? --")
    allcover = True
    pf_cover = True
    n_pf = 0
    n_le1 = 0
    for r in rows:
        ok = all(k < r["m"] for k in r["kmins"])
        pf = (r["pcp"] == 0 and r["pcm"] == 0)
        if not ok:
            allcover = False
            if pf:
                pf_cover = False
        if pf:
            n_pf += 1
            if max(r["kmins"]) <= 1:
                n_le1 += 1
        log("   %-6s qP=%-5d m=%d paraP=%d paraM=%d  k_min(D)=%s  cover=%s"
            % (r["name"], r["qP"], r["m"], r["pcp"], r["pcm"], r["kmins"],
               "YES" if ok else "NO"))
    log("   UNIFORM 100%% D-COVERAGE (all spectra): %s"
        % ("YES" if allcover else "NO"))
    log("   PARALLELOGRAM-FREE spectra: %d ; k_min(D) < m for all three cosets"
        " on all of them: %s" % (n_pf, "YES" if pf_cover else "NO"))
    log("   PARALLELOGRAM-FREE spectra with k_min(D) <= 1 for all three"
        " cosets: %d / %d" % (n_le1, n_pf))
    for mm in [2, 3, 4, 5, 6]:
        sub = [r for r in rows if r["m"] == mm and r["pcp"] == 0
               and r["pcm"] == 0]
        if not sub:
            continue
        ok = sum(1 for r in sub if all(k < mm for k in r["kmins"]))
        le1 = sum(1 for r in sub if max(r["kmins"]) <= 1)
        log("      m=%d : %d parallelogram-free spectra, k_min(D) < m on %d,"
            " k_min(D) <= 1 on %d" % (mm, len(sub), ok, le1))
    log("")
    log("-- S_0 = 0 locus (the 6-tuple analogue of the equianharmonic stratum) --")
    log("   %-6s %-5s %-3s %-7s %-7s %-9s %-12s %-12s %-12s"
        % ("tuple", "qP", "m", "S_0", "S_1", "S_2", "N_nc%2", "X_nc=0?", "k_min"))
    for r in rows:
        if r["ns"] == 6:
            log("   %-6s %-5d %-3d %-7s %-7s %-9s %-12s %-12s %-12s"
                % (r["name"], r["qP"], r["m"],
                   "0" if r["s0"] == 0 else "nz",
                   "0" if r["s1"] == 0 else "nz",
                   "0" if r["s2"] == 0 else "nz",
                   str(r["nnc"]), str(r["xnc0"]), str(r["kmins"])))
    log("")
    log("-- can S_0 = 0 and S_1 = 0 vanish simultaneously? --")
    both = [r for r in rows if r["ns"] == 6 and r["s0"] == 0 and r["s1"] == 0]
    pf_both = [r for r in both if r["pcp"] == 0 and r["pcm"] == 0]
    log("   spectra with S_0 = 0 and S_1 = 0 : %d" % len(both))
    log("   of which parallelogram-free     : %d" % len(pf_both))
    for r in both:
        log("      %-6s qP=%-5d m=%d paraP=%d paraM=%d"
            % (r["name"], r["qP"], r["m"], r["pcp"], r["pcm"]))
    log("")
    log("SUITE 5: automaton mismatches: %d" % nbad_auto)
    log("SUITE 5: N_nc parity identity mismatches: %d" % nbad_nnc)
    log("SUITE 5: X_nc identity mismatches: %d" % nbad_xnc)
    assert nbad_auto == 0, "Suite 5 automaton mismatch"
    assert nbad_nnc == 0, "Suite 5 N_nc identity mismatch"
    assert nbad_xnc == 0, "Suite 5 X_nc identity mismatch"
    return rows, allcover


def main():
    t0 = time.time()
    out_lines = []

    def log(s=""):
        out_lines.append(s)
        print(s)

    log("Wave 101-B: equianharmonic c(w) up to q_P = 4096 and the 2s = 6 automaton")
    log("=" * 78)
    R2, R4, ir2, ir4, eq = suite0_setup(log)

    c1, b1 = suite1_verify(R4, ir4, eq, log)
    log("   [wall time after Suite 1: %.2f s]" % (time.time() - t0))
    log("")

    rows2 = suite2_equianharmonic(R4, ir4, eq, log)
    log("   [wall time after Suite 2: %.2f s]" % (time.time() - t0))
    log("")

    c3, b3 = suite3_cformula(R4, ir4, eq, log)
    log("   [wall time after Suite 3: %.2f s]" % (time.time() - t0))
    log("")

    rows4 = suite4_fulltable(R4, ir4, eq, log)
    log("   [wall time after Suite 4: %.2f s]" % (time.time() - t0))
    log("")

    rows5, allcover = suite5_six(R2, R4, ir2, ir4, log)
    log("   [wall time after Suite 5: %.2f s]" % (time.time() - t0))
    log("")

    log("=" * 78)
    log("SUMMARY")
    log("=" * 78)
    log("Suite 1: %d exact row comparisons, %d mismatches" % (c1, b1))
    log("Suite 2: %d equianharmonic (tuple, prime, coset) spectra" % len(rows2))
    log("         deg_ANF(1_nc) = m and k_min = m on every spectrum: YES")
    for mm in [2, 3, 4, 5, 6]:
        sub = [r for r in rows2 if r["m"] == mm]
        if not sub:
            continue
        c1s = sorted(set(r["ones1"] for r in sub))
        c2s = sorted(set(r["ones2"] for r in sub))
        mvs = sorted(set(r["minv2"] for r in sub))
        log("         m=%d : #c1 in %s, #c2 in %s, min v_2(W(0,.)) in %s"
            % (mm, c1s, c2s, mvs))
    log("Suite 3: %d closed-form c(w) configurations, %d mismatches" % (c3, b3))
    log("Suite 4: %d full Walsh tables" % len(rows4))
    log("Suite 5: %d six-point / four-point spectra; 100%% D-coverage: %s"
        % (len(rows5), "YES" if allcover else "NO"))
    npf = sum(1 for r in rows5 if r["pcp"] == 0 and r["pcm"] == 0)
    log("         parallelogram-free spectra: %d" % npf)
    log("Wall time: %.2f s" % (time.time() - t0))
    log("EXIT=0")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wave101b_probe_output.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
