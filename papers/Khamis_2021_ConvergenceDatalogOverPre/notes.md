---
title: "Convergence of Datalog over (Pre-) Semirings"
authors: "Mahmoud Abo Khamis, Hung Q. Ngo, Reinhard Pichler, Dan Suciu, Yisu Remy Wang"
year: 2021
venue: "arXiv 2105.14435 (extended version of PODS 2022 paper)"
doi_url: "https://arxiv.org/abs/2105.14435"
---

# Convergence of Datalog over (Pre-) Semirings

Reading status: PARTIAL READ under a 17:25 hard stop. Pages read so far: printed pp.1-15 and 17-25 (images page-000..page-014, page-016..page-024). Also read: pp.34-42 (images page-033..page-041). NOT read: p.16, pp.26-33, pp.43-55 (Sec 5 remainder, Sec 6 semi-naive, Sec 7 negation, Sec 8-9, appendix, references). 55 pages total. Page numbers below are the printed page numbers (printed = image index + 1).

## One-Sentence Summary
Defines datalog° (datalog over partially ordered pre-semirings, POPS) with least-fixpoint semantics, and characterizes exactly when the naive algorithm terminates: iff the semiring P (+) bottom is stable; with p-stability, a step bound depending only on the active domain; and gives a semi-naive generalization for a restricted class of POPS. *(p.1, p.4-5)*

## Notes by page

- Abstract: datalog over an arbitrary semiring; ordered semiring; least fixpoint; number of steps to reach it, "if ever"; algebraic properties that correspond to convergence; a class of ordered semirings where semi-naive can be used on any program. *(p.1)*
- K-relations of Green et al. [38] are the basis; existential quantifier becomes a (+)-aggregate. *(p.2)*
- "With some abuse, we will say ... that a datalog° program converges, if the naive algorithm terminates in a finite number of steps; we do not consider 'convergence in the limit', for example in omega-continuous semirings [19, 38]." *(p.2)*
- Prior work (Green et al. [38], Esparza et al. [19]) requires omega-continuity, which guarantees the least fixpoint exists "even if the naive algorithm diverges". *(p.2)*
- Newton's method (Esparza et al. [19]) is a second-order method; fewer iterations, but each iteration solves an inner least fixpoint; for commutative idempotent semirings Newton always converges while naive may diverge [19]. The paper studies only the naive algorithm. *(p.2-3)*
- Datalog rule syntax R0(X0) :- R1(X1) and ... and Rm(Xm); IDB/EDB; ADom(I) active domain; transitive closure T(X,Y) :- E(X,Y) or exists Z (T(X,Z) and E(Z,Y)) (eq. 2). *(p.3)*
- POPS: algebraic structure with (+), (x) on domain P, partially ordered with order and least element bottom. Boolean semiring is a POPS; tropical semiring Trop = (R, min, +) with order reversed; Trop+ is restriction to non-negative reals plus infinity. *(p.3-4)*
- Example 1.1 APSP: T(X,Y) :- E(X,Y) (+) (+)_Z T(X,Z) (x) E(Z,Y) over Trop+ (eq. 3-4); same program over B is transitive closure; over Trop+_p computes top p+1 shortest paths. *(p.4)*
- Naive algorithm: initialize IDBs to bottom, apply all rules, chain J(0) <= J(1) <= ...; stops when J(t) = J(t+1); "converges in t steps", else "diverges". *(p.4)*
- Five cases: (i) sup of J(t) not the least fixpoint; (ii) least fixpoint is the sup but may not converge; (iii) every program converges; (iv) converges in steps depending only on |ADom(I)|; (v) polynomial in |ADom(I)|. The paper gives necessary and sufficient conditions for (iii) and (iv), sufficient for (v); does not address (i)-(ii). Data complexity only. *(p.4)*
- P (+) bottom := {u (+) bottom | u in P} is a semiring (Prop 2.4). *(p.4)*

### Stability (core definition) *(p.5)*
$$
u^{(p)} = 1 \oplus u \oplus u^2 \oplus \cdots \oplus u^p
$$
Where: u in semiring S, u^i is u multiplied by itself i times. u is p-stable if u^(p) = u^(p+1); S is p-stable if every element is p-stable; S is stable if every element is stable for some p that may depend on u. A program is linear if every rule has at most one IDB predicate in the body. *(p.5)*

### Theorem 1.2 *(p.5)*
- Every datalog° program converges iff P (+) bottom is stable.
- Every program converges in a number of steps depending only on |ADom(I)| iff P (+) bottom is p-stable for some p. More precisely, every program converges in sum_{i=1..N} (p+2)^i steps, N = number of ground tuples of IDB predicates over ADom(I). Linear programs converge in sum_{i=1..N} (p+1)^i steps.
- If P (+) bottom is 0-stable, every program converges in N steps; polynomial time in the input size.
- ACC (ascending chain condition) is only sufficient, not necessary: Trop+ is 0-stable so every program converges on it, yet it fails ACC. *(p.5)*

### Semi-naive *(p.5-6)*
- Semi-naive for pure datalog (eq. 5): delta(t) = (OR_z delta(t-1)(X,Z) and E(Z,Y)) minus T(t); T(t+1) = T(t) union delta(t). *(p.5)*
- For APSP over tropical, needs a "minus" operator: v (-) u = v if v < u, infinity if v >= u (eq. 6); delta(t) = (min_Z delta(t-1)(X,Z)+E(Z,Y)) (-) T(t); T(t+1) = min(T(t), delta(t)) (eq. 7). Only tuples whose value strictly decreased are processed next. *(p.6)*
- Negation: via POPS THREE with Fitting's three-valued semantics; not(0)=1, not(1)=0, not(bottom)=bottom monotone in knowledge order (Sec 7). *(p.6)*

### Definition 2.1 (pre-semiring) *(p.6)*
A pre-semiring is S = (S, (+), (x), 0, 1) where (S,(+),0) is a commutative monoid, (S,(x),1) is a monoid, (x) distributes over (+). When absorption x (x) 0 = 0 holds it is a semiring. Only commutative pre-semirings are considered. *(p.6-7)*

- Natural preorder x <=_S y iff exists z: x (+) z = y; when antisymmetric, S is naturally ordered. *(p.7)*
- Example 2.2: B, N = (N,+,x,0,1), R = (R,+,x,0,1). N's natural order is the usual <=. "R is not naturally ordered, because x <=_R y holds for every x, y in R." Trop+ = (R+ u {inf}, min, +, inf, 0) naturally ordered by reverse order. *(p.7)*
- Definition 2.3 POPS: (P, (+), (x), 0, 1, order) with (P,order) a poset, (+),(x) monotone; minimum element bottom. *(p.7)*
- bottom (+) bottom = bottom and bottom (x) bottom = bottom; (x) is strict if x (x) bottom = bottom for all x; strictness assumed throughout. *(p.7)*
- Proposition 2.4: P (+) bottom = {x (+) bottom} with (+),(x), 0 (+) bottom, 1 (+) bottom is a semiring, the core semiring of P. *(p.7)*
- Every naturally ordered semiring is a POPS with bottom = 0, strict (x), core = itself. Lifted reals R_bottom = (R u {bottom}, +, *, 0, 1, order) with x + bottom = x * bottom = bottom: not naturally ordered; core is trivial {bottom}. *(p.7)*

### 2.2 Polynomials over POPS *(p.8)*
- Monomial m = c x1^k1 ... xN^kN (eq. 8), polynomial = sum of monomials (eq. 9); vector-valued polynomial function f: P^N -> P^M. Polynomials are monotone in each argument. *(p.8)*
- Subtlety: when the POPS is not a semiring, a monomial cannot be "removed" by setting its coefficient to 0 (0 not absorbing); e.g. in R_bottom, f(x)=ax+b with a=0 gives f(bottom)=bottom, not b. *(p.8)*

### 2.3 P-relations *(p.8-9)*
- Ground atoms GA(sigma, D) (Herbrand base). A P-instance is I: GA(sigma,D) -> P with finite support (atoms mapped to elements other than bottom). For a naturally ordered semiring the support is the atoms with non-zero value. ADom(I) = constants in the support. *(p.8)*
- Inst(sigma, D0, P) is isomorphic to P^N, N = |GA(sigma, D0)|. Key space D vs value space P. An R-relation is a sparse tensor. *(p.9)*

### 2.4 Sum-product queries *(p.9-11)*
- Two disjoint vocabularies: sigma interpreted over POPS P, sigma_B interpreted over the Booleans. Key variables (upper case) range over D; value variables (lower case) over P. *(p.9)*
- Definition 2.5 (conditional) sum-product rule (eq. 10): T(X1..Xk) :- (+)_{X_{k+1}..X_p} { R1(X1) (x) ... (x) Rm(Xm) | Phi(V) }, where each Rj is a sigma-atom and Phi is a first-order formula over sigma_B (the Boolean vocabulary). Head = free variables; others bound. *(p.9)*
- Without Phi, sum-product over semirings is FAQ [4] (databases), Shenoy-Shafer, Dechter, Kohlas-Wilson (AI). *(p.9)*
- Example 2.6: path of length 2 over B; total cost of neighbours T(X) :- sum_Y {C(Y) | E(X,Y)} with C an R_bottom-relation and E a Boolean relation (eq. 11). The indicator-function trick 1_E * C fails in R_bottom because 0 * bottom = bottom; the explicit conditional restricts Y to neighbours. *(p.9-10)*
- Semantics via provenance polynomials (lineage/groundings) [38]: one POPS variable x per input ground atom; a valuation theta: V -> D0 gives monomial theta(body) = x_{R1(theta(X1))} ... x_{Rm(theta(Xm))} (eq. 12). Provenance polynomial of output tuple T(a): f_{T(a)} = sum over valuations theta with theta(head vars)=a and I_B satisfies Phi[theta] of theta(body) (eq. 13). M polynomials in N variables give f: P^N -> P^M; semantics is f evaluated at the input instance. "once we have constructed the provenance polynomial, we no longer need to deal with the conditional Phi, because the grounded version does not have Phi anymore." *(p.10)*
- Domain independence: with a larger domain D0', spurious monomials have value bottom (not 0) and may change the result; Phi controls the range of variables. *(p.11)*
- Definition 2.7 sum-sum-product rule T :- E1 (+) ... (+) Eq, provenance = sum of the bodies' provenance. *(p.11)*

### 2.5 Examples of POPS *(p.11-12)*
- Lifted POPS S_bottom (undefined), completed POPS S_bottom^top (contradiction), powerset POPS P(S) (incomplete values); core semirings trivial for the first two. *(p.11)*
- Lemma 2.8: any POPS extension of (R,+,*,0,1) is not a semiring (fails 0*x=0). Proof p.12. *(p.11-12)*
- THREE = ({bottom,0,1}, or, and, 0, 1, knowledge order): Kleene three-valued logic; core semiring {bottom,1} isomorphic to B; used for negation in Sec 7. *(p.12)*
- 2.5.3 Stable semirings: examples adapted from [33] (Gondran-Minoux) Example 7.1.4 and Chapter 8 Sec 1.3.2: P_fin, B_fin sets/bags of size p over R+ u inf; Example 2.9 min_p of a bag (continues p.13). *(p.12)*
- Example 2.9 cont.: Trop+_p = (B_{p+1}(R+ u inf), min_p of bag union, min_p of pairwise sums, 0_p, 1_p): keeps the p+1 smallest values; naturally ordered (Prop 5.3); p=0 gives Trop+. *(p.13)*
- Example 2.10: Trop+_{<=eta}: sets within eta of the minimum; naturally ordered (Prop 5.4); stable only when defined on sets. *(p.13)*
- 2.5.4 Cartesian product of POPS is a POPS; core semiring may be non-trivial, e.g. S x P with P strict-addition gives core S x {bottom_P} (Example 2.11). *(p.14)*

### 3 Least fixpoint *(p.14-15)*
- omega-sequence f^(0)(bottom) = bottom, f^(n+1)(bottom) = f(f^(n)(bottom)) (eq. 17); any fixpoint is above every f^(n)(bottom). omega-completeness and omega-continuity guarantee the lub exists and equals lfp (Kleene); used by Green et al. [38]; this paper does not use it. *(p.14)*
- Definition 3.1: monotone f is p-stable if f^(p+1)(bottom) = f^(p)(bottom); stability index = minimum such p; stable if p-stable for some p. If f is p-stable, lfp(f) = f^(p)(bottom); "the sequence converges". *(p.14)*
- ACC (no infinite strictly increasing chains) implies every function is stable; preserved under products; but for polynomials ACC is only sufficient (Sec 5). *(p.14-15)*
- Printed p.16 (image page-015) NOT READ (time limit): it holds Lemma 3.3 statement and start of its proof.
- Fig. 1 / proof of Lemma 3.3 cont. (horizontal/vertical steps computing fixpoint of (f,g)); c-clone definition: monotone functions closed under composition containing projections and constants; multivariate polynomials over a POPS form a c-clone. *(p.17)*
- Theorem 3.4: c-clone over posets L1..Ln, every unary f: Li -> Li in C is p_i-stable with p1 >= ... >= pn; h = (f1..fn) is p-stable with p = sum_{k=1..n} prod_{i=1..k} p_i; tight. *(p.18)*

### 4 datalog° *(p.18-22)*
- EDBs are either P-relations (sigma) or standard B-relations (sigma_B); all IDBs are P-relations (tau). *(p.18)*
- Program = n sum-sum-product rules, rule i has head T_i (eq. 26); linear if each sum-product expression has at most one IDB predicate. *(p.19)*
- 4.1 Immediate consequence operator F(I, I_B, J); semantics = least fixpoint of F, when it exists. *(p.19)*
- Algorithm 1 (naive evaluation for datalog°): J(0) <- bottom (0 in naturally ordered semiring); loop J(t+1) <- F(J(t)); if J(t+1) = J(t) break; return J(t). Terminates = converges and returns lfp; otherwise diverges. *(p.19)*
- 4.2 five possibilities: (i) N x N lexicographic, F(x,y)=(x,y+1): sup (1,0) is not a fixpoint; (ii) N u {inf}, F(x) = x+1: fixpoint inf, not computable in finitely many steps. *(p.19)*
- (iii) always terminates, steps depend on EDB ground atoms AND their values; (iv) depends only on number of EDB ground atoms; (v) polynomial in that number. *(p.20)*
- 4.3 grounded program: one POPS variable per ground IDB tuple; grounding x_{T_i(a)} :- f_{T_i(a)}(z..., x...) with EDB variables substituted by their values; grounded program x_i :- f_i(x1..xN) (eq. 27); semantics lfp(f), equal to lfp of the ICO. *(p.20)*
- 4.4 indicator function [C]^1_0 in a naturally ordered semiring; desugars to adding C to the conditional Phi. *(p.20-21)*
- Example 4.1: L(X) :- [X=a] (+) (+)_Z (L(Z) (x) E(Z,X)) (eq. 28): over B reachability from a; over Trop+ single-source shortest paths, converges after 5 steps on Fig 2(a) (table L(0)..L(5): final L(a)=0, L(b)=1, L(c)=4, L(d)=8); over Trop+_p with p=1, bags of two shortest path lengths L(a)={0,3}, L(b)={1,4}, L(c)={4,5}, L(d)={8,9}; over Trop+_{<=eta}, all path lengths within eta of shortest. *(p.21-22)*
- **Example 4.2 (bill of material, the case that matters for cyclic sums):** T(X) :- C(X) + sum_Y {T(Y) | E(X,Y)}, E Boolean, C an N- or R_bottom-relation. Correct on trees. With a cycle (Fig 2(b): a<->b, a->c, b->c, c->d; C=1,1,1,10), grounded program T(a) :- C(a)+T(b)+T(c); T(b) :- C(b)+T(a)+T(c); T(c) :- C(c)+T(d); T(d) :- C(d). "First, the naturally ordered semiring (N,+,*,0,1). Here the program diverges, since the naive algorithm will compute ever increasing values for T(a) and T(b), which are on a cycle." Over lifted reals R_bottom the program converges in 3 steps with T(a) = T(b) = bottom (undefined), T(c) = 11, T(d) = 10. *(p.22)*
- 4.5 Extensions: case statements T :- case C1: E1; C2: E2; ... [else En] (continues p.23). *(p.22)*
- Case statements desugar to sum-sum-product {E1 | C1} (+) {E2 | not C1 and C2} (+) ...; lfp semantics and Sec 5 results still hold. Prefix-sum example W(i) :- case i=0: V(0); i<100: W(i-1)+V(i). *(p.23)*
- Multiple value spaces: monotone functions mapping between POPS keep lfp semantics; "otherwise the program needs to be stratified." *(p.23)*
- **Example 4.3 (company control, from [71, Example 3.2]):** S(X,Y) = n in R+ is the fraction of shares X owns in Y. CV(X,Z,Y) :- [X=Z]*S(X,Y) + [C(X,Z)]*S(Z,Y); T(X,Y) :- sum_Z {CV(X,Z,Y) | Company(Z)}; C(X,Y) :- [T(X,Y) > 0.5]. X controls Y if shares X owns in Y plus shares in Y owned by companies X controls exceed 0.5. sigma = {S}, sigma_B = {Company}, tau = {CV, T} (R+-relations), tau_B = {C} (Boolean). Indicator [Phi] in R+ maps between the two POPS. "All rules are monotone, w.r.t. the natural orders on R+ and B, and, thus, the least-fixpoint semantics continues to apply to this program. But the results in Sec. 5 apply only to fixpoints of polynomials, while the grounding of our program is no longer a polynomial due to the use of the indicator functions." *(p.23)*
- Interpreted functions over the key space (e.g. date+1) can grow the active domain and cause divergence; Sec 5 results apply only with a fixed active domain. *(p.23)*
- Keys to values: a key variable can become a POPS value, e.g. ShortestLength(X,Y) :- min_C([Length(X,Y,C)]^0_inf + C) over Trop+. *(p.23-24)*

### 5 Characterizing convergence *(p.24-)*
- Only "converge" = naive terminates in finitely many steps; "we are not interested in 'convergence in the limit'". Program assumed grounded (eq. 27). *(p.24)*
- Canonical program x :- 1 + cx (eq. 29): naive gives 0, 1, 1+c, 1+c+c^2, ..., 1+c+...+c^(q-1). If every program is to converge on P, this one must; main result: the converse holds too. "(29) diverges on the semiring N, because, if c = 2, then f^(q)(0) = 1+2+2^2+...+2^(q-1) -> infinity." Converges on Trop+. *(p.24)*
- Eq. 30: c^(p) = 1 + c + c^2 + ... + c^p. Definition 5.1: c is p-stable if c^(p) = c^(p+1); stable if some p; S stable if every element stable; uniformly stable (p-stable semiring) if one p works for all. Equivalent: c^(p) = c^(q) for all q > p (eq. 31), since c^(q) = 1 + c * c^(q-1). *(p.24-25)*
- Proposition 5.2 (from [33]): if 1 is p-stable then S is naturally ordered; every stable semiring is naturally ordered. Proof p.25. *(p.25)*
- "The converse does not hold in general, for example the semiring N is naturally ordered but is not stable." Naturally ordered + ACC implies stable; converse fails: Trop+ is 0-stable but has infinite ascending chain 1 > 1/2 > 1/3 > ... *(p.25)*
- 0-stable semirings: "simple" (Lehmann [52]), "c-semirings" (Kohlas [47]), "absorptive" (Dannert et al. [15]); all require 1 + a = 1 for all a (equivalently b + ab = b), equivalent to (S,+) being a join-semilattice with maximal element 1. Tropical semiring and every distributive lattice (+ = join, * = meet) are 0-stable. *(p.25)*
- Proposition 5.3: Trop+_p is p-stable, bound tight. Proof p.25. *(p.25)*
- Proposition 5.4: Trop+_{<=eta} is stable but not p-stable for any p (non-uniform); for c with smallest nonzero x0, p = ceil(eta/x0). *(p.25)*
- (pp.26-33 not read.)
- End of Sec 5.3 example: in a 1-stable semiring new monomials are absorbed by existing ones. *(p.34)*
- **5.4 Convergence in stable POPS.** Graph G_f over the ground variables x1..xN: edge x_i -> x_j if f_j depends on x_i (contains a monomial with x_i at degree >= 1). x_i is recursive if it lies on a cycle, or if some recursive x_j has an edge x_j -> x_i (downstream of a cycle); otherwise non-recursive. *(p.34)*
- Proposition 5.16: recursive variables never leave P (+) bottom: (f^(q)(bottom))_i in P (+) bottom for all q. *(p.34)*
- Split f = (g, h) with h the N0 non-recursive variables (h does not depend on recursive ones). By Lemma 3.2, if g and h stable then f stable; "the stability index of h is N0" (induction: acyclic G_h has a variable without incoming edge, a constant). So non-recursive ground variables converge in N0 steps in ANY POPS. *(p.34)*
- Intuition: values of recursive ground atoms cannot escape P + bottom; non-recursive atoms can; Example 4.2 over R_bottom: T(a), T(b) stay bottom while T(c), T(d) get values. "The convergence of a non-recursive grounded program, however, follows directly from the fact that its graph is acyclic." *(p.35)*
- Corollary 5.19: 0-stable POPS: every polynomial f is N-stable; polynomial time. B, Trop+ are 0-stable; R_bottom is 0-stable (core is trivial). *(p.35)*
- **5.5 linear programs:** linear F: S^N -> S^N written F(X) = AX + B (A an N x N matrix). After q+1 iterations naive computes F^(q+1)(0) = B + AB + A^2 B + ... + A^q B = A^(q) B with A^(q) = I + A + ... + A^q. Matrix A is q-stable [33] if A^(q) = A^(q+1); A q-stable iff F(X)=AX+B is q+1-stable for every B. No polynomial bound on matrix stability index known except p=0 (A is N-stable). *(p.35)*
- Lemma 5.20: every N x N matrix over Trop+_p is ((p+1)N - 1)-stable, tight; proof p.35-36. Corollary 5.21: linear datalog° over Trop+_p converges in (p+1)N - 1 steps, N = |D|^O(1) ground IDB tuples. *(p.35-36)*
- **"Gaussian elimination method, which coincides with the Floyd-Warshall-Kleene algorithm [52, 72], computes the closure A* of an N x N matrix in O(N^3) time, in a closed semiring."** Extends to p-stable semirings with a* := a^(p). [52] = Lehmann. *(p.36)*
- Theorem 5.22: P p-stable strict POPS with constant-time + and *; f1..fN linear in N variables; lfp(f1..fN) computable in O(pN + N^3). *(p.36)*

- Proof of Theorem 5.22 and Algorithm 2 LinearLFP(f1..fN): recursive elimination of the last variable: if fN independent of xN, c := fN; if fN = a_NN xN + b(x1..x_{N-1}), c := a_NN^(p) * b + bottom; recurse on f_i[c/xN]; then xN := c(x1..x_{N-1} solution). Linear polynomial must be represented by its explicit list of monomials (0 * bottom = bottom). Runtime O(pN + N^3). *(p.37)*
- **Section 6 semi-naive:** naive re-discovers facts; semi-naive computes only novel facts delta(t) = F(J(t)) - J(t). "no generic difference operator exists in an arbitrary POPS"; they restrict to complete, distributive dioids. *(p.37-38)*
- Dioid = semiring with idempotent (+). Proposition 6.1: a dioid is naturally ordered with order a <= b iff a + b = b, and + is the lub. *(p.38)*
- Definition 6.2: complete distributive dioid: dioid whose natural order is a complete distributive lattice; difference b (-) a = glb {c | a + c >= b} (eq. 58). Examples: (2^U, union, intersection, empty, U) with set difference; Trop+ with difference eq. 6; N u {inf} with max? (listed as "N u {inf} is also a complete, distributive dioid"). "On the other hand, Trop+_p, Trop+_{<=eta}, R_bottom are not dioids." *(p.38)*
- Lemma 6.3: if a <= b then a + (b (-) a) = b (eq. 59); (a+b) (-) (a+c) = b (-) (a+c) (eq. 60). *(p.38-39)*
- Algorithm 3 semi-naive for datalog°: J(0) <- 0; loop delta(t) <- F(J(t)) (-) J(t); J(t+1) <- J(t) + delta(t); if delta(t) = 0 break. *(p.39)*
- Theorem 6.4: over a complete distributive dioid, Algorithm 3 returns the same answer as naive Algorithm 1 (proof via eq. 59). *(p.39)*

- **6.3 Differential rule (Theorem 6.5):** assume each F_i affine in each argument T_j (each T_j occurs at most once per sum-product term; otherwise rename occurrences, Example 6.6). For t >= 1: delta_i(t) <- ( (+)_{j=1..n} F_i(T_1(t),...,T_{j-1}(t), delta_j(t-1), T_{j+1}(t-1),...,T_n(t-1)) ) (-) T_i(t) (eq. 64); if F_i = E_i (+) G_i with E_i EDB-only, use G_i (eq. 65). Proof uses idempotence: "because (+) is idempotent, E_ij (+) E_ij = E_ij" (p.41). Footnote 9: "linear" often used instead of "affine". *(p.40-41)*
- Example 6.6 quadratic transitive closure T(x,y) :- E(x,y) or exists z T(x,z) and T(z,y): delta(t) = (exists z delta(t-1)(x,z) and T(t-1)(z,y)) or (exists z T(t)(x,z) and delta(t-1)(z,y)) minus T(t). *(p.41)*
- 6.4: semi-naive "immediately extends to stratified datalog° (see Sec. 4.5), by applying the algorithm to each stratum." Alternatives: 2^n - 1 discrete differentials using only previous IDBs; higher-order differentials (DBToaster [45]). All of Section 6 requires a complete distributive dioid; extension beyond dioids with restricted (-) left as future work. *(p.41-42)*
- **7 POPS and the well-founded model:** approaches to negation: stratified datalog (most used, limited power [48]); stable models (high data complexity); non-monotone ICO (operational); well-founded semantics (Van Gelder et al. [29]; alternating fixpoint [28]; 3-valued, Przymusinski [68]; Fitting 4-valued [20]). Section 7 connects WFS to lfp of datalog° over POPS THREE. Win-move game Win(X) :- exists Y (E(X,Y) and not Win(Y)) (eq. 67), not stratifiable; Fig. 4 graph. (Sec 7.1 continues p.43, not read.) *(p.42)*

- Corollary 5.17: if P (+) bottom is stable, every polynomial function is stable; every datalog° program converges on P. Corollary 5.18: if P is p-stable, f is sum_{i=0..N}(p+2)^i-stable; linear: sum_{i=0..N}(p+1)^i-stable. *(p.34)*

- Lemma 3.2: if g: L2 -> L2 does not depend on the first argument, g is q-stable, and F(x) = f(x, g^(q)(bottom2)) is p-stable, then lfp(h) = (F^(p)(bottom1), g^(q)(bottom2)) and h = (f,g) is p+q-stable. (Layered/stratified composition of stability indices.) Proof p.15. *(p.15)*
