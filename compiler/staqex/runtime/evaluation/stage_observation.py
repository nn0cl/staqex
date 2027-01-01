"""Report the state after each statement of the statement loop (ADR 0231)."""

from __future__ import annotations

from typing import Any, Callable, Iterator, Sequence

from ...stage_observation_port import (
    AmplitudeRow,
    AmplitudeTable,
    AmplitudesWithheld,
    StageObservation,
)
from ..environment import has_environment

_UNIT_TOL = 1e-12


def observed_statements(
    context: Any, stmts: Sequence[Any], current_joint: Callable[[], Any]
) -> Iterator[Any]:
    """Yield statements; report each one the loop finished and continued past.

    A statement that raises, or the terminal ``Measure`` that ends the loop,
    is not reported.
    """

    for stmt in stmts:
        yield stmt
        if context.observer is not None:
            context.observer.after_statement(
                _observation(context, stmt, current_joint())
            )


def _observation(context: Any, stmt: Any, joint: Any) -> StageObservation:
    names = _listed_names(joint)
    table, withheld = _amplitudes(joint, names)
    return StageObservation(
        line=stmt.span.line,
        marginals=tuple(
            (name, tuple(joint.marginal(name).items()))
            for name in names
        ),
        mixed_states=tuple(sorted(context.mixed_states)),
        vacuum=joint.is_vacuum(),
        amplitudes=table,
        amplitudes_withheld=withheld,
    )


def _listed_names(joint: Any) -> tuple[str, ...]:
    """Coordinates that are reported; ``__`` names are internal."""

    return tuple(n for n in joint.variables() if not n.startswith("__"))


def _amplitudes(
    joint: Any, names: tuple[str, ...]
) -> tuple[AmplitudeTable | None, AmplitudesWithheld | None]:
    """Return the table, or why it is not shown (ADR 0233, LISS-0104)."""

    if joint.is_vacuum() or not names:
        return None, None
    if has_environment(joint.worlds):
        return None, AmplitudesWithheld.ENVIRONMENT
    worlds = joint.merge_support().worlds
    if _differ_only_in_unlisted(worlds, names):
        return None, AmplitudesWithheld.UNLISTED_VALUE
    # A stored factor of 1 changes nothing, so it gets no column.
    factor_names = tuple(
        name
        for name in names
        if any(abs(w.coord_phase.get(name, 1) - 1) > _UNIT_TOL for w in worlds)
    )
    rows = [
        AmplitudeRow(
            values=tuple(w.assign.get(name) for name in names),
            amplitude=w.amp,
            factors=tuple(w.coord_phase.get(name, 1 + 0j) for name in factor_names),
        )
        for w in worlds
    ]
    rows.sort(key=lambda row: tuple(_order(value) for value in row.values))
    return AmplitudeTable(names, factor_names, tuple(rows)), None


def _differ_only_in_unlisted(worlds: list[Any], names: tuple[str, ...]) -> bool:
    """True when rows with equal listed values differ in an internal value."""

    unlisted: dict[str, str] = {}
    for world in worlds:
        listed = repr([world.assign.get(name) for name in names])
        rest = repr(sorted((k, v) for k, v in world.assign.items() if k not in names))
        if unlisted.setdefault(listed, rest) != rest:
            return True
    return False


def _order(value: Any) -> tuple[int, Any]:
    """Numbers by size, then everything else by its spelling."""

    if isinstance(value, (int, float)):
        return 0, value
    return 1, repr(value)
