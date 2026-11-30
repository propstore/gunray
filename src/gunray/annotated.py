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
- A cyclic component under an ``OrderedFieldSemiring`` (``RATIONAL``) is
  solved exactly when it is linear in its own tuples; see
  ``_solve_linear_component``. The answer is the sum over all derivation
  paths, which naive evaluation approaches but never reaches (Section 5.5,
  p. 35).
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
from typing import Generic, Literal, Protocol, TypeVar, cast, runtime_checkable

from provenance_semiring import MinimalWitnessBasis, ProvenancePolynomial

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
from .errors import AnnotationSolveLimitError, NonConvergentAnnotationError
from .errors import format_ground_atom as _name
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


@runtime_checkable
class OrderedFieldSemiring(Semiring[K], Protocol[K]):
    """A semiring that is the non-negative part of an exact ordered field.

    Implementing this protocol is how a semiring declares that its cyclic
    components, when linear in their own tuples, can be solved exactly:
    the evaluator solves (I - A) x = b by elimination using exactly these
    operations and the semiring's own ``add`` and ``mul``. ``sub`` and
    ``div`` are the field's subtraction and division (``div`` is called only
    with a positive divisor), and ``positive`` is the field's strict order
    against zero. ``stability`` stays ``"none"``: naive evaluation still does
    not terminate on a cycle; the solve replaces it.

    The evaluator recognises the protocol structurally (``isinstance`` on a
    runtime-checkable protocol checks that the members exist), so another
    exact field opts in by implementing these three members, not by being
    named in the evaluator.
    """

    def sub(self, left: K, right: K) -> K: ...

    def div(self, left: K, right: K) -> K: ...

    def positive(self, value: K) -> bool: ...


DEFAULT_MAX_SOLVE_SIZE = 100
"""Largest cyclic component, in ground tuples, that the exact solve accepts
by default. Measured on dense components in ``Fraction`` (every tuple
depending on every other), evaluation took 0.26 s at 50 tuples, 2.75 s at
100, 13.8 s at 150 and 42 s at 200: the cost grows faster than the cube
because the denominators grow (about 300 digits at 100 tuples). 100 keeps the
worst case to seconds. A sparse component costs far less (a ring of 1000
tuples took 2.7 s), so callers with sparse data can raise the limit. The
timings are recorded in ``notes/annotated_evaluator.md``."""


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
    p. 24), so naive evaluation never finishes a cycle. It is the
    non-negative part of the ordered field Q, so it implements
    ``OrderedFieldSemiring`` and its linear cyclic components are solved
    exactly.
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

    def sub(self, left: Fraction, right: Fraction) -> Fraction:
        return left - right

    def div(self, left: Fraction, right: Fraction) -> Fraction:
        return left / right

    def positive(self, value: Fraction) -> bool:
        return value > 0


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


class _WhySemiring:
    """Why-provenance: provenance-semiring's ``MinimalWitnessBasis``.

    A value is an antichain of witnesses, each a set of source variables
    (the minimal witness basis; the dependency cites Buneman, Khanna, Tan
    2001, Definition 7, p. 325). Zero is the empty basis, one the basis
    holding the empty witness; ``+`` is union then minimisation, ``*``
    pairwise union then minimisation. It is a commutative
    semiring in the sense of Abo Khamis et al. 2021, Definition 2.1, pp. 6-7,
    and 0-stable, 1 + a = 1, since the empty witness is a subset of every
    witness (p. 25). Cycles therefore iterate: naive evaluation converges in
    at most N steps (Theorem 1.2, p. 5).
    """

    @property
    def zero(self) -> MinimalWitnessBasis:
        return MinimalWitnessBasis.zero()

    @property
    def one(self) -> MinimalWitnessBasis:
        return MinimalWitnessBasis.one()

    @property
    def stability(self) -> Stability:
        return "absorptive"

    def add(self, left: MinimalWitnessBasis, right: MinimalWitnessBasis) -> MinimalWitnessBasis:
        return left + right

    def mul(self, left: MinimalWitnessBasis, right: MinimalWitnessBasis) -> MinimalWitnessBasis:
        return left * right


BOOLEAN: Semiring[bool] = _BooleanSemiring()
NATURAL: Semiring[int] = _NaturalSemiring()
RATIONAL: OrderedFieldSemiring[Fraction] = _RationalSemiring()
PROVENANCE: Semiring[ProvenancePolynomial] = _ProvenanceSemiring()
WHY: Semiring[MinimalWitnessBasis] = _WhySemiring()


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
        max_solve_size: int = DEFAULT_MAX_SOLVE_SIZE,
    ) -> AnnotatedModel[K]:
        """Return the annotated least model.

        ``max_solve_size`` bounds the cyclic components that an
        ``OrderedFieldSemiring`` solves exactly; a larger one raises
        ``AnnotationSolveLimitError``.
        """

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
            _annotate_stratum(
                predicates, instances, support, inputs, values, semiring, max_solve_size
            )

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
    max_solve_size: int,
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
        elif isinstance(semiring, OrderedFieldSemiring):
            _solve_linear_component(component, bodies, inputs, values, semiring, max_solve_size)
        else:
            raise NonConvergentAnnotationError(
                tuple(sorted(component, key=lambda atom: (atom.predicate, repr(atom.arguments))))
            )


def _solve_linear_component(
    component: Sequence[GroundAtom],
    bodies: Mapping[GroundAtom, Sequence[tuple[GroundAtom, ...]]],
    inputs: Mapping[GroundAtom, K],
    values: dict[GroundAtom, K],
    semiring: OrderedFieldSemiring[K],
    max_solve_size: int,
) -> None:
    """Solve a cyclic component exactly as the sum over all derivation paths.

    Linear form. When every ground rule instance has at most one body tuple
    inside the component, the component's equations are x = A x + b: A[i][j]
    sums, over the instances for tuple i whose one inside body tuple is j,
    the product of the other body annotations (all finished, outside the
    component), and b[i] is tuple i's input annotation plus the products of
    the instances with no inside body tuple. Naive evaluation from zero
    computes the partial sums b + A b + ... + A^q b (Abo Khamis et al. 2021,
    Section 5.5, p. 35), the sum over derivation paths of length at most q.
    When the series converges its sum is (I - A)^-1 b (Caravelli 2025,
    p. 142), which this computes by Gaussian elimination in exact arithmetic,
    the Gauss-Jordan route Mohri 2002 attributes to Lehmann (p. 2, p. 6).
    An instance with two or more inside body tuples makes the system
    polynomial, not linear; it is refused, not solved.

    Validity test. Every entry of A must be non-negative, which makes I - A a
    Z-matrix (Fujimoto and Ranade 2004, p. 59). I - A is eliminated in the
    component's sorted node order with no row exchanges, and every pivot
    must be positive. Pivot k is the ratio of the k-th to the (k-1)-th
    leading principal minor (Fujimoto and Ranade 2004, p. 61), so this is the
    weak Hawkins-Simon condition, and for a Z-matrix that condition is
    necessary and sufficient for (I - A)^-1 >= 0 (Corollary 3.2, p. 62,
    proved there by this elimination). For A >= 0, (I - A)^-1 >= 0 holds
    exactly when the spectral radius of A is below 1, and then
    I + A + A^2 + ... converges to (I - A)^-1 (Hawkins-Simon theorem as
    stated by Caravelli 2025, pp. 141-142). What is proved in a source read
    and what is only sketched: Corollary 3.2 (positive pivots if and only if
    inverse-positive) is proved in Fujimoto and Ranade. The sufficient case
    where every row sum of A is below 1 is proved by Bindel 2026, p. 2
    (norm below 1 gives the Neumann series). The link from inverse-positive
    to spectral radius below 1, and so the statement that a non-positive
    pivot means the series diverges, is given in Caravelli only as a proof
    sketch citing Perron-Frobenius (p. 142). At the first pivot that is zero
    or negative the component is refused; rows are never exchanged to get
    past it, because the corollary is about elimination without exchanges.

    What the answer is. The solve returns the sum over all derivation paths,
    the quantity the ownership literature calls integrated ownership
    (Vitali, Glattfelder, Battiston 2011, SI p. 17). On a loop it counts a
    company's stake in itself through the loop and overstates control
    (their p. 18). A corrected figure that removes those self-loops,
    D = diag((I - C)^-1)^-1 applied to the all-paths sum, exists (their
    Eq. 12-15, p. 21); Gunray does not compute it. No total that these
    values must sum to is claimed.
    """

    order = tuple(sorted(component, key=lambda atom: (atom.predicate, repr(atom.arguments))))
    size = len(order)
    if size > max_solve_size:
        raise AnnotationSolveLimitError(order, max_solve_size)
    position = {atom: index for index, atom in enumerate(order)}
    zero = semiring.zero
    one = semiring.one
    coefficients = [[zero] * size for _ in range(size)]
    constants = [inputs.get(atom, zero) for atom in order]
    for row, atom in enumerate(order):
        for body in bodies.get(atom, ()):
            inside = [premise for premise in body if premise in position]
            if len(inside) > 1:
                raise NonConvergentAnnotationError(
                    order,
                    reason=(
                        f"Cyclic component is not linear in its own tuples: a rule instance "
                        f"for {_name(atom)} has {len(inside)} body tuples inside the "
                        "component, so its equations are polynomial and the exact linear "
                        "solve does not apply"
                    ),
                )
            product = one
            for premise in body:
                if premise not in position:
                    product = semiring.mul(product, values[premise])
            if inside:
                column = position[inside[0]]
                coefficients[row][column] = semiring.add(coefficients[row][column], product)
            else:
                constants[row] = semiring.add(constants[row], product)
    for row, atom in enumerate(order):
        for column, coefficient in enumerate(coefficients[row]):
            if coefficient != zero and not semiring.positive(coefficient):
                raise NonConvergentAnnotationError(
                    order,
                    reason=(
                        f"Cyclic component has a negative coefficient {coefficient} from "
                        f"{_name(order[column])} into {_name(atom)}; the convergence test "
                        "(Fujimoto and Ranade 2004, Corollary 3.2, p. 62) needs every "
                        "coefficient non-negative"
                    ),
                )
    matrix = [
        [
            semiring.sub(one if row == column else zero, coefficients[row][column])
            for column in range(size)
        ]
        for row in range(size)
    ]
    for step in range(size):
        pivot = matrix[step][step]
        if not semiring.positive(pivot):
            raise NonConvergentAnnotationError(
                order,
                reason=(
                    f"The sum over all derivation paths does not converge on this cyclic "
                    f"component: pivot {step + 1} of I - A, at {_name(order[step])}, is "
                    f"{pivot}, not positive, under elimination without row exchanges "
                    "(Fujimoto and Ranade 2004, Corollary 3.2, p. 62; Caravelli 2025, "
                    "p. 142)"
                ),
            )
        pivot_row = matrix[step]
        for row in range(step + 1, size):
            current = matrix[row]
            if current[step] == zero:
                continue
            factor = semiring.div(current[step], pivot)
            current[step] = zero
            for column in range(step + 1, size):
                if pivot_row[column] != zero:
                    current[column] = semiring.sub(
                        current[column], semiring.mul(factor, pivot_row[column])
                    )
            constants[row] = semiring.sub(constants[row], semiring.mul(factor, constants[step]))
    solution = [zero] * size
    for row in reversed(range(size)):
        total = constants[row]
        for column in range(row + 1, size):
            if matrix[row][column] != zero:
                total = semiring.sub(total, semiring.mul(matrix[row][column], solution[column]))
        solution[row] = semiring.div(total, matrix[row][row])
    for atom, value in zip(order, solution, strict=True):
        values[atom] = value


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
