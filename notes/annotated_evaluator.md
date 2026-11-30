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
