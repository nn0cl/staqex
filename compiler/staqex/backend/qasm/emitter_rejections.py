"""Emitter: rejections."""

from __future__ import annotations
from .circuit import Circuit


def _empty_rejection_circuit(
    code: str,
    *,
    provenance: dict[str, object] | None = None,
) -> Circuit:
    """Create the single empty envelope used by every target rejection."""
    return Circuit(
        n_qubits=0,
        n_bits=0,
        gates=[],
        reject_code=code,
        provenance=provenance,
        allocation_started=False,
        allocated_qubits=(),
        partial_program=None,
    )


def _projection_rejection(
    notes: list[str],
    code: str,
    *,
    provenance: dict[str, object] | None = None,
) -> EmitResult:
    """Build the fail-closed result shared by canonical projection rejects."""
    from .emitter import EmitResult

    return EmitResult(
        qasm="",
        notes=notes,
        ok=False,
        circuit=_empty_rejection_circuit(code, provenance=provenance),
    )


def _missing_canonical_input_rejection() -> EmitResult:
    """Reject direct emitter calls that lack compile-owned semantic IR."""

    from .emitter import EmitResult

    return EmitResult(
        qasm="",
        notes=[
            "E_QPU_CANONICAL_PROVENANCE: compile-owned semantic IR is "
            "required for QASM emission"
        ],
        ok=False,
        circuit=_empty_rejection_circuit("E_QPU_CANONICAL_PROVENANCE"),
    )
