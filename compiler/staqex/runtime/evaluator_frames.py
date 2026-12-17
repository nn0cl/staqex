"""Evaluator: frames."""

from __future__ import annotations
from typing import Any, Mapping, MutableMapping
from ..ast_nodes import Attr, Expr, Var
from .evaluation.partial_calls import PartialValue


def _evaluate_set_comprehension(self, expr: Any, assign: dict[str, Any]) -> Any:
    return self._eval_set_comprehension(expr, assign)


def _current_receiver(self) -> Any:
    return self._this


def _set_current_receiver(self, value: Any) -> None:
    self._this = value


def _make_partial_value(
    self, fun_name: str, slots: list[Expr | None]
) -> PartialValue:
    return PartialValue(fun_name=fun_name, slots=slots)


def _compilation_unit(self) -> Any:
    return getattr(self, "_unit", None)


def _expr_qualname(self, expr: Expr) -> str | None:
    """`Topology.ChainLattice` path from Var/Attr chain."""
    if isinstance(expr, Var):
        return expr.name
    if isinstance(expr, Attr):
        base = self._expr_qualname(expr.obj)
        if base is None:
            return None
        return f"{base}.{expr.name}"
    return None


def _frame_environment(self) -> Mapping[str, Any]:
    """Expose frame state through a narrow callback, without copying it."""
    return {"receiver": self._this, "units": self._frame_units}


def _make_class_instance(
    self, class_name: str, fields: dict[str, Any], mutable: set[str]
) -> ClassInstance:
    from .evaluator import ClassInstance

    return ClassInstance(class_name=class_name, fields=fields, mutable=mutable)


def _make_struct_value(
    self, struct_name: str, fields: dict[str, Any], field_units: dict[str, str]
) -> StructValue:
    from .evaluator import StructValue

    return StructValue(
        struct_name=struct_name, fields=fields, field_units=field_units
    )


def _copy_runtime_value(value: Any) -> Any:
    from .evaluator import StructValue

    return value.copy() if isinstance(value, StructValue) else value


def _set_initializing(self, value: bool) -> None:
    self._in_init = value


def _is_initializing(self) -> bool:
    return self._in_init


def _set_frame_units(self, value: dict[str, str]) -> None:
    self._frame_units = value


def _call_local_units_environment(self) -> MutableMapping[str, str] | None:
    """Expose the active call-local unit frame without copying it."""
    return getattr(self, "_call_local_units", None)


def _set_call_local_units_environment(
    self, value: MutableMapping[str, str] | None
) -> None:
    """Replace or clear the active call-local unit frame."""
    if value is None:
        if hasattr(self, "_call_local_units"):
            del self._call_local_units
        return
    self._call_local_units = value


def _scalar_units_environment(self) -> MutableMapping[str, str]:
    return self.scalar_units


def _restore_frame(
    self, receiver: Any, frame_units: dict[str, str]
) -> None:
    """Restore frame state for extracted invocation services."""
    self._this = receiver
    self._frame_units = frame_units
