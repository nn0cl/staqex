"""Binder lowering bounds."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping
from ..ast_nodes import (
    CompilationUnit,
    IndexDomain,
    OpBin,
    OpBinder,
    OpExpr,
    OpIdentity,
    OpLit,
    OpPauli,
    OpVar,
    RevDomain,
    StateBind,
    TypeRef,
)


MAX_EXPANSION_TERMS = 1_000_000


_BINDER_KINDS = frozenset({"Sigma", "Pi"})  # LISS-0420: renamed from sum/product


_INDEX_ACCESSORS = frozenset({"next", "wrap"})


_INDEX_ACCESS_ERROR = (
    "indexed Pauli must use the binder, next(binder), or wrap(binder)"
)


IDENTITY_ACTING_SPACE_UNDETERMINED = "IDENTITY_ACTING_SPACE_UNDETERMINED"


_REGISTER_TYPES = frozenset({"QubitRegister", "QutritRegister", "QuditRegister"})


@dataclass(frozen=True)
class _Context:
    bindings: Mapping[str, int]
    register_size: int | None
    domain_start: int | None = None
    domain_end: int | None = None
    # name → nested list[float|list] (rank-1 is list[float])
    arrays: Mapping[str, Any] = field(default_factory=dict)
    register_sizes: Mapping[str, int] = field(default_factory=dict)
    descending: bool = False


def _diagnostic(code: str, node: Any, message: str) -> dict[str, Any]:
    return {
        "code": code,
        "line": node.span.line,
        "col": node.span.col,
        "message": message,
    }


def _register_sizes(unit: CompilationUnit) -> dict[str, int]:
    sizes: dict[str, int] = {}
    if unit.main is None:
        return sizes
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name in _REGISTER_TYPES
            and len(stmt.names) == 1
        ):
            continue
        if stmt.ty.name == "QuditRegister" and len(stmt.ty.args) == 2:
            shape = stmt.ty.args[1].name
        elif stmt.ty.args:
            shape = stmt.ty.args[0].name
        else:
            continue
        if shape.isdigit():
            sizes[stmt.names[0]] = int(shape)
    return sizes


def _register_size(unit: CompilationUnit) -> int | None:
    sizes = _register_sizes(unit)
    if not sizes:
        return None
    return next(iter(sizes.values()))


def operator_declared_space(ty: TypeRef | None) -> int | None:
    """Return the concrete single-register shape carried by an operator type.

    LISS-0074 Slice C: resolve `QutritRegister<N>` / `QuditRegister<D,N>` as
    well as `QubitRegister<N>` so identity acting-space is not qubit-only.
    """
    if ty is None or ty.name != "Operator" or len(ty.args) != 1:
        return None
    register = ty.args[0]
    if register.name == "QubitRegister" and len(register.args) == 1:
        shape = register.args[0].name
        return int(shape) if shape.isdigit() else None
    if register.name == "QutritRegister" and len(register.args) == 1:
        shape = register.args[0].name
        return int(shape) if shape.isdigit() else None
    if register.name == "QuditRegister" and len(register.args) == 2:
        shape = register.args[1].name
        return int(shape) if shape.isdigit() else None
    return None


def _is_site_free_identity(expr: OpExpr) -> bool:
    if isinstance(expr, OpIdentity):
        return True
    return isinstance(expr, OpPauli) and expr.kind == "I" and expr.site is None


def _inclusive_bounds(domain: TypeRef) -> tuple[int, int] | None:
    if domain.name != "Index" or len(domain.args) != 2:
        return None
    try:
        return int(domain.args[0].name), int(domain.args[1].name)
    except ValueError:
        return None


def _eval_endpoint(
    expr: OpExpr,
    *,
    bindings: Mapping[str, int],
    register_sizes: Mapping[str, int],
) -> int:
    if isinstance(expr, OpLit):
        return int(expr.value)
    if isinstance(expr, OpVar):
        if expr.name in bindings:
            return int(bindings[expr.name])
        if expr.name in register_sizes:
            return int(register_sizes[expr.name])
        raise ValueError(
            f"static Index endpoint `{expr.name}` is not a binder or register size"
        )
    if isinstance(expr, OpBin) and expr.op in {"+", "-"}:
        lhs = _eval_endpoint(
            expr.lhs, bindings=bindings, register_sizes=register_sizes
        )
        rhs = _eval_endpoint(
            expr.rhs, bindings=bindings, register_sizes=register_sizes
        )
        return lhs + rhs if expr.op == "+" else lhs - rhs
    raise ValueError("unsupported static Index endpoint expression")


def _domain_bounds(
    domain: Any,
    *,
    bindings: Mapping[str, int],
    register_sizes: Mapping[str, int],
) -> tuple[int, int, bool]:
    """Return (start, end, descending) for a binder domain."""
    descending = False
    while isinstance(domain, RevDomain):
        descending = not descending
        domain = domain.inner
    if isinstance(domain, IndexDomain):
        start = _eval_endpoint(
            domain.start, bindings=bindings, register_sizes=register_sizes
        )
        end = _eval_endpoint(
            domain.end, bindings=bindings, register_sizes=register_sizes
        )
        return start, end, descending
    if isinstance(domain, TypeRef):
        bounds = _inclusive_bounds(domain)
        if bounds is None:
            if domain.name in {"Index", "Basis"} and len(domain.args) == 1:
                try:
                    n = int(domain.args[0].name)
                except ValueError as error:
                    raise ValueError("binder domain is not a finite Index or Basis") from error
                return 0, n - 1, descending
            raise ValueError("binder domain is not a finite Index or Basis")
        return bounds[0], bounds[1], descending
    raise ValueError("binder domain is not a finite Index or Basis")


def _raw_binder_bounds(
    expr: OpBinder,
    *,
    bindings: Mapping[str, int] | None = None,
    register_sizes: Mapping[str, int] | None = None,
) -> tuple[int, int]:
    start, end, _descending = _domain_bounds(
        expr.domain,
        bindings=bindings or {},
        register_sizes=register_sizes or {},
    )
    return start, end


def _binder_bounds(
    expr: OpBinder,
    *,
    bindings: Mapping[str, int] | None = None,
    register_sizes: Mapping[str, int] | None = None,
) -> tuple[int, int]:
    start, end = _raw_binder_bounds(
        expr, bindings=bindings, register_sizes=register_sizes
    )
    if start < 0 or end < 0:
        raise ValueError("Index endpoint must be non-negative")
    if end < start:
        raise ValueError("invalid binder range")
    return start, end
