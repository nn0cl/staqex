"""Static rules for `phase` and `path_phase` (ADR 0232).

`phase` is a physical phase of the state. `path_phase` is a relative phase of a
branch value that only `interfer` reads, so any other use would ignore it.
"""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from typing import Any, Iterator

from .ast_nodes import Block, Call, CompilationUnit, Hole, Measure, Pipe, StateBind, Var

PATH_PHASE_CONSUMER_ERROR = "PATH_PHASE_CONSUMER_ERROR"
INTERFER_PHASE_OPERAND_ERROR = "INTERFER_PHASE_OPERAND_ERROR"
QASM_VALUE_PHASE_UNSUPPORTED = "QASM_VALUE_PHASE_UNSUPPORTED"

QASM_VALUE_PHASE_MESSAGE = (
    "OpenQASM emission cannot express a value-specific `phase` yet. "
    "Emitting the program without it would change its result."
)

_CONSUMER_MESSAGE = (
    "A `path_phase` result can only be an operand of `interfer`; any other "
    "operation would ignore its phase. Use `phase` for a physical phase."
)
_OPERAND_MESSAGE = (
    "`phase` is a physical phase of the whole shared amplitude, so it gives "
    "`interfer` no relative phase. Use `path_phase` for this operand."
)


def check_phase_rules(unit: CompilationUnit) -> list[dict[str, Any]]:
    """Report misplaced `path_phase` results and `phase` operands of `interfer`."""

    diagnostics: list[dict[str, Any]] = []
    _visit((unit.decls, unit.main), {}, diagnostics)
    return diagnostics


def has_value_specific_phase(unit: CompilationUnit) -> bool:
    """Whether any `phase` in the unit marks one value (has an `only` argument)."""

    return any(
        name == "phase" and len(operands) >= 3
        for name, operands in map(_operation, _walk((unit.decls, unit.main)))
    )


def _operation(node: Any) -> tuple[str | None, list[Any]]:
    """Name and operands of a direct or piped call; (None, []) otherwise."""

    piped: list[Any] = []
    if isinstance(node, Pipe):
        piped, node = [node.lhs], node.rhs
    if not isinstance(node, Call) or not isinstance(node.callee, Var):
        return None, []
    return node.callee.name, piped + [a for a in node.args if not isinstance(a, Hole)]


def _node_fields(node: Any) -> Iterator[Any]:
    if isinstance(node, (list, tuple)):
        yield from node
    elif is_dataclass(node):
        for field in fields(node):
            yield getattr(node, field.name)


def _walk(node: Any) -> Iterator[Any]:
    yield node
    for child in _node_fields(node):
        yield from _walk(child)


def _kind(expr: Any, env: dict[str, str]) -> str | None:
    """"path" or "phase" when `expr` is such a call or a name bound by one."""

    if isinstance(expr, Var):
        return env.get(expr.name)
    name, _ = _operation(expr)
    return {"path_phase": "path", "phase": "phase"}.get(name or "")


def _report(diagnostics: list, code: str, message: str, node: Any) -> None:
    diagnostics.append(
        {"code": code, "line": node.span.line, "col": node.span.col, "message": message}
    )


def _visit(node: Any, env: dict[str, str], diagnostics: list) -> None:
    if isinstance(node, Block):
        env = dict(env)
    if isinstance(node, StateBind):
        _visit_bound(node.expr, env, diagnostics)
        kind = _kind(node.expr, env) if not isinstance(node.expr, Var) else None
        for name in node.names:
            env.pop(name, None)
            if kind is not None:
                env[name] = kind
        return
    if isinstance(node, Measure):
        if any(env.get(name) == "path" for name in node.tracing_out):
            _report(diagnostics, PATH_PHASE_CONSUMER_ERROR, _CONSUMER_MESSAGE, node)
    name, operands = _operation(node)
    if name == "interfer":
        _visit_interfer(node, operands, env, diagnostics)
        return
    if name == "path_phase":
        _report(diagnostics, PATH_PHASE_CONSUMER_ERROR, _CONSUMER_MESSAGE, node)
        _visit(operands, env, diagnostics)
        return
    if isinstance(node, Var) and env.get(node.name) == "path":
        _report(diagnostics, PATH_PHASE_CONSUMER_ERROR, _CONSUMER_MESSAGE, node)
    for child in _node_fields(node):
        _visit(child, env, diagnostics)


def _visit_bound(expr: Any, env: dict[str, str], diagnostics: list) -> None:
    """A binding is the one place a `path_phase` call may stand on its own."""

    name, operands = _operation(expr)
    if name == "path_phase":
        _visit(operands, env, diagnostics)
    else:
        _visit(expr, env, diagnostics)


def _visit_interfer(node: Any, operands: list, env: dict, diagnostics: list) -> None:
    for operand in operands:
        kind = _kind(operand, env)
        if kind == "phase":
            _report(diagnostics, INTERFER_PHASE_OPERAND_ERROR, _OPERAND_MESSAGE, node)
        elif kind == "path":
            if not isinstance(operand, Var):
                _visit(_operation(operand)[1], env, diagnostics)
        else:
            _visit(operand, env, diagnostics)
