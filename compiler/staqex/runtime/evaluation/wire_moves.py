"""An operation's result takes over the wire it transforms (LISS-0612).

Writing the result to a second coordinate leaves a copy that records
which-path information and destroys later interference, so the source
coordinate is renamed instead (ADR 0168).
"""

from __future__ import annotations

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
