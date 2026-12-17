"""Dimension-family entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import Attr, BraLit, Call, Expr, KetLit, ListExpr, LitFloat, LitInt, OpBin, OpExpr, OpIndexed, OpLit, OpVar, StateBind, TensorExpr, TypeRef, Var, WhenExpr
from ..dimensions import DIMLESS, Dim, ELABORATION_COEFFICIENT_HEADS, TYPE_DIMS, dim_of_type_name, format_dim_mismatch, product_payload, split_product_payload
from .context import Ty

from typing import Any

from .context import TypeCheckContext


from .local_dimensions import (
    _local_dimension_type_error as _local_dimension_type_error,
    _unsupported_local_dimension_error as _unsupported_local_dimension_error,
    _ty_is_mvp_d3_state as _ty_is_mvp_d3_state,
    _ty_is_deferred_qudit_state as _ty_is_deferred_qudit_state,
    _ty_is_deferred_qudit_operator as _ty_is_deferred_qudit_operator,
    _check_unsupported_qudit_runtime_ty as _check_unsupported_qudit_runtime_ty,
    _positive_type_level_int as _positive_type_level_int,
    _validate_local_dimension_surface as _validate_local_dimension_surface,
    _local_dim_of_state_carrier as _local_dim_of_state_carrier,
    _check_ket_bra_local_dimension as _check_ket_bra_local_dimension,
)


def check_assignment(
    context: TypeCheckContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate dimension/assignment checks through the shared context."""
    return context._legacy_check_dimensions(*args, **kwargs)


@staticmethod
def _is_static_shape_ref(ref: TypeRef) -> bool:
    """Recognize the Phase 2 type-level positive integer shape."""
    if ref.name != 'QubitRegister' or len(ref.args) != 1:
        return False
    try:
        return int(ref.args[0].name) > 0
    except ValueError:
        return False


def _check_assign(self, declared: Ty, inferred: Ty, line: int, col: int) -> None:
    if declared.kind == 'Classical' and inferred.kind == 'State' and declared.dim.matches(inferred.dim):
        return
    if declared.dim.is_dimensionless() and inferred.dim.is_dimensionless():
        return
    if declared.dim.matches(inferred.dim):
        return
    if inferred.payload == 'Any' and inferred.dim.is_dimensionless():
        return
    self.diagnostics.append({'code': 'DIMENSION_MISMATCH_ERROR', 'line': line, 'col': col, 'message': f'cannot assign {inferred} to declared {declared}: ' + format_dim_mismatch(declared.dim, inferred.dim, '=')})

def _check_payload_assign(self, declared: Ty, inferred: Ty, line: int, col: int) -> None:
    if declared.kind == 'Classical' and inferred.kind == 'State' and declared.dim.matches(inferred.dim):
        return
    if inferred.payload in {'Any', declared.payload}:
        return
    if declared.payload == 'Any':
        return
    if declared.payload in {'Any', 'Int'} and inferred.payload in {'Int', 'Qubit', 'Coin', 'Position', 'Any'}:
        return
    if inferred.payload in {'Int', 'Qubit', 'Coin'} and declared.payload in {'Qubit', 'Coin', 'Int'}:
        return
    if inferred.payload in {'Int', 'Position'} and declared.payload in {'Position', 'Int'}:
        return
    if declared.kind == 'Classical' and inferred.kind == 'State':
        if declared.dim.matches(inferred.dim):
            return
    self.diagnostics.append({'code': 'PRODUCT_TYPE_MISMATCH', 'line': line, 'col': col, 'message': f'cannot assign {inferred} to declared {declared}'})


@staticmethod
def _type_ref_from_ty(ty: Ty) -> TypeRef | None:
    """Map a unique elaboration Ty back to a surface TypeRef for desugar."""
    if ty.kind == 'Operator':
        return TypeRef(name='Operator')
    if ty.kind == 'Classical':
        return TypeRef(name=ty.payload)
    if ty.kind in {'Struct', 'Object', 'Enum'}:
        return TypeRef(name=ty.payload)
    return None


def _ty_from_ref(self, ref: TypeRef) -> Ty:
    if ref.name == 'Unit':
        return Ty('Unit', 'Unit', DIMLESS)
    if ref.name == 'Operator':
        if not ref.args:
            return Ty('Operator', 'Hamiltonian', DIMLESS)
        return Ty('Operator', self._operator_domain_payload(ref.args[0]), DIMLESS)
    if ref.name == 'POVM':
        payload = ref.args[0].name if ref.args else 'Any'
        return Ty('POVM', payload, DIMLESS)
    if ref.name == 'State':
        if not ref.args:
            return Ty('State', 'Any', DIMLESS)
        inner = ref.args[0]
        payload, dim = self._payload_dim_from_ref(inner)
        return Ty('State', payload, dim)
    if ref.name == 'Delta':
        if not ref.args:
            return Ty('Classical', 'Delta', DIMLESS)
        payload, dim = self._payload_dim_from_ref(ref.args[0])
        return Ty('Classical', f'Delta<{payload}>', dim)
    if ref.name in self._SEMANTIC_CARRIERS:
        return self._semantic_ty_from_ref(ref)
    if ref.name in ELABORATION_COEFFICIENT_HEADS:
        payload, dim = self._payload_dim_from_ref(ref)
        return Ty('Classical', payload, dim)
    if ref.name in self.enum_variants or ref.name.split('.')[-1] in self.enum_variants:
        key = ref.name if ref.name in self.enum_variants else ref.name.split('.')[-1]
        return Ty('Enum', key, DIMLESS)
    payload, dim = self._payload_dim_from_ref(ref)
    return Ty('State', payload, dim)

def _check_when_enum_exhaustive(self, expr: WhenExpr, ctrl_ty: Ty) -> None:
    """Hard-fail incomplete closed-enum `mix` without `else` (LISS-0304)."""
    if any((arm.is_else for arm in expr.arms)):
        return
    enum_key: str | None = None
    if ctrl_ty.kind == 'Enum':
        enum_key = ctrl_ty.payload
    elif ctrl_ty.payload in self.enum_variants:
        enum_key = ctrl_ty.payload
    elif ctrl_ty.payload.split('.')[-1] in self.enum_variants:
        enum_key = ctrl_ty.payload.split('.')[-1]
    if enum_key is None:
        return
    variants = self.enum_variants.get(enum_key) or self.enum_variants.get(enum_key.split('.')[-1])
    if not variants:
        return
    covered = {arm.pat for arm in expr.arms if not arm.is_else and isinstance(arm.pat, str)}
    missing = [v for v in variants if v not in covered]
    if not missing:
        return
    self.diagnostics.append({'code': 'WHEN_NONEXHAUSTIVE', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`mix` on enum `{enum_key}` is missing variant(s) {', '.join(missing)}; cover every variant or add `else`'})

def _semantic_ty_from_ref(self, ref: TypeRef) -> Ty:
    """Build a meaning-bearing discrete type without lowering it to Int."""
    argument = ''
    if ref.args:
        argument = '<' + ','.join((arg.name for arg in ref.args)) + '>'
    name = f'{ref.name}{argument}'
    if ref.name in {'ShotCount', 'IterationCount', 'Count'}:
        kind = 'Execution'
    elif ref.name in {'Basis', 'Bit', 'EnergyLevel', 'SpinProjection'}:
        kind = 'Discrete'
    else:
        kind = 'Meta'
    return Ty(kind, name, DIMLESS)

def _check_semantic_assignment(self, declared: Ty, inferred: Ty, expr: Expr, line: int, col: int) -> None:
    """Check explicit carrier boundaries before any indexed syntax exists."""
    if declared.kind == 'Meta' and declared.payload.startswith('Dimension'):
        if isinstance(expr, LitInt) and expr.value > 0:
            return
        if isinstance(expr, LitInt) and expr.value <= 0:
            self.diagnostics.append({'code': 'BINDER_DOMAIN_ERROR', 'line': line, 'col': col, 'message': 'finite `Dimension` values must be positive'})
            return
    if declared.kind == 'Execution' and declared.payload.startswith(('ShotCount', 'IterationCount', 'Count')):
        if isinstance(expr, LitInt) and expr.value >= 0:
            return
    if inferred.kind == declared.kind and (inferred.payload == declared.payload or inferred.payload.split('<', 1)[0] == declared.payload.split('<', 1)[0]):
        return
    if inferred.kind == 'Execution' and declared.kind != 'Execution':
        self.diagnostics.append({'code': 'PHASE_TYPE_VISIBILITY_ERROR', 'line': line, 'col': col, 'message': f'execution carrier `{inferred}` is not visible in theory type `{declared}`'})
        return
    self.diagnostics.append({'code': 'SEMANTIC_CARRIER_MISMATCH_ERROR', 'line': line, 'col': col, 'message': f'cannot assign semantic carrier {inferred} to {declared}'})

def _payload_dim_from_ref(self, ref: TypeRef) -> tuple[str, Dim]:
    if ref.name == 'Tuple':
        parts: list[str] = []
        for a in ref.args:
            p, _d = self._payload_dim_from_ref(a)
            parts.append(p)
        return (product_payload(parts), DIMLESS)
    if ref.name == 'Delta' and ref.args:
        inner_p, inner_d = self._payload_dim_from_ref(ref.args[0])
        return (f'Delta<{inner_p}>', inner_d)
    if ref.name == 'Qudit' and len(ref.args) == 1:
        return (f'Qudit<{ref.args[0].name}>', DIMLESS)
    if ref.name in TYPE_DIMS:
        return (ref.name, TYPE_DIMS[ref.name])
    return (ref.name, dim_of_type_name(ref.name))

def _assert_is_state(self, ty: Ty, line: int, col: int, what: str) -> None:
    if ty.kind not in {'State', 'Classical', 'Operator', 'Object', 'Enum', 'Struct', 'Partial', 'DiagnosticView'}:
        self.diagnostics.append({'code': 'TYPE_NOT_STATE', 'line': line, 'col': col, 'message': f'{what} has non-State type {ty}'})

def _expr_is_enum_variant(self, expr: Expr, enum_name: str, enum_names: set[str]) -> bool:
    if not isinstance(expr, Attr):
        return False
    q = None
    if isinstance(expr.obj, Var):
        q = expr.obj.name
    elif isinstance(expr.obj, Attr):
        parts: list[str] = []
        cur: Expr = expr.obj
        while isinstance(cur, Attr):
            parts.append(cur.name)
            cur = cur.obj
        if isinstance(cur, Var):
            parts.append(cur.name)
            q = '.'.join(reversed(parts))
    return q is not None and q in enum_names
