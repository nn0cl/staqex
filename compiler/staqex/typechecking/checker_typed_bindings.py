from __future__ import annotations

from ..ast_nodes import Call, LitBool, LitFloat, LitInt, LitString
from ..dimensions import DIMLESS, TYPE_DIMS
from .context import Ty
from .calls import _call_op_name

def _check_typed_binding(self, stmt, enum_names, struct_names, class_meta):
    if (
        stmt.ty is not None
        and stmt.ty.name == "Float"
        and len(stmt.ty.args) >= 1
    ):
        self._check_float_array_bind(stmt)
        return True

    if (
        stmt.ty is not None
        and stmt.ty.name == "Bool"
        and len(stmt.ty.args) >= 1
    ):
        self._check_bool_array_bind(stmt)
        return True

    if stmt.ty is not None:
        tname = stmt.ty.name
        if tname in self._SECOND_QUANTIZED_FAMILIES:
            family = (
                f"{tname}<{stmt.ty.args[0].name}>"
                if stmt.ty.args
                else tname
            )
            self._check_second_quantized_expr(stmt.expr, tname)
            for n in stmt.names:
                self.env[n] = Ty("Operator", family, DIMLESS)
            return True
        if tname == "Host":
            # ADR 0189: tomography is a Host/protocol operation.
            # Inspect it before the generic Host-in-Kernel guard so
            # it cannot fall through as an implicit State call.
            if (
                isinstance(stmt.expr, Call)
                and _call_op_name(stmt.expr) == "tomography"
            ):
                self._infer(stmt.expr)
            self.diagnostics.append(
                {
                    "code": "HOST_TYPE_IN_KERNEL_ERROR",
                    "line": stmt.span.line,
                    "col": stmt.span.col,
                    "message": "`Host<T>` belongs to the Host API, not QPU Kernel logic",
                }
            )
            for n in stmt.names:
                self.env[n] = Ty("Host", "Host", DIMLESS)
            return True
        if tname == "QubitRegister":
            if not self._is_static_shape_ref(stmt.ty):
                self.diagnostics.append(
                    {
                        "code": "STATIC_REGISTER_TYPE_ERROR",
                        "line": stmt.span.line,
                        "col": stmt.span.col,
                        "message": "`QubitRegister<N>` requires a positive integer type-level shape",
                    }
                )
            for n in stmt.names:
                self.env[n] = Ty("Register", "Qubit", DIMLESS)
                if stmt.ty.args:
                    try:
                        self.semantic_values[n] = int(stmt.ty.args[0].name)
                    except ValueError:
                        pass
            return True
        if tname == "QutritRegister":
            # Shape already validated by `_validate_local_dimension_surface`.
            for n in stmt.names:
                self.env[n] = Ty("Register", "Qutrit", DIMLESS)
                if stmt.ty.args:
                    try:
                        self.semantic_values[n] = int(stmt.ty.args[0].name)
                    except ValueError:
                        pass
            return True
        if tname == "QuditRegister":
            for n in stmt.names:
                dim = "Qudit"
                if len(stmt.ty.args) >= 1:
                    dim = f"Qudit<{stmt.ty.args[0].name}>"
                self.env[n] = Ty("Register", dim, DIMLESS)
                if len(stmt.ty.args) >= 2:
                    try:
                        self.semantic_values[n] = int(stmt.ty.args[1].name)
                    except ValueError:
                        pass
            return True
        if tname == "Param":
            carrier = stmt.ty.args[0].name if stmt.ty.args else "Any"
            if carrier not in {"Angle", "Float", "Int"}:
                self.diagnostics.append(
                    {
                        "code": "PARAMETER_TYPE_ERROR",
                        "line": stmt.span.line,
                        "col": stmt.span.col,
                        "message": "`Param<T>` requires a supported parameter carrier",
                    }
                )
            for n in stmt.names:
                self.env[n] = Ty("Param", carrier, DIMLESS)
            return True
        if tname in self._SEMANTIC_CARRIERS and tname not in enum_names:
            declared = self._ty_from_ref(stmt.ty)
            inferred = self._infer(stmt.expr)
            self._check_semantic_assignment(
                declared, inferred, stmt.expr, stmt.span.line, stmt.span.col
            )
            if isinstance(stmt.expr, LitInt):
                self.semantic_values[stmt.names[0]] = stmt.expr.value
            for n in stmt.names:
                self.env[n] = declared
            return True
        if tname in enum_names:
            if not self._expr_is_enum_variant(stmt.expr, tname, enum_names):
                # Integer / float literals are never enum tags
                if isinstance(stmt.expr, (LitInt, LitFloat, LitBool, LitString)):
                    self.diagnostics.append(
                        {
                            "code": "ENUM_TYPE_MISMATCH",
                            "line": stmt.span.line,
                            "col": stmt.span.col,
                            "message": (
                                f"cannot assign literal to enum `{tname}`; "
                                f"use `{tname}.Variant`"
                            ),
                        }
                    )
            for n in stmt.names:
                self.env[n] = Ty("Enum", tname, DIMLESS)
            return True
        if tname in struct_names or tname in class_meta:
            for n in stmt.names:
                kind = "Struct" if tname in struct_names else "Object"
                self.env[n] = Ty(kind, tname, DIMLESS)
            return True
        if tname == "Continuous":
            # ADR 0204 / LISS-0399: Continuous<Field> Host-backed
            # opaque carrier -- never Joint-compatible. Hard gates
            # against measure/evolve/gate-Call use live elsewhere
            # in this loop and in `_infer_evolve` / `_infer`.
            self._infer(stmt.expr)
            payload = (
                stmt.ty.args[0].name if stmt.ty.args else "Field"
            )
            for n in stmt.names:
                self.env[n] = Ty("Continuous", payload, DIMLESS)
            return True
        if tname == "Controller":
            # ADR 0197 / LISS-0382: Controller bind from `measure`
            # is mid-circuit only inside `dynamic qpu`. Outside the
            # lane, MeasureExpr must emit EARLY_COLLAPSE_ERROR via
            # `_infer`. Do not take the capitalized-Object shortcut.
            self._infer(stmt.expr)
            carrier = (
                stmt.ty.args[0].name if stmt.ty.args else "Bit"
            )
            for n in stmt.names:
                self.env[n] = Ty("Controller", carrier, DIMLESS)
            return True
        if tname in self.interface_names:
            self._infer(stmt.expr)
            for n in stmt.names:
                self.env[n] = Ty("Object", tname, DIMLESS)
            return True
        is_quantity = tname in TYPE_DIMS or tname in {
            "State",
            "Operator",
            "Delta",
            "Tuple",
        }
        if not is_quantity and (
            "." in tname or (tname[:1].isupper() and "(" not in tname)
        ):
            for n in stmt.names:
                self.env[n] = Ty("Object", tname, DIMLESS)
            return True

    return False
