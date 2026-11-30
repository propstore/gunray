# Design: annotated (semiring) Datalog for Gunray

Status: design draft for the owner's approval. Research window 16:56 to 17:25 MST, 2026-11-29. Every section is filled; the unread parts are listed under Risks.

Sources and notes on disk:
- Green 2007: existing notes only.
- Abo Khamis et al. 2021: C:\Users\Q\code\gunray\papers\Khamis_2021_ConvergenceDatalogOverPre\notes.md, partial read.
- Mohri 2002: C:\Users\Q\code\gunray\papers\Mohri_2002_SemiringFrameworksShortestDistance\notes.md, partial read.
- Not retrieved: Lehmann 1977 and Zhao et al. 2020.
- Page numbers are each paper's printed page numbers.

## 1. Green, Karvounarakis, Tannen 2007: definitions, fixpoint, semiring conditions, algorithms, recursion

Source: existing notes C:\Users\Q\code\propstore\papers\Green_2007_ProvenanceSemirings\notes.md (same text as the copy in provenance-semiring/papers). Not re-read.

- A K-relation is a map from tuples to a commutative semiring K with finite support (p.2). Union is pointwise +, join is pointwise times, projection sums over the tuples that project to the same tuple, selection keeps or zeroes (Definition 3.2, p.2).
- N[X], polynomials over one variable per base tuple, is the most general annotation. Every other notion (Why(X), lineage, N, B) is a homomorphic image. Evaluating in N[X] and then applying the homomorphism gives the same result as evaluating directly in K (Proposition 3.5, p.3).
- Datalog: the fixpoint is R(i+1) = R(0) + P(R(i)), and it exists when K is omega-continuous (p.5-6). Recursive provenance needs formal power series N_inf[[X]], because a recursive program can have infinitely many derivation trees (p.6).
- Two algorithms (p.7). "All Trees" multiplies body annotations for each rule and each match, and adds the product to the head; it uses N_inf[[X]] for infinite provenance. "Absorptive Monomial Coefficient" is for idempotent or absorptive semirings, and the notes say it "terminates even without omega-continuity".
- Limits: positive algebra only, with no negation or difference (p.0, p.8-9).
- Gap: the existing notes do not record Green's exact theorem statements for Datalog (decidability of whether provenance is finite, exact coefficient computation). I did not re-read the paper, so this report states nothing beyond the notes.

Verdict on the hypothesis, first half: (a), (b) and (c) are one feature for positive non-recursive Datalog, and for recursive Datalog over the right semirings. Green et al. define exactly this: a body multiplies, alternatives add, and projection sums (p.2). With source variables as the values, the result is all derivations, not the first one; see Q4 for why that stays finite only under restrictions. For recursion, the hypothesis is only partly right. Green's fixpoint is a limit (omega-continuity), not a finite computation. Q2 shows that exact rationals with ordinary + and times are exactly the case where naive iteration never terminates.

## 2. Convergence of recursive evaluation over semirings

Source: Abo Khamis, Ngo, Pichler, Suciu, Wang, "Convergence of Datalog over (Pre-) Semirings", arXiv 2105.14435v5. Notes: C:\Users\Q\code\gunray\papers\Khamis_2021_ConvergenceDatalogOverPre\notes.md (partial read; the pages read are listed there).

- "Converges" means the naive algorithm terminates in finitely many steps. They "do not consider 'convergence in the limit', for example in omega-continuous semirings [19, 38]" (p.2, p.24). [38] is Green et al.
- Naive evaluation (Algorithm 1, p.19): start every IDB at bottom (0), repeat J := F(J), and stop when nothing changes.
- Stability (p.5, Definition 5.1 p.24): c^(p) = 1 + c + c^2 + ... + c^p. An element c is p-stable if c^(p) = c^(p+1). A semiring is stable if every element is p-stable for some p, and p-stable if one p works for every element.
- Theorem 1.2 (p.5):
  - Every program converges iff the core semiring is stable.
  - The step count depends only on the active domain iff the core semiring is p-stable. The bound is sum_{i=1..N} (p+2)^i steps, or sum (p+1)^i for linear programs, where N is the number of ground IDB tuples.
  - A 0-stable semiring converges in N steps, which is polynomial.
- 0-stable means 1 + a = 1 for every a. These semirings are called "absorptive" (Dannert et al.), "simple" (Lehmann 1977) and "c-semirings" (Kohlas). Booleans, Trop+ and every distributive lattice are 0-stable (p.25).
- Every stable semiring is naturally ordered (Proposition 5.2, p.25). "The semiring N is naturally ordered but is not stable" (p.25). The single rule x :- 1 + cx diverges on N with c = 2 (p.24).
- **The case that matters.** The reals (R,+,x) are "not naturally ordered" (p.7), so by Proposition 5.2 they are not stable. Non-negative rationals with + and x are naturally ordered, but they are not stable. For any 0 < c < 1 the partial sums 1 + c + ... + c^p strictly increase and never repeat, so no p gives c^(p) = c^(p+1). (This is my own arithmetic on Definition 5.1, not a statement from the paper.) The paper's bill-of-material example (Example 4.2, p.22) is the same shape as cross-holdings: a sum over a cycle. They state that over N "the program diverges, since the naive algorithm will compute ever increasing values for T(a) and T(b), which are on a cycle". Over the lifted reals the cycle's values stay bottom (undefined), while the acyclic part gets real values (T(c) = 11, T(d) = 10).
- **Consequence:** naive or semi-naive evaluation over exact rationals is safe only when the dependency graph of the grounded program has no cycle. That is a property of the data, not of the rule text. On a cross-holding cycle, iteration never reaches a fixpoint. Lifting to bottom gives "undefined", not the economic answer.
- The paper itself discusses company control (Example 4.3, p.23; from its reference [71]). Shares are an R+-relation, control is Boolean, and an indicator [T(X,Y) > 0.5] maps between them. The authors say least-fixpoint semantics applies because every rule is monotone. They also say their convergence results "apply only to fixpoints of polynomials, while the grounding of our program is no longer a polynomial due to the use of the indicator functions" (p.23). So a threshold on an annotation inside recursion is outside every termination guarantee in this paper.
- Stratification (Lemma 3.2, p.15): if a lower stratum g is q-stable and the upper stratum, with g's fixpoint substituted, is p-stable, then the whole program is (p+q)-stable. Convergence composes stratum by stratum. Theorem 3.4 (p.18) gives the general bound.
- Semi-naive evaluation for annotated values needs a "minus" operator. For Trop+, v minus u = v if v < u, else infinity (eq. 6-7, p.6). "No generic difference operator exists in an arbitrary POPS" (p.38). Their semi-naive Algorithm 3 is proved equal to naive only over complete, distributive dioids, whose + is idempotent (Definition 6.2, p.38; Theorem 6.4, p.39). N, the rationals and N[X] are not idempotent, so Abo Khamis's semi-naive does not cover them. For those, Gunray needs Mohri's residual propagation (Q3: d and r per node, propagate only r; Mohri p.9-10). The minimal-witness semiring of Q4 is idempotent (a + a = a after minimisation), so either method applies to it.

## 3. Exact closed forms when iteration does not terminate (algebraic path, closed semirings, linear systems)

Source: Mohri 2002, "Semiring Frameworks and Algorithms for Shortest-Distance Problems". Notes: C:\Users\Q\code\gunray\papers\Mohri_2002_SemiringFrameworksShortestDistance\notes.md (partial; pp.1-10 read). Lehmann 1977 was not retrieved or read. Esparza et al. (Newton's method) is known to me only through Abo Khamis et al. p.2.

- The all-pairs version is the "algebraic path problem". Mohri says the closed-semiring axioms in several earlier papers "were not correct". Lehmann [25] corrected them and gave "a general semiring framework including non-idempotent semirings" (p.2).
- A closed semiring (Definition 7, p.6) needs the infinite sum 1 + a + a^2 + ... to be defined for every a, with associativity, commutativity and distributivity extended to countable sums. Idempotence "is not necessary for the proof of correctness of the generic all-pairs shortest-distance algorithms of Floyd-Warshall and Gauss-Jordan [25]". The cost is O(n^3 (T_plus + T_times + T_star)), with O(n^2) space (p.6).
- k-closed (Definition 6, p.5): 1 + ... + a^(k+1) = 1 + ... + a^k. This is the same condition as Abo Khamis et al.'s p-stability. "k-closed for G" (Definition 8, p.8) asks the condition only of cycle weights that actually occur in the graph G. That is the data-dependent form Gunray needs.
- Non-idempotent semirings need residual propagation. Re-relaxing the full tentative value gives a(1+b)^N instead of a b* (Figure 1, p.9). The generic algorithm (p.9-10) keeps, for each node, d[q] (the estimate) and r[q], "the total weight added to d[q] since the last time q was extracted". Only r is propagated.
- **Applied to exact rationals.** (Q>=0, +, x) is not closed in Mohri's sense, because 1 + a + a^2 + ... diverges for a >= 1. It is not k-closed for any graph that has a cycle with nonzero weight (my arithmetic; see Q2). So none of the iterative algorithms read here terminate on a cross-holding cycle. What remains is the Gauss-Jordan route that Mohri attributes to Lehmann (p.2, p.6). For a linear program (at most one IDB atom per body, Abo Khamis p.19), the grounded program is x = A x + b with A and b non-negative rationals. The least solution, read as the limit of naive iteration, is the series b + A b + A^2 b + ... . When that series converges it equals (I - A)^-1 b. Fraction-exact Gauss-Jordan computes it in O(n^3) rational operations, with n the number of ground IDB tuples in one strongly connected component.
- Abo Khamis et al. confirm the linear-system route (Section 5.5, pp.35-36). A linear program grounds to F(X) = AX + B. After q+1 rounds, naive evaluation computes B + AB + ... + A^q B (p.35). "Gaussian elimination method, which coincides with the Floyd-Warshall-Kleene algorithm [52, 72], computes the closure A* of an N x N matrix in O(N^3) time, in a closed semiring" (p.36); [52] is Lehmann. Their Theorem 5.22 (p.36) covers p-stable POPS, with lfp computable in O(pN + N^3). The rationals are neither closed nor p-stable, so their theorem does not cover them. What carries over is the algorithm, with a* = 1/(1 - a), defined only for a < 1. That carrying-over is my step, not theirs.
- Abo Khamis Section 5.4 (p.34-35) also supports computing by ground strongly connected component. Ground variables that are neither on a cycle nor downstream of one converge in N0 steps in any POPS: "the convergence of a non-recursive grounded program ... follows directly from the fact that its graph is acyclic" (p.35). Values on and below a cycle are where convergence depends on the semiring.
- **Unverified by any source read here.** The series for a non-negative A converges iff the spectral radius of A is below 1. A safe test is that Gaussian elimination on I - A, without pivoting, meets only positive pivots. Both are standard linear algebra (M-matrix theory), but I have not read a source for them in this job. Lehmann 1977 or a matrix-analysis text must confirm both before the solver PR merges. For ownership data the condition holds when every company has some holder outside the cycle, so that the stakes held inside the cycle sum to less than 1.
- **Not covered:** non-linear recursion, such as T :- T, T. The grounded system is then polynomial, not linear. Abo Khamis et al. mention Newton's method (Esparza et al.) and call each Newton step an inner fixpoint computation (p.2-3). It stays out of the design.

## 4. Keeping provenance finite under recursion

Sources: Green 2007 notes, Abo Khamis 2021 notes, and the provenance-semiring code.

- With one source variable per input fact, the full provenance of a recursive program is a formal power series in N_inf[[X]], not a polynomial (Green notes, p.6). Under recursion, gap (b) ("all derivations") is infinite in general, because a cycle gives infinitely many derivation trees.
- 0-stable (absorptive) semirings converge in at most N naive steps (Abo Khamis Theorem 1.2, p.5; definition p.25). The Green notes say the absorptive algorithm "terminates even without omega-continuity" (p.7).
- The finite option for recursion is minimal witnesses. A value is an antichain of sets of source variables. Plus is union followed by subset-minimisation; times is pairwise union followed by minimisation. One is {{}} and zero is {}. Then 1 + a = 1, because the empty witness subsumes every other witness. So the semiring is 0-stable, and naive evaluation over it terminates in at most N rounds by Theorem 1.2. (The construction and the 0-stability check are my own arithmetic. `why_provenance` and `normalize_why_supports` compute the same object from a finished polynomial: projections.py:82-121.)
- What is lost relative to N[X]: the coefficients (how many derivations), the exponents (how often one source is reused), and every non-minimal witness set. Counts and exact multiplicities come only from N[X] or N on non-recursive programs, or on data whose grounded graph has no cycle.
- provenance-semiring today offers minimal witnesses only as a projection of a finished polynomial (projections.py:82-100). That projection needs the polynomial first, and the polynomial is infinite under recursion. The package needs a small new closed type, a minimal-witness semiring value with `+` and `*`. That type belongs in provenance-semiring, not in Gunray.

## 5. Stratified negation and comparisons under annotation

- Green et al. cover positive algebra only. Negation and difference "require different algebraic treatment" (notes, p.0, p.8-9).
- Abo Khamis et al. split the vocabulary in two. Value-carrying relations are interpreted in the semiring, and Boolean relations appear only in a first-order condition Phi that filters valuations (Definition 2.5, p.9). Phi is gone after grounding (p.10). Phi can therefore hold comparisons on key columns, Boolean EDBs, and anything from a lower stratum, negation included. It filters which body matches contribute and never contributes a value itself.
- Mixing value spaces with non-monotone maps "needs to be stratified" (p.23). Company control applies a threshold on an annotation inside recursion, and the authors say it falls outside their polynomial convergence results (p.23).
- Semi-naive "immediately extends to stratified datalog° ..., by applying the algorithm to each stratum" (Abo Khamis 6.4, p.41). Their treatment of unstratified negation (Section 7, p.42) uses the three-valued POPS THREE and the well-founded model. It is about Boolean truth values, not numeric annotations, and its body (p.43 on) was not read. Negation inside a recursive annotated stratum is outside this feature.
- Their differential rule (Theorem 6.5, p.40-41) is proved using idempotence ("E (+) E = E", p.41), so it does not carry over to N or the rationals as stated. The design's own semi-naive for non-idempotent semirings has to be checked against naive evaluation by test (see Design).

Rule for Gunray:
- Negated atoms and comparisons may appear in an annotated rule only as Phi.
- A negated atom must name a predicate in a strictly lower stratum; stratify.py:46-49 already enforces this. It tests the support of that relation (annotation is not zero).
- A comparison may read key columns. It may also read an annotation that was finished in a lower stratum and is exposed as a Boolean-side value. It may never read an annotation of the stratum being computed.
- Thresholds such as "control if the stake exceeds 1/2" run as an ordinary Boolean rule in a higher stratum, over the finished rational annotation.

## 6. Gunray today: the seam

Files read: CLAUDE.md, ARCHITECTURE.md (overview and module list), README.md (derivation-trace section), src/gunray/evaluator.py, relation.py, schema.py, types.py, semantics.py, stratify.py, trace.py (lines 1-80), compiled.py (definitions list only), adapter.py (dispatch lines). In reviews/2026-04-16-full-review/SUMMARY.md I grepped only the evaluator and trace items. Its evaluator line numbers (evaluator.py:622-628, :668-672) are stale against the current 347-line file.

What Gunray does now:
- Values. `Scalar = str | int | float | bool` (types.py:8, duplicated at schema.py:20). Value terms are only `Variable | Constant | AddExpression | SubtractExpression` (types.py:47). semantics.py:38-58 defines + and - for int and float only. There is no exact rational and no multiplication.
- Relations are sets. `IndexedRelation` stores `set[tuple]` (relation.py:12), and `add` returns False on a duplicate row (relation.py:30-31). No value is attached to a row.
- Alternatives are dropped. `_apply_rule` skips a derived row already in the model (evaluator.py:194-195). `_apply_compiled_rule` does the same (evaluator.py:307-308). The derivation map records one proof step "at first insertion" (evaluator.py:200-204, citing Zhao et al. Def. 2.1). The README confirms "It records the first successful application, which can depend on evaluation order" (README.md:129-130). That one line is gaps (b) and (c): set semantics throws away every second derivation, so nothing can be summed or counted.
- Semi-naive is set difference. Iteration stops when every delta is empty (evaluator.py:114, :165-166). The old-only relation is `model.difference(delta)` (evaluator.py:122-125, relation.py:107-110). Each recursive body position takes its turn as the delta position (evaluator.py:127-151).
- Stratification uses predicate SCCs and rejects negative cycles (stratify.py:19-78). Strata run in topological order (evaluator.py:82-84).
- Dispatch: `GunrayEvaluator.evaluate` routes `Program` to `SemiNaiveEvaluator` and `DefeasibleTheory` to the defeasible engine (adapter.py:77-79, by `isinstance`). Closure policies go to `ClosureEvaluator` (ARCHITECTURE.md:10-18).
- Dependencies: gunray's runtime dependency is pyyaml only (pyproject.toml). provenance-semiring is not a dependency yet.

What provenance-semiring already gives (README.md and src read):
- `ProvenancePolynomial` (N[X]) with canonical + and times (polynomial.py:98-113).
- A `Homomorphism` protocol with members `zero`, `one`, `add`, `mul`, `variable` (homomorphism.py:21-32), and `evaluate` (homomorphism.py:35-47).
- Projections: `why_provenance` (minimal squarefree supports, projections.py:82-100), `derivation_count`, `boolean_presence`, `tropical_cost` (projections.py:124-154).
- It has no closed "why" semiring whose values combine under + and times without passing through a full polynomial. Q4 explains why recursion needs one.

The seam:
- A new evaluator beside `SemiNaiveEvaluator`, not a mode inside it. It reuses `parse_program`, `_normalize_rules`, `_validate_program`, `stratify`, `_order_positive_body` and the body-match iterators in `_internal.py`. Only the head step changes: instead of "skip if present" (evaluator.py:194), it adds the product of the matched body annotations into the head's annotation. A head counts as changed only when its annotation changed.
- Unchanged: the parser grammar for keys, `stratify`, `IndexedRelation` indexes (an annotated relation keeps a `dict[row, value]` next to an `IndexedRelation` of its support), `DefeasibleEvaluator`, `ClosureEvaluator`, `Model` and the set-valued API.
- Exit criteria (CLAUDE.md:48-50): unit suite, conformance suite, pyright strict and ruff all green. The conformance suite drives `Program` through `GunrayConformanceEvaluator` (README.md:314-315). Because the new evaluator is a separate entry point, conformance is unaffected by construction. Its own test is that the Boolean semiring reproduces `SemiNaiveEvaluator`'s model on the conformance programs that have no negation.
- CLAUDE.md:107-110: new non-trivial algorithms need paper, section and page citations from the first commit.

## Design

### Verdict on the hypothesis

- Right for positive non-recursive programs. One feature, annotated evaluation over a commutative semiring (Green Definition 3.2, p.2), closes all three gaps: (a) through the value type, (b) through N[X] or minimal witnesses, and (c) through N.
- Partly wrong for recursion. Which semiring is chosen decides whether evaluation terminates at all (Abo Khamis Theorem 1.2, p.5).
  - Exact rationals with + and x are not stable. Iteration never terminates on a cross-holding cycle (Q2), so rationals need a separate exact linear solve (Q3).
  - Full provenance N[X] is infinite on a cycle. It has to be replaced by the absorptive minimal-witness semiring (Q4).
  - N (counts) diverges on a cycle (Abo Khamis p.22, p.24).
- So the feature is one evaluator, plus a per-semiring rule for what happens on a grounded cycle.

### Smallest change

1. **Semiring protocol.** Gunray takes provenance-semiring as a dependency and reuses its `Homomorphism` protocol shape (zero, one, add, mul; homomorphism.py:21-32), with one extra class attribute that states the semiring's convergence behaviour:

   ```python
   class Semiring(Protocol[K]):
       zero: K; one: K
       def add(self, a: K, b: K) -> K: ...
       def mul(self, a: K, b: K) -> K: ...
       stability: Literal["absorptive", "none"]  # Abo Khamis Def 5.1 p.24: 0-stable or not stable
   ```

   Shipped instances: `BOOLEAN` (absorptive), `NATURAL` (none), `RATIONAL` (`fractions.Fraction`, none), `PROVENANCE` (`ProvenancePolynomial`, none) and `WHY` (minimal witnesses, absorptive; the new type in provenance-semiring).
2. **Annotated input and output.** Facts arrive as a mapping from row to value, and the model comes back the same way. Rule text does not change: a body multiplies, alternatives and projected-away variables add (Green Definition 3.2, p.2).

   ```python
   @dataclass(frozen=True, slots=True)
   class AnnotatedProgram:
       facts: Mapping[str, Mapping[FactTuple, K]]
       rules: list[str]
   class AnnotatedModel(Generic[K]):
       facts: Mapping[str, Mapping[FactTuple, K]]   # only non-zero annotations (Green p.2 finite support)
   AnnotatedEvaluator().evaluate(program, semiring=RATIONAL) -> AnnotatedModel[Fraction]
   ```

   The rule text needs no new syntax. Weights live in annotations, not in columns, so gap (a) no longer requires multiplication in rule terms, and `Scalar` stays as it is. Provenance is `PROVENANCE` or `WHY` with one variable per input fact, the caller passing `derive_source_variable_id(...)` values as the fact annotations (provenance-semiring README).
3. **Evaluation.**
   - Stratify with stratify.py unchanged.
   - Inside each stratum, ground over the support and build the dependency graph between ground IDB tuples.
   - Run semi-naive with value residuals, following Mohri's generic algorithm (p.9-10). The delta is the value added since a tuple was last processed, not the set of new rows.
   - For a body with several recursive atoms, the existing override pattern (evaluator.py:137-140: delta at position i, old-only before it, full model after it) is the expansion of the product of (old + delta), which holds in any commutative semiring. That is my algebra; the test "semi-naive equals naive" below checks it.
   - Stop when every residual is zero.
4. **Per-semiring rule on cycles.** Grounded tuples are computed one strongly connected component at a time, in topological order.
   - Absorptive semirings (`BOOLEAN`, `WHY`): iterate. Termination within N rounds is Theorem 1.2's third item (p.5).
   - Non-stable semirings (`NATURAL`, `PROVENANCE`): an acyclic component is computed exactly. A cyclic component with any nonzero cycle weight raises `NonConvergentAnnotationError(predicate, tuples_in_cycle)`.
   - `RATIONAL`: a cyclic component is solved exactly (decision below).
5. **Decision for rational cycles (recommendation: solve, do not refuse).** Refusing would remove the case econtop exists to answer, loops of holdings.
   - For a linear stratum (Abo Khamis p.19), solve x = A x + b on the component with `Fraction` Gauss-Jordan. This is the algebraic-path route Mohri attributes to Lehmann, correct without idempotence (Mohri p.2, p.6).
   - Raise `NonConvergentAnnotationError` when a pivot of I - A is not positive (divergent series; see the unverified note in Q3) or when the stratum is non-linear.
   - Until the solver lands, `RATIONAL` follows the refusal rule in item 4.
6. **Staying out of the other engines.** `AnnotatedEvaluator` is a new class in a new module. `GunrayEvaluator` dispatches to it only on `isinstance(item, AnnotatedProgram)`, beside the existing `Program` and `DefeasibleTheory` branches (adapter.py:77-79). It imports nothing from defeasible.py or closure.py and changes nothing in evaluator.py except moving shared helpers into `_internal.py` (CLAUDE.md:87-89).
7. **Derivations (gap b) without a semiring.** `capture_derivations` keeps meaning "first step". All derivations is `PROVENANCE` on non-recursive data and `WHY` on recursive data. The trace is not widened.

### Tests, each tied to the definition it checks

- `test_union_is_plus`, `test_join_is_times`, `test_projection_sums`: Green Definition 3.2, p.2. Run on every shipped semiring with hypothesis-generated K-relations.
- `test_homomorphism_commutes`: Green Proposition 3.5, p.3. Evaluating in `PROVENANCE` and then applying `evaluate(poly, hom)` gives the same result as evaluating directly in `NATURAL`, `BOOLEAN` and tropical, on non-recursive programs.
- `test_boolean_matches_seminaive`: the B instance of K-relations is ordinary set semantics (Green p.3-4). On every negation-free conformance program, the support of the `BOOLEAN` model equals `SemiNaiveEvaluator`'s model.
- `test_seminaive_equals_naive`: Abo Khamis Algorithm 1, p.19, against Mohri's residual algorithm, p.9-10. Hypothesis checks this on acyclic data for `NATURAL` and `RATIONAL`, and on all data for `WHY`.
- `test_natural_cycle_refused`: Abo Khamis Example 4.2, p.22. Their bill-of-material graph (Fig. 2(b): costs 1, 1, 1, 10) under `NATURAL` raises `NonConvergentAnnotationError` naming T(a) and T(b). The same graph with the a/b cycle removed gives T(c) = 11 and T(d) = 10, the values the paper reports for those tuples.
- `test_why_terminates_on_cycle`: Abo Khamis Theorem 1.2 third item, p.5 (0-stable converges in N steps). On a 3-cycle, the rounds taken are at most the number of ground IDB tuples.
- `test_why_equals_projection_on_acyclic`: on acyclic data, `WHY` evaluation equals `why_provenance(PROVENANCE result)` (projections.py:82-100).
- `test_two_company_cross_holding` (computed by hand). Company A owns 3/5 of B, and B owns 3/10 of A. Rules: `own(X,Y) :- stake(X,Y).` and `own(X,Y) :- stake(X,Z), own(Z,Y).` (linear). The grounded system is own = S + S own with S = [[0, 3/5], [3/10, 0]], so own = (I - S)^-1 S. det(I - S) = 1 - 9/50 = 41/50, and (I - S)^-1 = (50/41) [[1, 3/5], [3/10, 1]]. Multiplying out gives exactly:
  - own(A,B) = 30/41
  - own(A,A) = 9/41
  - own(B,A) = 15/41
  - own(B,B) = 9/41

  Series check for own(A,B): 3/5 (1 + r + r^2 + ...) with cycle weight r = (3/5)(3/10) = 9/50, giving (3/5)(50/41) = 30/41. Before the solver PR, the same input raises `NonConvergentAnnotationError`. After it, the result must be these exact `Fraction`s.
- `test_divergent_rational_cycle_refused`: cycle weight r = 2 (S = [[0, 2], [1, 0]]). The series diverges, and the solver must raise rather than return the finite value (I - S)^-1 S, which is negative here. This is the Q3 pivot test.
- `test_negation_only_lower_stratum`, `test_comparison_on_current_annotation_rejected`: Abo Khamis Definition 2.5, p.9 (Phi is Boolean only) and p.23 (thresholds on annotations break the polynomial results).

### Order of work (independent PRs against main, never stacked)

1. **provenance-semiring: minimal-witness semiring type.** Closed `+` and `*`, absorptive, plus a test that it is the image of `ProvenancePolynomial` under a homomorphism on finite polynomials. Independent of Gunray.
2. **gunray: `AnnotatedEvaluator` for non-recursive and acyclic data.** Ships `BOOLEAN`, `NATURAL`, `RATIONAL` and `PROVENANCE`, with refusal on any cyclic component. It depends only on the provenance-semiring release already published, so `PROVENANCE` uses the existing polynomial. Tests: Green Definition 3.2 and Proposition 3.5, the Boolean equivalence, `test_natural_cycle_refused`, and the refusal form of the cross-holding test.
3. **gunray: `WHY` on cycles.** Once PR 1 is released, add the `WHY` instance and the absorptive iteration path. If it is opened before PR 1 is released, it pins the new provenance-semiring version itself.
4. **gunray: exact linear solve for `RATIONAL` cyclic components.** Gauss-Jordan in `Fraction`, the pivot test and the cross-holding exact values. It changes only the `RATIONAL` branch of item 4. Its merge waits on a read of Lehmann 1977, or a matrix text, for the convergence test.

PR 1 is independent of the others. PRs 3 and 4 each extend the module that PR 2 creates, so each is branched from main after PR 2 merges, never stacked on PR 2's branch. PRs 3 and 4 are independent of each other.

## What stays out

- Negation, and comparisons on annotations, inside a recursive annotated stratum (Green p.0, p.8-9; Abo Khamis p.23). Abo Khamis Section 7 (THREE) is unread.
- Non-linear recursion over `RATIONAL` (needs Newton or polynomial solving; Abo Khamis p.2-3). It is refused.
- Aggregates beyond semiring sum (min, max, avg as separate operators). Tropical min-plus fits as just another semiring if wanted later.
- Annotated defeasible reasoning and closure. Neither engine changes.
- Arithmetic on values in rule terms (`Scalar` and semantics.py stay as they are). Weights are annotations.
- Floats as annotations. They are excluded on purpose: equality-based termination and the exact test values need `Fraction`.
- Interpreted functions that grow the key space (Abo Khamis p.23: they break the fixed-domain grounding).

## Risks

- **Walks versus simple paths.** The program sums over all walks, so own(A,A) = 9/41 is A's indirect stake in itself through the loop. Whether econtop's economics wants that quantity, or a Leontief-style adjustment that removes self-ownership, is a modelling decision outside this paper set. Check it against econtop's sources before PR 4.
- **The convergence test for rational solves is not yet backed by a source read here** (Q3). Lehmann 1977 was not retrieved.
- **Abo Khamis read partially.** Printed pp.1-15, 17-25 and 34-42 were read; p.16, pp.26-33 and pp.43-55 were not. The body of Section 7 (negation) is unread. Their semi-naive is proved only for idempotent dioids (p.38-39), so for N and the rationals the residual design rests on Mohri pp.9-10.
- **Green's Datalog algorithms (p.7) are known only from thin existing notes.** Read the paper's Datalog pages (p.5-7) themselves before PR 3 claims an algorithm from them.
- **Grounded SCCs cost memory.** Building the tuple-level dependency graph is O(ground tuples + rule firings). Gauss-Jordan is cubic in the component size (Mohri p.6). A dense ownership component of 10^4 companies is 10^12 rational operations, so PR 4 must state a component-size limit and refuse above it with a named error.
- **Zhao et al. not read.** The derivation trace stays first-step only, as the README states; nothing here changes it.
