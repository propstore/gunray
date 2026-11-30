"""Annotated (semiring) Datalog: each test names the definition it checks."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Generic, TypeVar

import pytest
from datalog_conformance.schema import TestCase as SuiteCase
from hypothesis import given, settings
from hypothesis import strategies as st
from provenance_semiring import (
    ProvenancePolynomial,
    SourceVariableId,
    derive_source_variable_id,
    evaluate,
)
from test_conformance import _discover_yaml_tests, _suite_root

from gunray import (
    BOOLEAN,
    NATURAL,
    PROVENANCE,
    RATIONAL,
    AnnotatedEvaluator,
    AnnotatedProgram,
    AnnotationSolveLimitError,
    GunrayEvaluator,
    NonConvergentAnnotationError,
    OrderedFieldSemiring,
    Program,
    SemiNaiveEvaluator,
    Semiring,
)
from gunray.annotated import Stability
from gunray.errors import ArityMismatchError, CyclicNegationError
from gunray.parser import parse_rule_text
from gunray.types import GroundAtom

K = TypeVar("K")

_VARIABLES = [derive_source_variable_id("fact", f"f{index}", "test") for index in range(4)]


def _monomial(variables: list[SourceVariableId]) -> ProvenancePolynomial:
    product = ProvenancePolynomial.one()
    for variable in variables:
        product = product * ProvenancePolynomial.variable(variable)
    return product


def _polynomial(monomials: list[list[SourceVariableId]]) -> ProvenancePolynomial:
    total = ProvenancePolynomial.zero()
    for variables in monomials:
        total = total + _monomial(variables)
    return total


_POLYNOMIALS = st.lists(st.lists(st.sampled_from(_VARIABLES), max_size=2), max_size=2).map(
    _polynomial
)

_SEMIRING_VALUES: list[tuple[Semiring[Any], st.SearchStrategy[Any]]] = [
    (BOOLEAN, st.booleans()),
    (NATURAL, st.integers(min_value=0, max_value=4)),
    (RATIONAL, st.fractions(min_value=0, max_value=3, max_denominator=6)),
    (PROVENANCE, _POLYNOMIALS),
]
_SEMIRING_IDS = ["boolean", "natural", "rational", "provenance"]

_KEYS = st.sampled_from(["a", "b", "c"])


def _relations(values: st.SearchStrategy[Any]) -> st.SearchStrategy[dict[tuple[str, str], Any]]:
    return st.dictionaries(st.tuples(_KEYS, _KEYS), values, max_size=6)


def _nonzero(relation: Mapping[Any, K], semiring: Semiring[K]) -> dict[Any, K]:
    return {row: value for row, value in relation.items() if value != semiring.zero}


def _evaluate(
    facts: Mapping[str, Mapping[Any, K]], rules: list[str], semiring: Semiring[K]
) -> Mapping[str, Mapping[Any, K]]:
    return AnnotatedEvaluator().evaluate(AnnotatedProgram(facts, rules), semiring=semiring).facts


# Green, Karvounarakis, Tannen 2007, Definition 3.2, p. 2.


@pytest.mark.property
@pytest.mark.parametrize(("semiring", "values"), _SEMIRING_VALUES, ids=_SEMIRING_IDS)
@given(data=st.data())
def test_union_is_plus(
    semiring: Semiring[Any], values: st.SearchStrategy[Any], data: st.DataObject
) -> None:
    left = data.draw(_relations(values))
    right = data.draw(_relations(values))
    model = _evaluate(
        {"r1": left, "r2": right}, ["u(X, Y) :- r1(X, Y).", "u(X, Y) :- r2(X, Y)."], semiring
    )
    expected = {
        row: semiring.add(left.get(row, semiring.zero), right.get(row, semiring.zero))
        for row in left.keys() | right.keys()
    }
    assert model.get("u", {}) == _nonzero(expected, semiring)


@pytest.mark.property
@pytest.mark.parametrize(("semiring", "values"), _SEMIRING_VALUES, ids=_SEMIRING_IDS)
@given(data=st.data())
def test_join_is_times(
    semiring: Semiring[Any], values: st.SearchStrategy[Any], data: st.DataObject
) -> None:
    r = data.draw(_relations(values))
    s = data.draw(_relations(values))
    model = _evaluate({"r": r, "s": s}, ["j(X, Y, Z) :- r(X, Y), s(Y, Z)."], semiring)
    expected = {
        (x, y, z): semiring.mul(r_value, s_value)
        for (x, y), r_value in _nonzero(r, semiring).items()
        for (y2, z), s_value in _nonzero(s, semiring).items()
        if y == y2
    }
    assert model.get("j", {}) == _nonzero(expected, semiring)


@pytest.mark.property
@pytest.mark.parametrize(("semiring", "values"), _SEMIRING_VALUES, ids=_SEMIRING_IDS)
@given(data=st.data())
def test_projection_sums(
    semiring: Semiring[Any], values: st.SearchStrategy[Any], data: st.DataObject
) -> None:
    r = data.draw(_relations(values))
    model = _evaluate({"r": r}, ["p(X) :- r(X, Y)."], semiring)
    expected: dict[tuple[str], Any] = {}
    for (x, _y), value in r.items():
        expected[(x,)] = semiring.add(expected.get((x,), semiring.zero), value)
    assert model.get("p", {}) == _nonzero(expected, semiring)


def test_comparison_on_key_columns_is_selection() -> None:
    """Selection keeps or zeroes a tuple's annotation (Definition 3.2, p. 2)."""

    model = _evaluate({"r": {(1, 2): 3, (2, 1): 5}}, ["s(X, Y) :- r(X, Y), X < Y."], NATURAL)
    assert model["s"] == {(1, 2): 3}


# Green et al. 2007, Proposition 3.5, p. 3.


@dataclass(frozen=True)
class _Valuation(Generic[K]):
    """The homomorphism N[X] -> K that extends a valuation of the variables."""

    semiring: Semiring[K]
    values: Mapping[SourceVariableId, K]

    @property
    def zero(self) -> K:
        return self.semiring.zero

    @property
    def one(self) -> K:
        return self.semiring.one

    def add(self, left: K, right: K) -> K:
        return self.semiring.add(left, right)

    def mul(self, left: K, right: K) -> K:
        return self.semiring.mul(left, right)

    def variable(self, variable: SourceVariableId) -> K:
        return self.values[variable]


class _Tropical:
    """Min-plus over non-negative costs; defined here only to test the protocol."""

    @property
    def zero(self) -> float:
        return math.inf

    @property
    def one(self) -> float:
        return 0.0

    @property
    def stability(self) -> Stability:
        return "absorptive"

    def add(self, left: float, right: float) -> float:
        return min(left, right)

    def mul(self, left: float, right: float) -> float:
        return left + right


_TARGETS: list[tuple[Semiring[Any], st.SearchStrategy[Any]]] = [
    (BOOLEAN, st.booleans()),
    (NATURAL, st.integers(min_value=0, max_value=4)),
    (RATIONAL, st.fractions(min_value=0, max_value=3, max_denominator=6)),
    (_Tropical(), st.integers(min_value=0, max_value=5).map(float)),
]
_HOMOMORPHISM_RULES = [
    "q(X, Z) :- r(X, Y), s(Y, Z).",
    "q(X, Z) :- t(X, Z).",
    "p(X) :- q(X, Z).",
]


@pytest.mark.property
@pytest.mark.parametrize(
    ("semiring", "values"), _TARGETS, ids=["boolean", "natural", "rational", "tropical"]
)
@given(data=st.data())
def test_homomorphism_commutes(
    semiring: Semiring[Any], values: st.SearchStrategy[Any], data: st.DataObject
) -> None:
    rows = st.sets(st.tuples(_KEYS, _KEYS), max_size=4)
    keys = {predicate: data.draw(rows) for predicate in ("r", "s", "t")}
    variables = {
        (predicate, row): derive_source_variable_id(predicate, repr(row), "test")
        for predicate, predicate_rows in keys.items()
        for row in predicate_rows
    }
    valuation = {variable: data.draw(values) for variable in variables.values()}

    provenance = _evaluate(
        {
            predicate: {
                row: ProvenancePolynomial.variable(variables[(predicate, row)])
                for row in predicate_rows
            }
            for predicate, predicate_rows in keys.items()
        },
        _HOMOMORPHISM_RULES,
        PROVENANCE,
    )
    direct = _evaluate(
        {
            predicate: {row: valuation[variables[(predicate, row)]] for row in predicate_rows}
            for predicate, predicate_rows in keys.items()
        },
        _HOMOMORPHISM_RULES,
        semiring,
    )
    hom = _Valuation(semiring, valuation)
    for predicate in ("q", "p"):
        projected = {
            row: evaluate(polynomial, hom)
            for row, polynomial in provenance.get(predicate, {}).items()
        }
        assert _nonzero(projected, semiring) == direct.get(predicate, {})


# The B instance of K-relations is set semantics (Green et al. 2007, p. 3).


def _negation_free_program_cases() -> list[Any]:
    root = _suite_root()
    params: list[Any] = []
    seen: set[tuple[tuple[str, ...], str]] = set()
    for yaml_path, case in _discover_yaml_tests(root):
        if case.program is None or case.expect_error is not None or case.skip is not None:
            continue
        # Multi-case files repeat one program once per queried predicate.
        fingerprint = (
            tuple(case.program.rules),
            repr(sorted((p, sorted(map(repr, rows))) for p, rows in case.program.facts.items())),
        )
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        # Wall-clock outliers deselected from the conformance run in conftest.py.
        if case.name in {"souffle_hmmer_CPtrLoad", "souffle_hmmer_CPtrStore"}:
            continue
        if any(parse_rule_text(rule).negative_body for rule in case.program.rules):
            continue
        test_id = f"{yaml_path.relative_to(root).with_suffix('').as_posix()}::{case.name}"
        params.append(pytest.param(yaml_path, case, id=test_id))
    return params


@pytest.mark.parametrize(("yaml_path", "case"), _negation_free_program_cases())
def test_boolean_matches_seminaive(yaml_path: Path, case: SuiteCase) -> None:
    assert case.program is not None
    facts = {
        predicate: [tuple(row) for row in rows] for predicate, rows in case.program.facts.items()
    }
    rules = list(case.program.rules)
    expected = SemiNaiveEvaluator().evaluate(Program(facts=facts, rules=rules))
    annotated = _evaluate(
        {predicate: dict.fromkeys(rows, True) for predicate, rows in facts.items()},
        rules,
        BOOLEAN,
    )
    assert all(value is True for rows in annotated.values() for value in rows.values())
    assert {predicate: set(rows) for predicate, rows in annotated.items()} == {
        predicate: rows for predicate, rows in expected.facts.items() if rows
    }


# Abo Khamis et al. 2021, Algorithm 1 (naive evaluation), p. 19, against the
# evaluator's semi-naive grounding, on acyclic data.

_LINEAR_PATH = ["path(X, Y) :- edge(X, Y).", "path(X, Y) :- edge(X, Z), path(Z, Y)."]
_NONLINEAR_PATH = ["path(X, Y) :- edge(X, Y).", "path(X, Y) :- path(X, Z), path(Z, Y)."]


def _naive_path(
    edges: Mapping[tuple[int, int], K], semiring: Semiring[K], *, nonlinear: bool
) -> dict[tuple[int, int], K]:
    """J(t+1) = F(J(t)) from J(0) = 0 until J(t+1) = J(t)."""

    current: dict[tuple[int, int], K] = {}
    while True:
        updated: dict[tuple[int, int], K] = {}
        for row, value in edges.items():
            updated[row] = semiring.add(updated.get(row, semiring.zero), value)
        left = current if nonlinear else edges
        for (x, z), left_value in left.items():
            for (z2, y), right_value in current.items():
                if z == z2:
                    product = semiring.mul(left_value, right_value)
                    updated[(x, y)] = semiring.add(updated.get((x, y), semiring.zero), product)
        updated = _nonzero(updated, semiring)
        if updated == current:
            return current
        current = updated


_DAG_EDGES = st.sets(
    st.tuples(st.integers(0, 5), st.integers(0, 5)).filter(lambda edge: edge[0] < edge[1]),
    max_size=10,
)


@pytest.mark.property
@pytest.mark.parametrize("nonlinear", [False, True], ids=["linear", "nonlinear"])
@pytest.mark.parametrize(
    ("semiring", "values"),
    [
        (NATURAL, st.integers(min_value=1, max_value=4)),
        (RATIONAL, st.fractions(min_value=0, max_value=2, max_denominator=6)),
    ],
    ids=["natural", "rational"],
)
@settings(max_examples=50)
@given(data=st.data())
def test_seminaive_equals_naive_on_acyclic_data(
    semiring: Semiring[Any], values: st.SearchStrategy[Any], nonlinear: bool, data: st.DataObject
) -> None:
    edges = {edge: data.draw(values) for edge in sorted(data.draw(_DAG_EDGES))}
    model = _evaluate({"edge": edges}, _NONLINEAR_PATH if nonlinear else _LINEAR_PATH, semiring)
    assert model.get("path", {}) == _naive_path(
        _nonzero(edges, semiring), semiring, nonlinear=nonlinear
    )


# Abo Khamis et al. 2021, Example 4.2 (bill of material), Fig. 2(b), p. 22.

_BILL_OF_MATERIAL = ["t(X) :- c(X).", "t(X) :- e(X, Y), t(Y)."]
_COSTS = {("a",): 1, ("b",): 1, ("c",): 1, ("d",): 10}


def test_natural_cycle_refused() -> None:
    # E is a Boolean relation in the paper; here it carries the annotation 1.
    edges = dict.fromkeys([("a", "b"), ("b", "a"), ("a", "c"), ("b", "c"), ("c", "d")], 1)
    with pytest.raises(NonConvergentAnnotationError) as raised:
        _evaluate({"c": _COSTS, "e": edges}, _BILL_OF_MATERIAL, NATURAL)
    assert raised.value.atoms == (GroundAtom("t", ("a",)), GroundAtom("t", ("b",)))
    assert "t('a'), t('b')" in str(raised.value)


def test_natural_without_the_cycle_gives_the_paper_values() -> None:
    edges = dict.fromkeys([("a", "c"), ("b", "c"), ("c", "d")], 1)
    model = _evaluate({"c": _COSTS, "e": edges}, _BILL_OF_MATERIAL, NATURAL)
    # T(c) = 11 and T(d) = 10 are the values the paper reports (p. 22).
    assert model["t"][("c",)] == 11
    assert model["t"][("d",)] == 10
    # Computed by hand: T(a) = C(a) + T(c) = 12, and the same for b.
    assert model["t"][("a",)] == 12
    assert model["t"][("b",)] == 12


_OWNERSHIP = ["own(X, Y) :- stake(X, Y).", "own(X, Y) :- stake(X, Z), own(Z, Y)."]


# The exact solve of linear cyclic components over an ordered field: the sum
# over all derivation paths, (I - A)^-1 b, when every pivot of I - A is
# positive under elimination without row exchanges (Fujimoto and Ranade 2004,
# Corollary 3.2, p. 62; pivot k is a ratio of leading principal minors, p. 61).


def test_two_company_cross_holding_solved_exactly() -> None:
    # A owns 3/5 of B and B owns 3/10 of A. The grounded system splits by the
    # owned company Y into two cycles, {own(A,A), own(B,A)} and
    # {own(A,B), own(B,B)}. own = (I - S)^-1 S with S = [[0, 3/5], [3/10, 0]],
    # det = 41/50 (computed by hand in reports/design-annotated-datalog.md).
    stakes = {("a", "b"): Fraction(3, 5), ("b", "a"): Fraction(3, 10)}
    model = _evaluate({"stake": stakes}, _OWNERSHIP, RATIONAL)
    assert model["own"] == {
        ("a", "b"): Fraction(30, 41),
        ("a", "a"): Fraction(9, 41),
        ("b", "a"): Fraction(15, 41),
        ("b", "b"): Fraction(9, 41),
    }


def test_divergent_rational_cycle_refused_at_a_non_positive_pivot() -> None:
    # S = [[0, 2], [1, 0]]: cycle weight 2. I - S = [[1, -2], [-1, 1]] has
    # pivots 1 and -1, so the series diverges; (I - S)^-1 S exists but is
    # negative and must not be returned.
    stakes = {("a", "b"): Fraction(2), ("b", "a"): Fraction(1)}
    with pytest.raises(NonConvergentAnnotationError) as raised:
        _evaluate({"stake": stakes}, _OWNERSHIP, RATIONAL)
    assert raised.value.atoms in {
        (GroundAtom("own", ("a", "a")), GroundAtom("own", ("b", "a"))),
        (GroundAtom("own", ("a", "b")), GroundAtom("own", ("b", "b"))),
    }
    assert raised.value.reason is not None
    assert "does not converge" in raised.value.reason
    assert "pivot 2 of I - A" in raised.value.reason
    assert "is -1, not positive" in raised.value.reason


def test_rational_cycle_of_weight_one_refused_at_a_zero_pivot() -> None:
    # Cycle weight 1: I - S = [[1, -1], [-1, 1]] has pivots 1 and 0.
    stakes = {("a", "b"): Fraction(1), ("b", "a"): Fraction(1)}
    with pytest.raises(NonConvergentAnnotationError) as raised:
        _evaluate({"stake": stakes}, _OWNERSHIP, RATIONAL)
    assert raised.value.reason is not None
    assert "is 0, not positive" in raised.value.reason


def test_negative_coefficient_in_a_rational_cycle_refused() -> None:
    """Corollary 3.2 is for Z-matrices: every entry of A must be non-negative (p. 59)."""

    stakes = {("a", "b"): Fraction(-1, 2), ("b", "a"): Fraction(1, 2)}
    with pytest.raises(NonConvergentAnnotationError) as raised:
        _evaluate({"stake": stakes}, _OWNERSHIP, RATIONAL)
    assert raised.value.reason is not None
    assert "negative coefficient" in raised.value.reason


def test_three_company_ring_solved_exactly() -> None:
    # A owns 1/2 of B, B owns 1/3 of C, C owns 1/4 of A. Cycle weight
    # r = 1/24, so every path sum carries the factor 1/(1 - r) = 24/23
    # (computed by hand as a geometric series).
    stakes = {("a", "b"): Fraction(1, 2), ("b", "c"): Fraction(1, 3), ("c", "a"): Fraction(1, 4)}
    model = _evaluate({"stake": stakes}, _OWNERSHIP, RATIONAL)
    assert model["own"] == {
        ("a", "b"): Fraction(12, 23),
        ("a", "c"): Fraction(4, 23),
        ("a", "a"): Fraction(1, 23),
        ("b", "c"): Fraction(8, 23),
        ("b", "a"): Fraction(2, 23),
        ("b", "b"): Fraction(1, 23),
        ("c", "a"): Fraction(6, 23),
        ("c", "b"): Fraction(3, 23),
        ("c", "c"): Fraction(1, 23),
    }


def test_rational_cycle_between_acyclic_parts_above_and_below() -> None:
    # Below: stake is derived in a lower stratum, stake(b,a) through a fund.
    # The cycle: a owns 1/2 of b, b owns 1/2 * 1/2 = 1/4 of a, r = 1/8.
    # Above in the same stratum: d owns 1/5 of a and is owned by nobody, so
    # own(d, .) are acyclic tuples that read the solved cycle. Above in a
    # higher stratum: worth sums own times value. All computed by hand.
    model = _evaluate(
        {
            "direct": {("a", "b"): Fraction(1, 2), ("d", "a"): Fraction(1, 5)},
            "via": {("b", "f"): Fraction(1, 2)},
            "fund": {("f", "a"): Fraction(1, 2)},
            "value": {("a",): Fraction(10), ("b",): Fraction(20)},
        },
        [
            "stake(X, Y) :- direct(X, Y).",
            "stake(X, Y) :- via(X, Z), fund(Z, Y).",
            *_OWNERSHIP,
            "worth(X) :- own(X, Y), value(Y).",
        ],
        RATIONAL,
    )
    assert model["own"] == {
        ("a", "b"): Fraction(4, 7),
        ("b", "b"): Fraction(1, 7),
        ("b", "a"): Fraction(2, 7),
        ("a", "a"): Fraction(1, 7),
        ("d", "a"): Fraction(8, 35),
        ("d", "b"): Fraction(4, 35),
    }
    assert model["worth"] == {
        ("a",): Fraction(90, 7),
        ("b",): Fraction(40, 7),
        ("d",): Fraction(32, 7),
    }


_WEIGHTED = ["x(I) :- c(I).", "x(I) :- w(I, J), x(J)."]
_NAIVE_ROUNDS = 400
_NAIVE_TOLERANCE = 1e-12


@pytest.mark.property
@settings(max_examples=60, deadline=None)
@given(data=st.data())
def test_random_contracting_cycles_equal_the_naive_limit(data: st.DataObject) -> None:
    """Every row sum of A is at most 9/10 < 1, so naive iteration converges.

    Bindel 2026, p. 2: a norm below 1 gives (I - A)^-1 = I + A + A^2 + ...;
    the max row sum is such a norm (p. 1). After 400 rounds the remainder is
    at most 0.9^400 times 10 max(b), below 1e-17, so the solve must match the
    float iteration within 1e-12, and it must satisfy x = A x + b exactly.
    """

    size = data.draw(st.integers(min_value=2, max_value=4))
    cap = Fraction(9, 10 * size)
    weights: dict[tuple[int, int], Fraction] = {}
    for i in range(size):
        for j in range(size):
            # The ring entries are positive, so the whole system is one cycle.
            low = Fraction(1, 20 * size) if j == (i + 1) % size else Fraction(0)
            weight = data.draw(
                st.fractions(min_value=low, max_value=cap, max_denominator=20 * size)
            )
            if weight:
                weights[(i, j)] = weight
    constants = {
        (i,): data.draw(st.fractions(min_value=Fraction(1, 10), max_value=1, max_denominator=10))
        for i in range(size)
    }
    model = _evaluate({"c": constants, "w": weights}, _WEIGHTED, RATIONAL)
    solved = [model["x"][(i,)] for i in range(size)]

    for i in range(size):
        assert solved[i] == constants[(i,)] + sum(
            (weights.get((i, j), Fraction(0)) * solved[j] for j in range(size)), Fraction(0)
        )

    current = [0.0] * size
    for _ in range(_NAIVE_ROUNDS):
        current = [
            float(constants[(i,)])
            + sum(float(weights.get((i, j), 0)) * current[j] for j in range(size))
            for i in range(size)
        ]
    for i in range(size):
        assert abs(float(solved[i]) - current[i]) <= _NAIVE_TOLERANCE


def test_nonlinear_rational_cycle_refused() -> None:
    # path(a,a) :- path(a,b), path(b,a) has two body tuples inside the cycle.
    edges = {("a", "b"): Fraction(1, 3), ("b", "a"): Fraction(1, 3)}
    with pytest.raises(NonConvergentAnnotationError) as raised:
        _evaluate({"edge": edges}, _NONLINEAR_PATH, RATIONAL)
    assert raised.value.reason is not None
    assert "not linear in its own tuples" in raised.value.reason


def test_rational_cycle_above_the_size_limit_refused() -> None:
    stakes = {("a", "b"): Fraction(3, 5), ("b", "a"): Fraction(3, 10)}
    program = AnnotatedProgram({"stake": stakes}, _OWNERSHIP)
    with pytest.raises(AnnotationSolveLimitError) as raised:
        AnnotatedEvaluator().evaluate(program, semiring=RATIONAL, max_solve_size=1)
    assert raised.value.limit == 1
    assert len(raised.value.atoms) == 2
    assert "exceeds the exact solve limit of 1" in str(raised.value)
    model = AnnotatedEvaluator().evaluate(program, semiring=RATIONAL, max_solve_size=2)
    assert model.facts["own"][("a", "b")] == Fraction(30, 41)


class _ExactRationals:
    """An ordered field defined outside the evaluator, to check it opts in structurally."""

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


def test_any_ordered_field_semiring_gets_the_exact_solve() -> None:
    semiring = _ExactRationals()
    assert isinstance(semiring, OrderedFieldSemiring)
    stakes = {("a", "b"): Fraction(3, 5), ("b", "a"): Fraction(3, 10)}
    assert _evaluate({"stake": stakes}, _OWNERSHIP, semiring)["own"][("a", "b")] == Fraction(30, 41)


@pytest.mark.parametrize("semiring", [NATURAL, PROVENANCE], ids=["natural", "provenance"])
def test_natural_and_provenance_still_refuse_a_cycle(semiring: Semiring[Any]) -> None:
    stakes = {("a", "b"): semiring.one, ("b", "a"): semiring.one}
    with pytest.raises(NonConvergentAnnotationError) as raised:
        _evaluate({"stake": stakes}, _OWNERSHIP, semiring)
    assert raised.value.reason is None
    assert "not absorptive" in str(raised.value)


def test_boolean_iterates_on_a_cycle() -> None:
    """B is 0-stable, so naive evaluation converges (Theorem 1.2, p. 5)."""

    model = _evaluate({"stake": {("a", "b"): True, ("b", "a"): True}}, _OWNERSHIP, BOOLEAN)
    assert model["own"] == dict.fromkeys([("a", "a"), ("a", "b"), ("b", "a"), ("b", "b")], True)


def test_rational_stake_along_an_acyclic_chain() -> None:
    stakes = {("a", "b"): Fraction(1, 2), ("b", "c"): Fraction(2, 5), ("a", "c"): Fraction(1, 10)}
    model = _evaluate({"stake": stakes}, _OWNERSHIP, RATIONAL)
    assert model["own"] == {
        ("a", "b"): Fraction(1, 2),
        ("b", "c"): Fraction(2, 5),
        ("a", "c"): Fraction(3, 10),
    }


# Abo Khamis et al. 2021, Definition 2.5, p. 9: negation and comparisons are
# the Boolean condition Phi; they filter matches and contribute no value.


def test_negation_only_against_a_lower_stratum() -> None:
    model = _evaluate(
        {
            "pair": {("a", "b"): Fraction(2, 3), ("b", "c"): Fraction(1, 4)},
            "stake": {("a", "b"): Fraction(1, 2)},
        },
        ["unlinked(X, Y) :- pair(X, Y), not stake(X, Y)."],
        RATIONAL,
    )
    assert model["unlinked"] == {("b", "c"): Fraction(1, 4)}
    with pytest.raises(CyclicNegationError):
        _evaluate({"q": {("a",): 1}}, ["p(X) :- q(X), not p(X)."], NATURAL)


def test_comparison_on_an_annotation_is_rejected() -> None:
    """Annotations are not columns, so rule text cannot compare one (p. 23)."""

    with pytest.raises(ArityMismatchError):
        _evaluate(
            {"stake": {("a", "b"): Fraction(3, 5)}},
            ["own(X, Y) :- stake(X, Y).", "control(X, Y) :- own(X, Y, V), V > 0.5."],
            RATIONAL,
        )


def test_empty_relation_used_by_a_rule_gives_no_head_facts() -> None:
    """An empty K-relation has empty support, so no head tuple is derived (Green p. 2)."""

    assert _evaluate({"stake": {}}, _OWNERSHIP, RATIONAL) == {}


def test_gunray_evaluator_dispatches_annotated_programs() -> None:
    program = AnnotatedProgram({"stake": {("a", "b"): Fraction(1, 2)}}, _OWNERSHIP)
    model = GunrayEvaluator().evaluate(program, semiring=RATIONAL)
    assert model.facts["own"] == {("a", "b"): Fraction(1, 2)}
    with pytest.raises(ValueError):
        GunrayEvaluator().evaluate(program)  # type: ignore[call-overload]
