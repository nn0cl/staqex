"""An operation's result takes over the wire it transforms (LISS-0612).

Writing the result to a second coordinate leaves a copy that records
which-path information and destroys later interference, so the source
coordinate is renamed instead (ADR 0168).
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from ...ast_nodes import BinOp, Call, Expr, Var
from ..joint import Joint, World
from .context import EvaluatorContext
from .errors import KernelError
from .frame_moves import moves_arguments, rename_coords
from .liveness import joint_coord_names


def _record_move(
    context: EvaluatorContext, sources: Iterable[str], names: Iterable[str]
) -> None:
    """Mark ``sources`` as moved; ``names`` now hold wires again."""
    consumed = getattr(context, "_moved_coordinates", None)
    if consumed is not None:
        consumed.update(sources)
        consumed.difference_update(names)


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
    _record_move(context, [source], [name])
    return rename_coords(joint, {source: name})


_GATE_CALLS = {
    "apply", "capply", "controlled", "ocapply", "toffoli", "hadamard",
    "phase", "cnot", "walk_shift", "shift", "grover_diffuse", "diffuse",
}


def movable_seeds(
    context: EvaluatorContext, joint: Joint, seeds: list[Expr], body: Any
) -> list[str] | None:
    """Seed coordinates the body's result takes over, or None to borrow them.

    A gate or State-returning call on a seed takes it. Arithmetic bodies
    borrow their seeds, which stay readable (ADR 0142).
    """
    result = body.result if body is not None else None
    if joint.is_vacuum() or not _is_taking_call(context, result):
        return None
    if not all(isinstance(seed, Var) for seed in seeds):
        return None
    sources = [seed.name for seed in seeds]
    if len(set(sources)) != len(sources):
        return None
    if not {arg.name for arg in result.args if isinstance(arg, Var)} & set(sources):
        return None
    return sources if set(sources) <= joint_coord_names(joint) else None


def _is_taking_call(context: EvaluatorContext, expr: Any) -> bool:
    if not (isinstance(expr, Call) and isinstance(expr.callee, Var)):
        return False
    fun = context._function_environment().get(expr.callee.name)
    if fun is not None:
        return moves_arguments(fun)
    return expr.callee.name in _GATE_CALLS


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
    _record_move(context, mapping.keys(), mapping.values())
    return rename_coords(joint, mapping)


def drop_projected_source(
    context: EvaluatorContext, joint: Joint, expr: Expr, name: str
) -> Joint:
    """Let the result of ``project(source, ...)`` take over ``source``.

    ``name`` must already hold the projected value of ``source``, so removing
    ``source`` merges no rows. A temporary name leaves the source in place:
    a norm reads it, and the enclosing binding takes it over.
    """
    if not _is_projection(expr) or name.startswith("__") or joint.is_vacuum():
        return joint
    source = expr.args[0].name
    if source == name:
        return joint
    _record_move(context, [source], [name])
    return Joint(
        worlds=[_without_source(world, source, name) for world in joint.worlds]
    )


def binds_projection(expr: Expr) -> bool:
    """True when a binding takes over a wire by projecting it.

    Covers a projection alone or as an operand of an arithmetic expression.
    Such a statement has an effect even when its result is unused, so it must
    not be skipped.
    """
    if isinstance(expr, BinOp):
        return _is_projection(expr.lhs) or _is_projection(expr.rhs)
    return _is_projection(expr)


def _is_projection(expr: Expr) -> bool:
    return (
        isinstance(expr, Call)
        and isinstance(expr.callee, Var)
        and expr.callee.name == "project"
        and bool(expr.args)
        and isinstance(expr.args[0], Var)
    )


def _without_source(world: World, source: str, name: str) -> World:
    assign = {key: value for key, value in world.assign.items() if key != source}
    phases = dict(world.coord_phase)
    if source in phases:
        phases[name] = phases.pop(source)
    return World(assign, world.amp, phases)


def is_moved_away(
    context: EvaluatorContext, joint: Joint, name: str
) -> bool:
    """True for a name whose wire was taken, so there is nothing to trace."""
    consumed = getattr(context, "_moved_coordinates", None) or set()
    return name in consumed and name not in joint_coord_names(joint)
