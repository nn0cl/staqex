"""Expression-inference entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import Attr, BinOp, BlockExpr, BraLit, Call, Coin, Dirac, EvolveExpr, Expr, Hole, Inspect, KetLit, KetSumBinder, Lambda, ListExpr, LitBool, LitFloat, LitInt, LitString, MeasureExpr, NormExpr, OpAttr, OpBin, OpExpr, OpLit, OpNumber, OpVar, Pipe, SetComprehension, SetPowerDomain, SuperposeExpr, TensorExpr, TupleExpr, UnaryNot, UnitConvert, Vacuum, Var, WhenExpr
from ..dimensions import DIMLESS, Dim, ELABORATION_COEFFICIENT_HEADS, QUANTITY_CANONICAL_UNIT, TYPE_DIMS, UNIT_AFFINE_TO_CANONICAL, UNIT_SCALE_TO_CANONICAL, UNIT_TABLE, format_dim_mismatch, product_payload
from ..kernel_literals import RELATIONAL
from .context import Ty

from typing import Any

from .context import TypeCheckContext


from .pipe_inference import (
    _infer_pipe as _infer_pipe,
    _piped_call as _piped_call,
    _pipe_error as _pipe_error,
)


def infer_expression(
    context: TypeCheckContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate inference while keeping the TypeChecker environment authoritative."""
    return context._legacy_infer_expression(*args, **kwargs)


@staticmethod
def _expr_is_identity_atom(expr: Expr) -> bool:
    """Bare Identity atom for Slice B MVP (apply(I) / evolve under I)."""
    return isinstance(expr, Var) and expr.name.upper() in {'I', 'ID', 'IDENTITY'}

def type_of(self, expr: Expr) -> Ty | None:
    return self.typed.get(id(expr))

def _infer(self, expr: Expr) -> Ty:
    ty = self._infer_inner(expr)
    self.typed[id(expr)] = ty
    return ty

def _legacy_infer_expression(self, expr: Expr) -> Ty:
    if isinstance(expr, LitInt):
        return Ty('State', 'Int', DIMLESS)
    if isinstance(expr, LitFloat):
        return Ty('State', 'Float', DIMLESS)
    if isinstance(expr, LitBool):
        return Ty('State', 'Bool', DIMLESS)
    if isinstance(expr, LitString):
        return Ty('State', 'String', DIMLESS)
    if isinstance(expr, Coin):
        return Ty('State', 'Coin', DIMLESS)
    if isinstance(expr, Vacuum):
        return Ty('State', 'Any', DIMLESS)
    if isinstance(expr, SetPowerDomain):
        width_ty = self._infer(expr.width)
        if not width_ty.dim.is_dimensionless():
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': '`{...}^n` width must be dimensionless'})
        labels = ','.join((str(v) for v in expr.labels))
        return Ty('Domain', f'BitTuple<{{{labels}}}>', DIMLESS)
    if isinstance(expr, KetSumBinder):
        width_ty = self._infer(expr.domain.width)
        if not width_ty.dim.is_dimensionless():
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': 'Sigma ket-sum domain width must be dimensionless'})
        return Ty('State', 'Any', DIMLESS)
    if isinstance(expr, Dirac):
        inner = self._infer(expr.arg)
        return Ty('State', inner.payload, inner.dim)
    if isinstance(expr, (KetLit, BraLit)):
        return Ty('State', 'Qubit', DIMLESS)
    if isinstance(expr, Var):
        if expr.name == 'i':
            return Ty('Classical', 'ComplexUnit', DIMLESS)
        if expr.name == 'hbar':
            return Ty('Classical', 'Action', TYPE_DIMS['Energy'].mul(TYPE_DIMS['Time']))
        ty = self.env.get(expr.name, Ty('State', 'Any', DIMLESS))
        return ty
    if isinstance(expr, MeasureExpr):
        self.diagnostics.append({'code': 'EARLY_COLLAPSE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': '`measure` is terminal and cannot appear as an expression'})
        return self._infer(expr.expr)
    if isinstance(expr, BinOp):
        return self._infer_binop(expr)
    if isinstance(expr, WhenExpr):
        ctrl_ty = self._infer(expr.ctrl)
        if ctrl_ty.kind == 'Classical':
            self.diagnostics.append({'code': 'COEFFICIENT_IN_QUANTUM_POSITION', 'line': expr.span.line, 'col': expr.span.col, 'message': '`mix` control must be a quantum/probabilistic state, not an elaboration coefficient (classical Type-First quantity). Keep couplings in Operator formulas; put classical iteration in Host/Outer (ADR 0114).'})
        self._check_when_enum_exhaustive(expr, ctrl_ty)
        payloads: list[str] = []
        dims: list[Dim] = []
        for arm in expr.arms:
            t = self._infer(arm.body)
            payloads.append(t.payload)
            dims.append(t.dim)
        payload = payloads[0] if payloads else 'Any'
        dim = dims[0] if dims else DIMLESS
        for i in range(1, len(payloads)):
            payload = _promote(payload, payloads[i])
            if not dim.matches(dims[i]) and (not (dim.is_dimensionless() and dims[i].is_dimensionless())):
                self._dim_error(expr.span.line, expr.span.col, dim, dims[i], 'when-arm')
        return Ty('State', payload, dim)
    if isinstance(expr, SuperposeExpr):
        self._infer(expr.ctrl)
        payloads = []
        dims = []
        for arm in expr.arms:
            t = self._infer(arm.body)
            payloads.append(t.payload)
            dims.append(t.dim)
        payload = payloads[0] if payloads else 'Any'
        dim = dims[0] if dims else DIMLESS
        for i in range(1, len(payloads)):
            payload = _promote(payload, payloads[i])
            if not dim.matches(dims[i]) and (not (dim.is_dimensionless() and dims[i].is_dimensionless())):
                self._dim_error(expr.span.line, expr.span.col, dim, dims[i], 'superpose-arm')
        return Ty('State', payload, dim)
    if isinstance(expr, Call):
        return self._infer_call(expr)
    if isinstance(expr, Pipe):
        return self._infer_pipe(expr)
    if isinstance(expr, Lambda):
        self._infer(expr.body)
        return Ty('State', 'Any', DIMLESS)
    if isinstance(expr, Attr):
        return self._infer_attr(expr)
    if isinstance(expr, UnitConvert):
        return self._infer_unit_convert(expr)
    if isinstance(expr, Hole):
        self.diagnostics.append({'code': 'PARSE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': '`_` hole is only valid inside a call argument list'})
        return Ty('State', 'Any', DIMLESS)
    if isinstance(expr, Inspect):
        self._infer(expr.expr)
        return Ty('DiagnosticView', 'Any', DIMLESS)
    if isinstance(expr, TupleExpr):
        for it in expr.items:
            self._infer(it)
        return Ty('State', 'Any', DIMLESS)
    if isinstance(expr, BlockExpr):
        saved = dict(self.env)
        scope_declarations: dict[str, Any] = {}
        for let in expr.lets:
            self._check_duplicate_declarations([let.name], let.span, scope_declarations, let.expr)
            self.env[let.name] = self._infer(let.expr)
        result_ty = self._infer(expr.result)
        self.env = saved
        return result_ty
    if isinstance(expr, ListExpr):
        for item in expr.items:
            self._infer(item)
        return Ty('State', 'Any', DIMLESS)
    if isinstance(expr, EvolveExpr):
        return self._infer_evolve(expr)
    if isinstance(expr, TensorExpr):
        left = self._infer(expr.left)
        right = self._infer(expr.right)
        return Ty('State', product_payload([left.payload, right.payload]), DIMLESS)
    if isinstance(expr, UnaryNot):
        return self._infer(expr.expr)
    if isinstance(expr, NormExpr):
        inner = self._infer(expr.state)
        if inner.kind != 'State':
            self.diagnostics.append({'code': 'TYPE_MISMATCH', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`||...||` requires a State expression, got `{inner}`'})
        return Ty('Classical', 'Float', DIMLESS)
    if isinstance(expr, SetComprehension):
        return Ty('Classical', 'Set', DIMLESS)
    return Ty('State', 'Any', DIMLESS)

def _infer_attr(self, expr: Attr) -> Ty:
    if isinstance(expr.obj, Var) and expr.obj.name == 'Math' and (expr.name in {'pi', 'sqrt2', 'inv_sqrt2'}):
        return Ty('Classical', 'Float', DIMLESS)
    obj_ty = self._infer(expr.obj)
    if isinstance(expr.obj, (LitInt, LitFloat)) and expr.name in UNIT_TABLE:
        payload, dim = UNIT_TABLE[expr.name]
        return Ty('State', payload, dim, unit=expr.name)
    if isinstance(expr.obj, Var) and expr.obj.name == 'this':
        if self._in_class is not None:
            cls = self.class_meta.get(self._in_class)
            vis = self._member_visibility(cls, expr.name)
            _ = vis
            if cls is not None:
                field = next((f for f in cls.members if f.name == expr.name), None)
                if field is not None:
                    return self._ty_from_ref(field.ty)
                state_field = next((f for f in cls.fields if f.name == expr.name), None)
                if state_field is not None and state_field.ty is not None:
                    return self._ty_from_ref(state_field.ty)
        return Ty('State', obj_ty.payload, obj_ty.dim)
    self._check_external_member_access(obj_ty, expr.name, expr.span.line, expr.span.col)
    cls = self.class_meta.get(obj_ty.payload)
    if cls is not None:
        field = next((f for f in cls.members if f.name == expr.name), None)
        if field is not None:
            return self._ty_from_ref(field.ty)
        state_field = next((f for f in cls.fields if f.name == expr.name), None)
        if state_field is not None and state_field.ty is not None:
            return self._ty_from_ref(state_field.ty)
    st = self.struct_meta.get(obj_ty.payload)
    if st is not None:
        field = next((f for f in st.fields if f.name == expr.name), None)
        if field is not None:
            return self._ty_from_ref(field.ty)
    return Ty('State', obj_ty.payload, obj_ty.dim)


def _infer_operator_value(self, expr: OpExpr) -> Ty:
    """Infer the physical coefficient dimension of an Operator AST."""
    if isinstance(expr, OpVar):
        ty = self.env.get(expr.name)
        if ty is not None and ty.kind == 'Classical':
            return Ty('Operator', 'Hamiltonian', ty.dim, unit=ty.unit)
        if ty is not None and ty.kind == 'Operator':
            return ty
        return Ty('Operator', 'Hamiltonian', DIMLESS)
    if isinstance(expr, OpAttr):
        if isinstance(expr.obj, OpVar):
            obj_ty = self.env.get(expr.obj.name)
            if obj_ty is not None:
                struct = self.struct_meta.get(obj_ty.payload)
                if struct is not None:
                    field = next((f for f in struct.fields if f.name == expr.name), None)
                    if field is not None:
                        field_ty = self._ty_from_ref(field.ty)
                        return Ty('Operator', 'Hamiltonian', field_ty.dim, unit=field_ty.unit)
        return Ty('Operator', 'Hamiltonian', DIMLESS)
    if isinstance(expr, OpBin):
        left = self._infer_operator_value(expr.lhs)
        right = self._infer_operator_value(expr.rhs)
        if expr.op in {'+', '-'}:
            if left.dim.is_dimensionless() and (not right.dim.is_dimensionless()):
                return Ty('Operator', right.payload, right.dim)
            if right.dim.is_dimensionless() and (not left.dim.is_dimensionless()):
                return Ty('Operator', left.payload, left.dim)
            return Ty('Operator', left.payload, left.dim)
        if expr.op == '*':
            return Ty('Operator', left.payload, left.dim.mul(right.dim))
        if expr.op == '/':
            return Ty('Operator', left.payload, left.dim.div(right.dim))
    if isinstance(expr, (OpNumber, OpLit)):
        return Ty('Operator', 'Hamiltonian', DIMLESS)
    return Ty('Operator', 'Hamiltonian', DIMLESS)


def _payload_for_dim(dim: Dim, fallback: str) -> str:
    if dim.is_dimensionless():
        return fallback if fallback in {'Int', 'Float', 'Any'} else 'Float'
    for name, d in TYPE_DIMS.items():
        if name in {'Int', 'Float', 'Bool', 'String', 'Any', 'Angle', 'Dimensionless'}:
            continue
        if d.matches(dim):
            return name
    return fallback

def _promote(a: str, b: str) -> str:
    if a == b:
        return a
    if {a, b} <= {'Int', 'Float'}:
        return 'Float'
    if a == 'Any':
        return b
    if b == 'Any':
        return a
    if a in TYPE_DIMS and a not in {'Int', 'Float', 'Bool', 'String', 'Any'}:
        return a
    if b in TYPE_DIMS and b not in {'Int', 'Float', 'Bool', 'String', 'Any'}:
        return b
    return 'Any'
