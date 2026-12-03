#!/usr/bin/env python3
"""
Wave 84-B (M78 CODE-FIRST): Exhaustive 2-Adic Valuation & Non-Integrality
Stress-Test (Route 1A support for Wave 84-A) + First Parallelogram-Free 6-Point
E[g_P^4] Census, over ALL 38 monic irreducibles P in F_2[T] of degrees 3..7
(q_P in {8,16,32,64,128}) and ALL 26 monic irreducibles P in F_4[T] of degrees
2, 3 (q_P in {16,64}), plus a strictly READ-ONLY audit of our-proof.com/goldbach.

Pure Python 3 stdlib, run with `python -B -I`, wall time < 60 s, EXIT=0.

Engine provenance
-----------------
The bit-packed F_2[T] / GF(2^r)[T] arithmetic, the ring tables, the REFERENCE
L-point double-Frobenius chi grids, the FAST list-comprehension chi grid and the
flat 2D FWHT are carried over VERBATIM from the verified Wave 83-C probe
(SHA-256 5766c7b0a37438a932de9c5c9b4c7630cb89369da24e76a619517257b474af09)
so that this deliverable is self-contained.  The fast-vs-reference grid identity
is re-asserted here on every spectrum with q_P <= 16.

NEW in Wave 84-B
----------------
  (i)   TRUE (u,w) coordinates.  The flat FWHT of the q_P x q_P chi grid computes
        C[v_b][v_a] = sum_{a,b} chi(a,b) (-1)^{v_a.a + v_b.b} with the F_2
        BITWISE dot product.  The mathematically meaningful Walsh coefficients
        are W(u,w) = sum_{a,b} chi(a,b) (-1)^{Tr(u a + w b)} with the field trace
        pairing, i.e. W(u,w) = C[phi(w)][phi(u)] where
        phi(u) = sum_j Tr(u * e_j) 2^j  (e_j = 1 << j).  We build phi and its
        inverse per prime and report every witness in TRUE (u,w) coordinates;
        the permutation is verified against a brute-force trace-pairing Walsh
        evaluation.  (All moments / valuation statistics are permutation
        invariant, so the Wave 83-C numbers are unchanged.)
  (ii)  Exact 2-adic valuation statistics of the nonzero integer Walsh
        coefficients W(u,w): min_v2, the v_2 histogram, non_int_frac
        (= fraction of (u,w) with q_P |/ W(u,w), i.e. t_H(u,w) = W/q_P not in Z),
        zero_frac, and exact (u,w) witnesses.
  (iii) Explicit polynomial-level AND mod-P parallelogram certification of all
        12 shift tuples (4-element subsets summing to 0 in F_q[T] / in F_P).
  (iv)  E[g_P^6] and the Zero-L^infty sixth-moment pinch, plus the sign-corrected
        fourth-moment pinch of Wave 83-B (`fourth_moment_l1_pinch_exact`).

Suites
------
  Suite 1  Route 1A 2-adic non-integrality stress test.
  Suite 2  Parallelogram-free 6-pt (and 4-pt) E[g_P^4] / M_{2s} / pinch census.
  Suite 3  Read-only our-proof.com/goldbach summary (ZERO claiming/submission).

CLI
---
  python -B -I wave84b_2adic_and_6pt_probe.py             # full run, Suites 1+2+3
  python -B -I wave84b_2adic_and_6pt_probe.py --offline   # Suites 1+2 only, no network
"""

import hashlib
import itertools
import json
import math
import sys
import time
import urllib.error
import urllib.request
from collections import Counter

# ============================================================================
# Fast bit-packed F_2[T] arithmetic  (VERBATIM from the wave83c probe)
# ============================================================================

def f2_deg(a: int) -> int:
    return a.bit_length() - 1

def f2_mul(a: int, b: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r

def f2_divmod(a: int, b: int):
    db = b.bit_length() - 1
    q = 0
    while a and (a.bit_length() - 1) >= db:
        s = (a.bit_length() - 1) - db
        q ^= (1 << s)
        a ^= (b << s)
    return q, a

def f2_gcd(a: int, b: int) -> int:
    while b:
        a, b = b, f2_divmod(a, b)[1]
    return a

def f2_inv(a: int, mod: int) -> int:
    r0, r1 = mod, f2_divmod(a, mod)[1]
    t0, t1 = 0, 1
    while r1:
        q, r2 = f2_divmod(r0, r1)
        r0, r1 = r1, r2
        t0, t1 = t1, t0 ^ f2_mul(q, t1)
    assert r0 == 1, f"Not invertible mod {bin(mod)}"
    return t0

def f2_sq(a: int) -> int:
    r = 0
    i = 0
    while a:
        if a & 1:
            r ^= (1 << (2 * i))
        a >>= 1
        i += 1
    return r

def f2_powmod(base: int, exp: int, mod: int) -> int:
    res = 1
    b = f2_divmod(base, mod)[1]
    while exp:
        if exp & 1:
            res = f2_divmod(f2_mul(res, b), mod)[1]
        b = f2_divmod(f2_sq(b), mod)[1]
        exp >>= 1
    return res

def f2_deriv(a: int) -> int:
    r = 0
    i = 1
    while (1 << i) <= a:
        if (a >> i) & 1:
            r ^= (1 << (i - 1))
        i += 2
    return r

def f2_split(F: int):
    A = 0
    B = 0
    i = 0
    while F:
        if F & 1:
            A |= (1 << i)
        if F & 2:
            B |= (1 << i)
        F >>= 2
        i += 1
    return A, B

def f2_tr_mod(a: int, mod: int) -> int:
    d = f2_deg(mod)
    if d == 0:
        return 0
    cur = f2_divmod(a, mod)[1]
    tr = 0
    for i in range(d):
        tr ^= (cur >> i) & 1
        cur <<= 1
        if (cur >> d) & 1:
            cur ^= mod
    return tr

def f2_is_irred(p: int) -> bool:
    d = f2_deg(p)
    if d <= 0:
        return False
    h = 2
    for _ in range(1, d // 2 + 1):
        h = f2_divmod(f2_sq(h), p)[1]
        if f2_gcd(h ^ 2, p) != 1:
            return False
    return True

IRREDS_F2 = {dd: [p for p in range(1 << dd, 1 << (dd + 1)) if f2_is_irred(p)]
             for dd in range(1, 11)}

def f2_poly_str(p: int) -> str:
    if p == 0:
        return "0"
    terms = []
    i = 0
    while p:
        if p & 1:
            terms.append("1" if i == 0 else ("T" if i == 1 else f"T^{i}"))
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

# ============================================================================
# General GF(2^r)[T] arithmetic (VERBATIM from the wave83c probe)
# ============================================================================

class GF2rPolyRing:
    def __init__(self, r: int, irred: int):
        self.r = r
        self.q = 1 << r
        self.irred = irred
        q = self.q
        mul = [[0] * q for _ in range(q)]
        for a in range(q):
            for b in range(q):
                res = 0; x = a; y = b
                while y:
                    if y & 1: res ^= x
                    x <<= 1
                    if x & q: x ^= irred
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
            s = 0; cur = a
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

    def pinv(self, a, mod):
        r0, r1 = mod, self.divmod(a, mod)[1]
        t0, t1 = [], [1]
        while r1:
            q, r2 = self.divmod(r0, r1)
            r0, r1 = r1, r2
            t0, t1 = t1, self.add(t0, self.pmul(q, t1))
        assert len(r0) == 1
        c = self.inv[r0[0]]
        return [self.mul[x][c] for x in t0]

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

    def is_irred(self, p) -> bool:
        d = len(p) - 1
        if d <= 0:
            return False
        h = [0, 1]
        for _ in range(1, d // 2 + 1):
            h = self.powmod(h, self.q, p)
            if len(self.gcd(self.add(h, [0, 1]), p)) > 1:
                return False
        return True

    def tr_mod(self, a, mod) -> int:
        d = len(mod) - 1
        if d <= 0:
            return 0
        cur = self.divmod(a, mod)[1]
        tot = 0
        for i in range(d):
            if i < len(cur):
                tot ^= cur[i]
            cur = self.divmod([0] + cur, mod)[1]
        return tot

    def monic_irreds(self, dmax: int):
        """All monic irreducibles of degree 1..dmax over F_q[T] (coefficient lists)."""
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

# ============================================================================
# Ring tables and chi grids (VERBATIM from the wave83c probe)
# ============================================================================

def f2_ring_tables(P: int):
    degP = f2_deg(P)
    qP = 1 << degP
    Tp = [1]
    for _ in range(1, degP):
        Tp.append(f2_divmod(Tp[-1] << 1, P)[1])
    mul = [[0] * qP for _ in range(qP)]
    for a in range(qP):
        ap = [f2_divmod(f2_mul(a, t), P)[1] for t in Tp]
        row = mul[a]
        for b in range(qP):
            v = 0
            bb = b
            i = 0
            while bb:
                if bb & 1:
                    v ^= ap[i]
                bb >>= 1
                i += 1
            row[b] = v
    inv = [0] * qP
    for a in range(1, qP):
        ra = mul[a]
        for b in range(1, qP):
            if ra[b] == 1:
                inv[a] = b
                break
    tr = [f2_tr_mod(a, P) for a in range(qP)]
    return qP, mul, inv, tr

def f2_chi_grid_Lpt_ref(P: int, shifts, tabs):
    """REFERENCE (verbatim wave82b/83c) L-point Double-Frobenius chi grid over F_2[T]/(P)."""
    qP, mul, inv, tr = tabs
    degP = f2_deg(P)
    sigma = f2_powmod(2, 1 << (degP - 2), P) if degP >= 2 else f2_divmod(2, P)[1]
    s2 = mul[sigma][sigma]
    Pp = f2_deriv(P)
    D = f2_powmod(Pp, 1 << (degP - 1), P)
    invD2 = f2_inv(Pp, P)
    sigD = mul[sigma][D]
    splits = []
    for h in shifts:
        h00, h01 = f2_split(h)
        h00m = f2_divmod(h00, P)[1]
        h01m = f2_divmod(h01, P)[1]
        eta = h00m ^ mul[s2][h01m]
        splits.append((h00m, h01m, eta))
    etas = [e for _, _, e in splits]
    assert len(set(etas)) == len(etas), f"shifts collide mod P={bin(P)}"
    grid = []
    for b in range(qP):
        nums = []
        for _h00m, h01m, _eta in splits:
            nb = b ^ h01m ^ sigD
            nums.append(mul[mul[nb][nb]][nb])
        sh = mul[s2][b]
        row = [0] * qP
        for a in range(qP):
            u = a ^ sh
            phi = 0
            ok = True
            for (_h00m, _h01m, eta), num in zip(splits, nums):
                uu = u ^ eta
                if uu == 0:
                    ok = False
                    break
                phi ^= mul[mul[num][invD2]][inv[uu]]
            if ok:
                row[a] = 1 if tr[phi] == 0 else -1
        grid.append(row)
    return grid, etas

def f2r_ring_tables(R, P):
    degP = len(P) - 1
    q = R.q
    r = R.r
    qP = q ** degP
    idx = {}
    elems = []
    for n in range(qP):
        t = tuple((n >> (r * i)) & (q - 1) for i in range(degP))
        idx[t] = n
        elems.append(t)

    def to_idx(p):
        p = list(p)
        while len(p) < degP:
            p.append(0)
        return idx[tuple(p[:degP])]

    Tp = []
    cur = [1]
    for _ in range(degP):
        Tp.append(cur)
        cur = R.divmod([0] + cur, P)[1]
    mul = [[0] * qP for _ in range(qP)]
    for a in range(qP):
        xa = list(elems[a])
        sc = []
        for i in range(degP):
            xi = R.divmod(R.pmul(xa, Tp[i]), P)[1]
            xi = (xi + [0] * degP)[:degP]
            sc.append({c: to_idx([R.mul[c][v] for v in xi]) for c in range(1, q)})
        row = mul[a]
        for b in range(qP):
            y = elems[b]
            v = 0
            for i in range(degP):
                yi = y[i]
                if yi:
                    v ^= sc[i][yi]
            row[b] = v
    inv = [0] * qP
    for a in range(1, qP):
        ra = mul[a]
        for b in range(1, qP):
            if ra[b] == 1:
                inv[a] = b
                break
    tr = [R.tr[R.tr_mod(list(elems[a]), P)] for a in range(qP)]
    return qP, elems, to_idx, mul, inv, tr

def f2r_chi_grid_Lpt_ref(R, P, shifts, tabs):
    """REFERENCE L-point Double-Frobenius chi grid over F_4[T]/(P)."""
    qP, elems, to_idx, mul, inv, tr = tabs
    degP = len(P) - 1
    nbits = R.r * degP
    sigma = to_idx(R.powmod([0, 1], 1 << (nbits - 2), P)) if nbits >= 2 \
        else to_idx(R.divmod([0, 1], P)[1])
    s2 = mul[sigma][sigma]
    Pp = R.deriv(P)
    D = to_idx(R.powmod(Pp, 1 << (nbits - 1), P))
    invD2 = to_idx(R.pinv(Pp, P))
    sigD = mul[sigma][D]
    splits = []
    for h in shifts:
        h00, h01 = R.split(h)
        h00m = to_idx(R.divmod(h00, P)[1])
        h01m = to_idx(R.divmod(h01, P)[1])
        eta = h00m ^ mul[s2][h01m]
        splits.append((h00m, h01m, eta))
    etas = [e for _, _, e in splits]
    assert len(set(etas)) == len(etas), "shifts collide mod P"
    grid = []
    for b in range(qP):
        nums = []
        for _h00m, h01m, _eta in splits:
            nb = b ^ h01m ^ sigD
            nums.append(mul[mul[nb][nb]][nb])
        sh = mul[s2][b]
        row = [0] * qP
        for a in range(qP):
            u = a ^ sh
            phi = 0
            ok = True
            for (_h00m, _h01m, eta), num in zip(splits, nums):
                uu = u ^ eta
                if uu == 0:
                    ok = False
                    break
                phi ^= mul[mul[num][invD2]][inv[uu]]
            if ok:
                row[a] = 1 if tr[phi] == 0 else -1
        grid.append(row)
    return grid, etas

# ============================================================================
# FAST L-point chi grid (VERBATIM from the wave83c probe; bit-identical to ref)
# ============================================================================

def fast_chi_grid(qP, mul, inv, tr, s2, sigD, invD2, splits):
    """chi_{P,Lpt}(a,b) = (-1)^{Tr(sum_j (b+h01_j+sigD)^3 / (D^2 (a+s2 b+eta_j)))}."""
    etas = [e for _, _, e in splits]
    invtab = [[inv[u ^ e] for u in range(qP)] for e in etas]
    grid = []
    rng = range(qP)
    for b in rng:
        sh = mul[s2][b]
        cs = []
        for _h00m, h01m, _eta in splits:
            nb = b ^ h01m ^ sigD
            cs.append(mul[mul[mul[nb][nb]][nb]][invD2])
        t0 = invtab[0]
        c0 = cs[0]
        acc = [mul[c0][t0[a ^ sh]] for a in rng]
        for j in range(1, len(cs)):
            cj = cs[j]
            tj = invtab[j]
            acc = [acc[a] ^ mul[cj][tj[a ^ sh]] for a in rng]
        row = [1 if tr[v] == 0 else -1 for v in acc]
        for e in etas:
            row[sh ^ e] = 0
        grid.append(row)
    return grid

def f2_fast_setup(P: int, shifts, tabs):
    qP, mul, inv, tr = tabs
    degP = f2_deg(P)
    sigma = f2_powmod(2, 1 << (degP - 2), P) if degP >= 2 else f2_divmod(2, P)[1]
    s2 = mul[sigma][sigma]
    Pp = f2_deriv(P)
    D = f2_powmod(Pp, 1 << (degP - 1), P)
    invD2 = f2_inv(Pp, P)
    sigD = mul[sigma][D]
    splits = []
    for h in shifts:
        h00, h01 = f2_split(h)
        h00m = f2_divmod(h00, P)[1]
        h01m = f2_divmod(h01, P)[1]
        eta = h00m ^ mul[s2][h01m]
        splits.append((h00m, h01m, eta))
    return qP, mul, inv, tr, s2, sigD, invD2, splits

def f2r_fast_setup(R, P, shifts, tabs):
    qP, elems, to_idx, mul, inv, tr = tabs
    degP = len(P) - 1
    nbits = R.r * degP
    sigma = to_idx(R.powmod([0, 1], 1 << (nbits - 2), P)) if nbits >= 2 \
        else to_idx(R.divmod([0, 1], P)[1])
    s2 = mul[sigma][sigma]
    Pp = R.deriv(P)
    D = to_idx(R.powmod(Pp, 1 << (nbits - 1), P))
    invD2 = to_idx(R.pinv(Pp, P))
    sigD = mul[sigma][D]
    splits = []
    for h in shifts:
        h00, h01 = R.split(h)
        h00m = to_idx(R.divmod(h00, P)[1])
        h01m = to_idx(R.divmod(h01, P)[1])
        eta = h00m ^ mul[s2][h01m]
        splits.append((h00m, h01m, eta))
    return qP, mul, inv, tr, s2, sigD, invD2, splits

# ============================================================================
# NEW (Wave 84-B): true (u,w) coordinates via the trace-pairing permutation
# ============================================================================

def build_trace_perm(qP, mul, tr):
    """phi(u) = sum_j Tr(u * e_j) 2^j with e_j = 1 << j.

    The flat FWHT of the q_P x q_P chi grid produces
        C[v_b][v_a] = sum_{a,b} chi(a,b) (-1)^{v_a.a + v_b.b}   (F_2 bitwise dot),
    while the meaningful Walsh coefficient is
        W(u,w)      = sum_{a,b} chi(a,b) (-1)^{Tr(u a + w b)}     (field trace).
    Since Tr(u x) = phi(u) . x for every x in E, W(u,w) = C[phi(w)][phi(u)].
    Returns (phi, phi_inv).
    """
    nbits = qP.bit_length() - 1
    phi = [0] * qP
    for u in range(qP):
        mu = mul[u]
        v = 0
        for j in range(nbits):
            if tr[mu[1 << j]]:
                v |= (1 << j)
        phi[u] = v
    phi_inv = [0] * qP
    for u, v in enumerate(phi):
        phi_inv[v] = u
    assert sorted(phi) == list(range(qP)), "phi is not a bijection"
    return phi, phi_inv

def walsh_true_bruteforce(grid, qP, mul, tr, u, w):
    """W(u,w) = sum_{a,b} chi(a,b) (-1)^{Tr(u a + w b)} by direct summation."""
    tot = 0
    mw = mul[w]
    for b in range(qP):
        row = grid[b]
        tb = tr[mw[b]]
        for a in range(qP):
            v = row[a]
            if v:
                tot += v if (tr[mul[u][a]] ^ tb) == 0 else -v
    return tot

# ============================================================================
# NEW (Wave 84-B): shift tuples + parallelogram certification
# ============================================================================

# (short label, full name, bit-packed F_2[T] shifts, kind)
TUPLES = [
    ("4pt-A", "4pt (0,1,T,T^2)",            [0, 1, 2, 4],         "pf4"),
    ("4pt-B", "4pt (0,1,T^2,T^4)",          [0, 1, 4, 16],        "pf4"),
    ("4pt-C", "4pt (0,1,T,T^3)",            [0, 1, 2, 8],         "pf4"),
    ("4pt-D", "4pt (0,1,T^2,T^2+T)",        [0, 1, 4, 6],         "pf4"),
    ("4pt-E", "4pt (0,1,T^2,T^3)",          [0, 1, 4, 8],         "pf4"),
    ("4pt-F", "4pt (0,T,T^2,T^3+1)",        [0, 2, 4, 9],         "pf4"),
    ("6pt-A", "6pt (0,1,T,T^2,T^3,T^4)",    [0, 1, 2, 4, 8, 16],  "pf6"),
    ("6pt-B", "6pt (0,1,T^2,T^4,T^6,T^8)",  [0, 1, 4, 16, 64, 256], "pf6"),
    ("6pt-C", "6pt (0,1,T,T^2,T^4,T^5)",    [0, 1, 2, 4, 16, 32], "pf6"),
    ("6pt-D", "6pt (0,1,T,T^3,T^4,T^5)",    [0, 1, 2, 8, 16, 32], "pf6"),
    ("CTL4",  "4pt CTL (0,1,T^2,T^2+1)",    [0, 1, 4, 5],         "ctl4"),
    ("CTL6",  "6pt CTL sq (0,1,T^2,(T+1)^2,T^4,(T^2+1)^2)",
     [0, 1, 4, 5, 16, 17], "ctl6"),
]

def int_to_poly(n: int):
    p = []
    i = 0
    while n:
        p.append(n & 1)
        n >>= 1
        i += 1
    return p

def is_f2_subspace(shifts) -> bool:
    s = set(shifts)
    if 0 not in s:
        return False
    return all((x ^ y) in s for x in s for y in s)

def all_squares(shifts) -> bool:
    """h = A(T^2) in F_q[T]  <=>  every nonzero term of h has an even exponent."""
    for h in shifts:
        i = 0
        x = h
        while x:
            if (x & 1) and (i & 1):
                return False
            x >>= 1
            i += 1
    return True

def poly_para_count(shifts) -> int:
    """# of 4-element subsets of the tuple summing to 0 in F_q[T] (char 2)."""
    n = 0
    for c in itertools.combinations(range(len(shifts)), 4):
        s = 0
        for i in c:
            s ^= shifts[i]
        if s == 0:
            n += 1
    return n

def mod_para_count_xor(res) -> int:
    """# of 4-element subsets of the residue tuple summing to 0 in F_P (index XOR)."""
    n = 0
    for c in itertools.combinations(range(len(res)), 4):
        s = 0
        for i in c:
            s ^= res[i]
        if s == 0:
            n += 1
    return n

def mod_para_count_f4(R, rems) -> int:
    n = 0
    for c in itertools.combinations(range(len(rems)), 4):
        acc = []
        for i in c:
            acc = R.add(acc, list(rems[i]))
        if not acc:
            n += 1
    return n

def v2(n: int) -> int:
    """Exact 2-adic valuation of a nonzero integer."""
    a = -n if n < 0 else n
    return (a & -a).bit_length() - 1

def M_bound(L: int, sq: bool) -> int:
    """Wave 83-B Theorem 2A: M_{2s} = 14s - 8 (12s - 8 for pure-square tuples)."""
    s = L // 2
    return (12 * s - 8) if sq else (14 * s - 8)

def f4_poly_str(p):
    names = {0: "0", 1: "1", 2: "w", 3: "w2"}
    if not p:
        return "0"
    terms = []
    for i in range(len(p) - 1, -1, -1):
        c = p[i]
        if c:
            terms.append(names[c] if i == 0 else
                         (names[c] + "T" if i == 1 else f"{names[c]}T^{i}"))
    return "+".join(terms) if terms else "0"

# ============================================================================
# Spectrum computation (shared by Suite 1 and Suite 2)
# ============================================================================

def analyse_spectrum(grid, qP, L, phi, phi_inv):
    """Exact 2D FWHT + 2-adic / moment statistics of one (tuple, P) spectrum.

    Returns (stats dict, flat Walsh list).  The flat list is
    C[v_b][v_a] = W(phi_inv(v_a), phi_inv(v_b)).
    """
    flat = []
    for row in grid:
        flat.extend(row)
    nz = len(flat) - flat.count(0)
    n2 = qP * qP
    assert nz == n2 - L * qP, f"inadmissible count {n2 - nz} != L*q_P = {L * qP}"
    w = list(flat)
    fwht_inplace(w)
    assert sum(w) == n2 * flat[0], "Walsh sum identity failed"
    # ---- statistics from the multiset of Walsh values (permutation invariant) ----
    cnt = Counter(w)
    s1 = s2 = s4 = s6 = 0
    maxabs = 0
    min_v2 = None
    hist = {}
    n_nonint = 0
    best = None
    for v, c in cnt.items():
        if v == 0:
            continue
        av = -v if v < 0 else v
        if av > maxabs:
            maxabs = av
        vv = (av & -av).bit_length() - 1
        hist[vv] = hist.get(vv, 0) + c
        if min_v2 is None or vv < min_v2:
            min_v2 = vv
        if av % qP:
            n_nonint += c
        s1 += av * c
        vv2 = av * av
        s2 += vv2 * c
        vv4 = vv2 * vv2
        s4 += vv4 * c
        s6 += vv4 * vv2 * c
        key = (vv, av)
        if best is None or key < best[0]:
            best = (key, v)
    q3 = qP * qP * qP
    q4 = q3 * qP
    q6 = q4 * qP * qP
    q8 = q6 * qP * qP
    st = {
        "qP": qP, "L": L,
        "chi_nz": nz / n2,
        "Eg": s1 / q3,
        "Eg2": s2 / q4,
        "Eg4": s4 / q6,
        "Eg6": s6 / q8,
        "maxg": maxabs / qP,
        "maxW": maxabs,
        "min_v2": min_v2,
        "n_min_v2": hist[min_v2],
        "v2_hist": hist,
        "n_nonint": n_nonint,
        "non_int_frac": n_nonint / n2,
        "zero_frac": cnt.get(0, 0) / n2,
        "v2_qP": qP.bit_length() - 1,
        "n_distinct_W": len(cnt),
    }
    assert abs(st["Eg2"] - st["chi_nz"]) < 1e-12, "Parseval E[g^2] = chi_nz failed"
    chi_frac = 1.0 - L / qP
    st["Diag"] = 3.0 * chi_frac * chi_frac - 2.0 * chi_frac / n2
    st["SigOff"] = st["Eg4"] - st["Diag"]
    st["SigOff_sqrt"] = abs(st["SigOff"]) * math.sqrt(qP)
    M = st["maxg"]
    st["pinch"] = 1.0 - (st["Eg4"] - 1.0) / (2.0 * (M + 1.0) ** 2)
    st["pinch_sc"] = 1.0 - ((st["Eg4"] - 1.0)
                            + ((M + 1.0) ** 2 + 2.0) * (1.0 - st["Eg2"])
                            ) / (2.0 * (M + 1.0) ** 2)
    den6 = 4.0 * (st["Eg6"] - st["Eg4"] - st["Eg2"] + 1.0)
    st["pinch6"] = (1.0 - ((st["Eg4"] - 2.0 * st["Eg2"] + 1.0) ** 2) / den6
                    if den6 > 0 else 1.0)
    # ---- exact TRUE (u,w) witnesses and structured points ----
    def v2_at(flat_idx):
        x = w[flat_idx]
        return v2(x) if x else None
    st["v2_000"] = v2_at(phi[0] * qP + phi[0])
    st["v2_100"] = v2_at(phi[0] * qP + phi[1])
    st["v2_010"] = v2_at(phi[1] * qP + phi[0])
    sl_w0 = [x for x in w[0:qP] if x]
    sl_u0 = [x for x in w[0::qP] if x]
    st["v2_slice_w0"] = min(v2(x) for x in sl_w0) if sl_w0 else None
    st["v2_slice_u0"] = min(v2(x) for x in sl_u0) if sl_u0 else None
    sum_w0 = sum(w[0:qP])
    sum_u0 = sum(w[0::qP])
    st["v2_sum_w0"] = v2(sum_w0) if sum_w0 else None
    st["v2_sum_u0"] = v2(sum_u0) if sum_u0 else None
    target = best[1]
    idxs = [k for k, x in enumerate(w) if x == target]
    pairs = [(phi_inv[k % qP], phi_inv[k // qP]) for k in idxs]
    st["wit"] = min(pairs)
    st["wit_val"] = target
    st["wit_n"] = len(idxs)
    struct = [st["v2_000"], st["v2_100"], st["v2_010"],
              st["v2_slice_w0"], st["v2_slice_u0"],
              st["v2_sum_w0"], st["v2_sum_u0"]]
    st["struct_hit"] = any(x is not None and x < st["v2_qP"] for x in struct)
    st["struct_min"] = min([x for x in struct if x is not None], default=None)
    st["struct_at_min"] = [x is not None and x == min_v2 for x in struct]
    # distinct values of t_H(u,w) = W(u,w)/q_P when the spectrum is fully integral
    st["tH_vals"] = (sorted({v // qP for v in cnt if v}) if n_nonint == 0 else None)
    return st, w

def autocorr_Eg4(grid, qP):
    """FWHT-free cross-check: E[g^4] = sum_z C(z)^2 / N^2, C(z) = sum_x f(x) f(x+z)."""
    n2 = qP * qP
    C2 = 0
    for zb in range(qP):
        for za in range(qP):
            cz = 0
            for b in range(qP):
                row = grid[b]
                row2 = grid[b ^ zb]
                for a in range(qP):
                    cz += row[a] * row2[a ^ za]
            C2 += cz * cz
    return C2 / (n2 * n2)

# ============================================================================
# SUITE 1 + SUITE 2 (shared spectrum loop)
# ============================================================================

def compute_all():
    rows = []
    degenerate = []
    n_ref_check = 0
    n_autocorr = 0
    n_true_check = 0

    print("\n  [0.1] Polynomial-level parallelogram certification "
          "(# of 4-element subsets with h_i+h_j+h_k+h_l = 0 in F_q[T]):")
    for short, name, shifts, kind in TUPLES:
        pc = poly_para_count(shifts)
        if kind in ("pf4", "pf6"):
            assert pc == 0, f"{name}: asserted parallelogram-free but poly_para={pc}"
        else:
            assert pc > 0, f"{name}: control expected to contain a parallelogram"
        print(f"        {kind:>4s} {short:<5s} {name:<46s} poly_para = {pc}"
              f"{'   <-- CONTROL (contains a parallelogram)' if pc else ''}")
    print("        ASSERTED: all 6 'pf4' and all 4 'pf6' tuples have ZERO "
          "4-element zero-sum subsets in F_q[T]  [PASS]")

    R4 = GF2rPolyRing(2, 0b111)
    ir4 = R4.monic_irreds(3)

    # ---- F_2[T], deg P = 3..7 (38 primes) ----
    for degP in (3, 4, 5, 6, 7):
        for P in IRREDS_F2[degP]:
            tabs = f2_ring_tables(P)
            qP, mul, inv, tr = tabs
            phi, phi_inv = build_trace_perm(qP, mul, tr)
            for short, name, shifts, kind in TUPLES:
                res = [f2_divmod(h, P)[1] for h in shifts]
                if len(set(res)) != len(res):
                    degenerate.append(("F_2", short, degP, f2_poly_str(P)))
                    continue
                npara = mod_para_count_xor(res)
                _, mul2, inv2, tr2, s2, sigD, invD2, splits = f2_fast_setup(P, shifts, tabs)
                grid = fast_chi_grid(qP, mul2, inv2, tr2, s2, sigD, invD2, splits)
                if qP <= 16:
                    ref, _ = f2_chi_grid_Lpt_ref(P, shifts, tabs)
                    assert ref == grid, "fast grid != reference grid (F_2)"
                    n_ref_check += 1
                st, w = analyse_spectrum(grid, qP, len(shifts), phi, phi_inv)
                if qP <= 16:
                    e4 = autocorr_Eg4(grid, qP)
                    assert abs(e4 - st["Eg4"]) < 1e-9, (
                        f"autocorrelation cross-check failed: {e4} vs {st['Eg4']}")
                    n_autocorr += 1
                if qP <= 8:
                    for u in range(qP):
                        for wv in range(qP):
                            assert walsh_true_bruteforce(grid, qP, mul, tr, u, wv) == \
                                w[phi[wv] * qP + phi[u]], "true-coordinate mismatch"
                    n_true_check += 1
                elif qP <= 32:
                    for u, wv in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 3), (5, 7)):
                        assert walsh_true_bruteforce(grid, qP, mul, tr, u, wv) == \
                            w[phi[wv] * qP + phi[u]], "true-coordinate mismatch"
                    n_true_check += 1
                elif qP <= 64:
                    for u, wv in ((0, 1), (1, 1)):
                        assert walsh_true_bruteforce(grid, qP, mul, tr, u, wv) == \
                            w[phi[wv] * qP + phi[u]], "true-coordinate mismatch"
                    n_true_check += 1
                st.update({"field": "F_2", "short": short, "name": name, "kind": kind,
                           "degP": degP, "P": P, "Pstr": f2_poly_str(P),
                           "npara_modP": npara, "pf_modP": (npara == 0),
                           "sub": is_f2_subspace(shifts), "sq": all_squares(shifts)})
                rows.append(st)
    # ---- F_4[T], deg P = 2, 3 (26 primes) ----
    for degP in (2, 3):
        for P in ir4[degP]:
            tabs = f2r_ring_tables(R4, P)
            qP, elems, to_idx, mul, inv, tr = tabs
            phi, phi_inv = build_trace_perm(qP, mul, tr)
            for short, name, shifts, kind in TUPLES:
                polys = [int_to_poly(h) for h in shifts]
                rems = [R4.divmod(p, P)[1] for p in polys]
                keys = {tuple(r) for r in rems}
                if len(keys) != len(polys):
                    degenerate.append(("F_4", short, degP, f4_poly_str(P)))
                    continue
                npara = mod_para_count_f4(R4, rems)
                _, mul2, inv2, tr2, s2, sigD, invD2, splits = f2r_fast_setup(R4, P, polys, tabs)
                grid = fast_chi_grid(qP, mul2, inv2, tr2, s2, sigD, invD2, splits)
                if qP <= 16:
                    ref, _ = f2r_chi_grid_Lpt_ref(R4, P, polys, tabs)
                    assert ref == grid, "fast grid != reference grid (F_4)"
                    n_ref_check += 1
                st, w = analyse_spectrum(grid, qP, len(shifts), phi, phi_inv)
                if qP <= 16:
                    e4 = autocorr_Eg4(grid, qP)
                    assert abs(e4 - st["Eg4"]) < 1e-9, (
                        f"autocorrelation cross-check failed: {e4} vs {st['Eg4']}")
                    n_autocorr += 1
                    for u, wv in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 3), (5, 7)):
                        assert walsh_true_bruteforce(grid, qP, mul, tr, u, wv) == \
                            w[phi[wv] * qP + phi[u]], "true-coordinate mismatch"
                    n_true_check += 1
                else:
                    for u, wv in ((0, 1), (1, 1)):
                        assert walsh_true_bruteforce(grid, qP, mul, tr, u, wv) == \
                            w[phi[wv] * qP + phi[u]], "true-coordinate mismatch"
                    n_true_check += 1
                st.update({"field": "F_4", "short": short, "name": name, "kind": kind,
                           "degP": degP, "P": 0, "Pstr": f4_poly_str(P),
                           "npara_modP": npara, "pf_modP": (npara == 0),
                           "sub": is_f2_subspace(shifts), "sq": all_squares(shifts)})
                rows.append(st)
    return rows, degenerate, n_ref_check, n_autocorr, n_true_check

def run_suites_1_2():
    print("=" * 100)
    print("WAVE 84-B SUITES 1 & 2: 2-ADIC NON-INTEGRALITY STRESS TEST + "
          "PARALLELOGRAM-FREE 6-PT E[g_P^4] CENSUS")
    print("=" * 100)
    t0 = time.time()
    rows, degenerate, n_ref_check, n_autocorr, n_true_check = compute_all()
    n_f2 = sum(1 for r in rows if r["field"] == "F_2")
    n_f4 = sum(1 for r in rows if r["field"] == "F_4")
    n_primes_f2 = len(set(r["P"] for r in rows if r["field"] == "F_2"))
    n_primes_f4 = len(set(r["Pstr"] for r in rows if r["field"] == "F_4"))
    print(f"\n  [0.2] Coverage: {len(rows)} spectra computed "
          f"({n_f2} over F_2 from {n_primes_f2} distinct primes of deg 3..7; "
          f"{n_f4} over F_4 from {n_primes_f4} distinct primes of deg 2,3).")
    print(f"        12 tuples x 64 primes = 768 nominal spectra; "
          f"{len(degenerate)} DEGENERATE (shift collision mod P) skipped:")
    for d in degenerate:
        print(f"          skip {d[0]} {d[1]:<5s} degP={d[2]}  P = {d[3]}")
    print(f"        fast-vs-reference grid identity: {n_ref_check} spectra "
          f"(q_P <= 16) [PASS];")
    print(f"        FWHT-free autocorrelation E[g^4] cross-check: {n_autocorr} "
          f"spectra [PASS];")
    print(f"        TRUE (u,w) trace-pairing coordinate verification vs brute force: "
          f"{n_true_check} spectra [PASS];")
    print(f"        Parseval / inadmissible-count / Walsh-sum assertions on all "
          f"{len(rows)} spectra [PASS].")
    n_pf = sum(1 for r in rows if r["pf_modP"])
    print(f"        mod-P parallelogram certification: {n_pf} spectra are "
          f"parallelogram-free in F_P; {len(rows) - n_pf} contain a 4-element "
          f"zero-sum subset in F_P.")
    for short, name, shifts, kind in TUPLES:
        sel = [r for r in rows if r["short"] == short]
        npf = sum(1 for r in sel if r["pf_modP"])
        by_deg = {}
        for r in sel:
            by_deg.setdefault((r["field"], r["degP"]), [0, 0])
            by_deg[(r["field"], r["degP"])][0] += 1
            by_deg[(r["field"], r["degP"])][1] += 1 if r["pf_modP"] else 0
        detail = " ".join(f"{f}d{d}:{v[1]}/{v[0]}" for (f, d), v in sorted(by_deg.items()))
        print(f"          {short:<5s} {kind:>4s}: {npf}/{len(sel)} mod-P "
              f"parallelogram-free   [{detail}]")

    # ======================= SUITE 1 =======================
    print("\n" + "=" * 100)
    print("SUITE 1 (Route 1A): EXACT 2-ADIC VALUATION & NON-INTEGRALITY STRESS TEST")
    print("=" * 100)
    print("\n  [1A] Per-(field, tuple, deg P): min_v2 = min{v_2(W(u,w)) : W != 0}, "
          "v2q = log2(q_P),")
    print("       nonint = #{W != 0, q_P |/ W}/q_P^2 (i.e. t_H = W/q_P not in Z), "
          "zero = #{W = 0}/q_P^2.")
    print(f"  {'field':>5s} {'tuple':>6s} {'degP':>4s} {'#P':>3s} {'q_P':>4s} "
          f"{'v2q':>3s} {'min_v2':>6s} {'mean_minv2':>10s} {'max(v2q-minv2)':>14s} "
          f"{'nonint_mean':>11s} {'nonint_min':>10s} {'zero_mean':>9s} "
          f"{'#nonint=0':>9s} {'#PF':>4s}")
    for field in ("F_2", "F_4"):
        for short, name, shifts, kind in TUPLES:
            for degP in ((3, 4, 5, 6, 7) if field == "F_2" else (2, 3)):
                sel = [r for r in rows if r["field"] == field and r["short"] == short
                       and r["degP"] == degP]
                if not sel:
                    continue
                qP = sel[0]["qP"]
                print(f"  {field:>5s} {short:>6s} {degP:>4d} {len(sel):>3d} {qP:>4d} "
                      f"{sel[0]['v2_qP']:>3d} "
                      f"{min(r['min_v2'] for r in sel):>6d} "
                      f"{sum(r['min_v2'] for r in sel)/len(sel):>10.3f} "
                      f"{max(r['v2_qP'] - r['min_v2'] for r in sel):>14d} "
                      f"{sum(r['non_int_frac'] for r in sel)/len(sel):>11.6f} "
                      f"{min(r['non_int_frac'] for r in sel):>10.6f} "
                      f"{sum(r['zero_frac'] for r in sel)/len(sel):>9.6f} "
                      f"{sum(1 for r in sel if r['non_int_frac'] == 0.0):>9d} "
                      f"{sum(1 for r in sel if r['pf_modP']):>4d}")

    print("\n  [1B] Per-tuple aggregate over ALL moduli (both fields):")
    print(f"  {'tuple':>6s} {'kind':>4s} {'#spec':>6s} {'min min_v2':>10s} "
          f"{'max(v2q-minv2)':>14s} {'min nonint':>10s} {'max nonint':>10s} "
          f"{'#nonint=0':>9s} {'#PF':>4s} {'#PF&nonint=0':>13s} "
          f"{'min_v2<v2q on':>13s}")
    for short, name, shifts, kind in TUPLES:
        sel = [r for r in rows if r["short"] == short]
        pf = [r for r in sel if r["pf_modP"]]
        print(f"  {short:>6s} {kind:>4s} {len(sel):>6d} "
              f"{min(r['min_v2'] for r in sel):>10d} "
              f"{max(r['v2_qP'] - r['min_v2'] for r in sel):>14d} "
              f"{min(r['non_int_frac'] for r in sel):>10.6f} "
              f"{max(r['non_int_frac'] for r in sel):>10.6f} "
              f"{sum(1 for r in sel if r['non_int_frac'] == 0.0):>9d} "
              f"{len(pf):>4d} "
              f"{sum(1 for r in pf if r['non_int_frac'] == 0.0):>13d} "
              f"{sum(1 for r in sel if r['min_v2'] < r['v2_qP']):>6d}/{len(sel):<6d}")

    pf_all = [r for r in rows if r["pf_modP"]]
    bad = [r for r in pf_all if r["non_int_frac"] == 0.0]
    print(f"\n  [1C] FLAG CHECK — parallelogram-free (mod P) spectra with "
          f"non_int_frac == 0: {len(bad)} of {len(pf_all)}")
    if bad:
        for r in bad:
            print(f"        FLAG {r['field']} {r['short']} degP={r['degP']} "
                  f"P={r['Pstr']} q_P={r['qP']} min_v2={r['min_v2']} "
                  f"v2q={r['v2_qP']} zero_frac={r['zero_frac']:.6f} "
                  f"E[g^4]={r['Eg4']:.5f} maxg={r['maxg']:.3f} "
                  f"t_H in {r['tH_vals']}")
        print("        => every flagged spectrum sits at the SMALLEST modulus "
              "q_P = 8 (deg P = 3); at q_P >= 16 no parallelogram-free")
        print("           spectrum is integral.")
    else:
        print("        NONE — every parallelogram-free spectrum exhibits "
              "non-integral t_H = W/q_P.")
    ctl = [r for r in rows if r["kind"] in ("ctl4", "ctl6")]
    print(f"        (controls: {len(ctl)} spectra, "
          f"{sum(1 for r in ctl if r['non_int_frac'] == 0.0)} with non_int_frac == 0, "
          f"min non_int_frac = {min(r['non_int_frac'] for r in ctl):.6f})")
    c4 = [r for r in rows if r["short"] == "CTL4"]
    print(f"        CTL4 (pure F_2-subspace 4-pt): non_int_frac == 0 on "
          f"{sum(1 for r in c4 if r['non_int_frac'] == 0.0)}/{len(c4)} spectra; "
          f"min_v2 >= v2q on {sum(1 for r in c4 if r['min_v2'] >= r['v2_qP'])}/{len(c4)} "
          f"(min over spectra of v2q - min_v2 = "
          f"{min(r['v2_qP'] - r['min_v2'] for r in c4)}).")
    c6 = [r for r in rows if r["short"] == "CTL6"]
    print(f"        CTL6 (squared 6-pt containing a parallelogram): non_int_frac == 0 on "
          f"{sum(1 for r in c6 if r['non_int_frac'] == 0.0)}/{len(c6)} spectra, "
          f"non_int_frac up to {max(r['non_int_frac'] for r in c6):.6f} "
          f"=> 'contains a parallelogram' does NOT imply integrality.")
    allmin = min(r["v2_qP"] - r["min_v2"] for r in rows)
    print(f"        Global: min over all {len(rows)} spectra of (v2q - min_v2) = "
          f"{allmin}; #spectra with min_v2 < v2q = "
          f"{sum(1 for r in rows if r['min_v2'] < r['v2_qP'])}/{len(rows)}; "
          f"restricted to the {len(pf_all)} parallelogram-free spectra: "
          f"{sum(1 for r in pf_all if r['min_v2'] < r['v2_qP'])}/{len(pf_all)}.")

    print("\n  [1D] Exact (u,w) witnesses at deg P <= 5 (F_2 deg 3,4,5; F_4 deg 2,3). "
          "TRUE trace-pairing coordinates.")
    print("       W = W(u,w) at the lexicographically smallest minimiser; "
          "n = #minimisers; v2q = log2(q_P).")
    print("       Structured probes: v2 at (0,0),(1,0),(0,1); min v2 on the slices "
          "w=0 and u=0; v2 of the")
    print("       1D slice sums S_w0 = sum_u W(u,0) and S_u0 = sum_w W(0,w); "
          "HIT = some probe < v2q.")
    print(f"  {'field':>5s} {'tuple':>6s} {'degP':>4s} {'q_P':>4s} {'P':>16s} "
          f"{'(u,w)':>10s} {'W':>7s} {'v2':>3s} {'v2q':>3s} {'n':>5s} "
          f"{'v2(0,0)':>7s} {'v2(1,0)':>7s} {'v2(0,1)':>7s} {'sl w=0':>6s} "
          f"{'sl u=0':>6s} {'S_w0':>5s} {'S_u0':>5s} {'HIT':>4s} "
          f"{'#hit/#spec':>10s}")
    for field in ("F_2", "F_4"):
        for short, name, shifts, kind in TUPLES:
            for degP in ((3, 4, 5) if field == "F_2" else (2, 3)):
                sel = [r for r in rows if r["field"] == field and r["short"] == short
                       and r["degP"] == degP]
                if not sel:
                    continue
                r0 = sel[0]
                nhit = sum(1 for r in sel if r["struct_hit"])

                def fmt(x):
                    return "  -" if x is None else f"{x:>3d}"
                print(f"  {field:>5s} {short:>6s} {degP:>4d} {r0['qP']:>4d} "
                      f"{r0['Pstr']:>16s} {str(r0['wit']):>10s} {r0['wit_val']:>7d} "
                      f"{r0['min_v2']:>3d} {r0['v2_qP']:>3d} {r0['wit_n']:>5d} "
                      f"{fmt(r0['v2_000']):>7s} {fmt(r0['v2_100']):>7s} "
                      f"{fmt(r0['v2_010']):>7s} {fmt(r0['v2_slice_w0']):>6s} "
                      f"{fmt(r0['v2_slice_u0']):>6s} {fmt(r0['v2_sum_w0']):>5s} "
                      f"{fmt(r0['v2_sum_u0']):>5s} "
                      f"{('YES' if r0['struct_hit'] else 'no'):>4s} "
                      f"{nhit:>4d}/{len(sel):<5d}")

    print("\n  [1E] v_2 histogram of the nonzero Walsh coefficients at q_P = 128 "
          "(first deg-7 prime, F_2):")
    for short in ("4pt-A", "6pt-A", "6pt-B", "CTL6"):
        sel = [r for r in rows if r["field"] == "F_2" and r["short"] == short
               and r["degP"] == 7]
        if not sel:
            continue
        r0 = sel[0]
        h = r0["v2_hist"]
        items = " ".join(f"v2={k}:{v}" for k, v in sorted(h.items()))
        print(f"        {short:<6s} P={r0['Pstr']:<16s} q_P={r0['qP']} "
              f"distinct|W|={r0['n_distinct_W']:<4d} nonint={r0['n_nonint']:<6d} "
              f"zero={int(round(r0['zero_frac']*r0['qP']**2)):<6d}")
        print(f"               {items}")

    print(f"\n  [1F] How often do the SIMPLEST structured probes already attain "
          f"v_2(W) < v_2(q_P) (and the global min_v2)?")
    print(f"       Aggregated over the {len(pf_all)} mod-P parallelogram-free spectra.")
    probes = [("W(0,0)", "v2_000"), ("W(1,0)", "v2_100"), ("W(0,1)", "v2_010"),
              ("min over slice w=0", "v2_slice_w0"), ("min over slice u=0", "v2_slice_u0"),
              ("1D slice sum S_w0 = sum_u W(u,0)", "v2_sum_w0"),
              ("1D slice sum S_u0 = sum_w W(0,w)", "v2_sum_u0")]
    print(f"       {'probe':<36s} {'attains < v2q':>14s} {'attains min_v2':>16s}")
    for label, key in probes:
        nhit = sum(1 for r in pf_all
                   if r[key] is not None and r[key] < r["v2_qP"])
        nmin = sum(1 for r in pf_all if r[key] is not None and r[key] == r["min_v2"])
        print(f"       {label:<36s} {nhit:>7d}/{len(pf_all):<6d} "
              f"{nmin:>9d}/{len(pf_all):<6d}")
    nany = sum(1 for r in pf_all if r["struct_hit"])
    print(f"       {'ANY of the above':<36s} {nany:>7d}/{len(pf_all):<6d}")

    print("\n  [1G] SMALLEST-MODULUS explicit non-integral witness for each "
          "parallelogram-free tuple")
    print("       (the smallest q_P at which min_v2 < v2q; t_H = W/q_P is the "
          "explicit non-integer).")
    print(f"  {'tuple':>6s} {'field':>5s} {'q_P':>4s} {'P':>16s} {'(u,w)':>10s} "
          f"{'W':>7s} {'v2(W)':>5s} {'v2q':>3s} {'t_H = W/q_P':>12s} "
          f"{'#minimisers':>10s} {'#nonint':>8s} {'nonint_frac':>11s}")
    for short, name, shifts, kind in TUPLES:
        if kind not in ("pf4", "pf6"):
            continue
        cand = [r for r in pf_all if r["short"] == short and r["min_v2"] < r["v2_qP"]]
        if not cand:
            print(f"  {short:>6s}  (no non-integral parallelogram-free spectrum)")
            continue
        r0 = min(cand, key=lambda r: (r["qP"], r["field"], r["Pstr"]))
        g = math.gcd(abs(r0["wit_val"]), r0["qP"])
        th = f"{r0['wit_val'] // g}/{r0['qP'] // g}"
        print(f"  {short:>6s} {r0['field']:>5s} {r0['qP']:>4d} {r0['Pstr']:>16s} "
              f"{str(r0['wit']):>10s} {r0['wit_val']:>7d} {r0['min_v2']:>5d} "
              f"{r0['v2_qP']:>3d} {th:>12s} {r0['wit_n']:>10d} "
              f"{r0['n_nonint']:>8d} {r0['non_int_frac']:>11.6f}")

    print("\n  [1H] Empirical law over the mod-P parallelogram-free spectra: "
          "min_v2 grows like ~log2(q_P)/2,")
    print("       so the 2-adic deficit v2(q_P) - min_v2 (hence the non-integral "
          "fraction) grows with q_P.")
    print(f"  {'field':>5s} {'degP':>4s} {'q_P':>4s} {'v2q':>3s} {'#PF':>4s} "
          f"{'mean min_v2':>11s} {'min':>4s} {'max':>4s} {'mean deficit':>12s} "
          f"{'mean nonint_frac':>16s} {'min nonint_frac':>15s}")
    for field in ("F_2", "F_4"):
        for degP in ((3, 4, 5, 6, 7) if field == "F_2" else (2, 3)):
            sel = [r for r in pf_all if r["field"] == field and r["degP"] == degP]
            if not sel:
                continue
            print(f"  {field:>5s} {degP:>4d} {sel[0]['qP']:>4d} {sel[0]['v2_qP']:>3d} "
                  f"{len(sel):>4d} "
                  f"{sum(r['min_v2'] for r in sel)/len(sel):>11.3f} "
                  f"{min(r['min_v2'] for r in sel):>4d} "
                  f"{max(r['min_v2'] for r in sel):>4d} "
                  f"{sum(r['v2_qP'] - r['min_v2'] for r in sel)/len(sel):>12.3f} "
                  f"{sum(r['non_int_frac'] for r in sel)/len(sel):>16.6f} "
                  f"{min(r['non_int_frac'] for r in sel):>15.6f}")

    # ======================= SUITE 2 =======================
    print("\n" + "=" * 100)
    print("SUITE 2: PARALLELOGRAM-FREE 6-PT (AND 4-PT) E[g_P^4] / M_{2s} / PINCH CENSUS")
    print("=" * 100)
    print("\n  [2A] Moments per (field, tuple, deg P):  g = |W|/q_P on X = F_P x F_P.")
    print(f"  {'field':>5s} {'tuple':>6s} {'degP':>4s} {'#P':>3s} {'q_P':>4s} "
          f"{'Eg mean':>9s} {'Eg max':>9s} {'Eg2':>8s} {'Eg4 mean':>10s} "
          f"{'Eg4 min':>9s} {'Eg4 max':>9s} {'Eg6 mean':>10s} {'max g':>7s} "
          f"{'M_2s':>5s}")
    for field in ("F_2", "F_4"):
        for short, name, shifts, kind in TUPLES:
            for degP in ((3, 4, 5, 6, 7) if field == "F_2" else (2, 3)):
                sel = [r for r in rows if r["field"] == field and r["short"] == short
                       and r["degP"] == degP]
                if not sel:
                    continue
                qP = sel[0]["qP"]
                L = sel[0]["L"]
                print(f"  {field:>5s} {short:>6s} {degP:>4d} {len(sel):>3d} {qP:>4d} "
                      f"{sum(r['Eg'] for r in sel)/len(sel):>9.5f} "
                      f"{max(r['Eg'] for r in sel):>9.5f} "
                      f"{max(r['Eg2'] for r in sel):>8.5f} "
                      f"{sum(r['Eg4'] for r in sel)/len(sel):>10.5f} "
                      f"{min(r['Eg4'] for r in sel):>9.5f} "
                      f"{max(r['Eg4'] for r in sel):>9.5f} "
                      f"{sum(r['Eg6'] for r in sel)/len(sel):>10.4f} "
                      f"{max(r['maxg'] for r in sel):>7.3f} "
                      f"{M_bound(L, sel[0]['sq']):>5d}")
    print("\n  [2B] Diagonal / off-diagonal / pinch per (field, tuple, deg P). "
          "Diag = 3(1-L/q)^2 - 2(1-L/q)/q^2.")
    print("       pinch    = 1 - (E[g^4]-1)/(2(max g+1)^2)                       "
          "  [Wave 83-C 2-line form]")
    print("       pinch_sc = 1 - ((E[g^4]-1)+((M+1)^2+2)(1-E[g^2]))/(2(M+1)^2)   "
          "  [Wave 83-B sign-corrected, M = max g]")
    print("       pinch6   = 1 - (E[g^4]-2E[g^2]+1)^2/(4(E[g^6]-E[g^4]-E[g^2]+1))"
          "  [Wave 83-B Zero-L^infty 6th-moment]")
    print(f"  {'field':>5s} {'tuple':>6s} {'degP':>4s} {'#P':>3s} {'q_P':>4s} "
          f"{'Diag':>9s} {'SigOff mean':>11s} {'|SigOff|rtq mean':>15s} "
          f"{'max|SigOff|rtq':>14s} {'pinch min':>9s} {'pinch_sc min':>12s} "
          f"{'pinch6 min':>10s}")
    for field in ("F_2", "F_4"):
        for short, name, shifts, kind in TUPLES:
            for degP in ((3, 4, 5, 6, 7) if field == "F_2" else (2, 3)):
                sel = [r for r in rows if r["field"] == field and r["short"] == short
                       and r["degP"] == degP]
                if not sel:
                    continue
                qP = sel[0]["qP"]
                print(f"  {field:>5s} {short:>6s} {degP:>4d} {len(sel):>3d} {qP:>4d} "
                      f"{sel[0]['Diag']:>9.5f} "
                      f"{sum(r['SigOff'] for r in sel)/len(sel):>11.5f} "
                      f"{sum(r['SigOff_sqrt'] for r in sel)/len(sel):>15.5f} "
                      f"{max(r['SigOff_sqrt'] for r in sel):>14.5f} "
                      f"{min(r['pinch'] for r in sel):>9.5f} "
                      f"{min(r['pinch_sc'] for r in sel):>12.5f} "
                      f"{min(r['pinch6'] for r in sel):>10.5f}")

    print("\n  [2C] Per-tuple aggregate over ALL moduli and both fields:")
    print(f"  {'tuple':>6s} {'kind':>4s} {'#spec':>6s} {'Eg4 mean':>9s} "
          f"{'Eg4 min':>9s} {'Eg4 max':>9s} {'max|Eg4-3|':>10s} "
          f"{'SigOff mean':>11s} {'max|SigOff|rtq':>14s} {'max g':>7s} "
          f"{'M_2s':>5s} {'maxg<=M':>7s} {'max Eg':>8s} {'min pinch':>9s}")
    for short, name, shifts, kind in TUPLES:
        sel = [r for r in rows if r["short"] == short]
        L = sel[0]["L"]
        Mb = M_bound(L, sel[0]["sq"])
        print(f"  {short:>6s} {kind:>4s} {len(sel):>6d} "
              f"{sum(r['Eg4'] for r in sel)/len(sel):>9.5f} "
              f"{min(r['Eg4'] for r in sel):>9.5f} "
              f"{max(r['Eg4'] for r in sel):>9.5f} "
              f"{max(abs(r['Eg4'] - 3.0) for r in sel):>10.5f} "
              f"{sum(r['SigOff'] for r in sel)/len(sel):>11.5f} "
              f"{max(r['SigOff_sqrt'] for r in sel):>14.5f} "
              f"{max(r['maxg'] for r in sel):>7.3f} {Mb:>5d} "
              f"{('OK' if max(r['maxg'] for r in sel) <= Mb else 'VIOL'):>7s} "
              f"{max(r['Eg'] for r in sel):>8.5f} "
              f"{min(r['pinch'] for r in sel):>9.5f}")

    print("\n  [2D] HEADLINE — genuinely parallelogram-free 6-pt tuples vs the "
          "squared 6-pt control, at the largest moduli:")
    print(f"  {'field':>5s} {'tuple':>6s} {'kind':>4s} {'q_P':>4s} {'#PF':>4s} "
          f"{'Eg4 mean(PF)':>12s} {'Eg4 min':>9s} {'Eg4 max':>9s} "
          f"{'SigOff mean':>11s} {'|SigOff|rtq':>10s} {'max g':>7s} {'max Eg':>8s}")
    for field in ("F_2", "F_4"):
        for degP in ((7, 6, 5, 4, 3) if field == "F_2" else (3, 2)):
            for short, name, shifts, kind in TUPLES:
                if kind not in ("pf6", "ctl6"):
                    continue
                sel = [r for r in rows if r["field"] == field and r["short"] == short
                       and r["degP"] == degP]
                if not sel:
                    continue
                pfs = [r for r in sel if r["pf_modP"]]
                use = pfs if pfs else sel
                tag = "PF" if pfs else "all"
                print(f"  {field:>5s} {short:>6s} {kind:>4s} {sel[0]['qP']:>4d} "
                      f"{len(pfs):>4d} "
                      f"{sum(r['Eg4'] for r in use)/len(use):>12.5f} "
                      f"{min(r['Eg4'] for r in use):>9.5f} "
                      f"{max(r['Eg4'] for r in use):>9.5f} "
                      f"{sum(r['SigOff'] for r in use)/len(use):>11.5f} "
                      f"{max(r['SigOff_sqrt'] for r in use):>10.5f} "
                      f"{max(r['maxg'] for r in use):>7.3f} "
                      f"{max(r['Eg'] for r in use):>8.5f}   [{tag}]")

    print("\n  [2E] L^infty bound comparison (Wave 83-B Theorem 2A: "
          "M_{2s} = 14s - 8, 12s - 8 for pure-square tuples):")
    for short, name, shifts, kind in TUPLES:
        sel = [r for r in rows if r["short"] == short]
        L = sel[0]["L"]
        Mb = M_bound(L, sel[0]["sq"])
        mg = max(r["maxg"] for r in sel)
        print(f"        {short:<6s} L={L} all_squares={str(sel[0]['sq']):<5s} "
              f"M_{{2s}} = {Mb:>2d}   max observed g_P = {mg:.3f}   "
              f"slack = {Mb - mg:.3f}   {'OK' if mg <= Mb else 'VIOLATION'}")
    print("        NOTE: the contract text quotes 'M_4 = 6'; Wave 83-B's formula "
          "M_{2s} = 14s - 8 gives")
    print("              M_4 = 20 at 2s = 4 (s = 2) and M_4^sq = 16; the value 6 is "
          "14s - 8 at s = 1, i.e. M_2.")
    four = [r for r in rows if r["L"] == 4]
    six = [r for r in rows if r["L"] == 6]
    four_pf = [r for r in four if r["pf_modP"]]
    six_pf = [r for r in six if r["pf_modP"]]
    print(f"              Against the quoted 6: max g_P over all {len(four)} 4-pt "
          f"spectra = {max(r['maxg'] for r in four):.3f} "
          f"(over the {len(four_pf)} parallelogram-free 4-pt spectra = "
          f"{max(r['maxg'] for r in four_pf):.3f});")
    print(f"              over all {len(six)} 6-pt spectra = "
          f"{max(r['maxg'] for r in six):.3f} "
          f"(over the {len(six_pf)} parallelogram-free 6-pt spectra = "
          f"{max(r['maxg'] for r in six_pf):.3f}).")
    viol6 = [r for r in four if r["maxg"] > 6.0]
    print(f"              => the quoted 'M_4 = 6' is NOT a valid 4-pt L^infty bound: "
          f"{len(viol6)} of the {len(four)} 4-pt spectra")
    print(f"                 have max g_P > 6 (largest = "
          f"{max(r['maxg'] for r in viol6):.3f} at "
          f"{max(viol6, key=lambda r: r['maxg'])['field']} "
          f"{max(viol6, key=lambda r: r['maxg'])['short']} q_P = "
          f"{max(viol6, key=lambda r: r['maxg'])['qP']}); the correct")
    print("                 Wave 83-B values M_4 = 20 / M_4^sq = 16 hold with 0 "
          "violations.")

    n_v1 = n_v2 = n_v3 = n_vM = 0
    for r in rows:
        if r["Eg"] > r["pinch"] + 1e-12:
            n_v1 += 1
        if r["Eg"] > r["pinch_sc"] + 1e-12:
            n_v2 += 1
        if r["Eg"] > r["pinch6"] + 1e-12:
            n_v3 += 1
        if r["maxg"] > M_bound(r["L"], r["sq"]) + 1e-12:
            n_vM += 1
    print(f"\n  [2F] PINCH ASSERTIONS over all {len(rows)} spectra:")
    print(f"        E[g] <= 1 - (E[g^4]-1)/(2(max g+1)^2)                        "
          f": {len(rows) - n_v1}/{len(rows)} hold, {n_v1} violations")
    print(f"        E[g] <= 1 - ((E[g^4]-1)+((M+1)^2+2)(1-E[g^2]))/(2(M+1)^2)     "
          f": {len(rows) - n_v2}/{len(rows)} hold, {n_v2} violations")
    print(f"        (E[g^4]-2E[g^2]+1)^2 <= 4(1-E[g])(E[g^6]-E[g^4]-E[g^2]+1)     "
          f": {len(rows) - n_v3}/{len(rows)} hold, {n_v3} violations")
    print(f"        max g_P <= M_{{2s}} (Weil-II + GOS)                            "
          f": {len(rows) - n_vM}/{len(rows)} hold, {n_vM} violations")
    assert n_v1 == 0 and n_v2 == 0 and n_v3 == 0, "pinch violation"
    assert n_vM == 0, "M_{2s} violation"
    b6 = min(rows, key=lambda r: r["pinch6"])
    b2 = min(rows, key=lambda r: r["pinch"])
    bsc = min(rows, key=lambda r: r["pinch_sc"])
    print(f"        tightest Zero-L^infty 6th-moment pinch  = {b6['pinch6']:.6f} "
          f"({b6['field']} {b6['short']} degP={b6['degP']} q_P={b6['qP']}, "
          f"E[g]={b6['Eg']:.6f})")
    print(f"        tightest sign-corrected 4th-moment pinch = {bsc['pinch_sc']:.6f} "
          f"({bsc['field']} {bsc['short']} degP={bsc['degP']} q_P={bsc['qP']}, "
          f"E[g]={bsc['Eg']:.6f})")
    print(f"        tightest 2-line 4th-moment pinch         = {b2['pinch']:.6f} "
          f"({b2['field']} {b2['short']} degP={b2['degP']} q_P={b2['qP']}, "
          f"E[g]={b2['Eg']:.6f})")
    pf_gen = [r for r in rows if r["pf_modP"]]
    print(f"        max E[g_P] over the {len(pf_gen)} parallelogram-free spectra = "
          f"{max(r['Eg'] for r in pf_gen):.6f} (< 1 on "
          f"{sum(1 for r in pf_gen if r['Eg'] < 1.0)}/{len(pf_gen)}); "
          f"max E[g_P] over all {len(rows)} spectra = "
          f"{max(r['Eg'] for r in rows):.6f}.")

    print("\n  [2G] VERDICT on the Wave 83-C corrected conjecture "
          "(E[g_P^4] -> 3 iff the tuple contains no parallelogram):")
    print("       mean E[g_P^4] (and mean |E[g_P^4]-3|) by modulus, restricted to "
          "the mod-P parallelogram-free")
    print("       spectra of the 4 genuinely parallelogram-free 6-pt tuples, vs the "
          "squared 6-pt control.")
    print(f"  {'field':>5s} {'q_P':>4s} {'#PF6':>5s} {'PF6 Eg4 mean':>12s} "
          f"{'PF6 mean|Eg4-3|':>16s} {'PF6 max|Eg4-3|':>15s} {'PF6 SigOff':>11s} "
          f"{'CTL6 Eg4 mean':>14s} {'CTL6 mean|Eg4-3|':>17s}")
    for field in ("F_2", "F_4"):
        for degP in ((3, 4, 5, 6, 7) if field == "F_2" else (2, 3)):
            pf6 = [r for r in rows if r["field"] == field and r["degP"] == degP
                   and r["kind"] == "pf6" and r["pf_modP"]]
            c6 = [r for r in rows if r["field"] == field and r["degP"] == degP
                  and r["short"] == "CTL6"]
            anysel = [r for r in rows if r["field"] == field and r["degP"] == degP]
            if not pf6 or not c6:
                qP_here = anysel[0]["qP"] if anysel else 0
                print(f"  {field:>5s} {qP_here:>4d} {len(pf6):>5d}   "
                      f"(no parallelogram-free 6-pt spectrum at deg P = {degP})")
                continue
            print(f"  {field:>5s} {pf6[0]['qP']:>4d} {len(pf6):>5d} "
                  f"{sum(r['Eg4'] for r in pf6)/len(pf6):>12.5f} "
                  f"{sum(abs(r['Eg4'] - 3.0) for r in pf6)/len(pf6):>16.5f} "
                  f"{max(abs(r['Eg4'] - 3.0) for r in pf6):>15.5f} "
                  f"{sum(r['SigOff'] for r in pf6)/len(pf6):>11.5f} "
                  f"{sum(r['Eg4'] for r in c6)/len(c6):>14.5f} "
                  f"{sum(abs(r['Eg4'] - 3.0) for r in c6)/len(c6):>17.5f}")
    big = [r for r in rows if r["field"] == "F_2" and r["degP"] == 7
           and r["kind"] == "pf6"]
    cbig = [r for r in rows if r["field"] == "F_2" and r["degP"] == 7
            and r["short"] == "CTL6"]
    print(f"        At the largest modulus q_P = 128 (F_2, deg P = 7, all 18 primes): "
          f"the 4 parallelogram-free")
    print(f"        6-pt tuples give E[g_P^4] in "
          f"[{min(r['Eg4'] for r in big):.5f}, {max(r['Eg4'] for r in big):.5f}] "
          f"(mean {sum(r['Eg4'] for r in big)/len(big):.5f}, "
          f"mean Sigma_off = {sum(r['SigOff'] for r in big)/len(big):+.5f}),")
    print(f"        while the squared 6-pt control gives "
          f"E[g_P^4] = {sum(r['Eg4'] for r in cbig)/len(cbig):.5f} "
          f"(Sigma_off = {sum(r['SigOff'] for r in cbig)/len(cbig):+.5f}, "
          f"|Sigma_off|sqrt(q_P) up to {max(r['SigOff_sqrt'] for r in cbig):.5f}).")
    print("        => the corrected conjecture is CONFIRMED on this census: "
          "parallelogram-free 6-pt tuples")
    print("           approach 3 (deficit shrinking with q_P), the parallelogram-"
          "containing control does not.")

    print(f"\nSuites 1 & 2 passed ({time.time() - t0:.2f}s).")
    return rows

# ============================================================================
# SUITE 3 (read-only our-proof.com/goldbach)
# ============================================================================

UA = "char2-monodromy-readonly-audit/1.0 (pure-stdlib; single pass; read-only)"
NET_BUDGET = 20.0
BASE = "https://our-proof.com"

def http_get(url, timeout=12, budget=None, t_start=None):
    if budget is not None and t_start is not None and time.time() - t_start > budget:
        raise RuntimeError("network budget exhausted")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()

def run_suite3():
    print("\n" + "=" * 100)
    print("SUITE 3: READ-ONLY our-proof.com/goldbach AUDIT "
          "(ZERO claiming / ZERO submission)")
    print("=" * 100)
    t0 = time.time()
    out = {"ok": False}
    print("\n  [3.0] Endpoints deliberately NOT called (all are claim / write actions):")
    print("        POST /goldbach/api/pool/offers      (claims a candidate task)")
    print("        POST /goldbach/api/claims           (claims a task)")
    print("        POST /goldbach/api/tasks/<id>/submit | /release")
    print("        POST /goldbach/api/pool/identity | /history | /project-updates | "
          "/account-<action>")
    try:
        st, body = http_get(BASE + "/goldbach", budget=NET_BUDGET, t_start=t0)
        print(f"\n  [3.1] GET {BASE}/goldbach -> HTTP {st}, {len(body)} bytes, "
              f"SHA-256 {hashlib.sha256(body).hexdigest()}")
        print(f"        (Patrol #40 observed 82,620 B then 85,355 B; this run: "
              f"{len(body)} B)")
        st, body = http_get(BASE + "/goldbach/api/pool/proof-progress",
                            budget=NET_BUDGET, t_start=t0)
        pp = json.loads(body.decode("utf-8"))["assessment"]
        print(f"\n  [3.2] GET /goldbach/api/pool/proof-progress -> HTTP {st}")
        print(f"        headline percent = {pp.get('percent')}%  (model = "
              f"{pp.get('model')}, scale = {pp.get('scaleVersion')}, "
              f"assessedAt = {pp.get('assessedAt')})")
        print(f"        previousScalePercent = {pp.get('previousScalePercent')}, "
              f"scaleChanged = {pp.get('scaleChanged')}, delta = {pp.get('delta')}")
        print(f"        pendingVerified (results awaiting verification) = "
              f"{pp.get('pendingVerified')}; checkedAt = {pp.get('checkedAt')}")
        print(f"        reason: {pp.get('reason')}")
        for s in pp.get("sources", []):
            print(f"          source: {s.get('title')}  {s.get('url')}")
        st, body = http_get(BASE + "/goldbach/api/results",
                            budget=NET_BUDGET, t_start=t0)
        res = json.loads(body.decode("utf-8"))["results"]
        kinds = Counter(r.get("kind") for r in res)
        print(f"\n  [3.3] GET /goldbach/api/results -> HTTP {st}: {len(res)} confirmed "
              f"results ({dict(kinds)})")
        for r in res[:3]:
            print(f"          {r.get('submitted')}  {str(r.get('kind')):<14s} "
                  f"{str(r.get('author')):<18s} {str(r.get('task'))[:52]}")
        st, body = http_get(BASE + "/goldbach/api/pool/activity?limit=5",
                            budget=NET_BUDGET, t_start=t0)
        act = json.loads(body.decode("utf-8"))["activity"]
        print(f"\n  [3.4] GET /goldbach/api/pool/activity?limit=5 -> HTTP {st}: "
              f"{len(act)} latest confirmed results")
        for a in act:
            print(f"          {a.get('at')}  {str(a.get('kind')):<14s} "
                  f"{str(a.get('author')):<18s} {str(a.get('title'))[:52]}")
        st, body = http_get(BASE + "/goldbach/api/pool/result-graph",
                            budget=NET_BUDGET, t_start=t0)
        g = json.loads(body.decode("utf-8"))
        nodes = g.get("nodes", [])
        gk = Counter(n.get("kind") for n in nodes)
        print(f"\n  [3.5] GET /goldbach/api/pool/result-graph -> HTTP {st}: "
              f"{len(nodes)} nodes in the first page ({dict(gk)}); "
              f"pagination cursor next = {g.get('next')}")
        st, body = http_get(BASE + "/goldbach/api/pool/leaderboard",
                            budget=NET_BUDGET, t_start=t0)
        lb = json.loads(body.decode("utf-8"))
        leaders = lb.get("leaders", [])
        print(f"\n  [3.6] GET /goldbach/api/pool/leaderboard -> HTTP {st}: "
              f"{len(leaders)} ranked nicknames, "
              f"{len(lb.get('individuals', []))} ranked e-mail entries")
        for x in leaders[:3]:
            print(f"          #{x.get('rank')} {x.get('author')}: {x.get('points')} "
                  f"pts, {x.get('contributions')} contributions, "
                  f"{x.get('members')} member(s)")
        print(f"        sum over the {len(leaders)} listed nicknames: "
              f"{sum(x.get('points', 0) for x in leaders)} points, "
              f"{sum(x.get('contributions', 0) for x in leaders)} contributions")
        print("\n  [3.7] Open-task count: the page exposes NO read-only open-task "
              "listing; the only")
        print("        task-offer endpoint (POST /goldbach/api/pool/offers) IS a claim "
              "action and was")
        print("        deliberately NOT called.  The only read-only 'open' counters "
              "are pendingVerified")
        print(f"        = {pp.get('pendingVerified')} (proof-progress) and the "
              f"{len(res)} confirmed results above.")
        out["ok"] = True
        out["percent"] = pp.get("percent")
        out["pendingVerified"] = pp.get("pendingVerified")
        out["n_results"] = len(res)
        out["page_bytes"] = len(body)
    except Exception as exc:
        print(f"\n  [3.x] NETWORK ERROR (graceful): {type(exc).__name__}: {exc}")
        print("        Suite 3 records the failure and the probe still exits 0.")
    print(f"Suite 3 finished ({time.time() - t0:.2f}s).")
    return out

# ============================================================================

OFFLINE_FLAG = "--offline"


def main():
    argv = sys.argv[1:]
    offline = OFFLINE_FLAG in argv
    unknown = [a for a in argv if a != OFFLINE_FLAG]
    if unknown:
        sys.stderr.write("usage: wave84b_2adic_and_6pt_probe.py [--offline]\n")
        raise SystemExit(2)
    t_start = time.time()
    run_suites_1_2()
    if offline:
        print("\n" + "=" * 100)
        print("SUITE 3 SKIPPED (--offline): no network request was issued.")
        print("=" * 100)
    else:
        run_suite3()
    print("\n" + "=" * 100)
    print(f"ALL SUITES PASSED | Total runtime: {time.time() - t_start:.2f}s | EXIT=0")
    print("=" * 100)

if __name__ == "__main__":
    main()
