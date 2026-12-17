"""Emitter: inputs."""

from __future__ import annotations
from ...ast_nodes import CompilationUnit, OpHop, OpNumber, OpQuadrature, OpVar, Var
from ...qpu_ir import QpuProgram
from .topology import grid


def _source_scalar_bindings(unit: CompilationUnit) -> dict[str, float]:
    """Resolve closed classical scalar bindings for rotation emission."""
    if unit.main is None:
        return {}
    bindings: dict[str, float] = {}
    for statement in unit.main.body.stmts:
        names = getattr(statement, "names", ())
        value = getattr(getattr(statement, "expr", None), "value", None)
        if len(names) == 1 and isinstance(value, (int, float)):
            bindings[names[0]] = float(value)
    return bindings


def _has_executable_canonical_instructions(canonical: QpuProgram) -> bool:
    """Identify canonical gate instructions without consulting the AST."""
    return any(
        instruction.opcode != "Measure"
        for instruction in canonical.get("instructions", ())
    )


def _contains_var_named(value: object, name: str) -> bool:
    if isinstance(value, Var) or getattr(value, "name", None) is not None:
        return getattr(value, "name", None) == name
    if isinstance(value, (list, tuple)):
        return any(_contains_var_named(item, name) for item in value)
    fields = getattr(value, "__dict__", None)
    return bool(fields) and any(_contains_var_named(item, name) for item in fields.values())


def _contains_fock_operator(value: object) -> bool:
    """Identify Fock/grid atoms before canonical QPU fallback can hide them."""
    if isinstance(value, (OpNumber, OpQuadrature, OpHop)):
        return True
    if isinstance(value, OpVar) and value.name in {"N", "Q", "P"}:
        return True
    if isinstance(value, (list, tuple)):
        return any(_contains_fock_operator(item) for item in value)
    fields = getattr(value, "__dict__", None)
    return bool(fields) and any(_contains_fock_operator(item) for item in fields.values())
