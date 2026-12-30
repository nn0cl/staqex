"""Discarded coordinates kept as a hidden environment (LISS-0614, ADR 0234).

Discarding a coordinate that is entangled with the rest leaves a mixed state.
A Joint holds amplitudes, so the coordinate stays in the rows under a reserved
name that source programs cannot spell. Nothing may read or list it, and no
operation may remove it or add amplitudes across its values.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

_PREFIX = "%env:"


def is_environment_name(name: str) -> bool:
    return name.startswith(_PREFIX)


def next_environment_name(worlds: list[Any]) -> str:
    """A reserved name that no row of this Joint uses yet."""
    used = [
        int(name[len(_PREFIX) :])
        for world in worlds
        for name in world.assign
        if is_environment_name(name)
    ]
    return f"{_PREFIX}{max(used, default=-1) + 1}"


def has_environment(worlds: list[Any]) -> bool:
    return any(is_environment_name(name) for world in worlds for name in world.assign)


def diffuse_per_branch(
    worlds: list[Any], src: str, dest: str
) -> list[tuple[dict[str, Any], complex, dict[str, complex]]]:
    """Inversion about the mean of ``src``, separately per other values.

    Rows that differ in another coordinate, hidden or visible, never add.
    Returns (assign, amp, coord_phase) rows before normalization.
    """
    values = list(dict.fromkeys(w.assign[src] for w in worlds if src in w.assign))
    branches: dict[str, dict[Any, Any]] = defaultdict(dict)
    for world in worlds:
        if src not in world.assign:
            continue
        rest = sorted(
            (k, v) for k, v in world.assign.items() if k not in {src, dest}
        )
        phases = sorted(
            (k, v.real, v.imag) for k, v in world.coord_phase.items() if k != src
        )
        branches[repr((rest, phases))][world.assign[src]] = world

    rows = []
    for branch in branches.values():
        amps = {value: world.amp_of(src) for value, world in branch.items()}
        mu = sum(amps.values()) / len(values)
        template = next(iter(branch.values()))
        for value in values:
            world = branch.get(value)
            phases = dict((world or template).coord_phase)
            if world is None:
                phases.pop(src, None)
            if src in phases and dest != src:
                phases[dest] = phases[src]
            flipped = 2 * mu - amps.get(value, 0j)
            assign = {**template.assign, src: value, dest: value}
            rows.append((assign, flipped / phases.get(src, 1), phases))
    return rows


def reduced_state_distance(left: list[Any], right: list[Any]) -> float:
    """Frobenius distance between the states of the visible coordinates."""
    lhs = _density(left)
    rhs = _density(right)
    squared = sum(
        abs(lhs.get(key, 0j) - rhs.get(key, 0j)) ** 2 for key in set(lhs) | set(rhs)
    )
    return squared**0.5


def _density(worlds: list[Any]) -> dict[tuple[str, str], complex]:
    """rho[v, v'] = sum over environment values e of c(v, e) conj(c(v', e))."""
    branches: dict[str, dict[str, complex]] = defaultdict(lambda: defaultdict(complex))
    for world in worlds:
        visible = sorted(
            (k, v) for k, v in world.assign.items() if not is_environment_name(k)
        )
        hidden = sorted(
            (k, v) for k, v in world.assign.items() if is_environment_name(k)
        )
        branches[repr(hidden)][repr(visible)] += world.amp
    rho: dict[tuple[str, str], complex] = defaultdict(complex)
    for branch in branches.values():
        for row, amp in branch.items():
            for column, other in branch.items():
                rho[(row, column)] += amp * other.conjugate()
    return rho
