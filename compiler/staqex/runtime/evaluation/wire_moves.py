"""An operation's result takes over the wire it transforms (LISS-0612).

Writing the result to a second coordinate leaves a copy that records
which-path information and destroys later interference, so the source
coordinate is renamed instead (ADR 0168).
"""

from __future__ import annotations

from typing import Any

from ...ast_nodes import Call, Expr, Var
from ..joint import Joint
from .context import EvaluatorContext
from .errors import KernelError
from .frame_moves import rename_coords
from .liveness import joint_coord_names


def take_wire(
    context: EvaluatorContext, joint: Joint, source: str, name: str
) -> Joint:
    """Rename ``source`` to ``name``; the old name cannot be read again."""
    # A bare statement has a discard name; the wire stays where it is.
    if source == name or name.startswith("__") or joint.is_vacuum():
        return joint
    live = joint_coord_names(joint)
    if source not in live:
        raise KernelError(f"unbound coordinate `{source}`")
    if name in live:
        joint = joint.trace_out(name)
    consumed = getattr(context, "_moved_coordinates", None)
    if consumed is not None:
        consumed.add(source)
        consumed.discard(name)
    return rename_coords(joint, {source: name})


_GATE_CALLS = {
    "apply", "capply", "controlled", "ocapply", "toffoli", "hadamard",
    "phase", "cnot", "walk_shift", "shift", "grover_diffuse", "diffuse",
}


def movable_seeds(
    joint: Joint, seeds: list[Expr], body: Any
) -> list[str] | None:
    """Seed coordinates a gate body takes over, or None to borrow them.

    Arithmetic bodies borrow their seeds, which stay readable (ADR 0142).
    """
    result = body.result if body is not None else None
    gate = (
        isinstance(result, Call)
        and isinstance(result.callee, Var)
        and result.callee.name in _GATE_CALLS
        and not body.lets
    )
    if not gate or joint.is_vacuum():
        return None
    if not all(isinstance(seed, Var) for seed in seeds):
        return None
    sources = [seed.name for seed in seeds]
    if len(set(sources)) != len(sources):
        return None
    return sources if set(sources) <= joint_coord_names(joint) else None


def take_wires(
    context: EvaluatorContext,
    joint: Joint,
    sources: list[str],
    names: list[str],
) -> Joint:
    """Rename several wires at once, so names may be swapped."""
    mapping = {s: n for s, n in zip(sources, names) if s != n}
    if not mapping or joint.is_vacuum():
        return joint
    for name in sorted(set(mapping.values()) - set(mapping)):
        if name in joint_coord_names(joint):
            joint = joint.trace_out(name)
    consumed = getattr(context, "_moved_coordinates", None)
    if consumed is not None:
        consumed.update(mapping)
        consumed.difference_update(mapping.values())
    return rename_coords(joint, mapping)


def is_moved_away(
    context: EvaluatorContext, joint: Joint, name: str
) -> bool:
    """True for a name whose wire was taken, so there is nothing to trace."""
    consumed = getattr(context, "_moved_coordinates", None) or set()
    return name in consumed and name not in joint_coord_names(joint)
