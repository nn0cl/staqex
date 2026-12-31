"""Lowering register expansion."""

from __future__ import annotations
from ....ast_nodes import ForEachStmt, Var
from ....register_wires import element_wire_name
from ..circuit import Gate
from ....static_hilbert import MVP_MAX_LOGICAL_QUBITS
from .gate_patterns import _static_register_size, _foreach_apply_call, _unitary_gate_name


def _expand_registers(binds, stmts, notes, gates, alloc, reject_code):
    register_sizes: dict[str, int] = {}
    for b in binds:
        if (
            b.ty is not None
            and b.ty.name == "QubitRegister"
            and len(b.ty.args) == 1
            and len(b.names) == 1
        ):
            try:
                register_sizes[b.names[0]] = int(b.ty.args[0].name)
            except ValueError:
                pass

    # ADR 0069: statically elaborate `forEach q in reg { apply(...) }`.
    # before ordinary source binds are lowered.  The generated element names
    # are compiler-internal and never become Staqex classical values.
    for stmt in stmts:
        if not isinstance(stmt, ForEachStmt):
            continue
        count = _static_register_size(stmt.collection, register_sizes)
        if count is None:
            notes.append("FOR_EACH_DYNAMIC_BOUND_ERROR: static register required")
            continue
        if count > MVP_MAX_LOGICAL_QUBITS:
            reject_code = "STATIC_HILBERT_RESOURCE_ERROR"
            notes.append(
                "STATIC_HILBERT_RESOURCE_ERROR: static Hilbert expansion exceeds "
                f"the MVP budget ({MVP_MAX_LOGICAL_QUBITS})"
            )
            continue
        for index in range(count):
            if isinstance(stmt.collection, Var):
                element_name = element_wire_name(stmt.collection.name, index)
            else:
                element_name = f"__foreach_{stmt.element}_{index}"
            q = alloc(element_name)
            for body_stmt in stmt.body.stmts:
                call = _foreach_apply_call(body_stmt, stmt.element)
                if call is None:
                    continue
                gate_nm = _unitary_gate_name(call.args[0])
                if gate_nm in {"x", "y", "z", "h", "s", "t"}:
                    gates.append(
                        Gate(
                            gate_nm,  # type: ignore[arg-type]
                            (q,),
                            comment=f"forEach {stmt.element}[{index}]",
                        )
                    )
    return reject_code
