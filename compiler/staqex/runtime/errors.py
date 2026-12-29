"""Runtime error types that both the joint store and the evaluator raise."""

from __future__ import annotations


class KernelError(Exception):
    """Base error raised while evaluating a Staqex kernel."""


class UnboundCoordinateError(KernelError, ValueError):
    """An operation read a coordinate that the joint does not hold."""

    def __init__(self, name: str) -> None:
        super().__init__(f"unbound coordinate `{name}`")
