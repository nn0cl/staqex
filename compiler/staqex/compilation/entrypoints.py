"""Compilation entrypoints."""

from __future__ import annotations
from pathlib import Path
from typing import Any
from ..ast_nodes import CompilationUnit
from ..lexer import Lexer
from ..modules import load_module_graph, merge_modules
from ..source_port import SourcePort
from ..parser import ParseError, Parser
from ..scientific_semantic_ir import build_inspection, build_scientific_semantic_ir
from .result import _HARD_CODES, CompileResult
from .analysis import _analyze_unit


def compile_source(source: str, *, strict_evolution: bool = False) -> CompileResult:
    from ..experiment_profile import detect_lane, has_experiment_profile
    from ..h1_authoring import analyze_h1_source, is_h1_unit

    lexer = Lexer(source)
    tokens, lex_diags = lexer.tokenize()
    diags: list[dict[str, Any]] = list(lex_diags)

    unit: CompilationUnit | None = None
    try:
        parser = Parser(
            tokens,
            experiment_profile=has_experiment_profile(source),
        )
        unit = parser.parse()
        diags.extend(parser.diagnostics)
    except ParseError as e:
        diags.append(
            {
                "code": getattr(e, "code", None) or "PARSE_ERROR",
                "line": e.line,
                "col": e.col,
                "message": e.message,
            }
        )
        return CompileResult(unit=None, diagnostics=diags)

    if unit is not None:
        unit.lane = detect_lane(source)
        if is_h1_unit(unit):
            analysis = analyze_h1_source(source, unit=unit)
            scientific_semantic_ir = build_scientific_semantic_ir(unit)
            return CompileResult(
                unit=unit,
                diagnostics=diags + analysis.diagnostics,
                symbolic_ir=None,
                physics_ir=analysis.physics_ir,
                state_transform_plan=analysis.state_transform_plan,
                quantum_semantic_ir=analysis.quantum_semantic_ir,
                scientific_semantic_ir=scientific_semantic_ir,
                semantic_inspection=build_inspection(scientific_semantic_ir),
                semantic_snapshot=build_inspection(scientific_semantic_ir),
                execution_authority="scientific_semantic_ir",
            )
    return _analyze_unit(
        unit, diags, strict_evolution=strict_evolution, source_id="<memory>"
    )


def compile_path(
    entry: str | Path,
    *,
    source_port: SourcePort | None = None,
    strict_evolution: bool = False,
) -> CompileResult:
    """Compile an entry `.sqx` file with ADR 0054 user-module import linking."""
    path = Path(entry)
    graph = load_module_graph(path, source_port=source_port)
    diags: list[dict[str, Any]] = list(graph.diagnostics)
    if any(d.get("code") in _HARD_CODES for d in diags):
        return CompileResult(unit=None, diagnostics=diags)

    unit = merge_modules(path.resolve(), graph)
    diags = list(graph.diagnostics)
    if unit is None:
        diags.append(
            {
                "code": "MODULE_NOT_FOUND_ERROR",
                "line": 1,
                "col": 1,
                "message": f"failed to merge modules for {path}",
            }
        )
        return CompileResult(unit=None, diagnostics=diags)

    if any(d.get("code") in _HARD_CODES for d in diags):
        return CompileResult(unit=unit, diagnostics=diags, checker=None)

    return _analyze_unit(
        unit,
        diags,
        strict_evolution=strict_evolution,
        source_id=str(path.resolve()),
    )


def analyze_source(source: str) -> list[dict[str, Any]]:
    """Drop-in for spec-verification compile_gate (same diagnostic dict shape)."""
    return compile_source(source).diagnostics
