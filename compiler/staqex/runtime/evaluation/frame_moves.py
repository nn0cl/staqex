"""Move-not-copy coordinate handling for user function frames (LISS-0611).

A State-returning call moves its input roots (ADR 0168). Copying a coordinate
and tracing the source later destroys phase, so arguments and returned locals
are renamed instead. Caller coordinates are set aside under a reserved prefix
while the callee runs, so callee names cannot overwrite them.
"""

from __future__ import annotations

from typing import Any

from ...ast_nodes import Call, Expr, TupleExpr, Var
from ...scientific_vocabulary import resolve_scientific_binding
from ..joint import Joint, World
from .context import EvaluatorContext
from .errors import KernelError
from .liveness import expr_free_vars, joint_coord_names

_CALLER = "%caller:"
_ARGUMENT = "%arg:"
_LINEAR_TYPES = {"State", "DensityState"}


def rename_coords(joint: Joint, mapping: dict[str, str]) -> Joint:
    """Rename coordinates all at once; amplitudes and phases are untouched."""
    if not mapping or joint.is_vacuum():
        return joint

    def renamed(values: dict[str, Any]) -> dict[str, Any]:
        return {mapping.get(key, key): value for key, value in values.items()}

    return Joint(
        worlds=[
            World(renamed(w.assign), w.amp, renamed(w.coord_phase))
            for w in joint.worlds
        ]
    )


def moves_arguments(fun: Any) -> bool:
    """True when the call result is a State, so State arguments are consumed."""
    result = fun.return_type
    if result is None:
        return True
    if result.name == "Tuple":
        return any(item.name in _LINEAR_TYPES for item in result.args)
    return result.name in _LINEAR_TYPES


def _is_linear_param(param: Any) -> bool:
    return param.ty is None or param.ty.name in _LINEAR_TYPES


def moved_read_error(name: str) -> KernelError:
    return KernelError(
        f"`{name}` was moved into a function call "
        "and cannot be read again"
    )


def reject_moved_reads(
    context: EvaluatorContext, joint: Joint, expr: Expr
) -> None:
    """Fail when an expression reads a coordinate a call has consumed."""
    consumed = getattr(context, "_moved_coordinates", None)
    if not consumed or joint.is_vacuum():
        return
    moved = expr_free_vars(expr) & consumed
    if not moved:
        return
    shadowed = (
        joint_coord_names(joint)
        | set(context._operator_environment())
        | set(context._object_environment())
    )
    for name in sorted(moved - shadowed):
        raise moved_read_error(name)


def bind_argument(
    context: EvaluatorContext,
    joint: Joint,
    index: int,
    param: Any,
    arg: Expr,
    fun: Any,
    moved: set[str],
    *,
    logs: list[str] | None,
    inspect_out: Any | None,
) -> tuple[Joint, tuple[str, str] | None]:
    """Bind one argument to a temporary; return it with its parameter name."""
    temporary = f"{_ARGUMENT}{index}:{param.name}"
    staged = (temporary, param.name)
    if not isinstance(arg, Var):
        # A single-wire apply relabels through the multi-name binder.
        if _is_apply(arg):
            joint = context._bind_names(
                joint, [temporary], arg, logs=logs, inspect_out=inspect_out
            )
        else:
            joint = context._bind(
                joint, temporary, arg, logs=logs, inspect_out=inspect_out
            )
        objects = context._object_environment()
        if temporary in objects:
            objects[param.name] = objects.pop(temporary)
        return joint, staged

    source = arg.name
    moving = moves_arguments(fun) and _is_linear_param(param)
    if joint.is_vacuum():
        return joint, None
    if source not in joint_coord_names(joint):
        if source in moved or source in context._moved_coordinates:
            raise moved_read_error(source)
        if source == param.name:
            return joint, None
        raise KernelError(
            f"RUNTIME_ERROR: unbound coordinate `{source}` while "
            f"binding parameter `{param.name}` of `{fun.name}`"
        )
    if moving:
        moved.add(source)
        return rename_coords(joint, {source: temporary}), staged
    return joint.bind_pushforward(temporary, lambda a: a[source]), staged


def _is_apply(expr: Expr) -> bool:
    return (
        isinstance(expr, Call)
        and isinstance(expr.callee, Var)
        and expr.callee.name == "apply"
    )


def enter_frame(
    joint: Joint, staged: list[tuple[str, str]], live: set[str]
) -> tuple[Joint, set[str]]:
    """Set caller coordinates aside, then give arguments their names."""
    temporaries = {temporary for temporary, _ in staged}
    stashed = {name: _CALLER + name for name in live - temporaries}
    joint = rename_coords(joint, stashed)
    return rename_coords(joint, dict(staged)), set(stashed.values())


def leave_frame(joint: Joint, stashed: set[str], results: list[str]) -> Joint:
    """Restore caller coordinates; a result name replaces its old value."""
    restored: dict[str, str] = {}
    for hidden in sorted(stashed):
        name = hidden[len(_CALLER) :]
        if name in results:
            joint = joint.trace_out(hidden)
        else:
            restored[hidden] = name
    return rename_coords(joint, restored)


def move_result(joint: Joint, names: list[str], result: Expr) -> Joint | None:
    """Rename returned locals to the caller's names, or None if not possible."""
    items = result.items if isinstance(result, TupleExpr) else [result]
    if joint.is_vacuum() or len(items) != len(names):
        return None
    if not all(isinstance(item, Var) for item in items):
        return None
    assign = joint.worlds[0].assign
    sources = [resolve_scientific_binding(item.name, assign) for item in items]
    if len(set(sources)) != len(sources) or not set(sources) <= set(assign):
        return None
    mapping = {s: n for s, n in zip(sources, names) if s != n}
    # A destination still held by another callee local is dead: trace it first.
    for name in sorted(set(mapping.values()) - set(mapping)):
        if name in joint_coord_names(joint):
            joint = joint.trace_out(name)
    return rename_coords(joint, mapping)
