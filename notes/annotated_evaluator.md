# Annotated (semiring) evaluator — checkpoint

**Date:** 2026-11-29
**Design:** `reports/design-annotated-datalog.md`, "Order of work" item 2.
**Branch:** `feat/annotated-evaluator`.

## What landed

- `src/gunray/annotated.py`: `AnnotatedEvaluator`, `AnnotatedProgram`,
  `AnnotatedModel`, the `Semiring` protocol and `BOOLEAN`, `NATURAL`,
  `RATIONAL` (`Fraction`), `PROVENANCE` (`ProvenancePolynomial`).
- `NonConvergentAnnotationError` in `errors.py`, carrying the ground
  atoms of the refused component.
- `GunrayEvaluator.evaluate(AnnotatedProgram, semiring=...)` dispatch.
- The semi-naive delta/old/full rewrite moved from `evaluator.py` into
  `_internal._seminaive_delta_overrides`; both engines use it.
- `provenance-semiring` (propstore/provenance-semiring 0.2.0, which
  already contains the minimal-witness type) pinned by git commit as a
  runtime dependency.

## How evaluation works

Per stratum: set-semantic semi-naive grounding records every ground rule
instance once (not deduplicated: a duplicate would be summed twice).
Annotations are then computed by ground strongly connected component in
dependency order. Acyclic component: one pass (Abo Khamis 2021 §5.4
pp. 34-35). Cyclic component: naive iteration if the semiring is
absorptive (Theorem 1.2 p. 5), otherwise `NonConvergentAnnotationError`.

## Where it departs from the design text, and why

- No value residuals (design item 3, Mohri pp. 9-10). Every value in
  this step is computed on an acyclic ground graph, where one pass in
  dependency order is exact; residuals belong to whichever later step
  iterates a non-idempotent semiring.
- The error carries ground atoms, not `(predicate, tuples)`: a ground
  component can span predicates under mutual recursion.
- The two-company cross-holding grounds to two cycles (one per owned
  company), {own(a,a), own(b,a)} and {own(a,b), own(b,b)}, not one
  four-tuple component.
- "Comparison on an annotation" has no syntax: annotations are not
  columns, so the only way to write one is an extra column, which arity
  validation rejects.

## Next steps (design items 3 and 4)

- `WHY` (minimal witnesses) is another absorptive semiring: the pinned
  provenance-semiring 0.2.0 already ships the type, so it needs only a
  `Semiring` instance and the existing absorptive branch.
- Exact `RATIONAL` solve: a branch before the raise in
  `_annotate_stratum` for cyclic components, Gauss-Jordan in `Fraction`.
  The exact cross-holding answers are in `tests/test_annotated.py`.

## 2026-11-29: exact solve of linear cyclic components (design item 4)

**Branch:** `feat/rational-cycle-solve`. Sources:
`reports/sources-rational-loop-solve.md` and the notes it names.

- `OrderedFieldSemiring` (sub-protocol of `Semiring`: `sub`, `div`,
  `positive`), runtime-checkable; `RATIONAL` implements it. One new
  branch in `_annotate_stratum` calls `_solve_linear_component`.
  `stability` stays `"none"` for `RATIONAL`: naive iteration still does
  not terminate, the solve replaces it. A flag alone could not be acted
  on without the evaluator hard-coding `Fraction` arithmetic; the
  sub-protocol carries the operations and leaves `Semiring` unchanged.
- Validity: A >= 0 entrywise, then elimination of I - A in sorted node
  order, no row exchanges, every pivot > 0 (Fujimoto and Ranade 2004,
  Corollary 3.2, p. 62; pivot = ratio of leading principal minors,
  p. 61). The divergence direction (failed pivot means the series
  diverges) rests on Caravelli 2025 p. 142, a proof sketch only.
- Refusals: non-positive pivot, negative coefficient, a rule instance
  with two or more body tuples inside the component (not linear): all
  `NonConvergentAnnotationError` with a `reason`. Component larger than
  `max_solve_size`: `AnnotationSolveLimitError`.
- The answer is the all-derivation-paths sum (integrated ownership,
  Vitali et al. 2011 SI p. 17), which overstates control on loops
  (p. 18); the self-loop correction (p. 21) is not computed.

Timings behind `DEFAULT_MAX_SOLVE_SIZE = 100` (whole `evaluate` call on
`x(I) :- c(I). x(I) :- w(I, J), x(J).`, Python 3.12, this machine):

| component | tuples | seconds | largest denominator |
|---|---|---|---|
| dense, w(i,j) = k/(10n), k in 1..9 | 10 | 0.01 | 20 digits |
| dense | 25 | 0.04 | 59 digits |
| dense | 50 | 0.26 | 134 digits |
| dense | 75 | 0.98 | 215 digits |
| dense | 100 | 2.75 | 300 digits |
| dense | 150 | 13.84 | 476 digits |
| dense | 200 | 42.15 | 659 digits |
| ring, w(i, i+1 mod n) = 1/2 | 100 | 0.03 | |
| ring | 1000 | 2.70 | |
| ring | 3000 | 28.89 | |

Dense cost grows faster than n^3 because the denominators grow with n.

## 2026-11-29: `WHY` on cycles (design item 3, branch `feat/why-on-cycles`)

- `WHY: Semiring[MinimalWitnessBasis]` in `annotated.py`, stability
  `"absorptive"`, operations delegated to provenance-semiring 0.2.0's
  `MinimalWitnessBasis`. `_annotate_stratum` is unchanged: the existing
  absorptive branch iterates `WHY` on cyclic components.
- Inputs are named as for `PROVENANCE`: each fact is annotated with
  `MinimalWitnessBasis.variable(derive_source_variable_id(...))`.
- On cycles: `NATURAL` and `PROVENANCE` refuse, `BOOLEAN` and `WHY`
  iterate, `RATIONAL` solves linear components (section above).
- Tests in `tests/test_annotated_why.py`: semiring laws and 0-stability
  on the instance; equality with the minimal-witness image of
  `PROVENANCE` on acyclic data (Green Proposition 3.5); on cyclic data,
  witnesses are minimal and sufficient (checked in `BOOLEAN` on the
  reduced input) and, on small generated graphs, exactly the minimal
  deriving subsets of the input; the round bound of Theorem 1.2 holds
  and is met with equality on a single cycle.
- Round count: the loop makes one more pass than the number of rounds
  that change a value, the pass that confirms the fixpoint. The bound
  in the docstring (component size) is on the changing rounds, as in
  Theorem 1.2 ("converges in N steps": J(N) = J(N+1)).
