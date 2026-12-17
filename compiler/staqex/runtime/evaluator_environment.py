"""Evaluator: environment."""

from __future__ import annotations
from typing import Any, Mapping


def _unitary_operator_definition(self, name: str) -> Any | None:
    """Return one operator definition for extracted gate services."""
    return self.operators.get(name)


def _unitary_operator_environment(self) -> Mapping[str, Any]:
    """Expose the live operator environment without transferring ownership."""
    return self.operators


def _scalar_environment(self) -> Mapping[str, Any]:
    """Expose scalar lookup values to extracted gate services."""
    return self.scalars


def _unit_for(self, name: str) -> str | None:
    """Resolve a live scalar/frame/call-local unit without copying state."""
    unit = self.scalar_units.get(name)
    if unit is None:
        unit = self._frame_units.get(name)
    if unit is None and hasattr(self, "_call_local_units"):
        unit = self._call_local_units.get(name)
    return unit


def _scalar_unit(self, name: str) -> str | None:
    return self.scalar_units.get(name)


def _make_enum_value(self, enum_name: str, variant: str) -> EnumValue:
    from .evaluator import EnumValue

    return EnumValue(enum_name=enum_name, variant=variant)


def _evaluate_classical_call(self, expr: Any, assign: dict[str, Any]) -> Any:
    return self._eval_classical_call(expr, assign)


def _evaluate_classical_op_binder(self, expr: Any, assign: dict[str, Any]) -> Any:
    return self._eval_classical_op_binder(expr, assign)


def _operator_environment(self) -> Mapping[str, Any]:
    return self.operators


def _grid_hamiltonian_environment(self) -> Mapping[str, Any]:
    return self.grid_hamiltonians


def _function_environment(self) -> Mapping[str, Any]:
    return self.funs


def _object_environment(self) -> Mapping[str, Any]:
    return self.objects


def _class_environment(self) -> Mapping[str, Any]:
    return self.classes


def _struct_environment(self) -> Mapping[str, Any]:
    return self.structs


def _enum_environment(self) -> Mapping[str, Any]:
    return self.enums


def _second_quantized_environment(self) -> Mapping[str, Any]:
    return self.second_quantized_operators


def _evaluate_value_with_unit(self, expr: Any, assign: dict[str, Any]) -> Any:
    return self._eval_value_with_unit(expr, assign)


def _evaluate_unit_convert(self, expr: Any, assign: dict[str, Any]) -> Any:
    return self._eval_unit_convert(expr, assign)


def _put_unit(store: dict[str, str], name: str, unit: str | None) -> None:
    if unit is not None:
        store[name] = unit
    else:
        store.pop(name, None)
