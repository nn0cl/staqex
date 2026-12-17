"""Qpu ir: fourier."""

from __future__ import annotations
import math
from typing import Any, Mapping
from .qpu_ir_provenance import _provenance


def _qft_instructions(
    size: int,
    *,
    inverse: bool,
    span: Any,
    source: str,
    target_offset: int = 0,
) -> tuple[QpuInstruction, ...]:
    """Expand exact QFT/IQFT into ADR 0086 basic gates."""
    from .qpu_ir import QpuInstruction

    result: list[QpuInstruction] = []
    provenance = _provenance(span, source)
    targets = (
        range(size - 1 + target_offset, target_offset - 1, -1)
        if inverse
        else range(target_offset, size + target_offset)
    )
    for target in targets:
        controls = (
            range(size - 1 + target_offset, target, -1)
            if inverse
            else range(target + 1, size + target_offset)
        )
        if not inverse:
            result.append(QpuInstruction("H", (target,), provenance=provenance))
        for control in controls:
            theta = math.pi / (2 ** (control - target))
            result.extend(
                _controlled_phase_instructions(
                    control, target, theta, inverse=inverse, provenance=provenance
                )
            )
        if inverse:
            result.append(QpuInstruction("H", (target,), provenance=provenance))
    for left in range(size // 2):
        right = size - left - 1
        left += target_offset
        right += target_offset
        result.extend(_swap_instructions(left, right, provenance))
    return tuple(result)


def _cqft_instructions(
    size: int,
    *,
    control: int,
    inverse: bool,
    span: Any,
    source: str,
    target_offset: int = 0,
) -> tuple[QpuInstruction, ...]:
    """Lift exact QFT/IQFT under one filled control (ADR 0120)."""
    from .qpu_ir import QpuInstruction

    base = _qft_instructions(
        size,
        inverse=inverse,
        span=span,
        source=source,
        target_offset=target_offset,
    )
    provenance = _provenance(span, source)
    lifted: list[QpuInstruction] = []
    for instruction in base:
        lifted.extend(
            _lift_basic_gate_under_control(control, instruction, provenance=provenance)
        )
    return tuple(lifted)


def _lift_basic_gate_under_control(
    control: int,
    instruction: QpuInstruction,
    *,
    provenance: Mapping[str, Any],
) -> tuple[QpuInstruction, ...]:
    """Decompose controlled-H / controlled-RZ / controlled-CX into basic gates."""
    from .qpu_ir import QpuInstruction

    if instruction.opcode == "H" and len(instruction.qubits) == 1:
        target = instruction.qubits[0]
        quarter = math.pi / 4.0
        return (
            QpuInstruction("RY", (target,), quarter, provenance=provenance),
            QpuInstruction("CX", (control, target), provenance=provenance),
            QpuInstruction("RY", (target,), -quarter, provenance=provenance),
        )
    if instruction.opcode == "RZ" and len(instruction.qubits) == 1:
        target = instruction.qubits[0]
        theta = float(instruction.parameter or 0.0)
        return _controlled_phase_instructions(
            control, target, theta, inverse=False, provenance=provenance
        )
    if instruction.opcode == "CX" and len(instruction.qubits) == 2:
        return _toffoli_basic(
            control, instruction.qubits[0], instruction.qubits[1], provenance
        )
    # Fallback: treat unsupported as identity under control (should not happen).
    return ()


def _toffoli_basic(
    c1: int, c2: int, target: int, provenance: Mapping[str, Any]
) -> tuple[QpuInstruction, ...]:
    """Ancilla-free CCX into H/CX/RZ (T = RZ(π/4))."""
    from .qpu_ir import QpuInstruction

    t_angle = math.pi / 4.0
    return (
        QpuInstruction("H", (target,), provenance=provenance),
        QpuInstruction("CX", (c2, target), provenance=provenance),
        QpuInstruction("RZ", (target,), -t_angle, provenance=provenance),
        QpuInstruction("CX", (c1, target), provenance=provenance),
        QpuInstruction("RZ", (target,), t_angle, provenance=provenance),
        QpuInstruction("CX", (c2, target), provenance=provenance),
        QpuInstruction("RZ", (target,), -t_angle, provenance=provenance),
        QpuInstruction("CX", (c1, target), provenance=provenance),
        QpuInstruction("RZ", (c2,), t_angle, provenance=provenance),
        QpuInstruction("RZ", (target,), t_angle, provenance=provenance),
        QpuInstruction("H", (target,), provenance=provenance),
        QpuInstruction("CX", (c1, c2), provenance=provenance),
        QpuInstruction("RZ", (c1,), t_angle, provenance=provenance),
        QpuInstruction("RZ", (c2,), -t_angle, provenance=provenance),
        QpuInstruction("CX", (c1, c2), provenance=provenance),
    )


def _controlled_phase_instructions(
    control: int,
    target: int,
    theta: float,
    *,
    inverse: bool,
    provenance: Mapping[str, Any],
) -> tuple[QpuInstruction, ...]:
    """Decompose the accepted controlled phase contract into CX/RZ."""
    from .qpu_ir import QpuInstruction

    cx = QpuInstruction("CX", (control, target), provenance=provenance)
    if inverse:
        return (
            cx,
            QpuInstruction("RZ", (target,), theta / 2.0, provenance=provenance),
            cx,
            QpuInstruction("RZ", (target,), -theta / 2.0, provenance=provenance),
        )
    return (
        QpuInstruction("RZ", (target,), theta / 2.0, provenance=provenance),
        cx,
        QpuInstruction("RZ", (target,), -theta / 2.0, provenance=provenance),
        cx,
    )


def _swap_instructions(
    left: int, right: int, provenance: Mapping[str, Any]
) -> tuple[QpuInstruction, ...]:
    """Decompose a register-reversal swap without adding a SWAP opcode."""
    from .qpu_ir import QpuInstruction

    return (
        QpuInstruction("CX", (left, right), provenance=provenance),
        QpuInstruction("CX", (right, left), provenance=provenance),
        QpuInstruction("CX", (left, right), provenance=provenance),
    )
