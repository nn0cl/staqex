"""Quantum-lineage and classical-measurement classification."""

from __future__ import annotations

from typing import Any

from .ast_nodes import (
    Attr, BinOp, Call, Coin, Dirac, EvolveExpr, Expr, Inspect, KetLit,
    KetSumBinder, Lambda, LitBool, LitFloat, LitInt, Pipe, SuperposeExpr,
    TensorExpr, TupleExpr, UnaryNot, Var, WhenExpr,
)
from .unitarity_ast import _op_name


_QUANTUM_OPS = frozenset(
    {
        "apply",
        "capply",
        "controlled",
        "ocapply",
        "toffoli",
        "hadamard",
        "cnot",
        "phase",
        "path_phase",
        "grover_diffuse",
        "diffuse",
        "interfer",
        "walk_shift",
        "shift",
        "wavepacket",
        "prepare_selection",
    }
)


_STRICT_QUANTUM_OPS = frozenset(
    {
        "apply",
        "capply",
        "ocapply",
        "toffoli",
        "hadamard",
        "cnot",
        "interfer",
        "walk_shift",
        "wavepacket",
    }
)


def _check_measure_target(
    expr: Expr, classical: dict[str, bool], diags: list[dict[str, Any]]
) -> None:
    if isinstance(expr, Var) and classical.get(expr.name, False):
        diags.append(
            {
                "code": "CANNOT_MEASURE_CLASSICAL_VALUE_ERROR",
                "line": expr.span.line,
                "col": expr.span.col,
                "message": (
                    f"`measure` cannot act on classical scalar / elaboration "
                    f"coefficient `{expr.name}` "
                    f"(e.g. ⟨O⟩ from `expect` or Type-First `Float J`). "
                    f"`measure` is Born collapse on a quantum State; "
                    f"classical values are already definite (ADR 0114)."
                ),
            }
        )
    if isinstance(expr, Call) and _op_name(expr) == "expect":
        diags.append(
            {
                "code": "CANNOT_MEASURE_CLASSICAL_VALUE_ERROR",
                "line": expr.span.line,
                "col": expr.span.col,
                "message": (
                    "`measure(expect(...))` is illegal: ⟨O⟩ is a classical scalar, "
                    "not a quantum State."
                ),
            }
        )


def _expr_is_classical_scalar(expr: Expr, classical: dict[str, bool]) -> bool:
    if isinstance(expr, Var):
        return classical.get(expr.name, False)
    if isinstance(expr, Call) and _op_name(expr) == "expect":
        return True
    if isinstance(expr, (LitInt, LitFloat, LitBool)):
        return True
    if isinstance(expr, Inspect):
        return _expr_is_classical_scalar(expr.expr, classical)
    return False


def _expr_is_quantum(
    expr: Expr, quantum: dict[str, bool], *, strict_mode: bool
) -> bool:
    ops = _STRICT_QUANTUM_OPS if strict_mode else _QUANTUM_OPS
    if isinstance(expr, KetLit):
        return True
    if isinstance(expr, KetSumBinder):
        return True
    if isinstance(expr, Coin):
        return False
    if isinstance(expr, Var):
        return quantum.get(expr.name, False)
    if isinstance(expr, Dirac):
        return _expr_is_quantum(expr.arg, quantum, strict_mode=strict_mode)
    if isinstance(expr, Inspect):
        return _expr_is_quantum(expr.expr, quantum, strict_mode=strict_mode)
    if isinstance(expr, UnaryNot):
        return _expr_is_quantum(expr.expr, quantum, strict_mode=strict_mode)
    if isinstance(expr, Call):
        op = _op_name(expr)
        if op in ops:
            return True
        if op == "expect":
            return False
        if op == "occupation":
            return False
        if not strict_mode and op in {"phase", "path_phase", "grover_diffuse"}:
            return True
        return any(
            _expr_is_quantum(a, quantum, strict_mode=strict_mode) for a in expr.args
        )
    if isinstance(expr, WhenExpr):
        return _expr_is_quantum(
            expr.ctrl, quantum, strict_mode=strict_mode
        ) or any(
            _expr_is_quantum(a.body, quantum, strict_mode=strict_mode)
            for a in expr.arms
        )
    if isinstance(expr, SuperposeExpr):
        # LISS-0375: `superpose (control) { ... }` is structurally
        # parallel to `WhenExpr` (SuperposeArm docstring) but was never
        # given the same coherent-lineage recognition here, so a state
        # bound via superpose was silently tracked as non-quantum.
        return _expr_is_quantum(
            expr.ctrl, quantum, strict_mode=strict_mode
        ) or any(
            _expr_is_quantum(a.body, quantum, strict_mode=strict_mode)
            for a in expr.arms
        )
    if isinstance(expr, BinOp):
        return _expr_is_quantum(
            expr.lhs, quantum, strict_mode=strict_mode
        ) or _expr_is_quantum(expr.rhs, quantum, strict_mode=strict_mode)
    if isinstance(expr, TensorExpr):
        return _expr_is_quantum(
            expr.left, quantum, strict_mode=strict_mode
        ) or _expr_is_quantum(expr.right, quantum, strict_mode=strict_mode)
    if isinstance(expr, EvolveExpr):
        if expr.hamiltonian is not None:
            return True
        return any(
            _expr_is_quantum(s, quantum, strict_mode=strict_mode) for s in expr.seeds
        )
    if isinstance(expr, TupleExpr):
        return any(
            _expr_is_quantum(it, quantum, strict_mode=strict_mode) for it in expr.items
        )
    if isinstance(expr, Pipe):
        return _expr_is_quantum(expr.rhs, quantum, strict_mode=strict_mode)
    if isinstance(expr, Attr):
        return _expr_is_quantum(expr.obj, quantum, strict_mode=strict_mode)
    if isinstance(expr, Lambda):
        return _expr_is_quantum(expr.body, quantum, strict_mode=strict_mode)
    return False
