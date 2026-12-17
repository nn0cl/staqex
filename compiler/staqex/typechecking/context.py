"""Explicit context contract for extracted typechecking families."""

from __future__ import annotations

from ..dimensions import DIMLESS, Dim
from dataclasses import dataclass

from typing import Any, Protocol


class TypeCheckContext(Protocol):
    """The single live environment and diagnostic owner for typechecking."""

    env: dict[str, Any]
    diagnostics: list[dict]

    def _check_declaration(self, *args: Any, **kwargs: Any) -> Any: ...

    def _check_operator(self, *args: Any, **kwargs: Any) -> Any: ...

    def _check_dimensions(self, *args: Any, **kwargs: Any) -> Any: ...

    def _infer_expression(self, *args: Any, **kwargs: Any) -> Any: ...

    def _check_evolution(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_check_declaration(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_check_operator(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_check_dimensions(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_infer_expression(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_check_evolution(self, *args: Any, **kwargs: Any) -> Any: ...


@dataclass(frozen=True, slots=True)
class Ty:
    """Runtime/static type: State wrapper, Classical scalar, Operator, + physical dimension."""
    kind: str
    payload: str
    dim: Dim = DIMLESS
    unit: str | None = None

    def __str__(self) -> str:
        if self.kind == 'Classical':
            base = f'Classical<{self.payload}>'
        elif self.kind == 'Operator':
            base = f'Operator<{self.payload}>'
        elif self.kind == 'Unit':
            return 'Unit'
        elif self.kind == 'Register':
            base = f'QubitRegister<{self.payload}>'
        elif self.kind == 'Param':
            base = f'Param<{self.payload}>'
        elif self.kind == 'POVM':
            base = f'POVM<{self.payload}>'
        elif self.kind in {'Meta', 'Execution', 'Discrete'}:
            return self.payload
        elif self.kind == 'DiagnosticView':
            base = f'DiagnosticView<{self.payload}>'
        elif self.kind == 'Continuous':
            base = f'Continuous<{self.payload}>'
        elif self.kind == 'Domain':
            base = f'Domain<{self.payload}>'
        elif self.dim.is_dimensionless():
            base = f'State<{self.payload}>'
        else:
            base = f'State<{self.payload}>{self.dim}'
        if self.unit:
            return f'{base}@{self.unit}'
        return base


setattr(Ty, "__module__", "compiler.staqex.typecheck")
