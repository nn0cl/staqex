from __future__ import annotations
from ..ast_nodes import Attr, BinOp, Call, Expr, LitFloat, LitInt, LitString, UnitConvert, Var
from ..dimensions import DIMLESS
from .calls import _PAULI_ATOM_NAMES, _call_op_name
from .context import Ty
from typing import Any
from ..ast_nodes import OpBinder, OpBin, OpIndexed, OpVar, OpLit, OpCall


def _looks_like_operator_ast(self, expr: Expr) -> bool:
    """ADR 0180: untyped bind RHS that should elaborate as Operator."""
    if isinstance(expr, (OpVar, OpBin, OpLit, OpBinder, OpCall, OpIndexed)):
        return True
    if isinstance(expr, BinOp) and expr.op in {'+', '-', '*'}:
        return self._looks_like_operator_ast(expr.lhs) or self._looks_like_operator_ast(expr.rhs)
    if isinstance(expr, Var) and expr.name in {'X', 'Y', 'Z', 'I', 'H'}:
        return True
    return False


def _ctor_type_name(self, expr: Call) -> str | None:
    """Resolve `Name(…)` / `A.B { … }` constructor head to a type path."""
    if isinstance(expr.callee, Var):
        return expr.callee.name
    if isinstance(expr.callee, Attr):
        parts: list[str] = []
        cur: Expr = expr.callee
        while isinstance(cur, Attr):
            parts.append(cur.name)
            cur = cur.obj
        if isinstance(cur, Var):
            parts.append(cur.name)
            return '.'.join(reversed(parts))
    return None


def _is_classical_coefficient_expr(self, expr: Expr) -> bool:
    """Pure classical numeric tree for ADR 0180 coefficient inference."""
    if isinstance(expr, (LitInt, LitFloat)):
        return True
    if isinstance(expr, Var):
        ty = self.env.get(expr.name)
        return ty is not None and ty.kind == 'Classical'
    if isinstance(expr, Attr):
        field_ty = self._infer_attr(expr)
        return field_ty.kind == 'Classical'
    if isinstance(expr, BinOp) and expr.op in {'+', '-', '*', '/'}:
        return self._is_classical_coefficient_expr(expr.lhs) and self._is_classical_coefficient_expr(expr.rhs)
    if isinstance(expr, UnitConvert):
        return self._is_classical_coefficient_expr(expr.expr)
    return False


@staticmethod
def _is_host_coefficient_call(expr: Any) -> bool:
    return isinstance(expr, Call) and isinstance(expr.callee, Var) and (expr.callee.name == 'host') and (len(expr.args) == 1) and isinstance(expr.args[0], LitString) and bool(expr.args[0].value.strip())


def _operator_value_kind(self, expr: Expr) -> str:
    if isinstance(expr, Var) and expr.name.upper() in {'I', 'X', 'Y', 'Z', 'H', 'S', 'T'}:
        return 'Operator'
    if isinstance(expr, Call) and _call_op_name(expr) in {'adjoint', 'outer', 'projector', 'commutator', 'anticommutator'}:
        return 'Operator'
    return self._infer(expr).kind


def _check_algebra_call(self, expr: Call) -> Ty:
    """Validate the first typed operator-algebra forms."""
    name = _call_op_name(expr)
    if name not in {'adjoint', 'inner', 'outer', 'projector', 'commutator', 'anticommutator'}:
        return self._infer(expr)
    args = [self._infer(arg) for arg in expr.args]
    kinds = [self._operator_value_kind(arg) for arg in expr.args]
    if name == 'adjoint' and (len(args) != 1 or kinds[0] != 'Operator'):
        self._operator_algebra_error(expr, 'adjoint requires one Operator')
    elif name in {'commutator', 'anticommutator'} and (len(args) != 2 or any((kind != 'Operator' for kind in kinds))):
        self._operator_algebra_error(expr, f'{name} requires two compatible Operators')
    elif name in {'commutator', 'anticommutator'} and (self._operator_domain(expr.args[0]) and self._operator_domain(expr.args[1]) and (self._operator_domain(expr.args[0]) != self._operator_domain(expr.args[1]))):
        self.diagnostics.append({'code': 'OPERATOR_DOMAIN_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'{name} operands require the same Hilbert-space domain'})
    elif name in {'inner', 'outer'} and (len(args) != 2 or any((arg.kind != 'State' for arg in args))):
        self._operator_algebra_error(expr, f'{name} requires two State values with one Hilbert carrier')
    elif name == 'inner' and len(expr.args) == 2:
        self._check_matrix_element_middle(expr)
    elif name == 'projector' and (len(args) != 1 or args[0].kind != 'State'):
        self._operator_algebra_error(expr, 'projector requires one State value')
    if name == 'adjoint':
        return Ty('Operator', self._operator_domain(expr.args[0]) or 'Algebra', DIMLESS)
    if name in {'commutator', 'anticommutator'}:
        return Ty('Operator', self._operator_domain(expr.args[0]) or 'Algebra', DIMLESS)
    if name in {'outer', 'projector'}:
        return Ty('Operator', args[0].payload if args else 'Algebra', DIMLESS)
    if name == 'inner':
        return Ty('Classical', 'Float', DIMLESS)
    return Ty('State', 'Any', DIMLESS)


def _operator_algebra_error(self, expr: Call, message: str) -> None:
    self.diagnostics.append({'code': 'OPERATOR_ALGEBRA_TYPE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': message})


def _check_matrix_element_middle(self, expr: Call) -> None:
    """`⟨φ|A|ψ⟩` → `inner(φ, A(ψ))`: middle callee must be Operator-shaped."""
    applied = expr.args[1]
    if not isinstance(applied, Call) or len(applied.args) != 1:
        return
    callee = applied.callee
    ty: Ty | None
    if isinstance(callee, Var):
        if callee.name in _PAULI_ATOM_NAMES:
            return
        ty = self.env.get(callee.name)
    elif isinstance(callee, Attr) and isinstance(callee.obj, Var):
        receiver_ty = self.env.get(callee.obj.name)
        ty = None
        if receiver_ty is not None and receiver_ty.kind in {'Object', 'Struct'}:
            entry = self.fun_returns.get(f'{receiver_ty.payload}.{callee.name}')
            if entry is not None:
                ty = entry[1]
    else:
        return
    if ty is not None and ty.kind != 'Operator':
        self._operator_algebra_error(expr, 'matrix element middle requires an Operator (not a State or other value)')


def _check_second_quantized_expr(self, expr: Expr, expected_family: str) -> None:
    if isinstance(expr, OpIndexed):
        self._check_operator_expr(expr)
        return
    if isinstance(expr, OpBin):
        self._check_second_quantized_expr(expr.lhs, expected_family)
        self._check_second_quantized_expr(expr.rhs, expected_family)
        return
    if isinstance(expr, Call):
        name = _call_op_name(expr)
        if name in {'create', 'annihilate', 'spin_raise', 'spin_lower'}:
            for arg in expr.args:
                self._infer(arg)
            return
        if name == 'map':
            if len(expr.args) != 2:
                self.diagnostics.append({'code': 'FERMION_MAPPING_REQUIRED_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'mapping requires an operator and an explicit mapping name'})
            else:
                op_arg, mapping_arg = expr.args
                op_ty = self.env.get(op_arg.name) if isinstance(op_arg, Var) else None
                source_family = op_ty.payload.split('<', 1)[0] if op_ty is not None and op_ty.kind == 'Operator' else None
                mapping_name = mapping_arg.name if isinstance(mapping_arg, Var) else None
                if source_family != 'FermionOperator' or mapping_name != 'JordanWigner':
                    self.diagnostics.append({'code': 'SECOND_QUANTIZATION_MAPPING_UNSUPPORTED', 'line': expr.span.line, 'col': expr.span.col, 'message': f'mapping `{mapping_name}` from `{source_family}` is not supported; only JordanWigner from FermionOperator is implemented (LISS-0032)'})
            for arg in expr.args:
                self._infer(arg)
            return
        self._infer(expr)
        return
    if isinstance(expr, BinOp):
        self._check_second_quantized_expr(expr.lhs, expected_family)
        self._check_second_quantized_expr(expr.rhs, expected_family)
        self._infer(expr)
        return
    self._infer(expr)
