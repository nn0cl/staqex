"""Joint store with complex amplitudes (stance a → amplitude-ready).

Each world carries amplitude c ∈ ℂ. Born weight is |c|².
Per-coordinate phase factors (from `phase`) apply when reading that
coordinate for interference — they do not mutate the shared world amp.

Coalescing **sums amplitudes** (interference); vacuum when Σ|c|² = 0.
"""

from __future__ import annotations

import cmath
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Callable, Iterable, Iterator

from .environment import (
    diffuse_per_branch,
    has_environment,
    is_environment_name,
    next_environment_name,
)
from .errors import UnboundCoordinateError
from .trace_reduction import factorized_rest

EPS = 1e-12

_world_workers: ContextVar[int] = ContextVar("staqex_world_workers", default=1)


@contextmanager
def world_workers(n: int) -> Iterator[None]:
    """Run joint maps in this context with up to `n` CPU threads.

    Args:
        n: Worker count. Values below 1 are treated as 1.

    Yields:
        None. The previous worker count is restored on exit, also after an error.
    """
    token = _world_workers.set(max(1, int(n)))
    try:
        yield
    finally:
        _world_workers.reset(token)


def current_world_workers() -> int:
    return max(1, int(_world_workers.get()))


def _coerce_joint_atom(value: Any) -> Any:
    """ADR 0160: Fraction may live on classical scalars; Joint coords stay f64."""
    if isinstance(value, Fraction):
        return float(value)
    return value


def _as_amp(x: complex | float | int) -> complex:
    if isinstance(x, complex):
        return x
    return complex(float(x), 0.0)


@dataclass
class World:
    assign: dict[str, Any]
    amp: complex
    # Multipliers applied when reading a coordinate's amplitude (interfer / phase).
    coord_phase: dict[str, complex] = field(default_factory=dict)

    @property
    def mass(self) -> float:
        """Born probability weight |amp|² (compat alias)."""
        return float(abs(self.amp) ** 2)

    def amp_of(self, name: str) -> complex:
        """Amplitude attributed to coordinate `name` (includes coord phase)."""
        return self.amp * self.coord_phase.get(name, 1.0 + 0.0j)


@dataclass
class Joint:
    """Finite-support joint over named coordinates with complex amplitudes."""

    worlds: list[World] = field(default_factory=list)

    @staticmethod
    def empty() -> Joint:
        return Joint(worlds=[])

    @staticmethod
    def unit() -> Joint:
        return Joint(worlds=[World(assign={}, amp=1.0 + 0.0j)])

    def norm(self) -> float:
        """Σ |c|²."""
        return float(sum(abs(w.amp) ** 2 for w in self.worlds))

    def is_vacuum(self) -> bool:
        return abs(self.norm()) <= EPS or len(self.worlds) == 0

    def variables(self) -> list[str]:
        keys: set[str] = set()
        for w in self.worlds:
            keys.update(w.assign.keys())
        return sorted(k for k in keys if not is_environment_name(k))

    def marginal(self, name: str) -> dict[Any, float]:
        """Born marginal: Σ |c|² over worlds with given coordinate value."""
        acc: dict[Any, float] = defaultdict(float)
        for w in self.worlds:
            if name in w.assign:
                acc[w.assign[name]] += abs(w.amp) ** 2
        return {k: v for k, v in acc.items() if v > EPS}

    def amplitude_marginal(self, name: str) -> dict[Any, complex]:
        """Sum complex amplitudes for each value of `name` (interferes paths)."""
        acc: dict[Any, complex] = defaultdict(complex)
        for w in self.worlds:
            if name in w.assign:
                acc[w.assign[name]] += w.amp_of(name)
        return {k: v for k, v in acc.items() if abs(v) ** 2 > EPS}

    def support_rows(self) -> list[dict[str, Any]]:
        """Describe each stored row, without the hidden environment names.

        Returns:
            One entry per row. Rows that differ only in the environment stay
            separate, so two entries may show the same assignment.
        """
        return [
            {
                "assignment": {
                    k: v for k, v in w.assign.items() if not is_environment_name(k)
                },
                "mass": w.mass,
                "amp": w.amp,
                "coord_phase": dict(w.coord_phase),
            }
            for w in self.worlds
        ]

    def merge_support(self) -> Joint:
        """Merge rows with equal assignment and equal coordinate phases.

        Returns:
            A new joint whose equal rows have their amplitudes added. Rows with
            `|amp|^2 <= EPS` are dropped. A vacuum input gives an empty joint.
        """
        if self.is_vacuum():
            return Joint.empty()
        return Joint(worlds=_coalesce(self.worlds))

    def bind_const(self, name: str, value: Any) -> Joint:
        """Give every row the same value for `name`.

        Args:
            name: Coordinate to add. It should not already exist.
            value: Value to bind. A `Fraction` is stored as `float`.

        Returns:
            A new joint with the same amplitudes and phases. A vacuum input gives an
            empty joint.

        Warning:
            An existing `name` is overwritten without merging rows, so two rows may
            end up with equal assignments.
        """
        if self.is_vacuum():
            return Joint.empty()
        coerced = _coerce_joint_atom(value)
        return Joint(
            worlds=[
                World(
                    assign={**w.assign, name: coerced},
                    amp=w.amp,
                    coord_phase=dict(w.coord_phase),
                )
                for w in self.worlds
            ]
        )

    def bind_pushforward(self, name: str, f: Callable[[dict[str, Any]], Any]) -> Joint:
        """Bind `name` to a function of each row's assignment.

        Args:
            name: Coordinate to add. It should not already exist.
            f: Pure function of the assignment. It may run on worker threads.

        Returns:
            A new joint with the same amplitudes and phases. A vacuum input gives an
            empty joint.

        Warning:
            An existing `name` is overwritten without merging rows. `bind_multi` and
            `bind_split` do merge rows in the same case, which changes the norm.
        """
        if self.is_vacuum():
            return Joint.empty()
        workers = current_world_workers()
        if workers <= 1 or len(self.worlds) < 2:
            return Joint(
                worlds=[
                    World(
                        assign={
                            **w.assign,
                            name: _coerce_joint_atom(f(w.assign)),
                        },
                        amp=w.amp,
                        coord_phase=dict(w.coord_phase),
                    )
                    for w in self.worlds
                ]
            )

        def _one(w: World) -> World:
            return World(
                assign={**w.assign, name: _coerce_joint_atom(f(w.assign))},
                amp=w.amp,
                coord_phase=dict(w.coord_phase),
            )

        with ThreadPoolExecutor(max_workers=workers) as pool:
            out = list(pool.map(_one, self.worlds))
        return Joint(worlds=out)

    def bind_multi(self, updates: dict[str, Callable[[dict[str, Any]], Any]]) -> Joint:
        """Bind several coordinates from each row's assignment at once.

        Args:
            updates: Coordinate name to pure function. Every function sees the
                assignment as it was before this call.

        Returns:
            A new joint with equal rows merged. A vacuum input gives an empty joint.

        Warning:
            Overwriting a coordinate can make rows equal; their amplitudes are then
            added and the norm may change.
        """
        if self.is_vacuum():
            return Joint.empty()
        workers = current_world_workers()

        def _one(w: World) -> World:
            new_a = dict(w.assign)
            computed = {
                k: _coerce_joint_atom(fn(w.assign)) for k, fn in updates.items()
            }
            new_a.update(computed)
            return World(assign=new_a, amp=w.amp, coord_phase=dict(w.coord_phase))

        if workers <= 1 or len(self.worlds) < 2:
            out = [_one(w) for w in self.worlds]
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                out = list(pool.map(_one, self.worlds))
        return Joint(worlds=_coalesce(out))

    def bind_split(
        self, name: str, dist: dict[Any, float] | Callable[[dict[str, Any]], dict[Any, float]]
    ) -> Joint:
        """Split each row into one row per value in a probability table.

        Args:
            name: Coordinate to add. It should not already exist.
            dist: Value to probability weight, or a function of the assignment that
                returns such a table.

        Returns:
            A new joint where each child amplitude is `parent * sqrt(p)`, with equal
            rows merged. Values with `p <= EPS` are skipped without an error. A vacuum
            input gives an empty joint.

        Warning:
            The weights are not checked to sum to 1, so the norm follows their sum.
        """
        if self.is_vacuum():
            return Joint.empty()
        out: list[World] = []
        for w in self.worlds:
            local = dist(w.assign) if callable(dist) else dist
            for val, p in local.items():
                if p <= EPS:
                    continue
                amp = w.amp * cmath.sqrt(p)
                if abs(amp) ** 2 > EPS:
                    out.append(
                        World(
                            assign={**w.assign, name: _coerce_joint_atom(val)},
                            amp=amp,
                            coord_phase=dict(w.coord_phase),
                        )
                    )
        return Joint(worlds=_coalesce(out))

    def _require_coord(self, name: str) -> None:
        """Reject a source that no row holds; an empty result would hide it."""
        if not any(name in w.assign for w in self.worlds):
            raise UnboundCoordinateError(name)

    def project_coord(self, name: str, pred: Callable[[Any], bool]) -> Joint:
        """Keep the rows whose value of `name` satisfies `pred`.

        Args:
            name: Coordinate to test.
            pred: Predicate on that coordinate's value.

        Returns:
            A new joint with the kept rows, without renormalizing.

        Raises:
            ValueError: The joint is not vacuum and no row holds `name`.
        """
        if self.is_vacuum():
            return Joint.empty()
        self._require_coord(name)
        kept = [
            World(
                assign=dict(w.assign),
                amp=w.amp,
                coord_phase=dict(w.coord_phase),
            )
            for w in self.worlds
            if name in w.assign and pred(w.assign[name])
        ]
        if not kept:
            return Joint.empty()
        return Joint(worlds=_coalesce(kept))

    def project_world(self, pred: Callable[[dict[str, Any]], bool]) -> Joint:
        """Keep the rows whose whole assignment satisfies `pred`.

        Args:
            pred: Predicate on a row's assignment.

        Returns:
            A new joint with the kept rows, without renormalizing. It is empty when no
            row matches.
        """
        kept = [
            World(
                assign=dict(w.assign),
                amp=w.amp,
                coord_phase=dict(w.coord_phase),
            )
            for w in self.worlds
            if pred(w.assign)
        ]
        if not kept:
            return Joint.empty()
        return Joint(worlds=_coalesce(kept))

    def map_coord(self, src: str, dest: str, f: Callable[[Any], Any]) -> Joint:
        """Set `dest` to `f(value of src)` in every row.

        Args:
            src: Coordinate to read.
            dest: Coordinate to write. It may equal `src`.
            f: Pure function of one value.

        Returns:
            A new joint with the same amplitudes. Rows are not merged, even when `f`
            maps different inputs to the same output.

        Raises:
            ValueError: The joint is not vacuum and no row holds `src`.

        Warning:
            If only some rows hold `src`, the others are dropped. Unlike the
            `bind_*` methods, a `Fraction` result is not converted.
        """
        if self.is_vacuum():
            return Joint.empty()
        self._require_coord(src)
        return Joint(
            worlds=[
                World(
                    assign={**w.assign, dest: f(w.assign[src])},
                    amp=w.amp,
                    coord_phase=dict(w.coord_phase),
                )
                for w in self.worlds
                if src in w.assign
            ]
        )

    def rename_coord(self, src: str, dest: str) -> Joint:
        """Rename coordinate `src` to `dest`, keeping amplitudes and phases.

        Args:
            src: Existing coordinate.
            dest: New name. No row may already use it.

        Returns:
            A new joint, or this same object when `src == dest` or the joint is
            vacuum.

        Raises:
            ValueError: `dest` is already used and differs from `src`, or the
                joint is not vacuum and no row holds `src`. Neither is checked
                when `src == dest`.
        """
        if src == dest or self.is_vacuum():
            return self
        self._require_coord(src)
        if any(dest in w.assign for w in self.worlds):
            raise ValueError(f"cannot rename `{src}` to occupied coordinate `{dest}`")
        return Joint(
            worlds=[
                World(
                    assign={
                        (dest if key == src else key): value
                        for key, value in w.assign.items()
                    },
                    amp=w.amp,
                    coord_phase={
                        (dest if key == src else key): value
                        for key, value in w.coord_phase.items()
                    },
                )
                for w in self.worlds
                if src in w.assign
            ]
        )

    def trace_out(self, name: str) -> Joint:
        """Discard coordinate `name`.

        If `name` factorizes from the other coordinates, it is removed and they
        keep their amplitudes up to a global phase. Otherwise it stays in the
        rows as part of the hidden environment (ADR 0234).

        Args:
            name: Coordinate to discard. A missing name leaves the rows as they are.

        Returns:
            A new joint in which `name` cannot be read or listed. A vacuum input
            gives an empty joint.
        """
        if self.is_vacuum():
            return Joint.empty()
        exact = factorized_rest(self.worlds, name)
        if exact is not None:
            return Joint(
                worlds=[
                    World(assign=assign, amp=amp, coord_phase=dict(phase))
                    for assign, amp, phase in exact
                    if abs(amp) ** 2 > EPS
                ]
            )
        hidden = next_environment_name(self.worlds)
        return Joint(
            worlds=[
                World(
                    assign={hidden if k == name else k: v for k, v in w.assign.items()},
                    amp=w.amp,
                    coord_phase={
                        k: v for k, v in w.coord_phase.items() if k != name
                    },
                )
                for w in self.worlds
            ]
        )

    def replace_coord(self, name: str, f: Callable[[Any], Any]) -> Joint:
        """Replace each value of `name` with `f(value)`.

        Equivalent to `map_coord(name, name, f)`, with the same errors and warnings.

        Args:
            name: Coordinate to rewrite.
            f: Pure function of one value.

        Returns:
            A new joint.
        """
        return self.map_coord(name, name, f)

    def scale_amp(self, factor: complex) -> Joint:
        """Multiply every amplitude by `factor`.

        Args:
            factor: Complex multiplier. The result is not renormalized.

        Returns:
            A new joint. A vacuum input gives an empty joint. A zero factor keeps
            rows with zero amplitude, which `is_vacuum` reports as vacuum.
        """
        if self.is_vacuum():
            return Joint.empty()
        return Joint(
            worlds=[
                World(
                    assign=dict(w.assign),
                    amp=w.amp * factor,
                    coord_phase=dict(w.coord_phase),
                )
                for w in self.worlds
            ]
        )

    def phase_copy(
        self,
        src: str,
        dest: str,
        theta: float,
        only: Any | None = None,
        *,
        path: bool = False,
    ) -> Joint:
        """Copy `src` to `dest` and apply `e^(i*theta)` (ADR 0232).

        Args:
            src: Coordinate to copy.
            dest: Coordinate that receives the value.
            theta: Phase angle in radians.
            only: If given, only rows where `src` equals this value get the
                phase (oracle mark).
            path: If false, the factor multiplies the row amplitude (a physical
                phase). If true, it is stored as `dest`'s coordinate phase,
                which only `interfer` reads.

        Returns:
            A new joint with equal rows merged. A vacuum input gives an empty
            joint.

        Raises:
            ValueError: The joint is not vacuum and no row holds `src`.

        Warning:
            If only some rows hold `src`, the others are dropped.
        """
        factor = cmath.exp(1j * float(theta))
        if self.is_vacuum():
            return Joint.empty()
        self._require_coord(src)
        out: list[World] = []
        for w in self.worlds:
            if src not in w.assign:
                continue
            ph = dict(w.coord_phase)
            src_ph = ph.get(src, 1.0 + 0.0j)
            val = w.assign[src]
            mark = only is None
            if not mark and val == only:
                mark = True
            elif (
                not mark
                and isinstance(val, (int, float))
                and isinstance(only, (int, float))
                and float(val) == float(only)
            ):
                mark = True
            ph[dest] = src_ph * factor if mark and path else src_ph
            out.append(
                World(
                    assign={**w.assign, dest: val},
                    amp=w.amp * factor if mark and not path else w.amp,
                    coord_phase=ph,
                )
            )
        return Joint(worlds=_coalesce(out))

    def diffuse_copy(self, src: str, dest: str) -> Joint:
        """Apply Grover diffusion to the values of `src` and copy them to `dest`.

        The amplitudes of `src` are summed per value, each sum `c` becomes `2*mean - c`
        over the values present, and the result is normalized. Rows are rescaled in
        proportion within their value. When a discarded coordinate is held as
        environment, this is done separately for each assignment of all other
        coordinates (ADR 0234), and the warning about lost rows does not apply.

        Args:
            src: Coordinate to diffuse.
            dest: Coordinate that receives the value. It may equal `src`.

        Returns:
            A new joint with equal rows merged. It is empty when the joint is vacuum or
            `src` has no nonzero amplitude.

        Warning:
            The mean is taken over values that are present, not over the full domain
            of `src`. Values whose summed amplitude is zero lose their rows.
        """
        if self.is_vacuum():
            return Joint.empty()
        if has_environment(self.worlds):
            rows = diffuse_per_branch(self.worlds, src, dest)
            total = sum(abs(amp) ** 2 for _, amp, _ in rows)
            if total <= EPS:
                return Joint.empty()
            scale = 1.0 / cmath.sqrt(total)
            return Joint(
                worlds=_coalesce(
                    World(assign=assign, amp=amp * scale, coord_phase=phases)
                    for assign, amp, phases in rows
                )
            )
        amps = self.amplitude_marginal(src)
        if not amps:
            return Joint.empty()
        mu = sum(amps.values()) / len(amps)
        flipped = {v: (2 * mu - c) for v, c in amps.items()}
        alive = {v: c for v, c in flipped.items() if abs(c) ** 2 > EPS}
        if not alive:
            return Joint.empty()
        total = sum(abs(c) ** 2 for c in alive.values())
        scale = 1.0 / cmath.sqrt(total)
        out: list[World] = []
        for w in self.worlds:
            if src not in w.assign:
                continue
            v = w.assign[src]
            if v not in alive:
                continue
            old_c = amps[v]
            if abs(old_c) <= EPS:
                continue
            new_amp = w.amp * ((alive[v] * scale) / old_c)
            if abs(new_amp) ** 2 <= EPS:
                continue
            assign = {**w.assign, dest: v}
            ph = dict(w.coord_phase)
            if src in ph and dest != src:
                ph[dest] = ph[src]
            out.append(World(assign=assign, amp=new_amp, coord_phase=ph))
        return Joint(worlds=_coalesce(out))


def _coalesce(worlds: Iterable[World]) -> list[World]:
    # Key: assignment + frozenset of coord phases (so phased copies don't falsely merge).
    acc: dict[tuple, complex] = defaultdict(complex)
    phase_of: dict[tuple, dict[str, complex]] = {}
    assign_of: dict[tuple, dict[str, Any]] = {}
    for w in worlds:
        phase_key = tuple(
            sorted((k, (v.real, v.imag)) for k, v in w.coord_phase.items())
        )
        key = (tuple(sorted(w.assign.items())), phase_key)
        acc[key] += w.amp
        phase_of[key] = dict(w.coord_phase)
        assign_of[key] = dict(w.assign)
    return [
        World(assign=assign_of[k], amp=a, coord_phase=phase_of[k])
        for k, a in acc.items()
        if abs(a) ** 2 > EPS
    ]


def sample_from_marginal(
    marginal: dict[Any, float],
    rng: Any,
) -> Any | None:
    items = [(v, m) for v, m in marginal.items() if m > EPS]
    if not items:
        return None
    total = sum(m for _, m in items)
    if total <= EPS:
        return None
    u = rng.random() * total
    acc = 0.0
    for v, m in items:
        acc += m
        if u <= acc:
            return v
    return items[-1][0]


def cis(theta: float) -> complex:
    """e^{iθ}."""
    return cmath.exp(1j * float(theta))
