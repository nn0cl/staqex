"""Modules: selection."""

from __future__ import annotations
from pathlib import Path
from .modules_paths import _is_stdlib_import, resolve_import_path
from .modules_references import _expand_selective_with_transitive_funs


def _selected_imports(graph, entry, entry_pkg, entry_unit):
    # ADR 0177: selective import — map dep path → allowed short names (None = all).
    # LISS-0295: expand each selective set with same-module free-fn callees so
    # nested free-fn bodies remain executable without forcing every helper into
    # the entry import list (and without inlining sample scores).
    selected_for_path: dict[Path, set[str] | None] = {}
    entry_dir = entry.parent
    for imp in entry_unit.imports:
        if _is_stdlib_import(imp):
            continue
        target = resolve_import_path(
            imp, entry_package=entry_pkg or [], entry_dir=entry_dir
        )
        if target is None:
            continue
        if imp.selected is not None:
            selected_for_path[target] = set(imp.selected)
        elif target not in selected_for_path:
            selected_for_path[target] = None

    for path, allowed in list(selected_for_path.items()):
        if allowed is None:
            continue
        unit = graph.units.get(path)
        if unit is None:
            continue
        selected_for_path[path] = _expand_selective_with_transitive_funs(
            unit, allowed
        )
    return selected_for_path
