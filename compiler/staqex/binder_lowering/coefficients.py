"""Binder lowering coefficients."""

from __future__ import annotations
from typing import Any, Mapping
from ..ast_nodes import Call, CompilationUnit, LitString, StateBind, Var
from .arrays import _collect_float_arrays


def _host_placeholder_keys(
    unit: CompilationUnit,
) -> dict[str, tuple[str, tuple[int, ...], str]]:
    """Map local Float/Bool name → (host key, declared shape, dtype) for
    `host(\"…\")` binds. LISS-0432: `Bool[N]…` reuses the identical
    placeholder mechanism `Float[N]…` already had (ADR 0119/LISS-0406),
    just carrying dtype through so the caller can validate/preserve Bool
    leaves instead of coercing them to float."""
    out: dict[str, tuple[str, tuple[int, ...], str]] = {}
    if unit.main is None:
        return out
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name in ("Float", "Bool")
            and len(stmt.ty.args) >= 1
            and len(stmt.names) == 1
            and isinstance(stmt.expr, Call)
            and isinstance(stmt.expr.callee, Var)
            and stmt.expr.callee.name == "host"
            and len(stmt.expr.args) == 1
            and isinstance(stmt.expr.args[0], LitString)
        ):
            continue
        shape: list[int] = []
        ok = True
        for arg in stmt.ty.args:
            try:
                dim = int(arg.name)
            except ValueError:
                ok = False
                break
            if dim <= 0:
                ok = False
                break
            shape.append(dim)
        if ok:
            out[stmt.names[0]] = (
                stmt.expr.args[0].value,
                tuple(shape),
                stmt.ty.name,
            )
    return out


def merge_host_coefficient_arrays(
    unit: CompilationUnit,
    host_tensors: Mapping[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Merge Kernel literals with Host CoefficientTensor overlays (ADR 0119)."""
    arrays = _collect_float_arrays(unit)
    diagnostics: list[dict[str, Any]] = []
    placeholders = _host_placeholder_keys(unit)
    literal_names = set(arrays) - set(placeholders)
    host_keys = set(host_tensors)

    for local_name in literal_names:
        # Conflict if Host supplies a key equal to the local literal name.
        if local_name in host_keys:
            diagnostics.append(
                {
                    "code": "HOST_COEFFICIENT_CONFLICT",
                    "message": (
                        f"coefficient `{local_name}` has both a Kernel literal and "
                        "a Host overlay"
                    ),
                }
            )

    referenced_keys = {key for key, _shape, _dtype in placeholders.values()}
    for key in sorted(host_keys - referenced_keys):
        if key in literal_names:
            continue  # already reported as HOST_COEFFICIENT_CONFLICT
        diagnostics.append(
            {
                "code": "HOST_COEFFICIENT_UNKNOWN",
                "message": f"unknown Host coefficient `{key}`",
            }
        )

    for local_name, (host_key, shape, _dtype) in placeholders.items():
        tensor = host_tensors.get(host_key)
        if tensor is None:
            diagnostics.append(
                {
                    "code": "HOST_COEFFICIENT_MISSING",
                    "message": f"missing Host coefficient `{host_key}`",
                }
            )
            continue
        tensor_shape = tuple(getattr(tensor, "shape", ()))
        if tensor_shape != shape:
            diagnostics.append(
                {
                    "code": "HOST_COEFFICIENT_SHAPE_ERROR",
                    "message": (
                        f"Host coefficient `{host_key}` shape {list(tensor_shape)} "
                        f"does not match declared {list(shape)}"
                    ),
                }
            )
            continue
        values = getattr(tensor, "values", None)
        if values is None:
            diagnostics.append(
                {
                    "code": "HOST_COEFFICIENT_VALUE_ERROR",
                    "message": f"Host coefficient `{host_key}` has no values",
                }
            )
            continue
        arrays[local_name] = _nested_tuple_to_lists(values)

    return arrays, diagnostics


def _nested_tuple_to_lists(values: Any) -> Any:
    if isinstance(values, tuple):
        return [_nested_tuple_to_lists(item) for item in values]
    return values
