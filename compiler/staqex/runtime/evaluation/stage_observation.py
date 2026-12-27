"""Report the state after each statement of the statement loop (ADR 0231)."""

from __future__ import annotations

from typing import Any, Callable, Iterator, Sequence

from ...stage_observation_port import StageObservation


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
    return StageObservation(
        line=stmt.span.line,
        marginals=tuple(
            (name, tuple(joint.marginal(name).items()))
            for name in joint.variables()
            if not name.startswith("__")
        ),
        mixed_states=tuple(sorted(context.mixed_states)),
        vacuum=joint.is_vacuum(),
    )
