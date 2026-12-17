"""Scientific semantic roles."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import BinOp, Call, EvolveExpr, Measure, OpBin


def _role_for(name: str) -> str:
    if "Measure" in name:
        return "terminal_classical"
    if name in {"Coin", "WhenExpr", "PhaseExpr", "InterferenceExpr"}:
        return "quantum"
    if name in {"Limit", "ExactExponential", "EvolveExpr"}:
        return "evolution"
    if "Operator" in name or "State" in name:
        return "quantum"
    if "Binder" in name or name in {"Sigma", "Pi"}:
        return "mathematical"
    return "classical"


def _type_for(name: str) -> str:
    if "State" in name or name in {
        "EvolveExpr",
        "Limit",
        "ExactExponential",
        "PhaseExpr",
        "InterferenceExpr",
    }:
        return "State<T>"
    if "Operator" in name:
        return "Operator"
    return "Unknown"


def _intent_for(name: str) -> str:
    if name == "Coin":
        return "coin_preparation"
    if name == "Limit":
        return "formal_evolution"
    if name == "EvolveExpr":
        return "evolution"
    if name == "ExactExponential":
        return "exact_evolution"
    if name == "PhaseExpr":
        return "phase_transform"
    if name == "InterferenceExpr":
        return "interference"
    if "Measure" in name:
        return "measurement"
    return "expression"


def _meaning_kind(name: str) -> str:
    if name == "Coin":
        return "coin"
    if name == "Limit":
        return "ideal_limit"
    if name == "ExactExponential":
        return "exact_exponential"
    if name == "WhenExpr":
        return "mixture"
    if name == "PhaseExpr":
        return "phase"
    if name == "InterferenceExpr":
        return "interference"
    if name in {"OpBin", "BinOp"}:
        return "mathematical_product"
    return "expression"


def _state_role(name: str) -> str:
    if name == "Coin":
        return "mixture_source"
    if name == "WhenExpr":
        return "mixed_state"
    if name in {"Limit", "ExactExponential", "EvolveExpr"}:
        return "evolution_operator"
    if name == "PhaseExpr":
        return "phase_transform"
    if name == "InterferenceExpr":
        return "interference"
    return "unspecified"


def _has_realize_call(value: Any) -> bool:
    """Recognize only the source call form ``Realize(...)``."""
    if value is None or isinstance(value, (str, int, float, bool, bytes)):
        return False
    if isinstance(value, (tuple, list)):
        return any(_has_realize_call(item) for item in value)
    if not hasattr(value, "__dataclass_fields__"):
        return False
    if type(value).__name__ == "Call":
        callee = getattr(value, "callee", None)
        if getattr(callee, "name", None) == "Realize":
            return True
    return any(
        _has_realize_call(getattr(value, field_name))
        for field_name in value.__dataclass_fields__
    )
