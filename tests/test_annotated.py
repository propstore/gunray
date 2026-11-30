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
    GunrayEvaluator,
    NonConvergentAnnotationError,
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


def test_two_company_cross_holding_refused() -> None:
    # A owns 3/5 of B and B owns 3/10 of A. The grounded system splits by the
    # owned company Y into two cycles, {own(A,A), own(B,A)} and
    # {own(A,B), own(B,B)}. Naive evaluation over the rationals never reaches
    # a fixpoint on either, so this step refuses. The later exact solver must
    # return own = (I - S)^-1 S with S = [[0, 3/5], [3/10, 0]], det = 41/50:
    #   own(A,B) = 30/41, own(A,A) = 9/41, own(B,A) = 15/41, own(B,B) = 9/41.
    stakes = {("a", "b"): Fraction(3, 5), ("b", "a"): Fraction(3, 10)}
    with pytest.raises(NonConvergentAnnotationError) as raised:
        _evaluate({"stake": stakes}, _OWNERSHIP, RATIONAL)
    assert raised.value.atoms in {
        (GroundAtom("own", ("a", "a")), GroundAtom("own", ("b", "a"))),
        (GroundAtom("own", ("a", "b")), GroundAtom("own", ("b", "b"))),
    }


@pytest.mark.parametrize("semiring", [NATURAL, RATIONAL, PROVENANCE], ids=_SEMIRING_IDS[1:])
def test_every_non_absorptive_semiring_refuses_a_cycle(semiring: Semiring[Any]) -> None:
    stakes = {("a", "b"): semiring.one, ("b", "a"): semiring.one}
    with pytest.raises(NonConvergentAnnotationError):
        _evaluate({"stake": stakes}, _OWNERSHIP, semiring)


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
