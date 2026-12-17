"""Modules: visibility."""

from __future__ import annotations
from typing import Any
from .access import normalize_visibility
from .ast_nodes import CompilationUnit, Visibility


def _pkg(unit: CompilationUnit) -> list[str] | None:
    return list(unit.package.path) if unit.package else None


def _visible_across(
    vis: Visibility,
    *,
    decl_pkg: list[str] | None,
    use_pkg: list[str] | None,
    same_file: bool,
    same_module: bool = True,
) -> bool:
    _ = decl_pkg, use_pkg
    v = normalize_visibility(vis)
    if v == "private":
        return same_file
    if v == "module":
        return same_module
    return True  # public


def _decl_names(decl: Any) -> list[str]:
    names: list[str] = []
    n = getattr(decl, "name", None)
    q = getattr(decl, "qualified_name", None)
    if isinstance(n, str):
        names.append(n)
    if isinstance(q, str) and q not in names:
        names.append(q)
    return names
