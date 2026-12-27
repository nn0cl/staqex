"""Simulator-only observation between statements of ``main`` (ADR 0231)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class StageObservation:
    """State after one statement, as values only (never the live ``Joint``)."""

    line: int
    marginals: tuple[tuple[str, tuple[tuple[Any, float], ...]], ...]
    mixed_states: tuple[str, ...] = ()
    vacuum: bool = False


class ExecutionObserverPort(Protocol):
    def after_statement(self, observation: StageObservation) -> None:
        """Receive the state after a statement completed."""
        ...
