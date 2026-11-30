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


def format_ground_atom(atom: GroundAtom) -> str:
    """Render a ground atom as ``p('a', 1)`` for error messages."""

    return f"{atom.predicate}({', '.join(repr(value) for value in atom.arguments)})"


def _name_atoms(atoms: tuple[GroundAtom, ...]) -> str:
    return ", ".join(format_ground_atom(atom) for atom in atoms)


class NonConvergentAnnotationError(GunrayError):
    """Raised when annotated evaluation meets a ground cycle it cannot finish.

    Naive evaluation over a semiring that is not stable never reaches a
    fixpoint on a cycle: over N the values on the cycle grow without bound
    (Abo Khamis et al. 2021, Example 4.2, p. 22; Theorem 1.2, p. 5).
    ``atoms`` are the ground tuples of the strongly connected component.
    ``reason`` says why the component was refused when the semiring has an
    exact solve for cyclic components and that solve does not apply: the
    component is not linear in its own tuples, or the sum over all
    derivation paths does not converge.
    """

    code = "non_convergent_annotation"

    def __init__(self, atoms: tuple[GroundAtom, ...], reason: str | None = None) -> None:
        self.atoms = atoms
        self.reason = reason
        if reason is None:
            reason = (
                "Annotated evaluation does not terminate on a cyclic component under a "
                "semiring that is not absorptive (Abo Khamis et al. 2021, Theorem 1.2, "
                "p. 5)"
            )
        super().__init__(f"{reason}: {_name_atoms(atoms)}")


class AnnotationSolveLimitError(GunrayError):
    """Raised when a cyclic component is larger than the exact solve allows.

    The exact solve eliminates a dense system in exact arithmetic, whose cost
    grows with the cube of the component size and with the size of the
    numbers. ``atoms`` are the component's ground tuples and ``limit`` the
    largest component the caller allowed.
    """

    code = "annotation_solve_limit"

    def __init__(self, atoms: tuple[GroundAtom, ...], limit: int) -> None:
        self.atoms = atoms
        self.limit = limit
        super().__init__(
            f"Cyclic component of {len(atoms)} ground tuples exceeds the exact solve "
            f"limit of {limit} tuples (raise max_solve_size to allow it): "
            f"{_name_atoms(atoms)}"
        )
