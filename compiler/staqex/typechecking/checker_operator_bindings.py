from __future__ import annotations

from ..ast_nodes import Call, OpExpr
from .context import Ty

def _check_operator_binding(self, stmt):
    if stmt.ty is not None and stmt.ty.name == "Operator":
        declared_operator = self._ty_from_ref(stmt.ty)
        self._check_silent_qubit_operator_coercion(
            stmt.ty, stmt.span.line, stmt.span.col
        )
        if isinstance(stmt.expr, Call):
            if self._is_qft_call(stmt.expr):
                self._check_qft_call(
                    stmt.expr, stmt.span.line, stmt.span.col
                )
            inferred_operator = self._check_algebra_call(stmt.expr)
            if inferred_operator.kind != "Operator":
                inferred_operator = self._infer(stmt.expr)
            if not stmt.ty.args and inferred_operator.kind == "Operator":
                declared_operator = inferred_operator
            if (
                stmt.ty.args
                and inferred_operator.kind == "Operator"
                and declared_operator.payload != inferred_operator.payload
            ):
                self.diagnostics.append(
                    {
                        "code": (
                            "ACTING_SPACE_MISMATCH"
                            if declared_operator.payload.startswith("RegisterSet<")
                            or inferred_operator.payload.startswith("RegisterSet<")
                            else "OPERATOR_DOMAIN_ERROR"
                        ),
                        "line": stmt.span.line,
                        "col": stmt.span.col,
                        "message": (
                            f"operator domain `{inferred_operator.payload}` "
                            f"does not match `{declared_operator.payload}`"
                        ),
                    }
                )
        else:
            previous_register_set = self._active_register_set
            self._active_register_set = self._register_set_name(
                declared_operator.payload
            )
            try:
                self._check_operator_expr(stmt.expr)
            finally:
                self._active_register_set = previous_register_set
        # Preserve the physical dimension carried by an explicit
        # Operator expression (for example `scale * X`).  The
        # operator's identifier is not a type annotation: a name
        # such as `H` must not be treated as a Hamiltonian by
        # convention.
        inferred_value = (
            self._infer_operator_value(stmt.expr)
            if isinstance(stmt.expr, OpExpr)
            else self._infer(stmt.expr)
            if not isinstance(stmt.expr, Call)
            else declared_operator
        )
        if (
            inferred_value.kind == "Operator"
            and not stmt.ty.args
        ):
            declared_operator = Ty(
                "Operator",
                declared_operator.payload,
                inferred_value.dim,
                unit=inferred_value.unit,
            )
        for n in stmt.names:
            self.env[n] = declared_operator
        return True

    return False
