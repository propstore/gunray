"""Why-provenance (``WHY``) in the annotated evaluator: each test names the definition it checks.

A ``WHY`` value is a minimal witness basis: the minimal sets of input facts
from which a tuple is derived. Inputs are named as for ``PROVENANCE``: each
input fact is annotated with the basis of its own source variable,
``MinimalWitnessBasis.variable(derive_source_variable_id(...))``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from itertools import combinations
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from provenance_semiring import (
    MinimalWitnessBasis,
    MinimalWitnessHomomorphism,
    ProvenancePolynomial,
    SourceVariableId,
    derive_source_variable_id,
    evaluate,
)
from test_annotated import (
    _DAG_EDGES,
    _HOMOMORPHISM_RULES,
    _KEYS,
    _LINEAR_PATH,
    _NONLINEAR_PATH,
    _OWNERSHIP,
    _evaluate,
)

from gunray import BOOLEAN, PROVENANCE, WHY
from gunray.annotated import Stability

Row = tuple[Any, ...]
Fact = tuple[str, Row]


def _variable(fact: Fact) -> SourceVariableId:
    predicate, row = fact
    return derive_source_variable_id(predicate, repr(row), "test")


def _why_facts(facts: Iterable[Fact]) -> dict[str, dict[Row, MinimalWitnessBasis]]:
    annotated: dict[str, dict[Row, MinimalWitnessBasis]] = {}
    for fact in facts:
        annotated.setdefault(fact[0], {})[fact[1]] = MinimalWitnessBasis.variable(_variable(fact))
    return annotated


def _witness_facts(value: MinimalWitnessBasis, facts: Iterable[Fact]) -> set[frozenset[Fact]]:
    by_variable = {_variable(fact): fact for fact in facts}
    return {frozenset(by_variable[variable] for variable in witness) for witness in value.witnesses}


def _boolean_model(
    facts: Iterable[Fact], predicates: Iterable[str], rules: list[str]
) -> Mapping[str, Mapping[Row, bool]]:
    """Evaluate in B on the given facts; every listed predicate is present, possibly empty."""

    relations: dict[str, dict[Row, bool]] = {predicate: {} for predicate in predicates}
    for predicate, row in facts:
        relations[predicate][row] = True
    return _evaluate(relations, rules, BOOLEAN)


# The semiring laws: Abo Khamis et al. 2021, Definition 2.1, pp. 6-7 (and
# Mohri 2002, Definition 1, p. 3): (K, +, 0) and (K, *, 1) commutative
# monoids, * distributes over +, 0 annihilates. 0-stability: 1 + a = 1,
# equivalently b + ab = b (Abo Khamis et al. 2021, p. 25).

_VARIABLES = [derive_source_variable_id("fact", f"f{index}", "test") for index in range(4)]
_BASES = st.lists(st.lists(st.sampled_from(_VARIABLES), max_size=3), max_size=4).map(
    MinimalWitnessBasis.from_witnesses
)


@pytest.mark.property
@given(_BASES, _BASES, _BASES)
def test_why_addition_is_a_commutative_monoid(
    a: MinimalWitnessBasis, b: MinimalWitnessBasis, c: MinimalWitnessBasis
) -> None:
    assert WHY.add(WHY.add(a, b), c) == WHY.add(a, WHY.add(b, c))
    assert WHY.add(a, b) == WHY.add(b, a)
    assert WHY.add(a, WHY.zero) == a


@pytest.mark.property
@given(_BASES, _BASES, _BASES)
def test_why_multiplication_is_a_commutative_monoid(
    a: MinimalWitnessBasis, b: MinimalWitnessBasis, c: MinimalWitnessBasis
) -> None:
    assert WHY.mul(WHY.mul(a, b), c) == WHY.mul(a, WHY.mul(b, c))
    assert WHY.mul(a, b) == WHY.mul(b, a)
    assert WHY.mul(a, WHY.one) == a


@pytest.mark.property
@given(_BASES, _BASES, _BASES)
def test_why_multiplication_distributes_over_addition(
    a: MinimalWitnessBasis, b: MinimalWitnessBasis, c: MinimalWitnessBasis
) -> None:
    assert WHY.mul(a, WHY.add(b, c)) == WHY.add(WHY.mul(a, b), WHY.mul(a, c))


@pytest.mark.property
@given(_BASES)
def test_why_zero_annihilates(a: MinimalWitnessBasis) -> None:
    assert WHY.mul(a, WHY.zero) == WHY.zero


@pytest.mark.property
@given(_BASES, _BASES)
def test_why_is_zero_stable(a: MinimalWitnessBasis, b: MinimalWitnessBasis) -> None:
    assert WHY.add(WHY.one, a) == WHY.one
    assert WHY.add(b, WHY.mul(a, b)) == b


def test_why_declares_absorptive_stability() -> None:
    absorptive: Stability = "absorptive"
    assert WHY.stability == absorptive


# Green et al. 2007, Proposition 3.5, p. 3: evaluating in N[X] and then
# applying the minimal-witness homomorphism equals evaluating in WHY, on
# programs whose ground data has no cycle (N[X] refuses a cycle).


def _assert_why_is_the_image_of_provenance(facts: list[Fact], rules: list[str]) -> None:
    provenance = _evaluate(
        {
            predicate: {
                row: ProvenancePolynomial.variable(_variable((predicate, row))) for row in rows
            }
            for predicate, rows in _why_facts(facts).items()
        },
        rules,
        PROVENANCE,
    )
    why = _evaluate(_why_facts(facts), rules, WHY)
    image = {
        predicate: {
            row: evaluate(polynomial, MinimalWitnessHomomorphism())
            for row, polynomial in rows.items()
        }
        for predicate, rows in provenance.items()
    }
    assert why == image


@pytest.mark.property
@given(data=st.data())
def test_why_equals_minimal_witness_image_of_provenance(data: st.DataObject) -> None:
    rows = st.sets(st.tuples(_KEYS, _KEYS), max_size=4)
    facts = [(predicate, row) for predicate in ("r", "s", "t") for row in data.draw(rows)]
    _assert_why_is_the_image_of_provenance(facts, _HOMOMORPHISM_RULES)


@pytest.mark.property
@pytest.mark.parametrize("nonlinear", [False, True], ids=["linear", "nonlinear"])
@settings(max_examples=50)
@given(edges=_DAG_EDGES)
def test_why_equals_minimal_witness_image_of_provenance_on_recursive_acyclic_data(
    nonlinear: bool, edges: set[tuple[int, int]]
) -> None:
    facts: list[Fact] = [("edge", edge) for edge in sorted(edges)]
    _assert_why_is_the_image_of_provenance(facts, _NONLINEAR_PATH if nonlinear else _LINEAR_PATH)


# On cyclic data: evaluation terminates (Abo Khamis et al. 2021, Theorem 1.2,
# third item, p. 5) and each witness is minimal and sufficient. Sufficient:
# B derives the tuple from the witness's facts alone. Minimal: removing any
# one fact of the witness loses the derivation in B. B is the set semantics
# of K-relations (Green et al. 2007, p. 3).


def _assert_witnesses_minimal_and_sufficient(facts: list[Fact], rules: list[str]) -> None:
    predicates = {predicate for predicate, _row in facts}
    why = _evaluate(_why_facts(facts), rules, WHY)
    full = _boolean_model(facts, predicates, rules)
    assert {predicate: set(rows) for predicate, rows in why.items()} == {
        predicate: set(rows) for predicate, rows in full.items()
    }
    for predicate, rows in why.items():
        for row, value in rows.items():
            assert value != WHY.zero
            for witness in _witness_facts(value, facts):
                assert row in _boolean_model(witness, predicates, rules).get(predicate, {})
                for fact in witness:
                    reduced = _boolean_model(witness - {fact}, predicates, rules)
                    assert row not in reduced.get(predicate, {})


def test_why_two_company_cross_holding() -> None:
    # A holds a stake in B and B in A; the ground system has two cycles,
    # {own(a,a), own(b,a)} and {own(a,b), own(b,b)}, which N and N[X] refuse
    # and Q solves exactly.
    ab: Fact = ("stake", ("a", "b"))
    ba: Fact = ("stake", ("b", "a"))
    facts = [ab, ba]
    model = _evaluate(_why_facts(facts), _OWNERSHIP, WHY)
    witnesses = {row: _witness_facts(value, facts) for row, value in model["own"].items()}
    assert witnesses == {
        ("a", "b"): {frozenset({ab})},
        ("b", "a"): {frozenset({ba})},
        ("a", "a"): {frozenset({ab, ba})},
        ("b", "b"): {frozenset({ab, ba})},
    }
    _assert_witnesses_minimal_and_sufficient(facts, _OWNERSHIP)


@pytest.mark.parametrize("rules", [_LINEAR_PATH, _NONLINEAR_PATH], ids=["linear", "nonlinear"])
def test_why_transitive_closure_on_a_cycle(rules: list[str]) -> None:
    # The cycle a -> b -> c -> a with the chord a -> c.
    ab, bc, ca, ac = (("edge", edge) for edge in [("a", "b"), ("b", "c"), ("c", "a"), ("a", "c")])
    facts: list[Fact] = [ab, bc, ca, ac]
    model = _evaluate(_why_facts(facts), rules, WHY)
    assert len(model["path"]) == 9
    assert _witness_facts(model["path"][("a", "c")], facts) == {
        frozenset({ac}),
        frozenset({ab, bc}),
    }
    assert _witness_facts(model["path"][("a", "a")], facts) == {
        frozenset({ac, ca}),
        frozenset({ab, bc, ca}),
    }
    _assert_witnesses_minimal_and_sufficient(facts, rules)


_CYCLIC_EDGES = st.sets(st.tuples(st.integers(0, 3), st.integers(0, 3)), max_size=6)


@pytest.mark.property
@pytest.mark.parametrize("rules", [_LINEAR_PATH, _NONLINEAR_PATH], ids=["linear", "nonlinear"])
@settings(max_examples=40, deadline=None)
@given(edges=_CYCLIC_EDGES)
def test_why_witnesses_are_exactly_the_minimal_deriving_subsets(
    rules: list[str], edges: set[tuple[int, int]]
) -> None:
    """Every witness is minimal and sufficient, and no minimal deriving subset is missing.

    The subsets of the input are enumerated and each is evaluated in B; for
    each derived tuple the inclusion-minimal subsets that derive it must be
    exactly its witnesses. Graphs include cycles and self-loops.
    """

    facts: list[Fact] = [("edge", edge) for edge in sorted(edges)]
    why = _evaluate(_why_facts(facts), rules, WHY)
    deriving: dict[Row, list[frozenset[Fact]]] = {}
    for size in range(len(facts) + 1):
        for subset in map(frozenset, combinations(facts, size)):
            for row in _boolean_model(subset, ["edge"], rules).get("path", {}):
                if not any(smaller <= subset for smaller in deriving.get(row, [])):
                    deriving.setdefault(row, []).append(subset)
    assert {row: _witness_facts(value, facts) for row, value in why.get("path", {}).items()} == {
        row: set(subsets) for row, subsets in deriving.items()
    }


# The round bound in the evaluator's docstring: a cyclic component under an
# absorptive semiring converges in at most as many rounds as the component
# has tuples (Abo Khamis et al. 2021, Theorem 1.2, third item, p. 5).


class _CountingWhy:
    """WHY, counting multiplications to recover the number of naive rounds."""

    def __init__(self) -> None:
        self.multiplications = 0

    @property
    def zero(self) -> MinimalWitnessBasis:
        return WHY.zero

    @property
    def one(self) -> MinimalWitnessBasis:
        return WHY.one

    @property
    def stability(self) -> Stability:
        return WHY.stability

    def add(self, left: MinimalWitnessBasis, right: MinimalWitnessBasis) -> MinimalWitnessBasis:
        return WHY.add(left, right)

    def mul(self, left: MinimalWitnessBasis, right: MinimalWitnessBasis) -> MinimalWitnessBasis:
        self.multiplications += 1
        return WHY.mul(left, right)


_REACH = ["reach(X) :- start(X).", "reach(Y) :- reach(X), edge(X, Y)."]


@pytest.mark.parametrize("length", [1, 2, 3, 5, 8])
def test_why_cycle_converges_within_component_size_rounds(length: int) -> None:
    # reach(0..n-1) over the cycle 0 -> 1 -> ... -> n-1 -> 0 is one ground
    # component of n tuples and nothing else is derived. Each round derives
    # every tuple once, one multiplication per body atom: 1 for
    # reach(0) :- start(0), and 2 for each of the n edge bodies. Rounds that
    # change a value are the rounds minus the final one that confirms the
    # fixpoint. From start(0) the k-th round first reaches node k-1, so
    # exactly n rounds change a value: the bound is met with equality.
    facts: list[Fact] = [("start", (0,))]
    facts += [("edge", (node, (node + 1) % length)) for node in range(length)]
    semiring = _CountingWhy()
    model = _evaluate(_why_facts(facts), _REACH, semiring)
    assert len(model["reach"]) == length
    per_round = 1 + 2 * length
    assert semiring.multiplications % per_round == 0
    changing_rounds = semiring.multiplications // per_round - 1
    assert changing_rounds <= length
    assert changing_rounds == length
