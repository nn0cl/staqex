"""Expression-inference entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import Attr, BinOp, LitFloat, LitInt, TensorExpr, UnitConvert
from ..dimensions import (
    DIMLESS,
    ELABORATION_COEFFICIENT_HEADS,
    QUANTITY_CANONICAL_UNIT,
    UNIT_AFFINE_TO_CANONICAL,
    UNIT_SCALE_TO_CANONICAL,
    UNIT_TABLE,
    format_dim_mismatch,
)
from ..kernel_literals import RELATIONAL
from .context import Ty

from .inference import _payload_for_dim, _promote


def _infer_unit_convert(self, expr: UnitConvert) -> Ty:
    """ADR 0124/0132/0134: `expr to unit` — scale or affine, same Dim."""
    inner = self._infer(expr.expr)
    target = expr.target_unit
    if target not in UNIT_TABLE:
        self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'unknown target unit `{target}` for scale conversion'})
        return inner
    target_payload, target_dim = UNIT_TABLE[target]
    if not inner.dim.matches(target_dim):
        self.diagnostics.append({'code': 'DIMENSION_MISMATCH_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': format_dim_mismatch(inner.dim, target_dim, 'to')})
        return inner
    source_unit = None
    if isinstance(expr.expr, Attr) and expr.expr.name in UNIT_TABLE:
        source_unit = expr.expr.name
    elif inner.unit is not None:
        source_unit = inner.unit
    if source_unit is None:
        if inner.kind == 'Classical' and inner.payload in QUANTITY_CANONICAL_UNIT:
            source_unit = QUANTITY_CANONICAL_UNIT[inner.payload]
    if source_unit is None:
        self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': 'unit conversion requires a known source unit suffix'})
        return inner
    if source_unit in UNIT_SCALE_TO_CANONICAL and target in UNIT_SCALE_TO_CANONICAL:
        src_canon, src_factor = UNIT_SCALE_TO_CANONICAL[source_unit]
        tgt_canon, tgt_factor = UNIT_SCALE_TO_CANONICAL[target]
        if src_canon != tgt_canon:
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'cannot convert `{source_unit}` to `{target}` (canonical {src_canon} vs {tgt_canon})'})
            return inner
        _ = src_factor / tgt_factor
        return Ty(inner.kind, target_payload, target_dim, unit=target)
    if source_unit in UNIT_AFFINE_TO_CANONICAL and target in UNIT_AFFINE_TO_CANONICAL:
        src_canon, src_scale, src_off = UNIT_AFFINE_TO_CANONICAL[source_unit]
        tgt_canon, tgt_scale, tgt_off = UNIT_AFFINE_TO_CANONICAL[target]
        if src_canon != tgt_canon:
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'cannot convert `{source_unit}` to `{target}` (affine canonical {src_canon} vs {tgt_canon})'})
            return inner
        _ = (src_scale, src_off, tgt_scale, tgt_off)
        return Ty(inner.kind, target_payload, target_dim, unit=target)
    self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'SI conversion requires a known scale or affine pair (got source={source_unit!r} → {target})'})
    return inner

def _check_mixed_units(self, left: Ty, right: Ty, expr: BinOp) -> None:
    """ADR 0155: mixed units ok iff they share a canonical family; else error."""
    from ..dimensions import unit_canonical
    if left.unit is None or right.unit is None:
        return
    if left.unit == right.unit:
        return
    lc = unit_canonical(left.unit)
    rc = unit_canonical(right.unit)
    if lc is not None and lc == rc:
        return
    self.diagnostics.append({'code': 'UNIT_MIXED_ARITHMETIC_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'cannot apply `{expr.op}` to incompatible units `{left.unit}` and `{right.unit}` (no shared canonical; ADR 0155)'})

@staticmethod
def _promoted_result_unit(left: Ty, right: Ty) -> str | None:
    """ADR 0155 promote + ADR 0186: mixed shared-family → LHS display unit."""
    from ..dimensions import unit_canonical
    if left.unit and right.unit:
        if left.unit == right.unit:
            return left.unit
        lc = unit_canonical(left.unit)
        rc = unit_canonical(right.unit)
        if lc is not None and lc == rc:
            return left.unit
        return None
    if left.unit and right.unit is None:
        return left.unit
    if right.unit and left.unit is None:
        return right.unit
    return None

def _infer_binop(self, expr: BinOp) -> Ty:
    if expr.op in {'*', '/'} and (isinstance(expr.lhs, TensorExpr) or isinstance(expr.rhs, TensorExpr)):
        tensor_side = expr.lhs if isinstance(expr.lhs, TensorExpr) else expr.rhs
        if not getattr(tensor_side, '_explicitly_grouped', False):
            self.diagnostics.append({'code': 'TENSOR_GROUPING_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'tensor product mixed with arithmetic requires explicit parentheses'})
    left = self._infer(expr.lhs)
    right = self._infer(expr.rhs)
    if expr.op in {'+', '-', '*', '/', '^'} and (left.kind == 'Wire' or right.kind == 'Wire'):
        self.diagnostics.append({'code': 'QPU_CLASSICAL_CONTROL_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'an opaque `forEach` element handle cannot be used in numeric arithmetic'})
        return left if left.kind == 'Wire' else right
    if left.kind == 'Classical' and right.kind == 'State' and isinstance(expr.rhs, (LitInt, LitFloat)) and right.dim.is_dimensionless():
        right = Ty('Classical', right.payload, right.dim)
    elif right.kind == 'Classical' and left.kind == 'State' and isinstance(expr.lhs, (LitInt, LitFloat)) and left.dim.is_dimensionless():
        left = Ty('Classical', left.payload, left.dim)
    if left.kind == 'Operator' or right.kind == 'Operator':
        if left.kind == 'Operator' and right.kind == 'State' and (expr.op == '*'):
            return Ty('State', right.payload, right.dim)
        if right.kind == 'Operator' and left.kind == 'State' and (expr.op == '*'):
            self.diagnostics.append({'code': 'OPERATOR_STATE_APPLICATION_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'state application requires `Operator * State`, not `State * Operator`'})
            return Ty('State', left.payload, left.dim)
        if left.kind == 'Operator' and right.kind == 'Classical' and (expr.op in {'*', '/'}):
            dim = left.dim.mul(right.dim) if expr.op == '*' else left.dim.div(right.dim)
            return Ty('Operator', left.payload, dim)
        if right.kind == 'Operator' and left.kind == 'Classical' and (expr.op == '*'):
            return Ty('Operator', right.payload, left.dim.mul(right.dim))
        if left.kind != 'Operator' or right.kind != 'Operator':
            self.diagnostics.append({'code': 'SECOND_QUANTIZATION_TYPE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'second-quantized algebra cannot mix Operator and State values'})
            return Ty('Operator', 'SecondQuantized', DIMLESS)
        left_family = left.payload.split('<', 1)[0]
        right_family = right.payload.split('<', 1)[0]
        atoms = {'SecondQuantized', 'SecondQuantizedAtom'}
        if left_family not in atoms and right_family not in atoms and (left_family != right_family):
            self.diagnostics.append({'code': 'SECOND_QUANTIZATION_TYPE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'cannot combine `{left_family}` with `{right_family}`'})
        return Ty('Operator', left.payload, DIMLESS)
    semantic_kinds = {'Meta', 'Execution', 'Discrete'}
    if left.kind in semantic_kinds or right.kind in semantic_kinds:
        self.diagnostics.append({'code': 'SEMANTIC_CARRIER_OPERATION_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'operator `{expr.op}` is not defined for semantic carriers `{left}` and `{right}`'})
        return Ty('State', 'Any', DIMLESS)
    if left.kind == 'Classical' or right.kind == 'Classical':
        if left.kind == 'State' or right.kind == 'State':
            classical = left if left.kind == 'Classical' else right
            quantum = right if left.kind == 'Classical' else left
            if expr.op in {'*', '/'} and (not classical.dim.is_dimensionless() or classical.payload in ELABORATION_COEFFICIENT_HEADS or classical.payload.startswith('Delta<')):
                if expr.op == '*':
                    out_dim = classical.dim.mul(quantum.dim)
                elif left.kind == 'Classical':
                    out_dim = classical.dim.div(quantum.dim)
                else:
                    out_dim = quantum.dim.div(classical.dim)
                return Ty('State', quantum.payload, out_dim)
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'cannot mix classical Float (e.g. `pi` / `expect`) with quantum State via `{expr.op}` (Never Leave the State / Born-rule boundary)'})
            self.diagnostics.append({'code': 'EXPECT_CLASSICAL_ONLY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'cannot mix classical scalar with quantum State via `{expr.op}` (Born rule / Hilbert space confusion)'})
        if expr.op in {'+', '-'}:
            if not left.dim.matches(right.dim):
                self._dim_error(expr.span.line, expr.span.col, left.dim, right.dim, expr.op)
            self._check_mixed_units(left, right, expr)
            _bare_numeric = {'Int', 'Float', 'Bool', 'String', 'Any'}
            if left.payload not in _bare_numeric:
                payload = left.payload
            elif right.payload not in _bare_numeric:
                payload = right.payload
            else:
                payload = 'Float'
            return Ty('Classical', payload, left.dim, unit=self._promoted_result_unit(left, right))
        if expr.op == '*':
            dim = left.dim.mul(right.dim)
            payload = _payload_for_dim(dim, _promote(left.payload, right.payload))
            return Ty('Classical', payload, dim)
        if expr.op == '/':
            dim = left.dim.div(right.dim)
            payload = _payload_for_dim(dim, _promote(left.payload, right.payload))
            return Ty('Classical', payload, dim)
        if expr.op == '^':
            if not left.dim.is_dimensionless() or not right.dim.is_dimensionless():
                self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`^` requires dimensionless operands (got `{left}` and `{right}`)'})
            return Ty('Classical', 'Float', DIMLESS)
        if expr.op in RELATIONAL:
            if not left.dim.matches(right.dim):
                self._dim_error(expr.span.line, expr.span.col, left.dim, right.dim, expr.op)
            self._check_mixed_units(left, right, expr)
            return Ty('Classical', 'Bool', DIMLESS)
        if expr.op in {'&&', '||', 'Implies'}:
            if left.payload != 'Bool' or right.payload != 'Bool':
                self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{expr.op}` requires two Bool operands, got `{left.payload}` and `{right.payload}`'})
            return Ty('Classical', 'Bool', DIMLESS)
        return Ty('Classical', 'Float', DIMLESS)
    if expr.op in RELATIONAL:
        if not left.dim.matches(right.dim):
            self._dim_error(expr.span.line, expr.span.col, left.dim, right.dim, expr.op)
        self._check_mixed_units(left, right, expr)
        return Ty('State', 'Bool', DIMLESS)
    if expr.op in {'&&', '||', 'Implies'}:
        if left.payload != 'Bool' or right.payload != 'Bool':
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{expr.op}` requires two Bool operands, got `{left.payload}` and `{right.payload}`'})
        return Ty('State', 'Bool', DIMLESS)
    if expr.op in {'+', '-'}:
        if not left.dim.matches(right.dim):
            self._dim_error(expr.span.line, expr.span.col, left.dim, right.dim, expr.op)
        self._check_mixed_units(left, right, expr)
        payload = _promote(left.payload, right.payload)
        if not left.dim.is_dimensionless():
            payload = left.payload if left.payload not in {'Int', 'Float', 'Any'} else right.payload
        return Ty('State', payload, left.dim, unit=self._promoted_result_unit(left, right))
    if expr.op == '*':
        dim = left.dim.mul(right.dim)
        payload = _payload_for_dim(dim, _promote(left.payload, right.payload))
        return Ty('State', payload, dim)
    if expr.op == '/':
        dim = left.dim.div(right.dim)
        payload = _payload_for_dim(dim, _promote(left.payload, right.payload))
        return Ty('State', payload, dim)
    if expr.op == '^':
        if not left.dim.is_dimensionless() or not right.dim.is_dimensionless():
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`^` requires dimensionless operands (got `{left}` and `{right}`)'})
        return Ty('State', 'Float', DIMLESS)
    return Ty('State', 'Any', DIMLESS)
