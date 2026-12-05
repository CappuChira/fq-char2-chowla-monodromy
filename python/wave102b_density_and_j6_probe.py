#!/usr/bin/env python3
"""
Wave 102-B (Repo C discovery): the equianharmonic non-integrality density
lower bound (Theorem E) and the 2s = 6 J_6 = 0 stratum / 3-state automaton
non-vanishing invariant.

Pure Python 3 standard library.  Run with:

    python -B -I out/wave102b_density_and_j6_probe.py

Engine provenance
-----------------
The bit-packed F_2[T] arithmetic, the general GF(2^r)[T] polynomial ring, the
FastField log/antilog engine, the bit-packed Walsh row evaluator and the
2s = 6 base-4 carry automaton are carried over from the verified Wave 101-B
probe of the release repository fq-char2-chowla-monodromy.  New in Wave 102-B:

  (i)   the exact per-row second-moment identity
        sum_u W(u,w)^2 = qP^2 (4 C(w) + N_nc + qP [w = w_*]);
  (ii)  the exact identity W(u,w) = W(0,w) - 2^(m+1) T_w(u) and the
        integrality criterion T_w(u) = W(0,w)/2^(m+1) mod 2^(m-1);
  (iii) the level-(m+1) bit formula bit_{m+1} W(u,w) = bit_0(W(0,w)/2^(m+1))
        + Tr(u X_nc), which recovers the u-independence of Theorem F from
        X_nc = 0;
  (iv)  the exact variance formula Var_w(4C) = 4 sum n_j^2 - sum m_i^2;
  (v)   the moment-saturation obstruction;
  (vi)  the m = 6 rigidity of c_2 (7th-power coset structure, F_8-norm);
  (vii) the constructive J_6 = 0 search and the J_6 = 0 census;
  (viii) the exact criterion X_nc(D) = 0 <=> S_1 = chi_3(D) S_2 and the
        refutation of the automaton non-vanishing conjecture.

Mathematical conventions (identical to main.tex of the release repository)
--------------------------------------------------------------------------
  E   = F_q[T]/(P) = F_{2^d},  d = r deg P = 2m  (even absolute degree),
  Q(x)   = prod_j (x + eta_j),  A_0(x) = Q'(x)/Q(x) = sum_j 1/(x + eta_j),
  A(x)   = D^{-2} A_0(x),  D in E^x,
  U(E)   = E minus ({eta_j} union Z(A)),
  chi(a,b) = psi( sum_j (b + beta_j + sigma D)^3 / (D^2 (a + sigma^2 b + eta_j)) ),
  W(u,w)  = sum_{a,b in E} chi(a,b) (-1)^{Tr(u a + v b)},   v = u sigma^2 + w .
"""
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



def coset_reps(F):
    return [1, F.exp[1], F.exp[2]]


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

# ============================================================================
# Wave 102-B suites
# ============================================================================

# ---------------------------------------------------------------------------
# New tuple catalogues
# ---------------------------------------------------------------------------

# 11 certified J_6 = 0 parallelogram-free 6-tuples over F_2[T], generic
# stratum (e_1, e_3, e_4, e_5 all nonzero, e_4^2 = e_3 e_5), produced by the
# constructive search of Suite 6a (5 elements fixed, the 6th solved from the
# quadratic J_6 = 0).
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

# the two-orbit family {a, w a, w^2 a, b, w b, w^2 b} over F_4[T]:
# J_6 = 0 with e_1 = 0 (constant R), e_4 = e_5 = 0.
TWO_ORBIT = [([0, 1], [0, 0, 1]), ([1], [0, 1, 1]),
             ([0, 0, 1], [0, 0, 0, 1]), ([1, 1], [0, 0, 1, 1])]


def two_orbit_tuple(a, b):
    return [[GF2rPolyRing(2, 0b111).mul[c][2] for c in a],
            [GF2rPolyRing(2, 0b111).mul[c][3] for c in a], list(a),
            [GF2rPolyRing(2, 0b111).mul[c][2] for c in b],
            [GF2rPolyRing(2, 0b111).mul[c][3] for c in b], list(b)]


def f2p(p):
    return f2_poly_str(int("".join(str(b) for b in reversed(p)), 2))


# ---------------------------------------------------------------------------
# Artin-Schreier / quadratic solvers over F_q[T]
# ---------------------------------------------------------------------------

def as_solve(R, D):
    """All solutions of y^2 + y = D in F_q[T] (q = 2^r).  Coefficient
    recursion: y_0 solves y_0^2 + y_0 = D_0 in F_q; for j >= 1,
    y_j = D_j + (y_{j/2})^2 if j is even and y_j = D_j if j is odd.  A
    polynomial solution exists iff y_j = 0 for every j > deg(D)/2."""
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
                pr = R.pmul(pr, hs[i])
            acc = R.add(acc, pr)
        e[k] = acc
    return e


# ---------------------------------------------------------------------------
# Per-spectrum exact data
# ---------------------------------------------------------------------------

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


def cube_data(S, D):
    """C(w) = #{x in U : A(x) cube, Tr_{E/F4}((w+L(x))/A(x)^{1/3}) = 0},
    N_nc, N_cube, X_nc, and the two class-size sums sum n_j^2, sum m_i^2."""
    F = S.F
    qP = S.qP
    pd = phase_data(S, D)
    Nnc = 0
    Ncube = 0
    Xnc = 0
    Cw = [0] * qP
    cls_c = Counter()
    cls_h = Counter()
    for x, (a, Bx, Cx, E0x, Lx) in pd.items():
        if F.is_cube(a):
            Ncube += 1
            cx = F.exp[F.log[a] // 3]
            icx = F.inv(cx)
            for w in range(qP):
                if tr4(F, F.mul(w ^ Lx, icx)) == 0:
                    Cw[w] += 1
            # the direction of the hyperplane H_x = {w : Tr(w/c_x) =
            # Tr(L(x)/c_x)} is the class of c_x in E^x/F_4^x, indexed by
            # log(c_x) mod (qP-1)/3; the offset is Tr(L(x)/c_0) for the
            # coset representative c_0 = exp[k].
            k = F.log[cx] % ((qP - 1) // 3)
            c0 = F.exp[k]
            trL = tr4(F, F.mul(Lx, F.inv(c0)))
            cls_c[k] += 1
            cls_h[(k, trL)] += 1
        else:
            Nnc += 1
            Xnc ^= x
    sm2 = sum(v * v for v in cls_c.values())
    sn2 = sum(v * v for v in cls_h.values())
    return dict(Cw=Cw, Nnc=Nnc, Ncube=Ncube, Xnc=Xnc, sm2=sm2, sn2=sn2,
                nU=len(pd), ncls=len(cls_h))


# ---------------------------------------------------------------------------
# SUITE 1 -- engine verification
# ---------------------------------------------------------------------------

def suite1_verify(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 1  Fast bit-packed Walsh engines vs the brute-force chi grid")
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
        log("   %-5s verified at qP = 16, 64, 256" % name)
    log("")
    log("SUITE 1 TOTAL: %d exact comparisons, %d mismatches" % (ncase, nbad))
    assert nbad == 0, "Suite 1 mismatch"
    return ncase, nbad


# ---------------------------------------------------------------------------
# SUITE 2 -- the exact identities
# ---------------------------------------------------------------------------

def suite2_identities(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 2  Exact identities for the equianharmonic Walsh table")
    log("         (2a) sum_u W(u,w)^2 = qP^2 (4 C(w) + N_nc + qP [w = w_*])")
    log("         (2b) W(u,w) = W(0,w) - 2^(m+1) T_w(u),  T_w(u) in Z")
    log("         (2c) bit_{m+1} W(u,w) = bit_0(W(0,w)/2^(m+1)) + Tr(u X_nc)")
    log("         (2d) Var_w(4C) = 4 sum_j n_j^2 - sum_i m_i^2")
    log("=" * 78)
    b2a = b2b = b2c = b2d = 0
    nrow = 0
    nspec = 0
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
            for ci, D in enumerate(Ds):
                rows = full_W_rows(S, Tj, D, list(range(qP)))
                cd = cube_data(S, D)
                Cw = cd["Cw"]
                x0, wstar = zA_wstar(S, D)
                assert x0 is not None, "Z(A) is not a singleton"
                nspec += 1
                Sw2 = [rows[0][w] // (1 << (m + 1)) for w in range(qP)]
                for w in range(qP):
                    nrow += 1
                    lhs = sum(rows[u][w] ** 2 for u in range(qP))
                    rhs = qP * qP * (4 * Cw[w] + cd["Nnc"]
                                     + (qP if w == wstar else 0))
                    if lhs != rhs:
                        b2a += 1
                    if w == wstar:
                        continue
                    for u in range(qP):
                        diff = rows[0][w] - rows[u][w]
                        if diff % (1 << (m + 1)):
                            b2b += 1
                        bit = (rows[u][w] >> (m + 1)) & 1
                        pred = (Sw2[w] & 1) ^ F.tr[F.mul(u, cd["Xnc"])]
                        if bit != pred:
                            b2c += 1
                varZ = sum((4 * c - cd["Ncube"]) ** 2
                           for c in Cw) / float(qP)
                if abs(varZ - (4 * cd["sn2"] - cd["sm2"])) > 1e-6:
                    b2d += 1
        log("   %-5s done" % name)
    log("")
    log("   spectra %d, rows %d" % (nspec, nrow))
    log("   (2a) per-row second moment mismatches : %d" % b2a)
    log("   (2b) T_w(u) integrality failures       : %d" % b2b)
    log("   (2c) level-(m+1) bit formula failures  : %d" % b2c)
    log("   (2d) variance formula failures        : %d" % b2d)
    assert b2a == 0 and b2b == 0 and b2c == 0 and b2d == 0, "Suite 2 failure"
    return nspec, nrow, b2a, b2b, b2c, b2d


# ---------------------------------------------------------------------------
# SUITE 3 -- the moment obstruction
# ---------------------------------------------------------------------------

def suite3_moments(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 3  The moment route: exact data and the saturation obstruction")
    log("=" * 78)
    out = []
    for (name, desc, hs) in [eq[0], eq[3], eq[6]]:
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
                cd = cube_data(S, D)
                Cw = cd["Cw"]
                x0, wstar = zA_wstar(S, D)
                N = 0
                B = 0
                m2 = 0
                m4 = 0
                for u in range(qP):
                    ru = rows[u]
                    for w in range(qP):
                        v = ru[w]
                        if v == 0:
                            B += 1
                        elif v % qP:
                            N += 1
                        m2 += v * v
                        m4 += v * v * v * v
                gb = qP * (4 * qP - B) / float(qP - 4)
                Zw = [4 * Cw[w] - cd["Ncube"] for w in range(qP)]
                Z0w = [sum(1 for u in range(qP) if rows[u][w] == 0)
                       for w in range(qP)]
                rowb = sum(max(0.0, (5 - Zw[w] - (qP if w == wstar else 0)
                                     - Z0w[w])) * qP / float(qP - 4)
                           for w in range(qP))
                out.append((name, qP, m, ci, N, B, m2, m4, gb, rowb,
                            cd["sn2"], cd["sm2"]))
    log("%-5s %-6s %-3s %-4s %-9s %-9s %-8s %-14s %-12s %-12s"
        % ("tuple", "qP", "m", "cos", "N", "B=#W=0", "N/qP^2", "sum W^4/qP^6",
           "2nd-mom bnd", "row bnd"))
    for r in out:
        log("%-5s %-6d %-3d %-4d %-9d %-9d %-8.5f %-14.6f %-12.1f %-12.1f"
            % (r[0], r[1], r[2], r[3], r[4], r[5],
               r[4] / float(r[1] ** 2), r[7] / float(r[1] ** 6), r[8], r[9]))
    log("")
    log("   Global Parseval identity sum_{u,w} W^2 = qP^3 (qP - 4):")
    nbad = 0
    for r in out:
        if r[6] != r[1] ** 3 * (r[1] - 4):
            nbad += 1
    log("   checked on %d full tables, mismatches %d" % (len(out), nbad))
    assert nbad == 0, "Parseval identity failed"
    log("")
    log("   OBSTRUCTION (all-integral configurations saturating the moments).")
    log("   Second moment: qP(qP-4) points of |W| = qP and 4 qP zeros give")
    log("   sum W^2 = qP^3 (qP-4) exactly, with every point integral.")
    log("   Fourth moment: the integer distribution  P(W=0) = 1/2,")
    log("   P(|W| = qP) = 1/3, P(|W| = 2 qP) = 1/6  has  E[W^2] = qP^2 and")
    log("   E[W^4] = 3 qP^4, i.e. it matches the measured fourth moment")
    log("   sum W^4 ~ 3 qP^6 and is again entirely integral.")
    for r in out:
        if r[1] == 256 and r[3] == 0:
            log("      measured at %-5s qP=256 cos0: sum W^4/qP^6 = %.6f"
                % (r[0], r[7] / float(r[1] ** 6)))
            break
    return out


# ---------------------------------------------------------------------------
# SUITE 4 -- the 2^{-(m-2)} law
# ---------------------------------------------------------------------------

def suite4_law(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 4  The exact integrality criterion and the 2^{-(m-2)} law")
    log("         W(u,w) = W(0,w) - 2^(m+1) T_w(u)  and")
    log("         W(u,w) = 0 mod qP  <=>  T_w(u) = W(0,w)/2^(m+1) mod 2^(m-1).")
    log("         The measured non-integral count is compared with the")
    log("         'random target residue' value 1 - 2^-(m-2) * (1 - #c_1/qP);")
    log("         the residue distribution of T_w(u) mod 2^(m-1) is NOT")
    log("         uniform (see 'max bin'), so the agreement is an empirical")
    log("         law, not an equidistribution statement.")
    log("=" * 78)
    rows = []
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
                tab = full_W_rows(S, Tj, D, list(range(qP)))
                mod = 1 << (m - 1)
                c1 = [((tab[0][w] % (1 << (m + 2))) >> (m + 1)) & 1
                      for w in range(qP)]
                N = 0
                Npred = 0
                maxdev = 0
                for w in range(qP):
                    tgt = (tab[0][w] // (1 << (m + 1))) % mod
                    cnt = Counter()
                    for u in range(qP):
                        t = ((tab[0][w] - tab[u][w]) // (1 << (m + 1))) % mod
                        cnt[t] += 1
                        if tab[u][w] % qP:
                            N += 1
                    maxdev = max(maxdev, max(cnt.values()))
                    if c1[w]:
                        Npred += qP
                    else:
                        Npred += qP - cnt.get(tgt, 0)
                rows.append((name, qP, m, ci, N, Npred, maxdev,
                             sum(c1), qP))
    log("%-5s %-6s %-3s %-4s %-9s %-9s %-9s %-8s %-10s"
        % ("tuple", "qP", "m", "cos", "N", "predicted", "N/qP^2",
           "#c1=1", "max bin"))
    for r in rows:
        log("%-5s %-6d %-3d %-4d %-9d %-9d %-9.5f %-8d %-10d"
            % (r[0], r[1], r[2], r[3], r[4], r[5],
               r[4] / float(r[1] ** 2), r[7], r[6]))
    log("")
    log("   'max bin' is the largest multiplicity of a residue class of")
    log("   T_w(u) mod 2^(m-1) in a single row w; uniform would be qP/2^(m-2).")
    for r in rows:
        if r[1] == 256 and r[3] == 0:
            log("   uniform reference at qP=256: qP/2^(m-2) = %d" % (256 // 4))
            break
    return rows


# ---------------------------------------------------------------------------
# SUITE 5 -- the m = 6 rigidity
# ---------------------------------------------------------------------------

def suite5_rigidity(R4, ir4, eq, log):
    log("=" * 78)
    log("SUITE 5  The m = 6 rigidity of the level-(m+2) bit c_2")
    log("         (5a) |Walsh(c_2)| is constant on the 7th-power cosets of")
    log("              E^x/(E^x)^7 with values {136, 56, 8} and multiplicities")
    log("              1, 3, 3 cosets;")
    log("         (5b) the derivative counts d(v) = #{w : c_2(w) != c_2(w+v)}")
    log("              are constant on the same cosets, values {2048, 1952};")
    log("         (5c) c_2 is a function of the F_8-norm w^(q-1)/7 = w^585 on")
    log("              part of the spectra, giving #c_2 = 4*585 = 2340 and")
    log("              deg_ANF = weight(585) = 4.")
    log("=" * 78)
    P = ir4[6][0]
    rows = []
    npure = 0
    ntot = 0
    for (name, desc, hs) in eq:
        S = field_setup(R4, P, hs)
        if len(set(S.etas)) != len(S.etas):
            continue
        F = S.F
        qP = S.qP
        m = S.m
        Ds = coset_reps(F)
        Tj = build_Tj(S)
        W0 = fast_W0(S, Tj, Ds)
        mod2 = 1 << (m + 3)
        for ci, D in enumerate(Ds):
            c2 = [((v % mod2) >> (m + 2)) & 1 for v in W0[D]]
            sig = [1 - 2 * b for b in c2]
            t = sig[:]
            fwht_inplace(t)
            # |Walsh| per 7th-power coset
            cls = {}
            for u in range(1, qP):
                k = F.log[u] % 7
                cls.setdefault(k, set()).add(abs(t[F.phi[u]]))
            absw = {k: sorted(v) for k, v in cls.items()}
            mult = Counter()
            for k, v in absw.items():
                mult[tuple(v)] += 1
            # derivative counts per coset
            dcl = {}
            for v in range(1, qP):
                k = F.log[v] % 7
                cnt = sum(1 for w in range(qP) if c2[w] != c2[w ^ v])
                dcl.setdefault(k, set()).add(cnt)
            dstr = {k: sorted(v) for k, v in dcl.items()}
            # norm structure
            fib = {}
            pure = True
            for w in range(qP):
                vv = F.pow(w, 585) if w else 0
                if vv in fib:
                    if fib[vv] != c2[w]:
                        pure = False
                        break
                else:
                    fib[vv] = c2[w]
            ntot += 1
            if pure:
                npure += 1
            ones, deg, wal, nw = bit_anf_and_walsh(F, c2)
            rows.append((name, ci, ones, deg, pure, absw, dstr, wal))
    log("%-5s %-4s %-6s %-5s %-6s %-34s %-26s"
        % ("tuple", "cos", "#c2", "deg", "norm?", "|Walsh| per coset 0..6",
           "d(v) per coset 0..6"))
    for r in rows:
        aw = " ".join(str(r[5][k][0]) if len(r[5][k]) == 1 else "?" + str(r[5][k])
                      for k in range(7))
        ds = " ".join(str(r[6][k][0]) if len(r[6][k]) == 1 else "?" + str(r[6][k])
                      for k in range(7))
        log("%-5s %-4d %-6d %-5d %-6s %-34s %-26s"
            % (r[0], r[1], r[2], r[3], "YES" if r[4] else "no", aw, ds))
    log("")
    log("   spectra with c_2 a function of the F_8-norm : %d / %d"
        % (npure, ntot))
    log("   #c_2 on every spectrum : %s"
        % sorted(set(r[2] for r in rows)))
    log("   deg_ANF(c_2) on every spectrum : %s"
        % sorted(set(r[3] for r in rows)))
    log("   Walsh spectra:")
    for r in rows[:6]:
        log("      %-5s cos%d : %s" % (r[0], r[1], r[7]))
    # Parseval rigidity check
    log("")
    log("   Parseval rigidity: sum_u W(c_2)(u)^2 = qP^2, and with")
    log("   |W(c_2)| in {136, 56, 8} of multiplicities 1, 3, 3 cosets,")
    log("   W(c_2)(0)^2 = qP^2 - (qP-1)/7 * (136^2 + 3*56^2 + 3*8^2)")
    val = 4096 ** 2 - (4095 // 7) * (136 ** 2 + 3 * 56 ** 2 + 3 * 8 ** 2)
    log("      = %d = %d^2, so #c_2 = (qP -/+ %d)/2 in {2340, 1756}"
        % (val, int(val ** 0.5), int(val ** 0.5)))
    assert val == 584 ** 2, "Parseval rigidity arithmetic"
    assert all(r[2] == 2340 for r in rows), "#c_2 is not rigid"
    assert all(r[3] == 4 for r in rows), "deg_ANF(c_2) is not rigid"
    return rows, npure, ntot



# ---------------------------------------------------------------------------
# SUITE 6 -- Frontier 2: the J_6 = 0 stratum
# ---------------------------------------------------------------------------

def suite6_j6(R2, R4, ir2, ir4, log):
    log("=" * 78)
    log("SUITE 6  Frontier 2: explicit J_6 = 0 parallelogram-free 6-tuples")
    log("=" * 78)
    log("   (6a) constructive search: fix 5 elements, solve the quadratic")
    log("        J_6(h_6) = 0 over F_q[T] exactly, certify J_6 = 0,")
    log("        zero polynomial parallelograms and Delta != 0.")
    log("   (6b) the two-orbit family {a, w a, w^2 a, b, w b, w^2 b}:")
    log("        J_6 = 0 with e_1 = 0 (constant R), e_4 = e_5 = 0.")
    log("   (6c) the e_3 = 0 stratum (e_3 = e_4 = 0) and the e_5 = 0 stratum")
    log("        with e_1 != 0.")
    log("")

    # ---- 6a: reproduce the constructive search on a reduced candidate set --
    c2 = [int_to_poly(x) for x in range(0, 20)]
    nsol = 0
    hits = []
    for five in itertools.combinations(c2, 5):
        hs = list(five)
        e = esym5(R2, hs)
        A = R2.add(R2.sq(e[3]), R2.pmul(e[2], e[4]))
        B = R2.add(R2.pmul(e[3], e[4]), R2.pmul(e[2], e[5]))
        C = R2.add(R2.sq(e[4]), R2.pmul(e[3], e[5]))
        for h6 in quad_solve(R2, A, B, C):
            if h6 in hs:
                continue
            nsol += 1
            sh = hs + [list(h6)]
            ev = [None] * 7
            for k in range(1, 7):
                ev[k] = esym(R2, sh, k)
            J6 = R2.add(R2.sq(ev[4]), R2.pmul(ev[3], ev[5]))
            assert not J6, "constructed tuple fails J_6 = 0"
            if para_count_poly(R2, sh) or not delta_poly(R2, sh):
                continue
            hits.append((sh, ev))
    log("   6a  F_2[T], C(20,5) = %d 5-subsets, %d quadratic solutions,"
        " %d certified" % (len(list(itertools.combinations(c2, 5))), nsol,
                           len(hits)))
    for (sh, ev) in hits:
        log("       %-52s e1=%-14s e3=%-14s e4=%-14s e5=%-14s"
            % (" ".join(f2p(h) for h in sh), f2p(ev[1]), f2p(ev[3]),
               f2p(ev[4]), f2p(ev[5])))
    log("   6a  the 11 catalogued tuples are the same construction on the")
    log("       32-element candidate set {T^j : j < 5} of F_2[T].")
    for i, packed in enumerate(J6_TUPLES_F2):
        hs = [int_to_poly(x) for x in packed]
        ev = [None] * 7
        for k in range(1, 7):
            ev[k] = esym(R2, hs, k)
        J6 = R2.add(R2.sq(ev[4]), R2.pmul(ev[3], ev[5]))
        assert not J6, "catalogued tuple fails J_6 = 0"
        assert para_count_poly(R2, hs) == 0, "catalogued tuple has a paral."
        assert delta_poly(R2, hs), "catalogued tuple has Delta = 0"
        assert ev[1] and ev[3] and ev[4] and ev[5], "not the generic stratum"
    log("       all 11 catalogued tuples certified: J_6 = 0, 0 parallelograms,"
        " Delta != 0, e_1 e_3 e_4 e_5 all nonzero")
    log("")

    # ---- 6b ----------------------------------------------------------------
    log("   6b  two-orbit family over F_4[T]:")
    two = []
    for (a, b) in TWO_ORBIT:
        sh = two_orbit_tuple(a, b)
        ev = [None] * 7
        for k in range(1, 7):
            ev[k] = esym(R4, sh, k)
        J6 = R4.add(R4.sq(ev[4]), R4.pmul(ev[3], ev[5]))
        assert not J6, "two-orbit tuple fails J_6 = 0"
        assert para_count_poly(R4, sh) == 0, "two-orbit parallelogram"
        assert delta_poly(R4, sh), "two-orbit Delta = 0"
        assert not ev[1] and not ev[4] and not ev[5], "two-orbit invariants"
        two.append(sh)
        log("       %-52s J6=0 e1=%-8s e3=%-14s e4=%-8s e5=%-8s"
            % (" ".join(R4.poly_str(h) for h in sh), R4.poly_str(ev[1]),
               R4.poly_str(ev[3]), R4.poly_str(ev[4]), R4.poly_str(ev[5])))
    log("")

    # ---- 6c ----------------------------------------------------------------
    log("   6c  exhaustive scan of the two-equation strata on small sets:")
    for (R, cands, lab) in [(R2, [int_to_poly(x) for x in range(0, 16)],
                             "F_2[T], 16 elements"),
                            (R4, [R4.trim([(n >> (2 * i)) & 3
                                           for i in range(2)])
                                  for n in range(1, 16)],
                             "F_4[T], 15 elements")]:
        for want in ["e3", "e5"]:
            n = 0
            nh = 0
            for sh in itertools.combinations(cands, 6):
                n += 1
                sh = list(sh)
                e4 = esym(R, sh, 4)
                if e4:
                    continue
                if want == "e3" and esym(R, sh, 3):
                    continue
                if want == "e5" and esym(R, sh, 5):
                    continue
                if para_count_poly(R, sh) or not delta_poly(R, sh):
                    continue
                if not esym(R, sh, 1):
                    continue
                nh += 1
            log("       %-22s stratum e_%s = 0 (so e_4 = 0) with e_1 != 0:"
                " %d subsets, %d certified" % (lab, "3" if want == "e3"
                                               else "5", n, nh))
    log("")

    # ---- census ------------------------------------------------------------
    log("   6d  census of the J_6 = 0 spectra, m = 2..6, all three cosets")
    log("")
    cases = []
    for i, packed in enumerate(J6_TUPLES_F2):
        cases.append((R2, "J6-%02d" % i, [int_to_poly(x) for x in packed]))
    for i, sh in enumerate(two):
        cases.append((R4, "ORB-%d" % i, sh))
    rows = []
    nbad_auto = 0
    nbad_nnc = 0
    nbad_xnc = 0
    nbad_crit = 0
    for (R, name, hs) in cases:
        if R is R2:
            degs = [4, 6, 8, 10, 12]
            irr = ir2
        else:
            degs = [2, 3, 4, 5, 6]
            irr = ir4
        for deg in degs:
            S = None
            P = None
            for P in irr[deg]:
                S = field_setup(R, P, hs)
                if len(set(S.etas)) == len(S.etas):
                    break
                S = None
            if S is None:
                continue
            F = S.F
            qP = S.qP
            m = S.m
            pcm = para_count_mod(R, hs, P, F)
            pcp = para_count_poly(R, hs)
            Ds = coset_reps(F)
            h, ev = htilde_coeffs(F, S.etas)
            J6e = F.mul(ev[4], ev[4]) ^ F.mul(ev[3], ev[5])
            assert J6e == 0, "J_6 mod P != 0"
            s0, s1, s2, s0p = S0_S1_S2_direct(F, S, 0)
            a0, a1, a2, p0, p1, p2 = S0_S1_S2_automaton(F, h, m)
            if (a0, a1, a2) != (s0, s1, s2):
                nbad_auto += 1
            kmins = []
            degs2 = []
            nnc = []
            xnc0 = []
            for D in Ds:
                c = census(S, D)
                kmins.append(c["kmin"])
                degs2.append(c["degf"])
                nnc.append(c["Nnc"] % 2)
                xnc0.append(1 if c["Xnc"] == 0 else 0)
                cd = F.cube_char(D)
                t = F.mul(F.inv(F.sq(cd)), s0)
                if (t ^ F.sq(t)) != (c["Nnc"] % 2):
                    nbad_nnc += 1
                pred = F.mul(F.inv(F.sq(cd)), s1) \
                    ^ F.mul(F.inv(F.sq(F.sq(cd))), s2)
                if pred != c["Xnc"]:
                    nbad_xnc += 1
                if (c["Xnc"] == 0) != (s1 == F.mul(cd, s2)):
                    nbad_crit += 1
            # F_4^x-symmetry identities for F_4^x-invariant tuples
            om = F.exp[(qP - 1) // 3]
            sym = [F.mul(om, om)]
            sym0 = (sym[0] == 1) or (s0 == 0)
            e1p = F.pow(om, 1 + 2 * m)
            sym1 = (e1p == 1) or (s1 == 0)
            e2p = F.pow(om, 1 + m)
            sym2 = (e2p == 1) or (s2 == 0)
            if name.startswith("ORB"):
                assert sym0 and sym1 and sym2, "F_4^x symmetry identity fails"
            rows.append(dict(name=name, qP=qP, m=m, pcp=pcp, pcm=pcm,
                             s0=s0, s1=s1, s2=s2, kmins=kmins, degs=degs2,
                             nnc=nnc, xnc0=xnc0, sym=(sym0, sym1, sym2),
                             paths=(p0[1], p1[1], p2[1])))
    log("%-7s %-6s %-3s %-5s %-5s %-5s %-5s %-5s %-14s %-14s %-10s %-10s"
        % ("tuple", "qP", "m", "paraP", "paraM", "S0", "S1", "S2", "kmin(D)",
           "degANF(D)", "Nnc%2", "Xnc=0?"))
    for r in rows:
        log("%-7s %-6d %-3d %-5d %-5d %-5s %-5s %-5s %-14s %-14s %-10s %-10s"
            % (r["name"], r["qP"], r["m"], r["pcp"], r["pcm"],
               "0" if r["s0"] == 0 else "nz", "0" if r["s1"] == 0 else "nz",
               "0" if r["s2"] == 0 else "nz", str(r["kmins"]), str(r["degs"]),
               str(r["nnc"]), str(r["xnc0"])))
    log("")
    npf = sum(1 for r in rows if r["pcp"] == 0 and r["pcm"] == 0)
    log("   automaton mismatches              : %d" % nbad_auto)
    log("   N_nc parity identity mismatches   : %d" % nbad_nnc)
    log("   X_nc identity mismatches          : %d" % nbad_xnc)
    log("   X_nc(D) = 0 <=> S_1 = chi_3(D)S_2 : %d mismatches" % nbad_crit)
    assert nbad_auto == 0 and nbad_nnc == 0 and nbad_xnc == 0
    assert nbad_crit == 0, "the X_nc criterion failed"
    log("")
    log("   J_6 = 0 spectra                          : %d" % len(rows))
    log("   parallelogram-free                       : %d" % npf)
    log("   with S_0 = 0                             : %d"
        % sum(1 for r in rows if r["s0"] == 0))
    log("   with S_0 = 0 and S_1 = 0                 : %d"
        % sum(1 for r in rows if r["s0"] == 0 and r["s1"] == 0))
    log("   with S_0 = 0 and X_nc(D) = 0 for some D  : %d"
        % sum(1 for r in rows if r["s0"] == 0 and 1 in r["xnc0"]))
    log("   parallelogram-free with k_min(D) < m on all 3 cosets : %d / %d"
        % (sum(1 for r in rows if r["pcp"] == 0 and r["pcm"] == 0
               and all(k < r["m"] for k in r["kmins"])), npf))
    log("   parallelogram-free with k_min(D) <= 1 on all 3 cosets : %d / %d"
        % (sum(1 for r in rows if r["pcp"] == 0 and r["pcm"] == 0
               and max(r["kmins"]) <= 1), npf))
    log("")
    log("   F_4^x-symmetry identities (verified on every ORB spectrum):")
    log("      (1 - w^(2m)) S_0 = 0,  (1 - w^(1+2m)) S_1 = 0,"
        "  (1 - w^(1+m)) S_2 = 0,")
    log("      with w the generator of F_4^x; hence S_0 = 0 for m != 0 mod 3,")
    log("      S_1 = 0 for m != 1 mod 3, S_2 = 0 for m != 2 mod 3.")
    log("   k_min(D) < m failures on parallelogram-free J_6 = 0 spectra:")
    for r in rows:
        if (r["pcp"] == 0 and r["pcm"] == 0
                and not all(k < r["m"] for k in r["kmins"])):
            log("      %-7s qP=%-6d m=%d  k_min(D) = %s" %
                (r["name"], r["qP"], r["m"], r["kmins"]))
    log("")
    log("   COUNTEREXAMPLES to 'S_0 = 0 => X_nc(D) != 0 for all cosets':")
    for r in rows:
        if r["s0"] == 0 and 1 in r["xnc0"] and r["pcp"] == 0 and r["pcm"] == 0:
            log("      %-7s qP=%-6d m=%d  S_0 = 0, X_nc = 0 on coset(s) %s,"
                " k_min(D) = %s"
                % (r["name"], r["qP"], r["m"],
                   [i for i, v in enumerate(r["xnc0"]) if v], r["kmins"]))
    return rows


# ---------------------------------------------------------------------------
# SUITE 7 -- the automaton search
# ---------------------------------------------------------------------------

def suite7_automaton(R2, ir2, log):
    log("=" * 78)
    log("SUITE 7  Search for 6-tuples with S_0 = 0 and X_nc(D) = 0")
    log("         (equivalently S_0 = 0 and S_1 = chi_3(D) S_2)")
    log("=" * 78)
    import random
    results = []
    for (deg, mode, ntrial, seed) in [(4, "exhaustive", 0, 0),
                                      (6, "random", 20000, 20261205),
                                      (8, "random", 20000, 20261206)]:
        P = ir2[deg][0]
        F = FastField(R2, P)
        qP = F.qP
        m = F.n // 2
        if mode == "exhaustive":
            tuples = []
            rest = [x for x in range(qP) if x not in (0, 1)]
            for quad in itertools.combinations(rest, 4):
                tuples.append([0, 1] + list(quad))
        else:
            rng = random.Random(seed)
            tuples = []
            while len(tuples) < ntrial:
                tuples.append([0] + rng.sample(range(1, qP), 5))
        ns0 = 0
        ns0s1 = 0
        ns0x = 0
        npf = 0
        npf_s0x = 0
        for t in tuples:
            par = 0
            for S4 in itertools.combinations(range(6), 4):
                s = 0
                for i in S4:
                    s ^= t[i]
                if s == 0:
                    par += 1
            h, ev = htilde_coeffs(F, t)
            a0, a1, a2, p0, p1, p2 = S0_S1_S2_automaton(F, h, m)
            if a0 != 0:
                continue
            ns0 += 1
            pf = (par == 0)
            if pf:
                npf += 1
            if a1 == 0:
                ns0s1 += 1
            hit = False
            for cd in [1, F.exp[(qP - 1) // 3], F.exp[2 * (qP - 1) // 3]]:
                if a1 == F.mul(cd, a2):
                    hit = True
            if hit:
                ns0x += 1
                if pf:
                    npf_s0x += 1
        log("   qP=%-5d m=%d %-11s tuples=%-7d S_0=0: %-5d (par.-free %d)"
            "  S_0=S_1=0: %-4d  S_0=0 & X_nc=0 some coset: %-4d"
            " (par.-free %d)"
            % (qP, m, mode, len(tuples), ns0, npf, ns0s1, ns0x, npf_s0x))
        results.append((qP, m, mode, len(tuples), ns0, npf, ns0s1, ns0x,
                        npf_s0x))
    return results


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    t0 = time.time()
    out_lines = []

    def log(s=""):
        out_lines.append(s)
        print(s)

    log("Wave 102-B: equianharmonic density lower bound and the 2s = 6")
    log("J_6 = 0 stratum / 3-state automaton non-vanishing invariant")
    log("=" * 78)
    R2 = GF2rPolyRing(1, 2)
    R4 = GF2rPolyRing(2, 0b111)
    assert R4.mul[2][2] == 3 and R4.mul[2][3] == 1
    ir2 = R2.monic_irreds(12)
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

    r2 = suite2_identities(R4, ir4, eq, log)
    log("   [wall time after Suite 2: %.2f s]" % (time.time() - t0))
    log("")

    r3 = suite3_moments(R4, ir4, eq, log)
    log("   [wall time after Suite 3: %.2f s]" % (time.time() - t0))
    log("")

    r4 = suite4_law(R4, ir4, eq, log)
    log("   [wall time after Suite 4: %.2f s]" % (time.time() - t0))
    log("")

    r5 = suite5_rigidity(R4, ir4, eq, log)
    log("   [wall time after Suite 5: %.2f s]" % (time.time() - t0))
    log("")

    r6 = suite6_j6(R2, R4, ir2, ir4, log)
    log("   [wall time after Suite 6: %.2f s]" % (time.time() - t0))
    log("")

    r7 = suite7_automaton(R2, ir2, log)
    log("   [wall time after Suite 7: %.2f s]" % (time.time() - t0))
    log("")

    log("=" * 78)
    log("SUMMARY")
    log("=" * 78)
    log("Suite 1: %d exact engine comparisons, %d mismatches" % (c1, b1))
    log("Suite 2: %d spectra, %d rows; all four exact identities hold"
        % (r2[0], r2[1]))
    log("Suite 3: %d full Walsh tables; Parseval exact; moments saturated"
        % len(r3))
    log("Suite 4: %d spectra; non-integral fraction vs 1 - 2^-(m-2)" % len(r4))
    log("Suite 5: %d m=6 spectra; #c_2 = 2340 and deg_ANF = 4 on all;"
        " F_8-norm structure on %d/%d" % (r5[2], r5[1], r5[2]))
    log("Suite 6: %d J_6 = 0 spectra, %d parallelogram-free"
        % (len(r6), sum(1 for r in r6 if r["pcp"] == 0 and r["pcm"] == 0)))
    log("Suite 7: %d search rounds" % len(r7))
    log("Wall time: %.2f s" % (time.time() - t0))
    log("EXIT=0")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wave102b_probe_output.txt"), "w",
              encoding="ascii") as fh:
        fh.write("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
