"""Evaluator: formatting."""

from __future__ import annotations
from fractions import Fraction
from typing import Any
from ..ast_nodes import Call, Var
from .matrix import Matrix


def _format_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _call_name(expr: Call) -> str | None:
    return expr.callee.name if isinstance(expr.callee, Var) else None


def _float_scalars(scalars: dict[str, float | Fraction]) -> dict[str, float]:
    """Project evaluator scalars to float for mixed-state constructors."""
    out: dict[str, float] = {}
    for name, value in scalars.items():
        try:
            out[name] = float(value)
        except (TypeError, ValueError):
            continue
    return out


def _density_matrix_n_qubits(matrix: Matrix) -> int:
    """Qubit count implied by a density matrix's own dimension (LISS-0011):
    the DensityState type parameter, e.g. `Qubit`, is a domain label only
    and never encodes a qubit count -- the constructed matrix is the only
    source of truth."""
    return max(len(matrix), 2).bit_length() - 1
