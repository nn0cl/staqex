"""Lowering capabilities."""

from __future__ import annotations
from dataclasses import dataclass


# LISS-0050 (Architecture Path, 2026-07-25, ADR 0094): a plain
# `evolve ... under H for t` with no `using Suzuki(...)` policy has no
# non-arbitrary way to pick a Trotter step count. Reject rather than
# silently derive-and-clamp one.
QASM_TROTTER_STEPS_REQUIRED = "QASM_TROTTER_STEPS_REQUIRED"


# LISS-0049 (Architecture Path Option B, 2026-07-25): a call to a
# user-defined `fn` inside `main` has no QASM lowering yet. Reject with an
# actionable diagnostic instead of silently falling back to the
# empty-program sketch below.
QASM_FUNCTION_CALL_UNSUPPORTED = "QASM_FUNCTION_CALL_UNSUPPORTED"


_QASM_FUNCTION_CALL_UNSUPPORTED_MESSAGE = (
    "Emitting QASM for function calls is currently unsupported. Please "
    "inline the function logic manually."
)


# LISS-0372: an `apply(rx|ry|rz(theta), q)` whose angle does not resolve
# to a closed classical scalar must not silently drop the gate from the
# circuit -- reject explicitly instead.
QASM_ROTATION_ANGLE_UNRESOLVED = "QASM_ROTATION_ANGLE_UNRESOLVED"


QASM_EVOLVE_UNTIL_UNSUPPORTED = "E_QPU_UNSUPPORTED_CAPABILITY"


_QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE = (
    "QASM emission does not support runtime evolve-until repetition"
)


EVOLUTION_TARGET_UNSUPPORTED = "EVOLUTION_TARGET_UNSUPPORTED"


EVOLUTION_MAPPING_MISSING = "binder_register_mapping_missing"


EVOLUTION_BUDGET_EXCEEDED = "resource_budget_exceeded"


EVOLUTION_LIMIT_REALIZATION_PENDING = "formal_limit_realization_pending"


_EVOLUTION_TARGET_UNSUPPORTED_MESSAGE = (
    "the QPU backend does not yet lower the explicit `Operator * State` "
    "evolution surface; no circuit was emitted"
)


@dataclass(frozen=True)
class EvolutionTargetProfile:
    """Target-owned realization policy; never inferred from source physics."""

    suzuki_order: int = 2
    suzuki_steps: int = 1
    realization_mode: str = "approximate"
    resource_budget_qubits: int | None = None
    capability_limitations: tuple[str, ...] = ()
    # Explicit logical-register witness for finite binder realization. The
    # mapping is target input; it is never inferred from source binder names.
    register_mapping: dict[str, str] | None = None
    limit_realization_method: str | None = None
    limit_order: int | None = None
    limit_steps: int | None = None
    limit_error_budget: float | None = None


# LISS-0074 Slice E: never silently embed qudit carriers as qubit OPENQASM.
UNSUPPORTED_LOCAL_DIMENSION = "UNSUPPORTED_LOCAL_DIMENSION"


_UNSUPPORTED_LOCAL_DIMENSION_MESSAGE = (
    "qudit / qutrit carriers are not supported by OpenQASM emission "
    "(deferred; no silent qubit embedding)"
)


_QUDIT_TYPE_NAMES = frozenset({"Qutrit", "Qudit", "QutritRegister", "QuditRegister"})
