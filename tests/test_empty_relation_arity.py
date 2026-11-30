"""An empty fact relation carries no evidence about its predicate's arity.

Arity is checked in ``_internal._validate_program``. Every Datalog entry
point (``SemiNaiveEvaluator``, the strict-only defeasible fast path, program
files and the CLI's ``run --facts``) reaches it, so each is exercised here.
"""

from __future__ import annotations

import json

import pytest

from gunray import (
    DefeasibleEvaluator,
    DefeasibleTheory,
    Program,
    Rule,
    SemiNaiveEvaluator,
    evaluate_program_file,
)
from gunray.cli import main
from gunray.errors import ArityMismatchError


def test_empty_relation_used_by_rule_evaluates_to_no_derived_facts() -> None:
    model = SemiNaiveEvaluator().evaluate(
        Program(facts={"edge": []}, rules=["path(X,Y) :- edge(X,Y)."])
    )

    assert model.facts.get("path", set()) == set()


def test_empty_relation_used_by_no_rule_is_accepted() -> None:
    model = SemiNaiveEvaluator().evaluate(
        Program(facts={"unused": [], "node": [("a",)]}, rules=["seen(X) :- node(X)."])
    )

    assert model.facts.get("unused", set()) == set()
    assert model.facts["seen"] == {("a",)}


def test_empty_relation_with_two_rule_arities_is_still_an_arity_error() -> None:
    program = Program(
        facts={"edge": []},
        rules=["path(X,Y) :- edge(X,Y).", "loop(X) :- edge(X)."],
    )

    with pytest.raises(ArityMismatchError, match="Predicate edge has inconsistent arity"):
        SemiNaiveEvaluator().evaluate(program)


def test_empty_relation_alongside_non_empty_relations() -> None:
    model = SemiNaiveEvaluator().evaluate(
        Program(
            facts={"edge": [("a", "b"), ("b", "c")], "blocked": []},
            rules=[
                "path(X,Y) :- edge(X,Y), not blocked(X,Y).",
                "path(X,Z) :- path(X,Y), edge(Y,Z), not blocked(Y,Z).",
            ],
        )
    )

    assert model.facts["path"] == {("a", "b"), ("b", "c"), ("a", "c")}


def test_non_empty_relation_still_conflicts_with_rule_arity() -> None:
    program = Program(facts={"edge": [("a",)]}, rules=["path(X,Y) :- edge(X,Y)."])

    with pytest.raises(ArityMismatchError, match="Predicate edge has inconsistent arity"):
        SemiNaiveEvaluator().evaluate(program)


def test_empty_relation_in_strict_only_defeasible_theory() -> None:
    theory = DefeasibleTheory(
        facts={"edge": set()},
        strict_rules=[Rule(id="s1", head="path(X,Y)", body=["edge(X,Y)"])],
        defeasible_rules=[],
        defeaters=[],
        superiority=[],
        conflicts=[],
    )

    model = DefeasibleEvaluator().evaluate(theory)

    assert model.sections["yes"].get("path", set()) == set()


def test_empty_relation_in_defeasible_theory() -> None:
    theory = DefeasibleTheory(
        facts={"bird": {("tweety",)}, "penguin": set()},
        strict_rules=[],
        defeasible_rules=[
            Rule(id="r1", head="flies(X)", body=["bird(X)"]),
            Rule(id="r2", head="~flies(X)", body=["penguin(X)"]),
        ],
        defeaters=[],
        superiority=[],
        conflicts=[],
    )

    model = DefeasibleEvaluator().evaluate(theory)

    assert model.sections["yes"]["flies"] == {("tweety",)}


def test_empty_relation_in_program_file_and_extra_facts(tmp_path, capsys) -> None:
    path = tmp_path / "program.gnr"
    path.write_text("facts: {edge: []}\nrules: ['path(X,Y) :- edge(X,Y).']\n")
    additions = tmp_path / "extra.json"
    additions.write_text('{"edge": [], "other": []}')

    assert evaluate_program_file(path).facts.get("path", set()) == set()
    assert evaluate_program_file(path, facts={"edge": []}, query="path").facts == {"path": set()}
    assert main(["run", str(path), "--facts", str(additions), "--query", "path"]) == 0
    assert json.loads(capsys.readouterr().out) == {"path": []}


def test_empty_program_file_relation_takes_arity_from_extra_facts(tmp_path) -> None:
    path = tmp_path / "program.gnr"
    path.write_text("facts: {edge: []}\nrules: ['path(X,Y) :- edge(X,Y).']\n")

    model = evaluate_program_file(path, facts={"edge": [("a", "b")]}, query="path")

    assert model.facts == {"path": {("a", "b")}}
