"""User-module import resolution (ADR 0054) + encapsulation (ADR 0058).

`compile_path(entry)` walks `import` edges and merges accessible library
symbols into the entry compilation unit. Visibility: `pub` / default module /
leading `_` (no Java exports ceremony).

Cross-module: only `pub` symbols merge; use of a skipped module-private name
from another module yields `MODULE_PRIVATE_ACCESS_ERROR`.

Scientific scope blocks (`theory` / `experiment` / `workflow` / `execution` /
`report`) always merge across the import graph so body-level phase visibility
(LISS-0076) applies at the module boundary.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .access import find_module_info, normalize_visibility, same_package
from .ast_nodes import (
    Attr,
    Call,
    ClassDecl,
    CompilationUnit,
    EnumDecl,
    FunDecl,
    ImportDecl,
    MainDecl,
    Pipe,
    ScientificScopeDecl,
    StateBind,
    StructDecl,
    Var,
    Visibility,
)
from .lexer import Lexer
from .parser import ParseError, Parser
from .source_port import FilesystemSourceAdapter, SourcePort
from .modules_selection import _selected_imports
from .modules_paths import _parse_file, _is_stdlib_import
from .modules_visibility import _pkg, _visible_across, _decl_names
from .modules_references import (
    _collect_free_call_names,
    _fun_body_free_call_names,
    _expand_selective_with_transitive_funs,
    _collect_entry_refs,
)
from . import modules_paths as _paths


@dataclass
class ModuleGraph:
    """Loaded units keyed by resolved file path."""

    units: dict[Path, CompilationUnit] = field(default_factory=dict)
    diagnostics: list[dict[str, Any]] = field(default_factory=list)
    order: list[Path] = field(default_factory=list)  # deps-first
    module_root: dict[Path, Path | None] = field(default_factory=dict)
    hidden: dict[str, dict[str, Any]] = field(default_factory=dict)


def resolve_import_path(
    imp: ImportDecl,
    *,
    entry_package: list[str],
    entry_dir: Path,
) -> Path | None:
    """Map `import a.b.c.mod` → `entry_dir/…/mod.sqx` under the entry package.

    ADR 0183: package-relative paths use leading `.` segments (each `.` walks
    one package parent, then remaining idents are path under that package).
    """
    return _paths.resolve_import_path(imp, entry_package=entry_package, entry_dir=entry_dir)


def load_module_graph(
    entry: Path,
    *,
    source_port: SourcePort | None = None,
) -> ModuleGraph:
    entry = entry.resolve()
    port: SourcePort = source_port if source_port is not None else FilesystemSourceAdapter()
    graph = ModuleGraph()
    if not entry.is_file():
        graph.diagnostics.append(
            {
                "code": "MODULE_NOT_FOUND_ERROR",
                "line": 1,
                "col": 1,
                "message": f"entry file not found: {entry}",
            }
        )
        return graph

    entry_unit, diags = _parse_file(entry, source_port=port)
    graph.diagnostics.extend(diags)
    if entry_unit is None:
        return graph

    # ADR 0178: attach lane from source marker for soft diagnostics.
    try:
        from .experiment_profile import detect_lane

        entry_src = port.read_text(str(entry))
        entry_unit.lane = detect_lane(entry_src)
    except OSError:
        pass

    entry_package = list(entry_unit.package.path) if entry_unit.package else []
    entry_dir = entry.parent
    graph.units[entry] = entry_unit

    entry_mod_root, _entry_mod, mod_diags = find_module_info(entry, source_port=port)
    graph.diagnostics.extend(mod_diags)
    graph.module_root[entry] = entry_mod_root

    visiting: set[Path] = set()
    done: set[Path] = set()

    def visit(path: Path) -> None:
        if path in done:
            return
        if path in visiting:
            graph.diagnostics.append(
                {
                    "code": "MODULE_CYCLE_ERROR",
                    "line": 1,
                    "col": 1,
                    "message": f"import cycle involving {path.name}",
                }
            )
            return
        visiting.add(path)
        unit = graph.units.get(path)
        if unit is None:
            unit, d2 = _parse_file(path, source_port=port)
            graph.diagnostics.extend(d2)
            if unit is None:
                visiting.discard(path)
                return
            graph.units[path] = unit
        if path not in graph.module_root:
            root, _info, d_m = find_module_info(path, source_port=port)
            graph.diagnostics.extend(d_m)
            graph.module_root[path] = root
        pkg = list(unit.package.path) if unit.package else entry_package
        for imp in unit.imports:
            if _is_stdlib_import(imp):
                continue
            target = resolve_import_path(
                imp, entry_package=pkg if pkg else entry_package, entry_dir=entry_dir
            )
            if target is None:
                target = resolve_import_path(
                    imp, entry_package=entry_package, entry_dir=entry_dir
                )
            if target is None:
                graph.diagnostics.append(
                    {
                        "code": "MODULE_NOT_FOUND_ERROR",
                        "line": imp.span.line,
                        "col": imp.span.col,
                        "message": (
                            f"cannot resolve import `{'.'.join(imp.path)}` "
                            f"from {path.name}"
                        ),
                    }
                )
                continue

            if target not in graph.units:
                u2, d3 = _parse_file(target, source_port=port)
                graph.diagnostics.extend(d3)
                if u2 is None:
                    continue
                graph.units[target] = u2
            tgt_root, _tgt_mod, d4 = find_module_info(target, source_port=port)
            graph.diagnostics.extend(d4)
            graph.module_root[target] = tgt_root
            visit(target)
        visiting.discard(path)
        done.add(path)
        graph.order.append(path)

    visit(entry)
    return graph


def merge_modules(entry: Path, graph: ModuleGraph) -> CompilationUnit | None:
    """Deps-first merge of accessible declarations and class fields."""
    if entry not in graph.units:
        return None
    entry_unit = graph.units[entry]
    entry_pkg = _pkg(entry_unit)
    entry_root = graph.module_root.get(entry)
    merged_decls: list[Any] = []
    harvested_fields: list[StateBind] = []
    entry_refs = _collect_entry_refs(entry_unit)

    selected_for_path = _selected_imports(graph, entry, entry_pkg, entry_unit)

    for path in graph.order:
        if path == entry:
            continue
        unit = graph.units[path]
        unit_pkg = _pkg(unit)
        same_file = False
        dep_root = graph.module_root.get(path)
        same_module = dep_root == entry_root
        allowed = selected_for_path.get(path)
        for decl in unit.decls:
            # LISS-0076 Slice C: scientific scopes participate in the linked
            # program's phase graph even when they lack a `pub` marker, so
            # Execution symbols cannot leak into Theory across imports.
            if isinstance(decl, ScientificScopeDecl):
                merged_decls.append(decl)
                continue
            vis: Visibility = getattr(decl, "visibility", "module")  # type: ignore[assignment]
            if not _visible_across(
                vis,
                decl_pkg=unit_pkg,
                use_pkg=entry_pkg,
                same_file=same_file,
                same_module=same_module,
            ):
                for n in _decl_names(decl):
                    graph.hidden[n] = {
                        "visibility": normalize_visibility(vis),
                        "path": str(path),
                    }
                    short = n.split(".")[-1]
                    if n in entry_refs or short in entry_refs:
                        graph.diagnostics.append(
                            {
                                "code": "MODULE_PRIVATE_ACCESS_ERROR",
                                "line": 1,
                                "col": 1,
                                "message": (
                                    f"cannot access module-private `{n}` from "
                                    f"another module (mark `pub` to export)"
                                ),
                            }
                        )
                continue
            # ADR 0177: skip decls not named in selective import braces.
            if allowed is not None:
                short_names = {n.split(".")[-1] for n in _decl_names(decl)}
                if short_names.isdisjoint(allowed):
                    continue
            if isinstance(decl, ClassDecl):
                merged_decls.append(decl)
                if vis == "public" or same_package(unit_pkg, entry_pkg) or same_module:
                    for f in decl.fields or []:
                        harvested_fields.append(f)
            elif isinstance(decl, (EnumDecl, StructDecl)):
                merged_decls.append(decl)
            elif isinstance(decl, FunDecl):
                if decl.visibility == "public" or (
                    decl.visibility in {"module", "package"} and same_module
                ):
                    merged_decls.append(decl)

    for decl in entry_unit.decls:
        merged_decls.append(decl)

    main = entry_unit.main
    harvested_all = list(harvested_fields)
    if main is not None and harvested_all:
        entry_bind_names: set[str] = set()
        for stmt in main.body.stmts:
            if isinstance(stmt, StateBind):
                entry_bind_names.update(stmt.names)
        for hb in harvested_all:
            for n in hb.names:
                if n in entry_bind_names:
                    graph.diagnostics.append(
                        {
                            "code": "CONFIG_HARVEST_COLLISION_ERROR",
                            "line": getattr(hb.span, "line", 1),
                            "col": getattr(hb.span, "col", 1),
                            "message": (
                                f"harvested config `{n}` collides with entry "
                                f"main bind (rename one side)"
                            ),
                        }
                    )
        from .ast_nodes import Block

        new_stmts = harvested_all + list(main.body.stmts)
        main = MainDecl(
            params=main.params,
            body=Block(stmts=new_stmts, span=main.body.span),
            span=main.span,
            return_type=main.return_type,
        )

    return CompilationUnit(
        package=entry_unit.package,
        imports=entry_unit.imports,
        decls=merged_decls,
        main=main,
        span=entry_unit.span,
        lane=entry_unit.lane,
    )
