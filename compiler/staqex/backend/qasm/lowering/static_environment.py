"""Lowering static environment."""

from __future__ import annotations
from ....ast_nodes import Attr, LitFloat, LitInt, OpExpr, TupleExpr, UnitConvert
from ....second_quantization import SecondQuantizationMappingError, resolve_mapping_expr
from ....finite_binder import lower_finite_binder_operators
from ....kernel_literals import SECOND_QUANTIZED_FAMILIES as _SECOND_QUANTIZED_FAMILIES


def _static_environment(unit, binds):
    # Classical / Operator env for Trotter (LISS-0008)
    op_env: dict[str, OpExpr] = {}
    source_operator_env: dict[str, OpExpr] = {}
    scalars: dict[str, float] = {}
    from ....stdlib.prelude import PRELUDE_CONSTANTS

    scalars.update({k: float(v) for k, v in PRELUDE_CONSTANTS.items()})
    # Typed second-quantized locals, kept symbolic until a JordanWigner
    # mapping resolves them into an ordinary Pauli OpExpr in op_env
    # (LISS-0032, ADR 0093).
    second_quantized_env: dict[str, object] = {}
    lowered_binders, _ = lower_finite_binder_operators(unit)
    # LISS-0411/0412 (ADR 0206 completion for this static-only backend):
    # struct-of-literals objects, needed both for the JordanWigner
    # mapping below (struct-field fermionic coefficients) and for the
    # op_env resolution pass after the loop.
    from ....static_operator_resolution import collect_static_operator_context

    _, _, static_objects = collect_static_operator_context(unit)
    for b in binds:
        if b.ty is not None and b.ty.name == "Operator" and len(b.names) == 1:
            source_operator_env[b.names[0]] = b.expr  # type: ignore[assignment]
            op_env[b.names[0]] = lowered_binders.get(b.names[0], b.expr)  # type: ignore[assignment]
        elif b.ty is not None and b.ty.name in {"Float", "Int"} and len(b.names) == 1:
            if isinstance(b.expr, LitFloat):
                scalars[b.names[0]] = float(b.expr.value)
            elif isinstance(b.expr, LitInt):
                scalars[b.names[0]] = float(b.expr.value)
        # ADR 0195: Type-First dimensioned locals (Energy/Time/...) --
        # canonicalize to the SI value so `for dur` / dimensioned
        # coefficients are visible to Trotter QASM lowering the same way
        # the real-hbar runtime evolve path already sees them.
        elif b.ty is not None and len(b.names) == 1 and isinstance(b.expr, (Attr, UnitConvert)):
            from ....dimensions import to_canonical_magnitude

            canon = None
            if isinstance(b.expr, UnitConvert) and isinstance(b.expr.expr, Attr):
                inner = b.expr.expr
                if isinstance(inner.obj, (LitFloat, LitInt)):
                    try:
                        raw, _unit = to_canonical_magnitude(float(inner.obj.value), inner.name)
                        canon = raw
                    except KeyError:
                        canon = None
            elif isinstance(b.expr, Attr) and isinstance(b.expr.obj, (LitFloat, LitInt)):
                try:
                    raw, _unit = to_canonical_magnitude(float(b.expr.obj.value), b.expr.name)
                    canon = raw
                except KeyError:
                    canon = None
            if canon is not None:
                scalars[b.names[0]] = canon
        # ADR 0184 / LISS-0305: classical multi-bind `J, h = 1.0, 0.5` → QASM coeffs.
        elif (
            len(b.names) >= 2
            and isinstance(b.expr, TupleExpr)
            and len(b.expr.items) == len(b.names)
        ):
            for name, item in zip(b.names, b.expr.items):
                if isinstance(item, LitFloat):
                    scalars[name] = float(item.value)
                elif isinstance(item, LitInt):
                    scalars[name] = float(item.value)
        elif (
            b.ty is not None
            and b.ty.name in _SECOND_QUANTIZED_FAMILIES
            and len(b.names) == 1
        ):
            name = b.names[0]
            mapped_expr = None
            if b.ty.name == "QubitOperator":
                try:
                    mapped_expr = resolve_mapping_expr(
                        b.expr, second_quantized_env, scalars, static_objects
                    )
                except SecondQuantizationMappingError:
                    mapped_expr = None
            if mapped_expr is not None:
                op_env[name] = mapped_expr  # type: ignore[assignment]
            else:
                second_quantized_env[name] = b.expr

    # LISS-0411 (ADR 0206 completion for this static-only backend): resolve
    # struct-field coefficients and nested Operator-returning calls in
    # op_env, the same way the live Evaluator does at runtime
    # (LISS-0407/0410) -- e.g. `Operator H = scale * f(weights)` already
    # runs fine via `evolve`; QASM emission previously still hit the
    # pre-ADR-0206 vague `cannot compile sparse Pauli for OpCall`.
    from ....static_operator_resolution import resolve_static_operator

    for op_name, op_ast in list(op_env.items()):
        try:
            op_env[op_name] = resolve_static_operator(
                op_ast, unit=unit, operators=op_env, objects=static_objects
            )
        except (ValueError, TypeError, KeyError):
            pass
    return op_env, source_operator_env, scalars
