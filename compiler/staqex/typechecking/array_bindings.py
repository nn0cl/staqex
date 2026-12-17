"""Dimension-family entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import (
    Call,
    ListExpr,
    LitFloat,
    LitInt,
    OpBin,
    OpExpr,
    OpIndexed,
    OpLit,
    OpVar,
    StateBind,
    TensorExpr,
    TypeRef,
    Var,
)
from ..dimensions import DIMLESS, product_payload, split_product_payload
from .context import Ty
from typing import Any


def _bind_product_components(self, stmt: StateBind) -> bool:
    """Split product/tensor into per-coordinate types. Returns True if handled."""
    names = stmt.names
    expr = stmt.expr
    declared_parts: list[str] | None = None
    if stmt.ty is not None:
        declared = self._ty_from_ref(stmt.ty)
        declared_parts = split_product_payload(declared.payload)
        if declared_parts is None:
            return False
        if len(declared_parts) != len(names):
            self.diagnostics.append({'code': 'PRODUCT_ARITY_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': f'product type has {len(declared_parts)} components, bind has {len(names)} names'})
            return True
    if isinstance(expr, TensorExpr):
        left_ty = self._infer(expr.left)
        right_ty = self._infer(expr.right)
        if len(names) != 2:
            self.diagnostics.append({'code': 'PRODUCT_ARITY_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`*|*` bind expects exactly two names `(a, b)`'})
            return True
        components = [Ty('State', left_ty.payload, left_ty.dim), Ty('State', right_ty.payload, right_ty.dim)]
        product = Ty('State', product_payload([c.payload for c in components]), DIMLESS)
        self.typed[id(expr)] = product
        if declared_parts is not None:
            for name, part, comp in zip(names, declared_parts, components):
                want = Ty('State', part, comp.dim)
                self._check_payload_assign(want, comp, stmt.span.line, stmt.span.col)
                self.env[name] = want
                self._assert_is_state(want, stmt.span.line, stmt.span.col, name)
        else:
            for name, comp in zip(names, components):
                self.env[name] = comp
                self._assert_is_state(comp, stmt.span.line, stmt.span.col, name)
        return True
    if declared_parts is not None:
        inferred = self._infer(expr)
        inf_parts = split_product_payload(inferred.payload)
        for i, name in enumerate(names):
            payload = declared_parts[i]
            if inf_parts is not None and i < len(inf_parts):
                got = Ty('State', inf_parts[i], DIMLESS)
                want = Ty('State', payload, DIMLESS)
                self._check_payload_assign(want, got, stmt.span.line, stmt.span.col)
            self.env[name] = Ty('State', payload, DIMLESS)
            self._assert_is_state(self.env[name], stmt.span.line, stmt.span.col, name)
        return True
    return False

def _try_desugar_omitted_bind(self, stmt: StateBind) -> bool:
    """Fill omitted `ty` + env for unique ADR 0180 elaborations.

        Returns True when the bind was fully handled (caller should `continue`).
        """
    if stmt.ty is not None or stmt.via_state_keyword:
        return False
    if self._looks_like_operator_ast(stmt.expr):
        self._check_operator_expr(stmt.expr)
        self._commit_omitted_bind(stmt, TypeRef(name='Operator'), Ty('Operator', 'Operator', DIMLESS))
        return True
    if len(stmt.names) == 1 and self._is_classical_coefficient_expr(stmt.expr):
        head = 'Int' if isinstance(stmt.expr, LitInt) else 'Float'
        self._commit_omitted_bind(stmt, TypeRef(name=head), Ty('Classical', head, DIMLESS))
        return True
    if len(stmt.names) == 1 and isinstance(stmt.expr, Call) and isinstance(stmt.expr.callee, Var) and (stmt.expr.callee.name in self.fun_returns):
        _fun, result_ty = self.fun_returns[stmt.expr.callee.name]
        if result_ty.kind == 'Classical' and result_ty.payload == 'Float':
            self._infer(stmt.expr)
            self._commit_omitted_bind(stmt, TypeRef(name='Float'), result_ty)
            return True
    if len(stmt.names) == 1 and isinstance(stmt.expr, Call):
        ctor = self._ctor_type_name(stmt.expr)
        if ctor is not None and ctor in self.struct_meta:
            st = self.struct_meta[ctor]
            self._commit_omitted_bind(stmt, TypeRef(name=st.qualified_name), Ty('Struct', st.qualified_name, DIMLESS))
            return True
        if ctor is not None and ctor in self.class_meta:
            cls = self.class_meta[ctor]
            self._commit_omitted_bind(stmt, TypeRef(name=cls.qualified_name), Ty('Object', cls.qualified_name, DIMLESS))
            return True
    return False

def _commit_omitted_bind(self, stmt: StateBind, type_ref: TypeRef, env_ty: Ty) -> None:
    """Write desugared TypeRef onto the AST and bind names in env."""
    self._fill_bind_ty(stmt, type_ref)
    for n in stmt.names:
        self.env[n] = env_ty

@staticmethod
def _fill_bind_ty(stmt: StateBind, ty: TypeRef) -> None:
    """ADR 0180 Decision §3: write omitted type onto the AST bind."""
    stmt.ty = ty

def _check_float_array_bind(self, stmt: StateBind) -> None:
    """LISS-0143/0144: validate `Float[N]… name = […]` and register shape."""
    assert stmt.ty is not None
    shape: list[int] = []
    for arg in stmt.ty.args:
        try:
            dim = int(arg.name)
        except ValueError:
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Float[N]…` requires positive integer lengths'})
            return
        if dim <= 0:
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Float[N]…` lengths must be positive'})
            return
        shape.append(dim)
    shape_t = tuple(shape)
    product = 1
    for dim in shape_t:
        product *= dim
        if product > 1000000:
            self.diagnostics.append({'code': 'BINDER_RESOURCE_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Float[N]…` element count exceeds the Kernel resource budget'})
            return
    if isinstance(stmt.expr, ListExpr):
        err = self._validate_float_tensor_literal(stmt.expr, shape_t, depth=0)
        if err is not None:
            self.diagnostics.append(err)
            return
    elif isinstance(stmt.expr, OpIndexed):
        if not self._check_float_partial_bind(stmt, shape_t):
            return
    elif self._is_host_coefficient_call(stmt.expr):
        pass
    else:
        self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Float[N]…` requires a nested list literal `[…]`, a static partial index, or `host("…")`'})
        return
    label = ''.join((f'[{d}]' for d in shape_t))
    for n in stmt.names:
        self.env[n] = Ty('Classical', f'Float{label}', DIMLESS)
        self.float_arrays[n] = shape_t

def _check_bool_array_bind(self, stmt: StateBind) -> None:
    """LISS-0432: `Bool[N]… name = host("…")` -- a Host-bound Bool
        coefficient array (e.g. the confirmed S02 step 2 design's
        `Bool[8][8] C = host("pairwise_compatible")`). Deliberately
        narrower than `_check_float_array_bind`: only the `host("…")` RHS
        is supported (no literal Bool-tensor list, no static partial
        index) since no confirmed design needs either yet -- adding them
        speculatively would be unused surface, not a real requirement."""
    assert stmt.ty is not None
    shape: list[int] = []
    for arg in stmt.ty.args:
        try:
            dim = int(arg.name)
        except ValueError:
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Bool[N]…` requires positive integer lengths'})
            return
        if dim <= 0:
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Bool[N]…` lengths must be positive'})
            return
        shape.append(dim)
    shape_t = tuple(shape)
    product = 1
    for dim in shape_t:
        product *= dim
        if product > 1000000:
            self.diagnostics.append({'code': 'BINDER_RESOURCE_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Bool[N]…` element count exceeds the Kernel resource budget'})
            return
    if not self._is_host_coefficient_call(stmt.expr):
        self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`Bool[N]…` requires a `host("…")` source'})
        return
    label = ''.join((f'[{d}]' for d in shape_t))
    for n in stmt.names:
        self.env[n] = Ty('Classical', f'Bool{label}', DIMLESS)
        self.bool_arrays[n] = shape_t

def _check_float_partial_bind(self, stmt: StateBind, declared_shape: tuple[int, ...]) -> bool:
    """ADR 0118: `Float[M…] row = h[i]` with static literal indices."""
    assert isinstance(stmt.expr, OpIndexed)
    root, indices = self._peel_indexed(stmt.expr)
    if not isinstance(root, OpVar) or root.name not in self.float_arrays:
        self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': 'partial Float index requires a known `Float[…]` tensor root'})
        return False
    parent_shape = self.float_arrays[root.name]
    if not 0 < len(indices) < len(parent_shape):
        self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': f'partial Float index must apply a proper prefix of axes (rank {len(parent_shape)})'})
        return False
    remaining = parent_shape[len(indices):]
    if remaining != declared_shape:
        self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': f'partial Float bind shape does not match the remaining axes (expected {list(remaining)}, declared {list(declared_shape)})'})
        return False
    for axis, index_expr in enumerate(indices):
        if not isinstance(index_expr, OpLit):
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': stmt.span.line, 'col': stmt.span.col, 'message': 'classical partial Float indices must be static integer literals'})
            return False
        try:
            index = int(index_expr.value)
        except (TypeError, ValueError):
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': index_expr.span.line, 'col': index_expr.span.col, 'message': 'Float index must be an integer literal'})
            return False
        if index < 0 or index >= parent_shape[axis]:
            self.diagnostics.append({'code': 'BINDER_INDEX_OUT_OF_BOUNDS', 'line': index_expr.span.line, 'col': index_expr.span.col, 'message': f'Float index {index} is out of bounds for axis {axis} of length {parent_shape[axis]}'})
            return False
    return True

def _validate_float_tensor_literal(self, expr: Any, shape: tuple[int, ...], *, depth: int) -> dict | None:
    """Recursively check nested ListExpr against remaining shape axes."""
    if depth >= len(shape):
        if not isinstance(expr, (LitInt, LitFloat)):
            return {'code': 'TYPE_MISMATCH', 'line': getattr(expr, 'span', None).line if getattr(expr, 'span', None) else 0, 'col': getattr(expr, 'span', None).col if getattr(expr, 'span', None) else 0, 'message': '`Float[N]…` leaf elements must be numeric literals'}
        return None
    if not isinstance(expr, ListExpr):
        return {'code': 'TYPE_MISMATCH', 'line': getattr(expr, 'span', None).line if getattr(expr, 'span', None) else 0, 'col': getattr(expr, 'span', None).col if getattr(expr, 'span', None) else 0, 'message': f'`Float[…]` axis {depth} requires a list of length {shape[depth]}'}
    if len(expr.items) != shape[depth]:
        return {'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`Float[…]` axis {depth} has length {len(expr.items)}; expected {shape[depth]}'}
    for item in expr.items:
        err = self._validate_float_tensor_literal(item, shape, depth=depth + 1)
        if err is not None:
            return err
    return None

@staticmethod
def _peel_indexed(expr: OpExpr) -> tuple[OpExpr, list[OpExpr]]:
    indices: list[OpExpr] = []
    cur: OpExpr = expr
    while isinstance(cur, OpIndexed):
        indices.append(cur.index)
        cur = cur.base
    indices.reverse()
    return (cur, indices)

def _require_full_rank_coeff(self, expr: OpExpr) -> None:
    """Reject partial `h[p]` when `h` is an ND Float tensor (LISS-0144)."""
    if isinstance(expr, OpBin):
        self._require_full_rank_coeff(expr.lhs)
        self._require_full_rank_coeff(expr.rhs)
        return
    if not isinstance(expr, OpIndexed):
        return
    root, indices = self._peel_indexed(expr)
    if not isinstance(root, OpVar) or root.name not in self.float_arrays:
        return
    shape = self.float_arrays[root.name]
    if len(indices) != len(shape):
        self.diagnostics.append({'code': 'BINDER_LOWERING_UNSUPPORTED', 'line': expr.span.line, 'col': expr.span.col, 'message': f'indexed coefficient `{root.name}` requires {len(shape)} indices, got {len(indices)}'})
