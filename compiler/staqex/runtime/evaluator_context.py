"""Evaluator: context."""

from __future__ import annotations
from dataclasses import field
from typing import Any, Mapping
from ..continuous_field import ContinuousFieldPort
from ..ast_nodes import Call
from .joint import Joint
from .evaluation import liveness as _liveness_evaluation
from .evaluation.values import evaluate_value


def _evaluate_nested_value(self, expr: Any, assign: dict[str, Any]) -> Any:
    """Evaluate a nested value through the existing value entrypoint."""
    return evaluate_value(self, expr, assign)


def _value_environment(self) -> Mapping[str, Any]:
    """Expose evaluator-owned object bindings to value services."""
    return self.objects


def _continuous_field_port(self) -> ContinuousFieldPort | None:
    """Expose the injected continuous-field port without copying it."""
    return self.continuous_field


def _runtime_seed(self) -> int | None:
    """Expose the evaluator seed to deterministic continuous services."""
    return self.seed


def _store_runtime_object(self, name: str, value: Any) -> None:
    """Store an opaque runtime value in the evaluator-owned object map."""
    self.objects[name] = value


def _joint_coord_names(joint: Joint) -> set[str]:
    return _liveness_evaluation.joint_coord_names(joint)


def _trace_out_dead_fn_locals(
    self, joint: Joint, pre_live: set[str], result_names: list[str]
) -> Joint:
    """ADR 0138: drop fn-local axes not live before the Call and not results."""
    return _liveness_evaluation.trace_out_dead_fn_locals(
        joint, pre_live, result_names
    )


def _set_fusion_evidence(
    self,
    algebraic: tuple[float, float] | None,
    polynomial: tuple[float, ...] | None,
) -> None:
    self.last_algebraic_fusion = algebraic
    self.last_poly_fusion = polynomial
