"""Recursive expression-site analysis for static unitarity diagnostics."""

from __future__ import annotations

from typing import Any

from .ast_nodes import (
    BinOp, Call, Coin, CompilationUnit, EvolveExpr, Expr, Lambda, Var, WhenExpr,
)
from .unitarity_ast import _children, _op_name
from .unitarity_closed import (
    _lambda_collapses_bits, _lambda_is_constant, _when_collapses,
)
from .unitarity_lineage import _expr_is_quantum
from .unitarity_operators import _check_apply_unitary, _check_hamiltonian_hermitian
from .unitarity_transparency import _expr_is_transparent
from .runtime.unitaries import named_gate_matrix


def _check_expr_unitarity(
    expr: Expr,
    quantum: dict[str, bool],
    strict: dict[str, bool],
    operators: dict[str, Any],
    scalars: dict[str, float],
    objects: dict[str, Any],
    unit: CompilationUnit,
    diags: list[dict[str, Any]],
) -> None:
    if isinstance(expr, Call):
        op = _op_name(expr)
        if op == "project" and expr.args:
            src = expr.args[0]
            tgt = expr.args[1] if len(expr.args) > 1 else None
            if isinstance(tgt, Lambda):
                diags.append(
                    {
                        "code": "PREDICATE_PROJECTOR_ERROR",
                        "line": expr.span.line,
                        "col": expr.span.col,
                        "message": (
                            "`project` is the Hilbert projector |k⟩⟨k|, not a "
                            "classical predicate filter. Write project(psi, 0) or "
                            "project(psi, |0>)."
                        ),
                    }
                )
            elif not _expr_is_quantum(src, quantum, strict_mode=False) and not _expr_is_quantum(
                src, strict, strict_mode=True
            ):
                # classical coin / non-quantum carrier
                if isinstance(src, Var) and not quantum.get(src.name, False) and not strict.get(
                    src.name, False
                ):
                    # allow if somehow quantum via ket lineage stored in quantum map
                    pass
                if isinstance(src, (Coin,)) or (
                    isinstance(src, Var)
                    and not quantum.get(src.name, False)
                    and not strict.get(src.name, False)
                ):
                    diags.append(
                        {
                            "code": "PREDICATE_PROJECTOR_ERROR",
                            "line": expr.span.line,
                            "col": expr.span.col,
                            "message": (
                                "`project` requires a quantum State (Hilbert space). "
                                "Classical `coin()` filters are forbidden."
                            ),
                        }
                    )
            # Hilbert project on quantum with basis label is allowed (not an error)
        if op == "map" and len(expr.args) >= 2:
            src, fn = expr.args[0], expr.args[1]
            if _expr_is_quantum(src, strict, strict_mode=True):
                if _lambda_is_constant(fn) or _lambda_collapses_bits(fn):
                    diags.append(
                        {
                            "code": "NON_UNITARY_TRANSFORM_ERROR",
                            "line": expr.span.line,
                            "col": expr.span.col,
                            "message": (
                                "`map` on a quantum State collapses distinct bit "
                                "labels (non-injective / non-isometric). Use a "
                                "bijective remap or a unitary (`apply`)."
                            ),
                        }
                    )
        if op in {"apply", "capply", "ocapply"} and expr.args:
            if op == "apply":
                u_expr = expr.args[0]
                n_wires = len(expr.args) - 1
            else:
                u_idx = None
                for i, a in enumerate(expr.args):
                    if isinstance(a, Var) and (
                        a.name in operators or named_gate_matrix(a.name) is not None
                    ):
                        u_idx = i
                        break
                if u_idx is None or u_idx < 1 or u_idx >= len(expr.args) - 1:
                    u_expr = None
                    n_wires = 0
                else:
                    u_expr = expr.args[u_idx]
                    n_wires = len(expr.args) - u_idx - 1
            if u_expr is not None and n_wires >= 1:
                _check_apply_unitary(u_expr, n_wires, operators, scalars, objects, unit, diags, expr)
        for a in expr.args:
            _check_expr_unitarity(a, quantum, strict, operators, scalars, objects, unit, diags)
        return

    if isinstance(expr, WhenExpr):
        if _expr_is_quantum(expr.ctrl, strict, strict_mode=True) and _when_collapses(
            expr
        ):
            diags.append(
                {
                    "code": "NON_UNITARY_TRANSFORM_ERROR",
                    "line": expr.span.line,
                    "col": expr.span.col,
                    "message": (
                        "`mix` on a quantum control maps distinct arms to the same "
                        "value (non-injective / non-unitary). Prefer `apply` / `capply`."
                    ),
                }
            )
        _check_expr_unitarity(expr.ctrl, quantum, strict, operators, scalars, objects, unit, diags)
        for arm in expr.arms:
            _check_expr_unitarity(
                arm.body, quantum, strict, operators, scalars, objects, unit, diags
            )
        return

    if isinstance(expr, EvolveExpr) and expr.hamiltonian is not None:
        hop = expr.hamiltonian
        if isinstance(hop, Var) and hop.name in operators:
            _check_hamiltonian_hermitian(
                hop.name, operators[hop.name], operators, scalars, objects, unit, diags, expr
            )
        for s in expr.seeds:
            _check_expr_unitarity(s, quantum, strict, operators, scalars, objects, unit, diags)
        return

    if isinstance(expr, EvolveExpr) and expr.explicit_transform:
        # The explicit surface carries its own transform expression.  Do not
        # route it through the times-block opacity rule: typechecking proves
        # the required Operator * State shape, while target realization owns
        # the propagator-specific proof.
        # Shape errors are owned by the typechecker; do not duplicate them
        # from the unitarity pass.  When the written propagator is the
        # canonical exponential, retain the generator check instead of
        # treating the whole explicit block as opaque.
        transform = (
            expr.body.result.lhs
            if expr.body is not None
            and isinstance(expr.body.result, BinOp)
            and expr.body.result.op == "*"
            else None
        )
        propagator = transform
        if isinstance(transform, Var):
            propagator = operators.get(transform.name)
        if (
            isinstance(propagator, Call)
            and isinstance(propagator.callee, Var)
            and propagator.callee.name == "exp"
            and len(propagator.args) == 1
        ):
            exponent = propagator.args[0]
            if (
                isinstance(exponent, BinOp)
                and exponent.op == "/"
                and isinstance(exponent.lhs, BinOp)
                and exponent.lhs.op == "*"
                and isinstance(exponent.lhs.lhs, BinOp)
                and exponent.lhs.lhs.op == "*"
            ):
                generator = exponent.lhs.lhs.rhs
                if isinstance(generator, Var) and generator.name in operators:
                    _check_hamiltonian_hermitian(
                        generator.name,
                        operators[generator.name],
                        operators,
                        scalars,
                        objects,
                        unit,
                        diags,
                        expr,
                    )
        for s in expr.seeds:
            _check_expr_unitarity(s, quantum, strict, operators, scalars, objects, unit, diags)
        return

    if isinstance(expr, EvolveExpr) and expr.hamiltonian is None and expr.body is not None:
        # LISS-0436: `Evolve (vars) times N { block }` has no Hamiltonian to
        # check Hermiticity of -- unlike the `under H for dur` branch above,
        # nothing here previously verified the block's own content at all
        # (it fell through to the generic `_children` walk, which only finds
        # *nested* Evolve/apply/map/etc. sites to check, never asks whether
        # the block itself is built from anything trustworthy). A block that
        # calls an arbitrary user function is opaque: that function's own
        # body is never inspected, so nothing here actually guarantees the
        # block is a coherent transform at all. Require every `lets`/`result`
        # expression to be built only from State arithmetic/tensor-products
        # and calls to the closed, already-unitarity-checked vocabulary
        # (`_QUANTUM_OPS`) or to another user function whose own body
        # satisfies this same constraint, recursively -- fail closed
        # (`EVOLVE_BLOCK_OPAQUE_TRANSFORM`) on anything else, rather than
        # silently trusting it.
        verified: dict[str, bool] = {}
        transparent = True
        for lb in expr.body.lets:
            if not _expr_is_transparent(lb.expr, unit, verified, frozenset()):
                transparent = False
                break
        if transparent and not _expr_is_transparent(
            expr.body.result, unit, verified, frozenset()
        ):
            transparent = False
        if not transparent:
            diags.append(
                {
                    "code": "EVOLVE_BLOCK_OPAQUE_TRANSFORM",
                    "line": expr.span.line,
                    "col": expr.span.col,
                    "message": (
                        "`Evolve (...) times N { ... }`'s block must be built "
                        "only from State arithmetic/tensor-products and calls "
                        "to an already-unitarity-checked primitive (apply/"
                        "capply/controlled/walk_shift/...) or a user function "
                        "whose own body satisfies the same constraint -- an "
                        "opaque call whose body is not itself verified is not "
                        "allowed here."
                    ),
                }
            )
        for s in expr.seeds:
            _check_expr_unitarity(s, quantum, strict, operators, scalars, objects, unit, diags)
        return

    for child in _children(expr):
        _check_expr_unitarity(child, quantum, strict, operators, scalars, objects, unit, diags)
