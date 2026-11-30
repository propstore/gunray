# feat/rational-cycle-solve

## Goal

Design item 4 of `reports/design-annotated-datalog.md`: solve cyclic ground
components exactly under `RATIONAL` when they are linear in their own tuples,
with the pivot test from `reports/sources-rational-loop-solve.md`.

## State

Built and tested: `OrderedFieldSemiring`, `_solve_linear_component`, the
`max_solve_size` argument (default 100), `AnnotationSolveLimitError`, the
`reason` on `NonConvergentAnnotationError`, tests, README, ARCHITECTURE and
`notes/annotated_evaluator.md`. Committed on this branch; push and pull
request are the lead's.

## Decisions and why

- Opt-in by sub-protocol, not a third `Stability` value: the solve needs
  `sub`, `div` and a sign test the `Semiring` protocol lacks, and
  `RATIONAL` is still not stable. `Semiring` itself is unchanged, so the
  concurrent minimal-witness semiring (absorptive branch) merges cleanly.
- Node order: the component sorted by (predicate, repr(arguments)), the
  order the existing error already uses. For I minus a non-negative
  matrix the order does not change the verdict (sources report, question 2,
  reader's step).
- Default limit 100 from measured dense timings (2.75 s at 100, 42 s at
  200); table in `notes/annotated_evaluator.md`.
- Negative coefficients are refused: Corollary 3.2 needs a Z-matrix.

## Surprises

- Dev tools are the `dev` optional extra: `uv run --frozen --extra dev ...`.
- `test_every_non_absorptive_semiring_refuses_a_cycle` used weight-1
  stakes; under the solve the RATIONAL case is still refused, at a zero
  pivot, so it became its own test.

## Next step

Self-loop-corrected ownership (Vitali et al. 2011 Eq. 12-15, p. 21) is not
computed; it would be a separate design decision.
