# Full-Space Characteristic-$2$ Chowla Cancellation for Generic Four-Point and Higher-Order Square-Shift Tuples

[![Part I · Main Repo: fq-char2-full-chowla-collapse](https://img.shields.io/badge/Part_I_%C2%B7_Main_Repo-fq--char2--full--chowla--collapse-1f6feb?style=for-the-badge&logo=github)](https://github.com/CappuChira/fq-char2-full-chowla-collapse)
[![Part II · Monodromy & 2-adic Spectrum (This Repo)](https://img.shields.io/badge/Part_II_%C2%B7_Monodromy_%26_2--adic_Spectrum-This_Repo-8957e5?style=for-the-badge&logo=github)](https://github.com/CappuChira/fq-char2-chowla-monodromy)
[![Part III · Companion: Exponential, Sub-Exp & Type II](https://img.shields.io/badge/Part_III_%C2%B7_Exponential_%26_Type_II-Companion_Repo-d29922?style=for-the-badge&logo=github)](https://github.com/429349613/fq-char2-superpoly-chowla)
[![Char-3 Sibling (F3 / F9) · fq-char3-chowla-legendre](https://img.shields.io/badge/Char--3_Sibling_(F3_%2F_F9)-fq--char3--chowla--legendre-2da44e?style=for-the-badge&logo=github)](https://github.com/CappuChira/fq-char3-chowla-legendre)

> [!IMPORTANT]
> **Three-Repository Characteristic-2 Chowla Program (Part I ↔ Part II & Part III)**
>
> **Which repository should I read?**
> - Looking for the **strongest fixed-shift global rates** (purely elementary, all orders $L \ge 1$, arbitrary mixed shifts, up to $O_{q,\mathbf{h}}((\log n)^2/n^2)$ over every $\mathbb{F}_{2^r}[T]$, Liouville $\lambda$-Chowla, and four applications)? Go to [**Part I: `fq-char2-full-chowla-collapse`**](https://github.com/CappuChira/fq-char2-full-chowla-collapse) (**135 `Part*.lean` modules, 1,487 `#print axioms` declarations**).
> - Looking for the **independent geometric monodromy route & fine local $2$-adic spectral theory** (universal compact-group Cartan coset fourth-moment gap $\tau_4(K,f) \ge 2$, exact higher-order $2$-adic Walsh calculus $\bmod 2^{m+k+1}$, closed-form base-$4$ carry automata, Deligne/Laumon + order-$3$ complex reflection monodromy, $2s=4,6,8$ spectral invariants $J_4, J_6$, and $\theta \in [2/3, 1)$ reversal-duality AP probes)? Stay in **Part II (this repo)** (**10 Lean 4.36 modules / 218 theorems** + 30+ Python probes).
> - Looking for **downstream super-polynomial / $\exp(-c\sqrt{n})$ / $q^{-\delta_k n}$ moving-shift bounds & quarter-band Type II sums** built atop Part I? See [**Part III: `fq-char2-superpoly-chowla`**](https://github.com/429349613/fq-char2-superpoly-chowla) ([Zenodo](https://doi.org/10.5281/zenodo.25012626), **301 modules, 314 `#print axioms` theorems**).
>
> | Repository | Role & Method | Unique Contributions | Lean 4.36 Scope |
> | :--- | :--- | :--- | :--- |
> | **Part I — [`fq-char2-full-chowla-collapse`](https://github.com/CappuChira/fq-char2-full-chowla-collapse) *(main repo)*** | Purely elementary Frobenius splitting + 3-step norm annihilation + $T$-duality (zero $\ell$-adic geometry) | Fibrewise $L^1$ bounds for fixed shifts: all-order arbitrary-shift $\mu$-Chowla over every $\mathbb{F}_{2^r}[T]$ (`Parts 1–28c`: $O_{q,\mathbf{h}}(n^{-1})$; extended via `Part29a–30c` to $O_{q,\mathbf{h}}((\log n)^2/n^2)$, prime-fibre $L^1$, uniform moving-shift Walsh/BDH & Gowers $U^s$ doubling), complete general-$L$ $\lambda$-Chowla, and four applications (short intervals, bounded-ANF Sarnak, progressions/BDH, and Gowers norms) | **135 `Part*.lean` modules, 1,487 `#print axioms` declarations** in `AxiomsCheck.lean` |
> | **Part II — [`fq-char2-chowla-monodromy`](https://github.com/CappuChira/fq-char2-chowla-monodromy) *(this repo)*** | Independent geometric monodromy & fine local $2$-adic spectral companion (branched from `v1.1.1`) | Independent theories **not in Part I**: universal compact-group Cartan coset fourth-moment gap $\tau_4(K,f) \ge 2$, exact higher-order $2$-adic Walsh calculus ($\bmod 2^{m+k+1}$), closed-form base-$4$ carry automata, Deligne/Laumon + order-$3$ complex reflection monodromy, $2s=4,6,8$ spectral invariants ($J_4, J_6$), and $\theta \in [2/3, 1)$ reversal-duality AP probes | **10 modules, 218 Lean 4.36 theorems** + 30+ Python probes |
> | **Part III — [`fq-char2-superpoly-chowla`](https://github.com/429349613/fq-char2-superpoly-chowla) *(downstream companion, [Zenodo](https://doi.org/10.5281/zenodo.25012626))*** | Downstream Lake extension built on Part I (`Char2Chowla`, pinned `14025b63`): $d$-axis decoupling, pairwise-witness variance, marked prime-bin schedules, and Frobenius-freezing bilinear Type II | Super-polynomial $\exp(-c(\ln n)(\ln\ln n))$, sub-exponential $\exp(-c\sqrt{n})$, and exponential $q^{-\delta_k n}$ moving-shift $\mu$/$\lambda$-Chowla & Walsh estimates over every $\mathbb{F}_{2^r}[T]$; quarter-band $B \le (1/4-\varepsilon)n$ complex-weight Type II and signed Möbius and Liouville averages over products of two irreducibles; shift-averaged balanced Type II; mod-$8$ binary shift-$1$ correlation congruence & $2$-adic density $3/\pi^2$; Frobenius rank--nullity & $K[T]/(P^2)$ obstructions | **301 modules, 314 `#print axioms` headline theorems** (`v0.4.0`) + 43 Python suites |
>
> ```mermaid
> flowchart LR
>     F["Frobenius Splitting: F = F0^2 + T F1^2 (Char 2 Foundation)"]
>     P1["Part I: fq-char2-full-chowla-collapse (Elementary Global Engine, 135 Lean Modules)"]
>     P2["Part II: fq-char2-chowla-monodromy (Monodromy & 2-Adic Local Spectrum, 218 Theorems)"]
>     P3["Part III: fq-char2-superpoly-chowla (Exponential, Sub-Exp & Type II, 301 Lean Modules)"]
>     F -->|"3-Step Annihilation + T-Duality (All Shifts, Exp 1 -> Exp 2)"| P1
>     F -->|"Cartan tau4 >= 2 + Base-4 Automaton + Order-3 Reflections"| P2
>     P1 <-->|"Pinned v1.1.1 Base & Independent Geometric Cross-Checks"| P2
>     P1 -->|"Lake Dependency (14025b63): d-Axis, q^(-delta n) & Quarter-Band Type II"| P3
> ```
>
> *Sibling odd-characteristic project:* [`fq-char3-chowla-legendre`](https://github.com/CappuChira/fq-char3-chowla-legendre) proves unconditional Legendre–Möbius cancellation over $\mathbb{F}_3[T]$ and $\mathbb{F}_9[T]$ (`597` Lean 4.36 theorems).

Independently runnable research package (citing two proof inputs — the elementary square-parallelogram theorem and Double-Frobenius localization lemma — from the pinned companion release [`fq-char2-full-chowla-collapse` `v1.1.1`](https://github.com/CappuChira/fq-char2-full-chowla-collapse/releases/tag/v1.1.1), Zenodo DOI [`10.5281/zenodo.24795303`](https://doi.org/10.5281/zenodo.24795303), concept DOI `10.5281/zenodo.24787714`) with an arXiv-ready `amsart` manuscript proving unconditional full-space Chowla cancellation over $\mathbb{F}_q[T]$ in characteristic $2$ for **generic actual square-shift tuples** $\prod_{j=1}^{2s}\mu(F + h_j^2)$ — including **every** pairwise distinct four-tuple of square shifts over $\mathbb{F}_2[T]$ — accompanied by a pure-standard-library Python verification suite and a Lean 4.36 repository. Specifically, the manuscript (`paper/main.tex`) proves the global geometric cancellation theorems (including Deligne's Weil II, Laumon's Fourier transform, and normal-surface specialization), the Lean 4.36 repository (`lean/`) formalizes the supporting algebraic, Cartan–Cauchy–Schwarz, Selberg–Markov, Riemann–Hurwitz, base-$4$ automaton, and moment-pinch lemmas (`0 sorry`, standard axioms), and the pure-Python suite (`python/`) performs exact finite-field spectral computations and empirical stress tests.

## Plain-Language Overview

Over a finite field $\mathbb{F}_q$ the polynomial Möbius function $\mu(F)$ is $+1$ on a squarefree polynomial with an even number of irreducible factors, $-1$ on one with an odd number, and $0$ when $F$ has a repeated factor. The **Chowla conjecture** predicts that the average of the shifted product $\prod_{j=1}^k \mu(F + H_j)$ over monic polynomials $F \in \mathbb{F}_q[T]$ of degree $n$ tends to $0$ as $n \to \infty$.

In odd characteristic, Sawin and Shusterman (2022) proved the fixed-$q$ $k$-point Chowla conjecture under the hypothesis $q > p^2 k^2 e^2$ (and the twin-prime conjecture for $q > 685{,}090\,p^2$) using $\ell$-adic cohomology, while characteristic $2$ had previously been proved only in the opposite large-$q$ limit (Carmon 2015). The earlier `v1.1.1` release of [`fq-char2-full-chowla-collapse`](https://github.com/CappuChira/fq-char2-full-chowla-collapse) turned characteristic $2$ into an engine and proved unconditional full-space cancellation by purely elementary methods for every shift of degree $\le 1$, every four-point square parallelogram, and every $2^d$-point square hypercube. At that `v1.1.1` stage, the elementary Double-Frobenius method stalled on **generic** square-shift tuples such as $(0,1,T^2,T^4)$ (shift parameters $(0,1,T,T^2)$): the local Walsh spectrum is then non-integral, so no polynomial root-count identity is available and elementary Cauchy–Schwarz stalled at $1$. *(Subsequent elementary passes in the Part I main repository — three-step Frobenius-norm annihilation and $T$-duality, `Parts 24–30c` — later closed all arbitrary shifts over every $\mathbb{F}_{2^r}[T]$ up to $O_{q,\mathbf{h}}((\log n)^2/n^2)$; this Part II companion repository develops an independent geometric monodromy proof and a fine $2$-adic local spectral calculus.)*

This repository closes the generic four-point square-shift problem unconditionally (for arbitrary shift parameters $h_j = h_{00,j}^2 + T h_{01,j}^2$, with $\boldsymbol{\beta} = (h_{01,j})$ possibly nonzero) and, under an explicit modulus-$3$ Kummer condition over $\overline{\mathbb{F}_q(T)}$, the generic fourth-power shift problem ($\boldsymbol{\beta} = 0$, $h_j^2 = h_{00,j}^4$) in every even order.

---

## Main Proved Theorems

Let $q = 2^r$ ($r \ge 1$, **including $q = 2$**), let $\mathcal{M}_n(\mathbb{F}_q)$ denote the monic polynomials of degree $n$ ($|\mathcal{M}_n(\mathbb{F}_q)| = q^n$), let $\mathbf{h} = (h_1,\dots,h_{2s}) \in \mathbb{F}_q[T]^{2s}$ be pairwise distinct shift parameters with actual square shifts $h_j^2$, and let $e_1(\mathbf{h})$, $J_4(\mathbf{h}) = e_2(\mathbf{h})^2 + e_1(\mathbf{h})e_3(\mathbf{h}) \in \mathbb{F}_q[T]$ be the elementary symmetric invariants of a four-tuple.

| Theorem | Scope (actual square shifts $F + h_j^2$) | Proved quantitative rate |
| --- | --- | --- |
| **Theorem 1.1(i)** | Full $\mathcal{M}_n(\mathbb{F}_q)$ four-point **square parallelogram** Chowla ($e_1(\mathbf{h}) = 0 \iff \sum h_j^2 = 0$), companion elementary theory | $\dfrac{1}{q^n}\Bigl|\sum_{F}\prod_{j=1}^4\mu(F+h_j^2)\Bigr| \ll_{q,\mathbf{h},\varepsilon} n^{-1/4+\varepsilon}$ |
| **Theorem 1.1(ii)** | Full $\mathcal{M}_n(\mathbb{F}_q)$ four-point square-shift Chowla for **every** non-parallelogram, non-equianharmonic four-tuple ($\boldsymbol{\beta}$ arbitrary); $J_4(\mathbf{h}) \ne 0$ is automatic when $r$ is odd | $\ll_{q,\mathbf{h},\varepsilon} n^{-\kappa_4+\varepsilon}$, **$\kappa_4 = 1/3528$** |
| **Theorem 1.1(ii), fourth powers** | Same, when every parameter $h_j = h_{00,j}^2$ is a square ($\boldsymbol{\beta} = 0$, so actual shifts $h_j^2 = h_{00,j}^4$ are fourth powers) | **$\kappa_4^{\mathrm{sq}} = 1/2312$** |
| **Theorem 1.2** | Universal Cartan–coset fourth-moment gap for **any** infinite compact irreducible $K \subset U(N)$ and any normalizing $f$ with real traces | **$\tau_4(K,f) \ge 2$**, sharp at $\mathrm{SU}(2)$ and at the odd coset $O(4)\setminus SO(4)$ |
| **Theorem 1.3** | Full $\mathcal{M}_n(\mathbb{F}_q)$ $2s$-point **fourth-power shift** ($\boldsymbol{\beta} = 0$) Chowla, all $2s \ge 4$, under modulus-$3$ Kummer translation-freeness over $\overline{\mathbb{F}_q(T)}$ (unnecessary for non-parallelogram $2s = 4$) | $\ll_{q,\mathbf{h},s,\varepsilon} n^{-\kappa_{2s}^{\mathrm{sq}}+\varepsilon}$, **$\kappa_{2s}^{\mathrm{sq}} = \dfrac{1}{8(12s-7)^2}$** |
| **Theorem 1.4** | Full $\mathcal{M}_n(\mathbb{F}_q)$ $2s$-point **general square-shift** ($\boldsymbol{\beta} \neq 0$) Chowla, $2s \ge 6$, given one good-reduction witness prime with special-fiber compatibility (infinite monodromy for $\ge 2/3$ of $D$) | $\ll_{q,\mathbf{h},s,\varepsilon} n^{-\kappa_{2s}+\varepsilon}$, **$\kappa_{2s} = \dfrac{\rho(\mathbf{h})}{12(14s-7)^2}$** |
| **Corollary 1.5** | All even Rademacher moments and antipodal sign-pattern equidistribution on $\mathcal{M}_n^{\mathrm{adm}}(\mathbb{F}_q;\mathbf{h}^2)$ under local admissibility $\nu_{\mathbf{h}^2}(P) < |P|$ | $\mathbb{E}[S_L^{2k}] = \mathbb{E}[(\sum\varepsilon_j)^{2k}] + O(n^{-\kappa+\varepsilon})$; antipodal density $2^{-(L-1)}$; $\ge 2^{L-1}$ distinct patterns (at least one per pair has upper density $\ge 2^{-L}$) |

> **Ongoing post-`v1.0.0` research note (`paper/main.tex` remains at the pinned `v1.0.0` baseline above pending manuscript revision):** Recent exact computational & Lean 4.36 developments (`Wave 100-A/B`, `Wave 101-A/B`, `Wave 102-A/B`, `Wave 103-A/B`, `Wave 104-A/B`, `Wave 105-B`, `Wave 106-B`, `Wave 107-B`, `Wave 108-C`, `Wave 109-C`, `Wave 110-C`, `Wave 111-B`, `Wave 111-C`, `Wave 112-B`, `Wave 113-B`, formalized in `Part7HigherWalshAndSharpBounds.lean`, `Part8EquianharmonicAndSixPointAutomaton.lean`, `Part9RowMomentsAndSixPointSymmetry.lean`, and `Part10LevelM2AndSixPointStrata.lean`, and cross-checked in `python/wave100a_*`, `wave100b_*`, `wave101b_*`, `wave102b_*`, `wave103b_*`, `wave104b_*`, `wave105b_*`, `wave106b_*`, `wave107b_*`, `wave108c_*`, `wave109c_*`, `wave110c_*`, `wave111b_*`, `wave111c_*`, `wave112b_*`, `wave113b_*`) establish:
> - **Sharpened char-$2$ $L^\infty$ / Swan bounds and unconditional exponents (Proposition 1.1 & `Part7` + `Wave 108-C`–`113-B` Full-Modulus Parseval, $e_1 = 0$ / $e_1 = e_3 = 0$ / $4$-Block Packing Swan, Odd-Degree $\mathcal{M}_{2m+1}$ $3$-Pt, $\mathrm{PGL}_2(\mathbb{F}_2)$ Mixed-Shift Bypass, Direct $\mathbb{F}_2[T]$ `r = 5, 6, 7` Monodromy, AP Level Beyond BV `1/2`, & Super-Compressed Carry Automata)**: using $Q' = R^2$ ($\deg R \le s-1 \implies z \le s-1$) and exact Airy Swan reductions ($\mathrm{Swan}_{x_0} \le m_{x_0}/2$ for $\boldsymbol{\beta}=0$, $\le 2m_{x_0}-3$ for $\boldsymbol{\beta}\ne 0$), $M_{2s}^{\mathrm{sq}} = 7s - 3$ (`16 -> 11` at $s=2$) and $M_{2s} = 8s - 4$ (`20 -> 12`), sharpening the unconditional exponents first to $\kappa_4 = 1/1352$, $\kappa_4^{\mathrm{sq}} = 1/1152$, $\kappa_{2s}^{\mathrm{sq}} = 1/(8(7s-2)^2)$, and $\kappa_{2s} = \rho/(12(8s-3)^2)$ (`Part7`), and via **Full-Modulus Parseval (`N_mod = D_1 H`) + $\eta \to 0$ pinching** (`Wave 108-C`, $4\times$ boost) to **$\kappa_4 = 1/338$**, **$\kappa_4^{\mathrm{sq}} = 1/288$**, **$\kappa_{2s}^{\mathrm{sq}} = 1/(2(7s-2)^2)$**, and **$\kappa_{2s} = \rho/(3(8s-3)^2)$**; `Wave 110-C` proves **$M_{2s}^{e_1=0,\mathrm{sq}} = 7s - 6$** (**$\kappa_6^{\mathrm{2orb,sq}} = 1/512$**, **$\kappa_8^{e_1=0,\mathrm{sq}} = 1/1058$**), derives a 5-line $1$-pt Walsh law $\mathbb{E}[g_P] = \frac{2}{3}(1-q_P^{-2}) < \frac{2}{3}$, and proves **unconditional full-space $\mathcal{M}_{2m}(\mathbb{F}_2[T])$ $3$-point square Chowla** ($\kappa_3^{\mathrm{sq}} = \mathbf{1/200}$, $\kappa_3 = \mathbf{1/242}$). `Wave 111-B` extends parity-free CRT to **all odd degrees $\mathcal{M}_{2m+1}(\mathbb{F}_{2^r}[T])$** ($k = 0$, $\mathrm{Res}_\infty = (-1)^{1+r\binom{m+1}{2}}$, zero Walsh dependence, unconditionally yielding **$\kappa_3^{\mathrm{sq}} = 1/200$, $\kappa_3 = 1/242$ on $\mathcal{M}_{2m+1}(\mathbb{F}_2[T])$**), proves odd-order $M_{2s+1}(\lambda) = 8s+2$ is partition-invariant while $4$-block packing $[4^q]$ minimizes pure-square $M_{2s+1}^{\min,\mathrm{sq}} = \lfloor(11s+5)/2\rfloor$ ($M_5^{e_2=0}=13$, refuting naive odd $e_1=0$), and documents exact $\mathbb{F}_4$ ($J_3=0$) & $\mathbb{F}_8$ ($K_3=0$, $56/56$ $5$-pt vanishing) Route 1A boundaries. `Wave 111-C` removes `Real.log` via $(x^2-1)^2 \le (M+1)^2(x-1)^2$, proves $e_1=e_3=0$ lowers $M_6^{\mathrm{sq}}$ to `13` (**$\kappa_6^{e_1=e_3=0,\mathrm{sq}} = 1/392$**; $M_8^{e_1=e_3=e_5=0}=19 \implies 1/800$), compresses the $\beta = 0$ and general $\beta \neq 0$ `2/3`-slope carry automata (`960 -> 160 -> 7` nonzero states / `88` critical edges; `5985/738/2.40M -> 561` core / `47` nonzero states / `2,190` critical edges), proves **$\mathrm{PGL}_2(\mathbb{F}_2)$ full-space mixed-shift collapse** for $h = T, T+1, T^2+T$ ($\kappa = \mathbf{4/9}$) and $3$-pt $(0, T, T^3)$ ($\kappa_3 = \mathbf{1/242}$) with birational classification, and proves an elementary zero-geometry formal-group Stepanov Hasse bound over $\mathbb{F}_{3^d}$. `Wave 112-B` proves local-prime zero-block reduction vs active-block Marchenko–Pastur bulk for $T^3+1$ & `(0, 1, T)` (while measuring $2^{m/4}$ cross-$F_1$ dispersion saving in dim $3m/2$), proves **unconditional $\rho = 1$ & $\kappa_5^{\mathrm{sq}} = 1/392$** for $Q = x^5 + c$ over $\mathbb{F}_{16}[T]$ and **$\kappa_7^{[6],\mathrm{sq}} = 1/800$** for $Q = x^7 + c$ over $\mathbb{F}_8[T]$ (closing Wave 111-B Refutation 3; $\{M_3, M_5\}$ closes `739/739` primes on $\mathbb{F}_2[T]$ through `d=12`), and proves the exact **$2\lceil 2m/3 \rceil$** even $2$-adic lift for $J_3 = 0, \beta = 0$ for ALL $m \ge 1$ via a 3-nonzero-state potential with zero `rc = 1` edges $T_0 \to S_0$ (`q_P` checked through $2^{20}$). `Wave 113-B` proves **direct $\mathbb{F}_2[T]$ unconditional $\rho = 1$ & $\kappa_6^{e_1=e_3=0,\mathrm{sq}} = \mathbf{1/392}$** (`NO` field extension needed, since $\mathrm{supp}(Q) \subset \{0,1,2,4,6\}$ collapses Route 1A to $\Delta_{\mathrm{R1A}} = e_4 + e_2^2$ whose primes all have $\deg \le 4$; `739/739` for $d=5..12$ + `3/3` at $d=4$ via $\{M_3, M_5\}$!), maps 4-pt Weyl off-diagonal bulk ($\mathrm{Off}_4 / \mathrm{Off}_{\mathrm{MP}} = 0.950\times, 1.030\times$ at `n=14`; exact `T(T+1) nmid delta` extinction + unique shifted `(1, T)` involution), and proves zero-$\mathrm{Res}_\infty$ 4th-power short intervals $I(A_{\mathrm{top}}^4; L)$ for ALL $L \le n/3$ (`4/9, 1/200, 1/392`) plus reversal-duality APs $F \equiv A_0^4 \pmod{T^{d_Q}}$ at every **$\theta \in [2/3, 1)$ strictly beyond Bombieri–Vinogradov $\theta = 1/2$**. `Wave 108-C`–`110-C` prove for ALL $m \ge 1$ and ALL $\beta_j \in E$ (`EQ-A..D`) that **`v_2(Delta_V W) >= ceil((4m+2k)/3)`**, **`v_2(W-z) >= ceil(4m/3)`**, and **`min_w v_2(Delta J'_tot) >= ceil(4m/3) - 2`**; `Wave 109-C` also proves `Z/8Z` trace-law co-degree bound `<= 2k-1`, `O(2^{-k/48})` coset/short-interval 3-pt Chowla saving, and `r=0` skewed `(G,H)`-box Coulter mixed-shift collapse.
> - **Exact higher-order $2$-adic Walsh calculus, cubic-Gauss three-layer law, `deg_u = min(2m, f(3 lev - m))` invariance, & equianharmonic closure (`Part7`–`Part10` & `Wave 102-B`–`107-B`)**: $k$-fold Walsh differences satisfy $\Delta_{u_1}\dots\Delta_{u_k} W(u_0,w) \equiv 2^{m+k} G_k(u_1,\dots,u_k) \pmod{2^{m+k+1}}$ for all $k \ge 0$ (`8,790,816` exact checks, `0` mismatches); `Part8`–`Part10` formalize $\mathbb{F}_4$-hyperplane cube support, Theorem W0, Theorem E closure, row second moments, `W(u,w) = W(0,w) - 2^{m+1} T_w(u)`, `bit_{m+1}`, moment-obstruction integral witnesses, `noncube_indicator_eq_chi_sum`, level-`(m+2)` bit/affine formulas (`walsh_level_m2_bit`, `walsh_level_m2_affine`), polar form $B(u,v) = G_2(u,v)$ collapse (`polar_form_eq_G2_vanishes_of_deg_lt`), and the exact $|E|/2$ non-integral density lower bound (`nonintegral_density_lower_bound`). Wave 105-B–107-B prove the exact cubic-Gauss-sum decomposition $\Theta(w,c) = 1 - K(c) + 4J(w,c)$ giving **`W = 2^m N_nc + 2^{m+1} C + z`** (`404,592` checks), prove `bit_1(N_nc) = bit_0(C)` ($m \ge 4$, `200,448` checks) is equivalent to $w$-independence of $J_{\mathrm{tot}}'(u,w) \bmod 2^m$ with exact sharp valuation **`min_w v_2(Jtot'(u,w) - Jtot'(u,0)) = m` ($m \ge 4$)**; complete `m = 8` (`q_P = 65,536`, `EQ-A/S/C`) proving `#c_1 = #c_2 = #{L'_w!=0} = #{L''_w!=0} = 0` and proving **`bit_{m+4} W` is exact quadratic at $m=7, 8$** (`0 / 245,760` quadratic failures), with exact staircase scaling **`deg_u(bit_{m+lev} W(.,w)) = min(2m, f(3 lev - m))`** across `6,976` ANF checks (`f(0..10) = 0,0,1,1,2,2,3,4,4,>=6,8`).
> - **$2s = 6$ carry automaton, `rank B_Q != 0 => k_min <= 2`, universal `w_min(m) = ceil(m/2)`, & `2s = 8` `k_min = 1` (`Part8`–`Part10` & `Wave 102-B`–`107-B`)**: `Part8`–`Part10` formalize `h_3 = e_1 e_5^2 + e_3 J_6`, path counts (`6*4^{m-1}-2`), `chi3_eq_one_iff_isCube`, `X_nc(D) = 0 <=> S_1 = \chi_3(D) S_2`, $\mathbb{F}_4^\times$-symmetry, $J_6$ shift identities, and two-orbit power-sum / $3 \nmid m$ vanishing theorems. Wave 104-B–107-B find `341 + 186` explicit parallelogram-free `J_6 = 0` witnesses over $\mathbb{F}_{32}$, verify `k_min(D) < m` on `36/36` (`m=5`) and `12/12` (`m=3`) spectra (no new obstruction), prove **`rank B_Q = rank(M'_{2^k+2^j} mod 2)` and `rank B_Q != 0 => k_min <= 2`** (`324` spectra), **prove `w_min(m) = ceil(m/2)` for all $m \ge 1$** via the exact $(t, \kappa)$ base-$4$ min-plus carry automaton (subset-construction DP up to `m=24`, $|res2| = 3^m - 2^m$), and show on symmetric $2s = 8$ `e_1 = 0` tuples ($m = 3..5$) that `|supp|` covers nearly all of $\mathbb{Z}/(4^m-1)$ with **`k_min = 1`** (so `ceil(m/2)` is specific to $2s = 6$ two-orbit).
> - **$\tau_4 = 2$ sharpness refinement (`Wave 100-B`)**: connected $K = \mathrm{SU}(2)^r$ on $(\mathbb{C}^2)^{\otimes r}$ with the cyclic outer tensor-slot permutation $f$ gives $\tau_4 = 2$ for arbitrarily large $N = 2^r$ (`Part7.tensor_cycle_fixed_words_card_two`), refuting any "$m = 1 \implies \tau_4 \ge 3$" strengthening without excluding outer automorphisms.

---

## The Three New Ingredients

1. **Exact $2$-adic calculus and a base-$4$ digit automaton (Route 1A).** Exact valuations of the characteristic-$2$ cubic sum $S_3(a,b) = \sum_y \psi(ay^3+by)$ give exact Walsh congruences modulo $2^{m+1}$ and $2^{m+2}$. A closed-form base-$4$ digit automaton then evaluates the three decisive sums $S_0, S_1, S_2$ exactly, with $S_0 \neq 0$, $S_1 \neq 0$ and $S_2 = 0$, producing a non-integral Frobenius trace for **all** $D \in E^\times$. Passing to an even absolute degree constant extension with $|E'| > 2(D(2)+12)$ removes every small-modulus exception and yields prime density $\rho = 1$, turning the preliminary exponent $1/63504$ into $1/3528$.
2. **Normal-surface specialization and order-$3$ complex reflection theory (Route 1B).** The specialization to $w = 0$ is carried out through the normalization of a normal surface and proper base change, with no finite-étale section or lissity hypothesis (even when generic ranks match at $11 = 11$). Imprimitivity is excluded via order-$3$ block-permutation rigidity at $u = 0$ and a direct Riemann–Hurwitz computation ($2g - 2 = -2|G| + (|G|/e)d_\infty$ with $d_\infty \le 2e - 1 - t$), and the Shephard–Todd classification of primitive groups generated by order-$3$ reflections ($G_4, G_5, G_{20}, G_{25}, G_{32}$, excluding higher-order groups such as $G_{16}$) rules out all ranks $r \ge 5$. The modulus-$3$ Kummer condition over $\overline{\mathbb{F}_q(T)}$ specializes outside finitely many primes by Chevalley's theorem and cannot be weakened to pole translation-freeness (explicit degree-$14$ counterexample over $\mathbb{F}_4$).
3. **A universal Cartan–coset fourth-moment gap.** For any infinite compact irreducible $K \subset U(N)$, Clifford theory plus strict convexity of the maximal-norm weight sphere isolates a unique Cartan component in each $W_i^{\otimes 2}$, and a Cauchy–Schwarz inequality on the arithmetic coset gives $\mathbb{E}_g\sum_i a_i(g)^2 \ge 1$ on top of the constant projection. No classification of $K^\circ$ and no large-$q$ hypothesis is needed.

The global assembly in Section 6 writes out the complete Double-Frobenius $L^1$-Plancherel mechanism, Rankin smooth-divisor tails, and the **uniform unweighted per-class Selberg upper-bound sieve** $S(N; D_1, c, y) \le q^{N-a}/G_{D_1}(B)$ on $D_2 \bmod D_1$ with $B = \lfloor(N-a)/2\rfloor \ge 2y$, factoring the class-constant local $L^1$ weights outside the per-class bound before summing over unit classes. This preserves every exponent identically.

---

## Honest Scope Boundaries

* **Actual square shifts only.** All global correlations in Theorems 1.1, 1.3, 1.4 and Corollary 1.5 concern actual square shifts $F + h_j^2$ (allowing arbitrary parameters $h_j = h_{00,j}^2 + T h_{01,j}^2$ with $\boldsymbol{\beta} \neq 0$), so that $(F + h_j^2)' = F_1^2$ is shared across all $2s$ factors. Nonsquare mixed actual shifts $F + h_j$ (where $(F+h_j)' = (F_1+h_{01,j})^2 \neq F_1^2$) break the shared-$F_1$ factorization and remain outside the scope of this paper.
* **Local admissibility and antipodal pairs in Corollary 1.5.** For un-squared shifts, local admissibility mod $P^2$ is strictly necessary (over $\mathbb{F}_2[T]$, $(0,1,T,T+1+T^2)$ exhausts all four residues mod $T^2$, forcing $\mathcal{M}_n^{\mathrm{adm}} = \varnothing$). Even-order correlations determine only the antipodal-pair sums $d_{\boldsymbol{\varepsilon}}(n) + d_{-\boldsymbol{\varepsilon}}(n) \to 2^{-(L-1)}$, yielding at least $2^{L-1}$ distinct patterns and upper density $\ge 2^{-L}$ for at least one representative per pair, not positivity of every individual sign pattern.
* **The modulus-$3$ Kummer condition is not cosmetic.** Remark 1.5 (`rem:C1-counterexample`) exhibits an explicit degree-$14$ polynomial over $\mathbb{F}_4$ whose root set is translation-free over the algebraic closure but whose logarithmic derivative admits a nontrivial order-$2$ Artin–Schreier self-twist. For non-parallelogram four-point fourth-power tuples ($e_1 \neq 0$) the condition is unnecessary because $r_A^{\mathrm{mid}} = 5$ has no power-of-$2$ divisor $> 1$ (while parallelograms have $r_A^{\mathrm{mid}} = 4$ and are already proved by Theorem 1.1(i)).
* **The witness criterion of Theorem 1.4 requires special-fiber compatibility.** Good reduction of the smooth projective curve model, an unramified étale $2$-torsion $\chi_3$-eigenspace that commutes with specialization to the special fiber, and finite étale boundary data for all reduced deleted unramified fibers (including infinity when $3 \mid m_\infty$) must be verified. The congruence guarantees infinite monodromy for at least $2/3$ of $D \in E_P^\times$ (leaving $1/3$ undecided). The $33/42$ census curves are empirical only.
* **The computational census is empirical.** The finite-field numerical evidence toward $\mathbb{E}[g_P^4] \approx 3$ for parallelogram-free six-point tuples and $\min v_2 \approx \tfrac12\log_2 q_P$ comes from $584$ parallelogram-free spectra; it is empirical evidence, not a proved asymptotic.
* **The Lean formalization does not formalize the geometry.** It covers the supporting algebraic identities, the Cartan Cauchy–Schwarz inequality, the Selberg–Markov truncation, the Riemann–Hurwitz inequality, the fourth- and sixth-moment pinches, the base-$4$ automaton and the exponent arithmetic. Deligne's Weil II, Laumon's Fourier transform, the normal-surface specialization and the global Chowla theorem are carried by the proofs in the text.

---

## Empirical Verification Census

All local spectra are computed exactly in pure standard-library Python:

* **$758$ exact spectra**: $452$ over $\mathbb{F}_2[T]$ using all $38$ monic irreducibles of degrees $3$–$7$, and $306$ over $\mathbb{F}_4[T]$ using all $26$ monic irreducibles of degrees $2$ and $3$. Ten degenerate spectra (shift collision modulo $P$) are reported, not discarded.
* **Route 1A stress test**: $580$ of the $584$ parallelogram-free spectra satisfy $\min v_2(W) < v_2(q_P)$; all four exceptions sit at $q_P = 8$ and become non-integral upon passing to $\mathbb{F}_{64}$ ($m' = 3$, giving $3{,}088$ non-integral frequencies for the two mixed-parameter samples and $3{,}152$ for the two square-parameter samples with their actual $\boldsymbol{\beta}$-vectors).
* **Base-$4$ automaton**: $126/126$ exact matches over $\mathbb{F}_2[T]$ and $52/52$ over $\mathbb{F}_4[T]$, with $125$ audits of $100\%$ $D$-coset coverage; $5{,}320$ exhaustive cubic-sum checks and $38{,}016$ exact $2$-adic Walsh congruence points, with zero mismatches.
* **Fourth moments (empirical evidence)**: for parallelogram-free six-point tuples, the observed mean deficit $|\mathbb{E}[g_P^4] - 3|$ falls from $1.848$ to $0.975$ to $0.484$ to $0.267$ at $q_P = 16, 32, 64, 128$, while the squared control containing a parallelogram stays at $5.38688$.
* **Uniform bounds**: $M_{2s} = 14s-8$ and $M_{2s}^{\mathrm{sq}} = 12s-8$ hold on all $758$ spectra with zero violations; all three pinch inequalities hold on all $758$ spectra.
* **Tangent-line heuristic refuted**: over $\mathbb{F}_{16} = \mathbb{F}_2[z]/(z^4+z+1)$ with $\boldsymbol{\eta} = (0,1,2,6)$, $\boldsymbol{\beta} = 0$, $D = 4$, one has $W(0,w) \in \{0,16\}$ for every $w$ while $W(4,0) = 24$, so the minimum valuation on the line $u = 0$ is $4$ while the plane minimum is $3$.

---

## Verified Lean 4.36 Theorems

All **$218$** supporting headline theorems (`17` + `15` + `33` + `25` + `39` + `26` + `28` + `13` + `10` + `12`, expanding the pinned Zenodo `v1.0.0` `65`-theorem snapshot) across the ten modules (`Part1FourthMomentPinch`, `Part2MonodromyGap`, `Part3UpgradesAndSieve`, `Part4PolySieveAndWitnesses`, `Part5FiniteFieldCubicAndJ4`, `Part6Base4AutomatonAndGlobalAssembly`, `Part7HigherWalshAndSharpBounds`, `Part8EquianharmonicAndSixPointAutomaton`, `Part9RowMomentsAndSixPointSymmetry`, `Part10LevelM2AndSixPointStrata`, audited in `AxiomsCheck`) compile with **zero errors, zero incomplete proofs (`0 sorry`) and no custom axioms** under `leanprover/lean4:v4.36.0` + Mathlib (`204` use `[propext, Classical.choice, Quot.sound]`, `8` use `[propext, Quot.sound]`, `4` use `[propext]`, and `2` use no axioms at all).

| Module | Theorems | Content |
| --- | --- | --- |
| `Char2Monodromy/Part1FourthMomentPinch` | $17$ | Fourth-moment $L^1$ pinch (exact, rational and integer forms), sharp parametric Chebyshev quartic, zero-$L^\infty$ sixth-moment pinch (under $\mathbb{E}[g^2] \le 1$), characteristic-$2$ three-diagonal-plane identity, $\mathrm{PGL}_2(\mathbb{F}_2)$ fixation of $X^2+XY+Y^2$, characteristic-$2$ affine impossibility, Möbius obstruction, exact Parseval hole-perturbation bound, pinch-exponent positivity |
| `Char2Monodromy/Part2MonodromyGap` | $15$ | Walsh integrality divisibility, $2$-adic valuation drop, base-$4$ automaton uniqueness, $J_4$ translation invariance and cube-root implication, $\tau_4 = 1 \iff \pm 1$, double-weight sphere uniqueness, Cartan fiber fourth moment, universal Cartan coset gap, $d_4 = 3$ dimension separation, $A_4 \triangleleft S_4$ trap, assembled fourth/sixth pinches, exponent positivity |
| `Char2Monodromy/Part3UpgradesAndSieve` | $33$ | Finite and block Cauchy–Schwarz, weighted block average, **$\tau_4 \ge 2$** and its $\mathrm{SU}(2)$ sharpness, **$\kappa_4 = 1/3528$**, **$\kappa_4^{\mathrm{sq}} = 1/2312$**, unweighted per-class Selberg–Markov truncation bound ($48 \le 48$) and coset-averaged weight bound, normalized sixth-moment pinch under $\mathbb{E}[g^2] \le 1$ (zero-denominator characterization & $g \equiv 2$ loophole closed), Riemann–Hurwitz break-$\le 1$, pure-square block divisibility, half-space support and Parseval $L^1 \le 1/\sqrt{2}$, odd-$r$ $e_1 = 0$ non-vanishing of $J_4$ |
| `Char2Monodromy/Part4PolySieveAndWitnesses` | $25$ | Finite-set unweighted Selberg sieve & class-constant weight factoring (Prop. 6.1), Cor. 1.5 CRT cutoff $z = \lfloor \log_q(n/4) \rfloor$ & $O_{q,L}(n^{-1})$ density tail, non-admissible $\mathbb{F}_2[T]$ tuple mod $T^2$, $\mathbb{F}_4$ parallelogram $J_4 = 0$, and the degree-14 Kummer self-twist counterexample (`rem:C1-counterexample`) |
| `Char2Monodromy/Part5FiniteFieldCubicAndJ4` | $39$ | Genuine finite-field char-2 additive character orthogonality, exact odd/even-degree cubic exponential sums (`lem:cubic`), exact $2$-adic Walsh congruences mod $2^{m+1}$ & $2^{m+2}$ (`prop:walsh2adic`), and automatic $J_4$ non-vanishing in odd-degree extensions (`prop:J4`) |
| `Char2Monodromy/Part6Base4AutomatonAndGlobalAssembly` | $26$ | Closed-form base-$4$ digit automaton `prop:base4` ($S_0, S_1, S_2$), algebraic non-integrality half-plane theorem `prop:rho1` ($\rho = 1$), product-measure Markov bound `prop:selberg`(ii)–(iii) with global exponent chain `thm:global-assembly`, and order-$3$ pseudoreflection rank exclusion `prop:reflections` |
| `Char2Monodromy/Part7HigherWalshAndSharpBounds` | $28$ | Theorem E (`phiA_bijective`, `cubic_sum_noncube_exact`), all-$k$ $2$-adic Walsh difference congruence (`walsh_kfold_diff_congruence`), equianharmonic base-$4$ carry obstruction (`equianharmonic_base4_popcount_le`, `equianharmonic_normal_form_isCube`), char-$2$ derivative multiplicity (`char2_even_monic_zeroSet_le`, $z \le s - 1$), sharp $M_{2s}^{\mathrm{sq}} = 7s - 3$, $M_{2s} = 8s - 4$ and $\kappa_4 = 1/1352$, $\kappa_4^{\mathrm{sq}} = 1/1152$, plus wreath/tensor-cycle $\tau_4 = 2$ sharpness (`tensor_cycle_fixed_words_card_two`) |
| `Char2Monodromy/Part8EquianharmonicAndSixPointAutomaton` | $13$ | Cube-stratum $\mathbb{F}_4$-hyperplane support `cubicSum_cube_support` (Lemma C.2), Walsh fibre decomposition `walsh_fibre_decomposition` (Lemma C.1), integer row formula `walsh_row_zero_int_formula` (Theorem W0), Theorem E non-integrality closure `equianharmonic_nonintegral_closure`, $2s=6$ carry path counts `sixPoint_carry_path_counts`, and $J_6$ / parity dictionary (`Htilde_coeff_three`, `sixPoint_parity_dictionary`) |
| `Char2Monodromy/Part9RowMomentsAndSixPointSymmetry` | $10$ | Cyclic cube-character bridge `chi3_eq_one_iff_isCube`, exact per-row second moment `walsh_row_second_moment`, integrality criterion `walsh_integrality_criterion`, level-$(m+1)$ bit formula `walsh_level_m1_bit`, $(L^2,L^4)$ moment-obstruction integral witnesses (`moment_obstruction_integral_witness`), and $6$-point vanishing/symmetry theorems (`sixPoint_xnc_vanishing_criterion`, `sixPoint_F4x_symmetry_vanishing`) |
| `Char2Monodromy/Part10LevelM2AndSixPointStrata` | $12$ | Non-cube indicator `noncube_indicator_eq_chi_sum`, level-$(m+2)$ Walsh bit/affine decomposition (`walsh_level_m2_bit`, `walsh_level_m2_affine`), polar form $B(u,v) = G_2(u,v)$ collapse (`polar_form_of_Q`, `polar_form_vanishes_iff_linear`, `polar_form_eq_G2_vanishes_of_deg_lt`), exact $|E|/2$ density lower bound `nonintegral_density_lower_bound`, $J_6$ shift identities (`j6_shift_identity_e3`, `j6_shift_identity_e5`, `parallelogram_free_iff_shift_coprime`), and two-orbit power-sum / $3 \nmid m$ vanishing theorems (`sixPoint_power_sum_formulas`, `sixPoint_S0_vanish_of_not_dvd_three`) |
| `Char2Monodromy/AxiomsCheck` | $218$ `#print axioms` | One `#print axioms` line per headline theorem |

---

## Repository Layout

```text
fq-char2-chowla-monodromy/
├── README.md
├── LICENSE
├── CITATION.cff
├── .gitignore
├── check_latex_integrity.py                     # Static LaTeX / BibTeX / hygiene checker
├── paper/
│   ├── main.tex                                 # Complete publication-ready amsart manuscript
│   ├── main.pdf                                 # Compiled PDF built cleanly from paper/main.tex
│   └── refs.bib                                 # 30 live-verified references
├── lean/                                        # Companion Lean 4.36 package (Char2Monodromy)
│   ├── lean-toolchain
│   ├── lakefile.toml
│   ├── Char2Monodromy.lean
│   ├── verify_axioms.py
│   └── Char2Monodromy/
│       ├── Part1FourthMomentPinch.lean
│       ├── Part2MonodromyGap.lean
│       ├── Part3UpgradesAndSieve.lean
│       ├── Part4PolySieveAndWitnesses.lean
│       ├── Part5FiniteFieldCubicAndJ4.lean
│       ├── Part6Base4AutomatonAndGlobalAssembly.lean
│       ├── Part7HigherWalshAndSharpBounds.lean
│       ├── Part8EquianharmonicAndSixPointAutomaton.lean
│       ├── Part9RowMomentsAndSixPointSymmetry.lean
│       ├── Part10LevelM2AndSixPointStrata.lean
│       └── AxiomsCheck.lean
└── python/                                      # Companion pure-stdlib verification suite
    ├── run_all_fast.py
    ├── verify_fruit2_r2_checks.py
    ├── wave83b_generic_2s_full_chowla_probe.py
    ├── wave84a_close_h4_probe.py
    ├── wave84b_2adic_and_6pt_probe.py
    ├── wave100a_higher_walsh_probe.py
    ├── wave100b_exponent_monodromy_probe.py
    ├── wave101b_equianharmonic_and_6pt_probe.py
    ├── wave102b_density_and_j6_probe.py
    ├── wave103b_equianharmonic_Lw_and_6pt_probe.py
    ├── wave104b_anf_m7_j6_probe.py
    ├── wave105b_m8_j6_f32_twoorbit_probe.py
    ├── wave106b_m8_bitm4_and_twoorbit_weight_probe.py
    ├── wave107b_even_f_s22_and_jtot_probe.py
    ├── wave108c_mkappa_staircase_parseval_probe.py
    ├── wave109c_3pt_mixed_equianharmonic_probe.py
    ├── wave110c_equianharmonic_3pt_fullspace_probe.py
    ├── wave111b_odd_order_fullspace_probe.py
    ├── wave111c_part11_and_bypasses_probe.py
    ├── wave112b_beyond_pgl2_and_r5_probe.py
    ├── wave113b_char2_e1e3_weyl_ap_probe.py
    ├── wave114b_char2_alls_and_theta_probe.py
    ├── wave115c_char2_deg6_dispersion_probe.py
    ├── wave116c_deg8_odd2s12_dispersion_probe.py
    ├── wave117c_infinite_2s_and_char2_sieve_probe.py
    ├── wave118c_ternary_minor_arcs_and_infinite_2s_probe.py
    ├── wave119b_explicit_ternary_and_kms_probe.py
    ├── wave119c_mu8_octic_and_2s24_28_probe.py
    ├── wave120b_ternary_gap_and_dual_f4_probe.py
    ├── wave120c_ternary_l2_n0_and_2s32_36_probe.py
    ├── wave121c_w8_all_odd_d_and_all_n_ternary_probe.py
    ├── wave121b_all_char_ternary_and_2pt_as_poles.py
    ├── wave122c_w8_gl2_and_2s42_48_char3_probe.py
    └── wave123c_2s22_26_50_56_and_char3_sieve_probe.py
```

The `lean/` and `python/` directories are distributed as a companion package to this manuscript; the manuscript `paper/` cites only standard published/preprint literature plus two proof inputs from the pinned companion release [`fq-char2-full-chowla-collapse` `v1.1.1`](https://github.com/CappuChira/fq-char2-full-chowla-collapse/releases/tag/v1.1.1) (Zenodo DOI [`10.5281/zenodo.24795303`](https://doi.org/10.5281/zenodo.24795303), concept DOI `10.5281/zenodo.24787714`).

---

## Standalone Reproduction Instructions

```bash
# 1. Static integrity check of the manuscript (pure stdlib, < 1 s, EXIT=0)
python -B -I check_latex_integrity.py

# 2. Fast pure-stdlib Python verification suite (Python 3.10+, isolated mode: 13 [PASS] + 191 [OK], ~46 s)
python -B -I python/run_all_fast.py

# 3. Individual probes
python -B -I python/wave83b_generic_2s_full_chowla_probe.py     # EXIT=0, ~9 s
python -B -I python/wave84a_close_h4_probe.py                   # EXIT=0, ~1 s
python -B -I python/wave84b_2adic_and_6pt_probe.py --offline    # EXIT=0, ~14 s
python -B -I python/verify_fruit2_r2_checks.py                  # EXIT=0, 6 checks / 191 [OK], < 1 s
python -B -I python/wave100b_exponent_monodromy_probe.py        # EXIT=0, ~4 s
python -B -I python/wave101b_equianharmonic_and_6pt_probe.py    # EXIT=0, ~17 s
python -B -I python/wave100a_higher_walsh_probe.py              # EXIT=0, ~47 s (standalone heavy suite)
python -B -I python/wave102b_density_and_j6_probe.py           # EXIT=0, ~75 s (standalone heavy suite)
python -B -I python/wave103b_equianharmonic_Lw_and_6pt_probe.py  # EXIT=0, ~172 s (standalone heavy suite)
python -B -I python/wave104b_anf_m7_j6_probe.py                  # EXIT=0, ~67 s (standalone heavy suite)
python -B -I python/wave105b_m8_j6_f32_twoorbit_probe.py         # EXIT=0, ~92 s (standalone heavy suite)
python -B -I python/wave106b_m8_bitm4_and_twoorbit_weight_probe.py # EXIT=0, ~74 s (standalone heavy suite)
python -B -I python/wave107b_even_f_s22_and_jtot_probe.py         # EXIT=0, ~12 s (standalone suite)
python -B -I python/wave108c_mkappa_staircase_parseval_probe.py     # EXIT=0, ~21 s (standalone suite)
python -B -I python/wave109c_3pt_mixed_equianharmonic_probe.py     # EXIT=0, ~15 s (standalone suite)
python -B -I python/wave110c_equianharmonic_3pt_fullspace_probe.py # EXIT=0, ~20 s (standalone suite)
python -B -I python/wave111b_odd_order_fullspace_probe.py        # EXIT=0, ~3.4 s (standalone suite)
python -B -I python/wave111c_part11_and_bypasses_probe.py       # EXIT=0, ~1.8 s (standalone suite)
python -B -I python/wave112b_beyond_pgl2_and_r5_probe.py        # EXIT=0, ~34 s (standalone suite)
python -B -I python/wave113b_char2_e1e3_weyl_ap_probe.py        # EXIT=0, ~12.5 s (standalone suite)
python -B -I python/wave114b_char2_alls_and_theta_probe.py     # EXIT=0, ~12 s (standalone suite)
python -B -I python/wave115c_char2_deg6_dispersion_probe.py     # EXIT=0, ~12 s (standalone suite)
python -B -I python/wave116c_deg8_odd2s12_dispersion_probe.py   # EXIT=0, ~14 s (standalone suite)
python -B -I python/wave117c_infinite_2s_and_char2_sieve_probe.py # EXIT=0, ~5.3 s (standalone suite)
python -B -I python/wave118c_ternary_minor_arcs_and_infinite_2s_probe.py # EXIT=0, ~15 s (standalone suite)
python -B -I python/wave119b_explicit_ternary_and_kms_probe.py     # EXIT=0, ~28 s (standalone suite)
python -B -I python/wave119c_mu8_octic_and_2s24_28_probe.py             # EXIT=0, ~14 s (standalone suite)
python -B -I python/wave120b_ternary_gap_and_dual_f4_probe.py           # EXIT=0, ~18 s (standalone suite)
python -B -I python/wave120c_ternary_l2_n0_and_2s32_36_probe.py         # EXIT=0, ~16 s (standalone suite)
python -B -I python/wave121c_w8_all_odd_d_and_all_n_ternary_probe.py   # EXIT=0, ~20 s (standalone suite)
python -B -I python/wave121b_all_char_ternary_and_2pt_as_poles.py     # EXIT=0, ~46 s (standalone suite)
python -B -I python/wave122c_w8_gl2_and_2s42_48_char3_probe.py    # EXIT=0, ~24 s (standalone suite)
python -B -I python/wave123c_2s22_26_50_56_and_char3_sieve_probe.py # EXIT=0, ~7 s (standalone suite)

# 4. Lean 4.36.0 build and axioms audit (requires elan / Lean v4.36.0 + built Mathlib; 218/218, 0 sorryAx)
cd lean && lake build
python -B -I verify_axioms.py --project <path-to-built-mathlib-lake-project>

# 5. Compile the LaTeX manuscript
cd paper && pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

## Contact

- **Author:** Haoyu Wang (Northeast Agricultural University, NEAU)
- **Email:** `mianyuanchaofanhenhaochi@neau.edu.cn`

## License

MIT License. See `LICENSE`.
