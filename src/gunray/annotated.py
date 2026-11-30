"""Positive Datalog over semiring-annotated relations.

A K-relation maps each tuple to an element of a commutative semiring K, with
finitely many tuples mapped to a non-zero element. Union adds annotations,
join multiplies them, and projection sums the annotations of the tuples that
project to the same tuple (Green, Karvounarakis, and Tannen 2007,
Definition 3.2, p. 2). A rule body is a join followed by a projection onto
the head, and several rules for one head are a union, so the annotation of a
derived tuple is its input annotation plus, over every ground instance of
every rule with that head, the product of the body annotations. That is the
grounded program of Abo Khamis et al. 2021, eq. 13, p. 10, and eq. 27, p. 20.

Evaluation runs stratum by stratum. Inside a stratum the support is found by
set-semantic semi-naive evaluation, which records each ground rule instance
exactly once; the annotations are then computed one strongly connected
component of the ground dependency graph at a time, in dependency order.

- An acyclic component is one tuple whose body tuples are all finished, so
  its annotation is computed once. Non-recursive ground variables converge
  in any semiring (Abo Khamis et al. 2021, Section 5.4, pp. 34-35).
- A cyclic component under an absorptive (0-stable) semiring runs naive
  evaluation (Abo Khamis et al. 2021, Algorithm 1, p. 19) on that component,
  with everything below it fixed (Lemma 3.2, p. 15). It converges in at most
  as many rounds as the component has tuples (Theorem 1.2, p. 5).
- A cyclic component under any other semiring raises
  ``NonConvergentAnnotationError``: naive evaluation over N never terminates
  on a cycle (Example 4.2, p. 22), and neither does it over the non-negative
  rationals, whose partial sums 1 + c + ... + c^p never repeat for 0 < c < 1
  (Definition 5.1, p. 24).

Negated atoms and comparisons filter which body matches contribute and never
contribute a value (the condition Phi of Abo Khamis et al. 2021,
Definition 2.5, p. 9). A negated atom names a predicate of a strictly lower
stratum (``stratify``) and tests its support. A comparison reads key columns
only: annotations are not columns, so rule text cannot name one.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Generic, Literal, Protocol, TypeVar, cast

from provenance_semiring import ProvenancePolynomial

from ._internal import (
    RelationModel,
    RelationOverrides,
    _constraints_hold,
    _iter_positive_body_matches_from_ordered_atoms,
    _negative_body_holds,
    _normalize_rules,
    _order_positive_body,
    _seminaive_delta_overrides,
    _validate_program,
)
from .errors import NonConvergentAnnotationError
from .parser import ground_atom, parse_program
from .relation import IndexedRelation
from .schema import FactTuple, NegationSemantics
from .schema import Program as SchemaProgram
from .stratify import stratify
from .types import GroundAtom, Rule

K = TypeVar("K")

Stability = Literal["absorptive", "none"]
"""Abo Khamis et al. 2021, Definition 5.1, p. 24: ``"absorptive"`` is
0-stable (1 + a = 1 for every a, p. 25); ``"none"`` is not stable."""


class Semiring(Protocol[K]):
    """A commutative semiring, with its stability on ground cycles.

    The operations follow provenance-semiring's ``Homomorphism`` protocol
    (zero, one, add, mul).
    """

    @property
    def zero(self) -> K: ...

    @property
    def one(self) -> K: ...

    @property
    def stability(self) -> Stability: ...

    def add(self, left: K, right: K) -> K: ...

    def mul(self, left: K, right: K) -> K: ...


class _BooleanSemiring:
    """B = ({false, true}, or, and): set semantics (Green et al. 2007, p. 3)."""

    @property
    def zero(self) -> bool:
        return False

    @property
    def one(self) -> bool:
        return True

    @property
    def stability(self) -> Stability:
        return "absorptive"

    def add(self, left: bool, right: bool) -> bool:
        return left or right

    def mul(self, left: bool, right: bool) -> bool:
        return left and right


class _NaturalSemiring:
    """N = (N, +, x): bag semantics, counting derivations (Green et al. 2007, p. 3)."""

    @property
    def zero(self) -> int:
        return 0

    @property
    def one(self) -> int:
        return 1

    @property
    def stability(self) -> Stability:
        return "none"

    def add(self, left: int, right: int) -> int:
        return left + right

    def mul(self, left: int, right: int) -> int:
        return left * right


class _RationalSemiring:
    """The non-negative rationals with + and x, exact in ``Fraction``.

    Annotations must be non-negative: a negative one could cancel to zero on
    a tuple that is in the support. Not stable: for 0 < c < 1 the sums
    1 + c + ... + c^p never repeat (Abo Khamis et al. 2021, Definition 5.1,
    p. 24), so cycles are refused.
    """

    @property
    def zero(self) -> Fraction:
        return Fraction(0)

    @property
    def one(self) -> Fraction:
        return Fraction(1)

    @property
    def stability(self) -> Stability:
        return "none"

    def add(self, left: Fraction, right: Fraction) -> Fraction:
        return left + right

    def mul(self, left: Fraction, right: Fraction) -> Fraction:
        return left * right


class _ProvenanceSemiring:
    """N[X], provenance polynomials (Green et al. 2007, p. 3)."""

    @property
    def zero(self) -> ProvenancePolynomial:
        return ProvenancePolynomial.zero()

    @property
    def one(self) -> ProvenancePolynomial:
        return ProvenancePolynomial.one()

    @property
    def stability(self) -> Stability:
        return "none"

    def add(self, left: ProvenancePolynomial, right: ProvenancePolynomial) -> ProvenancePolynomial:
        return left + right

    def mul(self, left: ProvenancePolynomial, right: ProvenancePolynomial) -> ProvenancePolynomial:
        return left * right


BOOLEAN: Semiring[bool] = _BooleanSemiring()
NATURAL: Semiring[int] = _NaturalSemiring()
RATIONAL: Semiring[Fraction] = _RationalSemiring()
PROVENANCE: Semiring[ProvenancePolynomial] = _ProvenanceSemiring()


@dataclass(frozen=True, slots=True)
class AnnotatedProgram(Generic[K]):
    """Datalog rules over annotated input facts.

    ``facts`` maps each predicate to a mapping from row to annotation. Rows
    annotated with the semiring's zero are not in the support.
    """

    facts: Mapping[str, Mapping[FactTuple, K]]
    rules: list[str]


@dataclass(frozen=True, slots=True)
class AnnotatedModel(Generic[K]):
    """Annotated least model: only non-zero annotations (finite support, Green p. 2)."""

    facts: Mapping[str, Mapping[FactTuple, K]]


@dataclass(frozen=True, slots=True)
class _GroundInstance:
    head: GroundAtom
    body: tuple[GroundAtom, ...]


class AnnotatedEvaluator:
    """Evaluate positive stratified Datalog over a commutative semiring."""

    def evaluate(
        self,
        program: AnnotatedProgram[K],
        *,
        semiring: Semiring[K],
    ) -> AnnotatedModel[K]:
        facts, parsed_rules = parse_program(
            SchemaProgram(
                facts={predicate: tuple(rows) for predicate, rows in program.facts.items()},
                rules=program.rules,
            )
        )
        rules = _normalize_rules(parsed_rules)
        _validate_program(facts, rules, NegationSemantics.SAFE)

        values: dict[GroundAtom, K] = {
            GroundAtom(predicate, tuple(row)): value
            for predicate, rows in program.facts.items()
            for row, value in rows.items()
            if value != semiring.zero
        }
        inputs = dict(values)
        support: RelationModel = {predicate: IndexedRelation() for predicate in facts}
        for atom in values:
            support[atom.predicate].add(atom.arguments)

        for predicates in stratify(rules):
            stratum_rules = [rule for rule in rules if rule.heads[0].predicate in predicates]
            if not stratum_rules:
                continue
            instances = _ground_stratum(support, stratum_rules)
            _annotate_stratum(predicates, instances, support, inputs, values, semiring)

        model: dict[str, dict[FactTuple, K]] = {}
        for atom, value in values.items():
            if value != semiring.zero:
                model.setdefault(atom.predicate, {})[atom.arguments] = value
        return AnnotatedModel(facts=model)


def _ground_stratum(support: RelationModel, rules: list[Rule]) -> list[_GroundInstance]:
    """Saturate the stratum's support and return every ground rule instance once.

    The loop is the set-semantic semi-naive evaluation of ``evaluator.py``.
    Instances are not deduplicated: their annotations are summed, so a
    duplicate would be counted twice. ``_seminaive_delta_overrides`` produces
    each body match once, which the annotated tests check against naive
    evaluation.
    """

    stratum_predicates = {rule.heads[0].predicate for rule in rules}
    delta = {
        predicate: IndexedRelation(support.get(predicate, IndexedRelation()).as_set())
        for predicate in stratum_predicates
    }
    instances: list[_GroundInstance] = []
    first_iteration = True
    while first_iteration or any(delta_relation for delta_relation in delta.values()):
        next_delta = {predicate: IndexedRelation() for predicate in stratum_predicates}
        previous_only = {
            predicate: support.get(predicate, IndexedRelation()).difference(delta_relation)
            for predicate, delta_relation in delta.items()
        }
        for rule in rules:
            for delta_position, overrides in _seminaive_delta_overrides(
                rule, stratum_predicates, delta, previous_only
            ):
                _ground_rule(rule, support, overrides, delta_position, next_delta, instances)
            if not first_iteration or any(
                atom.predicate in stratum_predicates for atom in rule.positive_body
            ):
                continue
            _ground_rule(rule, support, {}, None, next_delta, instances)
        if not any(delta_relation for delta_relation in next_delta.values()):
            return instances
        for predicate, rows in next_delta.items():
            bucket = support.setdefault(predicate, IndexedRelation())
            for row in rows:
                bucket.add(row)
        delta = next_delta
        first_iteration = False
    return instances


def _ground_rule(
    rule: Rule,
    support: RelationModel,
    overrides: RelationOverrides,
    preferred_first_index: int | None,
    next_delta: RelationModel,
    instances: list[_GroundInstance],
) -> None:
    ordered_atoms = _order_positive_body(
        rule.positive_body,
        support,
        overrides,
        preferred_first_index=preferred_first_index,
    )
    premises: dict[int, GroundAtom] = {}
    for binding in _iter_positive_body_matches_from_ordered_atoms(
        ordered_atoms, support, overrides, premises
    ):
        if not _constraints_hold(rule.constraints, binding):
            continue
        if not _negative_body_holds(rule.negative_body, binding, support):
            continue
        head = ground_atom(rule.heads[0], binding)
        body = tuple(premises[index] for index in range(len(rule.positive_body)))
        instances.append(_GroundInstance(head=head, body=body))
        if head.arguments not in support.get(head.predicate, IndexedRelation()):
            next_delta.setdefault(head.predicate, IndexedRelation()).add(head.arguments)


def _annotate_stratum(
    predicates: frozenset[str],
    instances: list[_GroundInstance],
    support: RelationModel,
    inputs: Mapping[GroundAtom, K],
    values: dict[GroundAtom, K],
    semiring: Semiring[K],
) -> None:
    bodies: dict[GroundAtom, list[tuple[GroundAtom, ...]]] = {}
    for instance in instances:
        bodies.setdefault(instance.head, []).append(instance.body)
    nodes = [
        GroundAtom(predicate, cast(FactTuple, row))
        for predicate in sorted(predicates)
        for row in sorted(support.get(predicate, IndexedRelation()), key=repr)
    ]
    dependencies = {
        node: [
            atom for body in bodies.get(node, ()) for atom in body if atom.predicate in predicates
        ]
        for node in nodes
    }

    def derive(atom: GroundAtom) -> K:
        total = inputs.get(atom, semiring.zero)
        for body in bodies.get(atom, ()):
            product = semiring.one
            for premise in body:
                product = semiring.mul(product, values[premise])
            total = semiring.add(total, product)
        return total

    for component in _strongly_connected_components(nodes, dependencies):
        if len(component) == 1 and component[0] not in dependencies[component[0]]:
            values[component[0]] = derive(component[0])
        elif semiring.stability == "absorptive":
            for atom in component:
                values[atom] = semiring.zero
            while True:
                updated = {atom: derive(atom) for atom in component}
                if all(updated[atom] == values[atom] for atom in component):
                    break
                values.update(updated)
        else:
            raise NonConvergentAnnotationError(
                tuple(sorted(component, key=lambda atom: (atom.predicate, repr(atom.arguments))))
            )


def _strongly_connected_components(
    nodes: Sequence[GroundAtom],
    dependencies: Mapping[GroundAtom, Sequence[GroundAtom]],
) -> list[list[GroundAtom]]:
    """Return the components of the dependency graph, dependencies first.

    Iterative form of Tarjan's algorithm (Tarjan 1972, SIAM J. Comput. 1(2),
    146-160), the construction ``stratify`` applies to predicates. A
    component is emitted only after every component it depends on, so the
    emission order is an evaluation order. Iterative because a ground
    dependency chain can be longer than Python's recursion limit.
    """

    index: dict[GroundAtom, int] = {}
    lowlink: dict[GroundAtom, int] = {}
    stack: list[GroundAtom] = []
    on_stack: set[GroundAtom] = set()
    components: list[list[GroundAtom]] = []
    for root in nodes:
        if root in index:
            continue
        index[root] = lowlink[root] = len(index)
        stack.append(root)
        on_stack.add(root)
        work = [(root, iter(dependencies.get(root, ())))]
        while work:
            node, children = work[-1]
            descended = False
            for child in children:
                if child not in index:
                    index[child] = lowlink[child] = len(index)
                    stack.append(child)
                    on_stack.add(child)
                    work.append((child, iter(dependencies.get(child, ()))))
                    descended = True
                    break
                if child in on_stack:
                    lowlink[node] = min(lowlink[node], index[child])
            if descended:
                continue
            work.pop()
            if work:
                parent = work[-1][0]
                lowlink[parent] = min(lowlink[parent], lowlink[node])
            if lowlink[node] == index[node]:
                component: list[GroundAtom] = []
                while True:
                    item = stack.pop()
                    on_stack.discard(item)
                    component.append(item)
                    if item == node:
                        break
                components.append(component)
    return components
