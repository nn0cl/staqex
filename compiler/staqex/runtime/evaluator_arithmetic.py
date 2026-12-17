"""Evaluator: arithmetic."""

from __future__ import annotations
from fractions import Fraction
from typing import Any
from .evaluation.errors import KernelError


def _is_numeric(value: Any) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def _apply_op(op: str, l: Any, r: Any) -> Any:
    if op == "+":
        return l + r
    if op == "-":
        return l - r
    if op == "*":
        return l * r
    if op == "/":
        if r == 0 or r == 0.0:
            # failure as value tag (ADR 0025) — classical context in joint atom
            return ("Err", "DivByZero")
        # ADR 0160: exact rational on int/Fraction operands; float otherwise.
        if isinstance(l, bool) or isinstance(r, bool):
            return l / r
        if isinstance(l, Fraction) or isinstance(r, Fraction):
            return Fraction(l) / Fraction(r)
        if isinstance(l, int) and isinstance(r, int):
            return Fraction(l, r)
        return l / r
    if op == "^":
        return l**r
    if op == "==":
        return l == r
    if op == "!=":
        return l != r
    if op == "<":
        return l < r
    if op == "<=":
        return l <= r
    if op == ">":
        return l > r
    if op == ">=":
        return l >= r
    if op == "&&":
        # ADR 0196: total pushforward -- l/r are already fully evaluated by
        # the caller before this function runs (no lazy sub-expressions
        # reach here), so this is a plain truth-table combination of two
        # known values, not classical short-circuit control flow.
        return bool(l) and bool(r)
    if op == "||":
        return bool(l) or bool(r)
    if op == "Implies":
        # LISS-0425: A => B, i.e. !A || B.
        return (not bool(l)) or bool(r)
    raise KernelError(f"unknown op {op}")
