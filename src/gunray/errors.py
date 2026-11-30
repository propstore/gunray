"""Gunray error types with conformance-suite-compatible error codes."""

from __future__ import annotations

from .types import GroundAtom


class GunrayError(Exception):
    """Base class for evaluator errors."""

    code = "gunray_error"
    rule_text: str | None = None


class ParseError(GunrayError):
    """Raised when a rule string cannot be parsed."""

    code = "parse_error"


class SafetyViolationError(GunrayError):
    """Raised when a rule violates Datalog safety conditions."""

    code = "safety_violations"


class UnboundVariableError(GunrayError):
    """Raised when a head variable is not range-restricted."""

    code = "unbound_variable"


class ArityMismatchError(GunrayError):
    """Raised when a predicate is used with inconsistent arities."""

    code = "arity_mismatch"


class CyclicNegationError(GunrayError):
    """Raised when a program contains recursive negation."""

    code = "cyclic_negation"


class ContradictoryStrictTheoryError(GunrayError):
    """Raised when Pi (strict rules plus facts) is contradictory."""

    code = "contradictory_strict_theory"


class DuplicateRuleId(GunrayError):
    """Raised when a defeasible theory repeats a rule id across sections."""

    code = "duplicate_rule_id"


class NonConvergentAnnotationError(GunrayError):
    """Raised when annotated evaluation meets a ground cycle it cannot finish.

    Naive evaluation over a semiring that is not stable never reaches a
    fixpoint on a cycle: over N the values on the cycle grow without bound
    (Abo Khamis et al. 2021, Example 4.2, p. 22; Theorem 1.2, p. 5).
    ``atoms`` are the ground tuples of the strongly connected component.
    """

    code = "non_convergent_annotation"

    def __init__(self, atoms: tuple[GroundAtom, ...]) -> None:
        self.atoms = atoms
        named = ", ".join(
            f"{atom.predicate}({', '.join(repr(value) for value in atom.arguments)})"
            for atom in atoms
        )
        super().__init__(
            "Annotated evaluation does not terminate on a cyclic component under a "
            "semiring that is not absorptive (Abo Khamis et al. 2021, Theorem 1.2, "
            f"p. 5): {named}"
        )
