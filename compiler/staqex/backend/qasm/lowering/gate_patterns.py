"""Lowering gate patterns."""

from __future__ import annotations
from ....ast_nodes import BinOp, Call, Dirac, Expr, ExprStmt, LitFloat, LitInt, Var


def _static_register_size(
    collection: Expr, register_sizes: dict[str, int] | None = None
) -> int | None:
    """Return a finite register size, or None for a dynamic/unsupported bound."""
    if isinstance(collection, Var) and register_sizes is not None:
        size = register_sizes.get(collection.name)
        return size if size is not None and size > 0 else None
    if not (
        isinstance(collection, Call)
        and isinstance(collection.callee, Var)
        and collection.callee.name == "register"
        and len(collection.args) == 1
        and isinstance(collection.args[0], LitInt)
    ):
        return None
    size = collection.args[0].value
    return size if size > 0 else None


def _foreach_apply_call(stmt, element: str) -> Call | None:
    """Extract `apply(U, element)` from a static loop body."""
    if not isinstance(stmt, ExprStmt) or not isinstance(stmt.expr, Call):
        return None
    call = stmt.expr
    if not (
        isinstance(call.callee, Var)
        and call.callee.name == "apply"
        and len(call.args) == 2
        and isinstance(call.args[1], Var)
        and call.args[1].name == element
    ):
        return None
    return call


def _dirac_bit(expr) -> int:
    if isinstance(expr, LitInt):
        return int(expr.value)
    if isinstance(expr, Dirac):
        return _dirac_bit(expr.arg)
    return 0


def _unitary_gate_name(expr) -> str | None:
    """Map Staqex unitary token (Var `X`/`H`/`S`/… or `rx(θ)`) to QASM id."""
    if isinstance(expr, Var):
        n = expr.name
        if n in {"X", "Y", "Z", "H", "S", "T"}:
            return n.lower()
        if n in {"x", "y", "z", "h", "s", "t"}:
            return n
    if isinstance(expr, Call) and isinstance(expr.callee, Var):
        op = expr.callee.name.lower()
        if op in {"rx", "ry", "rz"}:
            return op
    return None


def _rotation_angle(expr, scalars: dict[str, float]) -> float | None:
    """Extract θ from rx|ry|rz(θ) Call; literals / named classical scalars."""
    if not (isinstance(expr, Call) and isinstance(expr.callee, Var)):
        return None
    if expr.callee.name.lower() not in {"rx", "ry", "rz"} or len(expr.args) != 1:
        return None
    arg = expr.args[0]
    if isinstance(arg, LitFloat):
        return float(arg.value)
    if isinstance(arg, LitInt):
        return float(arg.value)
    if isinstance(arg, Var):
        if arg.name in scalars:
            return float(scalars[arg.name])
    if isinstance(arg, BinOp) and arg.op == "/" and isinstance(arg.lhs, Var):
        # pi / 2.0
        if arg.lhs.name in scalars and isinstance(arg.rhs, (LitFloat, LitInt)):
            return float(scalars[arg.lhs.name]) / float(arg.rhs.value)
    return None
