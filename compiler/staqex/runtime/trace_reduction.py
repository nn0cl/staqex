"""Exact reduction of a Joint when the traced coordinate factorizes (LISS-0611).

A Joint holds one pure state. Tracing out a coordinate keeps it pure only when
the state is a product of that coordinate and the rest; then the amplitudes of
the rest are known exactly. Otherwise the caller keeps its diagonal reduction.
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any

_REL_TOL = 1e-9

_Key = tuple[tuple[str, Any], ...]


def factorized_rest(
    worlds: list[Any], name: str
) -> list[tuple[dict[str, Any], complex, dict[str, complex]]] | None:
    """Return (assign, amp, coord_phase) rows of the rest, or None if mixed."""
    columns: dict[Any, dict[_Key, complex]] = defaultdict(dict)
    rest: dict[_Key, tuple[dict[str, Any], dict[str, complex]]] = {}
    for world in worlds:
        assign = {k: v for k, v in world.assign.items() if k != name}
        phase = {k: v for k, v in world.coord_phase.items() if k != name}
        key = tuple(sorted(assign.items()))
        if key in rest and rest[key][1] != phase:
            return None
        rest[key] = (assign, phase)
        column = columns[world.assign.get(name)]
        if key in column:
            return None  # uncoalesced rows: keep the mass-based reduction
        column[key] = world.amp

    norms = {t: sum(abs(a) ** 2 for a in col.values()) for t, col in columns.items()}
    total = sum(norms.values())
    if total <= 0:
        return None
    pivot = columns[max(norms, key=norms.__getitem__)]
    pivot_key = max(pivot, key=lambda k: abs(pivot[k]))
    if not all(
        _proportional(column, pivot, pivot_key, rest)
        for column in columns.values()
    ):
        return None

    # The global phase is free: make the largest amplitude real and positive.
    unit = pivot[pivot_key].conjugate() / abs(pivot[pivot_key])
    scale = math.sqrt(total / sum(abs(a) ** 2 for a in pivot.values()))
    return [
        (rest[key][0], amp * unit * scale, rest[key][1])
        for key, amp in pivot.items()
    ]


def _proportional(
    column: dict[_Key, complex],
    pivot: dict[_Key, complex],
    pivot_key: _Key,
    keys: dict[_Key, Any],
) -> bool:
    """True when ``column`` is a complex multiple of ``pivot``."""
    ratio = column.get(pivot_key, 0j) / pivot[pivot_key]
    size = math.sqrt(sum(abs(a) ** 2 for a in column.values()))
    return all(
        abs(column.get(key, 0j) - ratio * pivot.get(key, 0j)) <= _REL_TOL * size
        for key in keys
    )
