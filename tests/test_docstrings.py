import ast
import inspect
from collections.abc import Iterator
from dataclasses import fields, is_dataclass
from enum import Enum
from functools import cache
from itertools import pairwise
from pathlib import Path

import pytest

import bzw

SELF_EXPLANATORY = {bzw.Color, bzw.SceneryMaterial, bzw.Team, bzw.TeamFlag, bzw.Texture, bzw.Variable}
CLASSES = [item for name in bzw.__all__ if isinstance(item := getattr(bzw, name), type)]
MODULES = [ast.parse(path.read_text(encoding="utf-8")) for path in Path(inspect.getfile(bzw)).parent.rglob("*.py")]


def is_docstring(statement: ast.stmt) -> bool:
    return isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant)


def variables(body: list[ast.stmt]) -> Iterator[tuple[str, bool]]:
    for statement, following in pairwise([*body, ast.Pass()]):
        targets = statement.targets if isinstance(statement, ast.Assign) else [getattr(statement, "target", None)]
        yield from ((target.id, is_docstring(following)) for target in targets if isinstance(target, ast.Name))


@cache
def members() -> dict[str, dict[str, bool]]:
    return {
        node.name: dict(variables(node.body))
        for module in MODULES
        for node in module.body
        if isinstance(node, ast.ClassDef)
    }


def is_documented(owner: type, name: str) -> bool:
    return next(members()[item.__name__][name] for item in owner.__mro__ if name in members().get(item.__name__, {}))


def docstring(item: object) -> str:
    return inspect.getdoc(item) or ""


def methods(owner: type) -> Iterator[str]:
    for item in owner.__mro__:
        if item.__module__.startswith("bzw"):
            public = {name: value for name, value in vars(item).items() if not name.startswith("_")}
            yield from (name for name, value in public.items() if inspect.isfunction(value) or type(value) is property)


@pytest.mark.parametrize("owner", CLASSES, ids=lambda owner: owner.__name__)
def test_public_classes_and_their_members_have_docstrings(owner: type) -> None:
    parameters = [spec.name for spec in fields(owner) if spec.init] if is_dataclass(owner) else []
    choices = list(owner.__members__) if issubclass(owner, Enum) and owner not in SELF_EXPLANATORY else []

    assert not (owner.__doc__ or f"{owner.__name__}(").startswith(f"{owner.__name__}(")
    assert [name for name in parameters + choices if not is_documented(owner, name)] == []
    assert [name for name in methods(owner) if not docstring(getattr(owner, name))] == []


def test_everything_else_that_is_public_has_a_docstring() -> None:
    documented = {name for module in MODULES for name, has_docstring in variables(module.body) if has_docstring}
    functions = {name for name in bzw.__all__ if inspect.isfunction(getattr(bzw, name))}

    assert all(docstring(getattr(bzw, name)) for name in functions)
    assert set(bzw.__all__) - functions - {owner.__name__ for owner in CLASSES} <= documented
