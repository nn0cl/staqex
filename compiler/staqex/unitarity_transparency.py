"""Fail-closed transparency checks for Evolve times-blocks."""

from __future__ import annotations

from .ast_nodes import (
    Attr, BinOp, Call, CompilationUnit, Expr, FunDecl, KetLit, LitBool,
    LitFloat, LitInt, LitString, ReturnStmt, StateBind, TensorExpr,
    TupleExpr, Var,
)
from .unitarity_ast import _op_name
from .unitarity_lineage import _QUANTUM_OPS


def _expr_is_transparent(
    expr: Expr,
    unit: CompilationUnit,
    verified: dict[str, bool],
    in_progress: frozenset[str],
) -> bool:
    """LISS-0436: does `expr` denote a coherent transform built only from
    State arithmetic/tensor-products, literals, and calls to either the
    closed `_QUANTUM_OPS` vocabulary or a user function whose own body
    satisfies this same constraint (checked recursively)? Fails closed
    (`False`) on anything else -- a classical control-flow construct
    (`WhenExpr`/`Mix`, `Pipe`, ...) or a call to an unrecognized/unverified
    callee -- rather than assuming it's safe."""
    if isinstance(expr, (Var, LitInt, LitFloat, LitBool, LitString, KetLit)):
        return True
    if isinstance(expr, BinOp):
        return _expr_is_transparent(
            expr.lhs, unit, verified, in_progress
        ) and _expr_is_transparent(expr.rhs, unit, verified, in_progress)
    if isinstance(expr, TensorExpr):
        return _expr_is_transparent(
            expr.left, unit, verified, in_progress
        ) and _expr_is_transparent(expr.right, unit, verified, in_progress)
    if isinstance(expr, TupleExpr):
        return all(_expr_is_transparent(it, unit, verified, in_progress) for it in expr.items)
    if isinstance(expr, Attr):
        return _expr_is_transparent(expr.obj, unit, verified, in_progress)
    if isinstance(expr, Call):
        name = _op_name(expr)
        args_ok = all(
            _expr_is_transparent(a, unit, verified, in_progress) for a in expr.args
        )
        if not args_ok:
            return False
        if name in _QUANTUM_OPS:
            return True
        return _fn_body_is_transparent(name, unit, verified, in_progress)
    return False


def _fn_body_is_transparent(
    name: str,
    unit: CompilationUnit,
    verified: dict[str, bool],
    in_progress: frozenset[str],
) -> bool:
    """Recursively verify a user-defined function's own body, memoizing by
    name (`verified`) and guarding against a call cycle (`in_progress` --
    a function already being verified higher up the same recursion stack
    is provisionally trusted, matching how a genuinely-cyclic pair of
    mutually-recursive transforms would still each individually reduce to
    the same closed vocabulary at their own base case)."""
    if name in verified:
        return verified[name]
    if name in in_progress:
        return True
    fn = next(
        (
            d
            for d in unit.decls
            if isinstance(d, FunDecl) and d.name == name
        ),
        None,
    )
    if fn is None:
        return False
    next_in_progress = in_progress | {name}
    ok = True
    for stmt in fn.body.stmts:
        if isinstance(stmt, StateBind):
            if stmt.ty is not None and stmt.ty.name == "Operator":
                # An Operator-typed bind constructs matrix/Hamiltonian
                # *data* (Pauli-atom OpBin/OpVar trees, a different AST
                # family from the general expression grammar this check
                # otherwise walks) -- it doesn't act on a State by itself,
                # so it isn't a "transform" this check needs to verify.
                # Its actual use (`apply(CoinOp, c)`) is what matters, and
                # that call site is already checked as an ordinary Call
                # below; `_check_apply_unitary` independently verifies the
                # matrix itself is unitary. Matches `check_unitarity`'s own
                # top-level loop, which skips Operator binds the same way.
                continue
            if not _expr_is_transparent(stmt.expr, unit, verified, next_in_progress):
                ok = False
                break
        elif isinstance(stmt, ReturnStmt):
            if not _expr_is_transparent(stmt.expr, unit, verified, next_in_progress):
                ok = False
                break
        else:
            ok = False
            break
    verified[name] = ok
    return ok
