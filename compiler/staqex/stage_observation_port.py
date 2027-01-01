"""Simulator-only observation between statements of ``main`` (ADR 0231)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Protocol


class AmplitudesWithheld(Enum):
    """Why a statement is reported without amplitudes."""

    ENVIRONMENT = "environment"  # a discarded coordinate was entangled
    UNLISTED_VALUE = "unlisted_value"  # rows differ only in a value not listed


@dataclass(frozen=True)
class AmplitudeRow:
    """One assignment of the listed coordinates and its stored amplitude."""

    values: tuple[Any, ...]
    amplitude: complex
    factors: tuple[complex, ...] = ()


@dataclass(frozen=True)
class AmplitudeTable:
    """Amplitudes over all listed coordinates (ADR 0233).

    ``factor_names`` lists the coordinates that carry a ``path_phase`` factor,
    in the order of ``AmplitudeRow.factors``.
    """

    names: tuple[str, ...]
    factor_names: tuple[str, ...]
    rows: tuple[AmplitudeRow, ...]


@dataclass(frozen=True)
class StageObservation:
    """State after one statement, as values only (never the live ``Joint``)."""

    line: int
    marginals: tuple[tuple[str, tuple[tuple[Any, float], ...]], ...]
    mixed_states: tuple[str, ...] = ()
    vacuum: bool = False
    amplitudes: AmplitudeTable | None = None
    amplitudes_withheld: AmplitudesWithheld | None = None


class ExecutionObserverPort(Protocol):
    def after_statement(self, observation: StageObservation) -> None:
        """Receive the state after a statement completed."""
        ...
