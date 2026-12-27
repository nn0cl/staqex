"""Implementation owner for the accepted responsibility family."""

from __future__ import annotations

from ..ast_nodes import Attr, Call, Hole, LitFloat, LitInt, LitString, Var
from ..dimensions import DIMLESS, product_payload
from .context import Ty


def _call_effects(self, expr: Call) -> frozenset[str]:
    if isinstance(expr.callee, Var):
        if expr.callee.name == 'inspect':
            return frozenset({'Inspect'})
        return self.fun_effects.get(expr.callee.name, frozenset())
    return frozenset()

def _check_call_effects(self, expr: Call) -> None:
    required = self._call_effects(expr)
    missing = required - self._current_effects
    if not missing:
        return
    self.diagnostics.append({'code': 'EFFECT_VIOLATION_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'function call requires effect(s): ' + ', '.join(sorted(missing))})

def _legacy_infer_call(self, expr: Call) -> Ty:
    op_name = _call_op_name(expr)
    self._check_call_effects(expr)
    if op_name == 'Realize':
        kwargs = dict(expr.kwargs or ())
        allowed = {'source', 'method', 'order', 'steps', 'error_budget'}
        unknown = sorted(set(kwargs) - allowed)
        if unknown:
            self.diagnostics.append({'code': 'EVOLUTION_REALIZATION_POLICY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'unknown Realize argument(s): ' + ', '.join(unknown)})
        method = kwargs.get('method')
        method_value = method.value if isinstance(method, LitString) else None
        required = {'source', 'method', 'steps', 'error_budget'}
        if method_value == 'suzuki':
            required.add('order')
        missing = sorted(required - set(kwargs))
        if missing:
            self.diagnostics.append({'code': 'EVOLUTION_REALIZATION_POLICY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'Realize requires: ' + ', '.join(missing)})
            return Ty('Operator', 'Propagator', DIMLESS)
        source_ty = self._infer(kwargs['source'])
        if source_ty.kind != 'Operator':
            self.diagnostics.append({'code': 'EVOLUTION_REALIZE_SOURCE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'Realize source must be an Operator'})
        if not isinstance(method, LitString) or method.value not in {'product', 'suzuki'}:
            self.diagnostics.append({'code': 'EVOLUTION_REALIZATION_POLICY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'Realize method must be `product` or `suzuki`'})
        names = ('order', 'steps') if method_value == 'suzuki' else ('steps',)
        for name in names:
            value = kwargs[name]
            if not isinstance(value, LitInt) or value.value <= 0:
                self.diagnostics.append({'code': 'EVOLUTION_REALIZATION_POLICY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'Realize {name} must be a positive integer'})
        error_budget = kwargs['error_budget']
        if not isinstance(error_budget, (LitInt, LitFloat)) or error_budget.value <= 0:
            self.diagnostics.append({'code': 'EVOLUTION_REALIZATION_POLICY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'Realize error_budget must be positive'})
        return Ty('Operator', 'Propagator', DIMLESS)
    if op_name == 'Limit':
        self.diagnostics.append({'code': 'EVOLUTION_REALIZATION_REQUIRED', 'line': expr.span.line, 'col': expr.span.col, 'message': 'formal Limit is source-preserving but requires an explicit finite target realization'})
        return Ty('Operator', 'Propagator', DIMLESS)
    if op_name == 'exp':
        if len(expr.args) != 1:
            self.diagnostics.append({'code': 'OPERATOR_EXP_DOMAIN_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'operator `exp` requires exactly one Operator exponent'})
            return Ty('Operator', 'Propagator', DIMLESS)
        exponent = self._infer(expr.args[0])
        if exponent.kind != 'Operator':
            self.diagnostics.append({'code': 'OPERATOR_EXP_DOMAIN_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'operator `exp` requires an Operator exponent'})
        elif not exponent.dim.is_dimensionless():
            self.diagnostics.append({'code': 'EVOLUTION_DIMENSION_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'operator exponent must be dimensionless, got {exponent.dim}'})
        return Ty('Operator', 'Propagator', DIMLESS)
    if op_name == 'tomography' and isinstance(expr.callee, Var) and (op_name not in self.fun_returns):
        for arg in expr.args:
            self._infer(arg)
        self.diagnostics.append({'code': 'OBSERVATION_UNSUPPORTED', 'line': expr.span.line, 'col': expr.span.col, 'message': '`tomography` is a Host observation protocol and is not executable in the Static Kernel lane'})
        return Ty('Host', 'ObservationReport', DIMLESS)
    if op_name == 'tensor':
        if len(expr.args) != 2:
            self.diagnostics.append({'code': 'TENSOR_ARITY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'tensor requires exactly two arguments; use explicit nesting for three or more factors'})
            for arg in expr.args:
                self._infer(arg)
            return Ty('State', 'Any', DIMLESS)
        left = self._infer(expr.args[0])
        right = self._infer(expr.args[1])
        return Ty('State', product_payload([left.payload, right.payload]), DIMLESS)
    if op_name in self.interface_names:
        self.diagnostics.append({'code': 'SYSTEM_EXPRESSION_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'interfaces, including `System`, are not value constructors'})
        return Ty('State', 'Any', DIMLESS)
    if op_name in {'create', 'annihilate', 'spin_raise', 'spin_lower'}:
        for arg in expr.args:
            self._infer(arg)
        return Ty('Operator', 'SecondQuantizedAtom', DIMLESS)
    if op_name == 'map':
        for arg in expr.args:
            self._infer(arg)
        return Ty('Operator', 'QubitOperator<Qubits>', DIMLESS)
    if op_name in {'adjoint', 'outer', 'projector', 'commutator', 'anticommutator'}:
        return self._check_algebra_call(expr)
    if op_name == 'inner':
        return self._check_algebra_call(expr)
    if isinstance(expr, Call) and self._is_qft_call(expr):
        for arg in expr.args:
            self._infer(arg)
        return Ty('Operator', 'Qubit', DIMLESS)
    if op_name == 'system':
        return Ty('Register', 'Qubit', DIMLESS)
    if op_name == 'parameter':
        return Ty('Param', 'Any', DIMLESS)
    if op_name == 'ComputationalBasis':
        return Ty('POVM', 'Qubit', DIMLESS)
    if op_name == 'apply' and expr.args:
        operator_arg = expr.args[0]
        allow_mvp_d3 = self._expr_is_identity_atom(operator_arg)
        if isinstance(operator_arg, Var):
            operator_ty = self.env.get(operator_arg.name)
            if operator_ty is None and operator_arg.name not in _PAULI_ATOM_NAMES or (operator_ty is not None and operator_ty.kind != 'Operator'):
                self.diagnostics.append({'code': 'LEXICAL_SCOPE_ERROR', 'line': operator_arg.span.line, 'col': operator_arg.span.col, 'message': f'Operator `{operator_arg.name}` is not in the current scope; pass it as a parameter or return it explicitly'})
            elif operator_ty is not None:
                self._check_unsupported_qudit_runtime_ty(operator_ty, expr.span.line, expr.span.col)
        for state_arg in expr.args[1:]:
            self._check_unsupported_qudit_runtime_ty(self._infer(state_arg), expr.span.line, expr.span.col, allow_mvp_d3=allow_mvp_d3)
    if op_name == 'index' and expr.args:
        arg = expr.args[0]
        if isinstance(arg, Var) and self.env.get(arg.name, Ty('State', 'Any')).kind == 'Wire':
            self.diagnostics.append({'code': 'QPU_CLASSICAL_CONTROL_ERROR', 'line': arg.span.line, 'col': arg.span.col, 'message': 'a `forEach` element handle cannot become a classical index'})
        return Ty('Meta', 'Index', DIMLESS)
    if op_name == 'basis':
        return Ty('Discrete', 'Basis', DIMLESS)
    for a in expr.args:
        if isinstance(a, Hole):
            continue
        at = self._infer(a)
        if at.kind == 'Continuous' and op_name not in _CONTINUOUS_COMPATIBLE_OPS:
            self.diagnostics.append({'code': 'CONTINUOUS_ESCAPE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{op_name}` cannot take a Continuous argument (Continuous values may only reach weight/mask/finiteize)'})
        if op_name in TRIG_AND_TRANS and (not at.dim.is_dimensionless()):
            self.diagnostics.append({'code': 'DIMENSION_MISMATCH_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{op_name}` requires a dimensionless argument, got {at.dim}'})
    if isinstance(expr.callee, Attr):
        recv = self._infer(expr.callee.obj)
        if not (isinstance(expr.callee.obj, Var) and expr.callee.obj.name == 'this'):
            self._check_external_member_access(recv, expr.callee.name, expr.span.line, expr.span.col)
    elif not isinstance(expr.callee, Var):
        self._infer(expr.callee)
    if isinstance(expr.callee, Var):
        partial_ty = self.env.get(expr.callee.name)
        if partial_ty is not None and partial_ty.kind == 'Partial':
            fun_name, _, hole_s = partial_ty.payload.partition('#')
            try:
                need = int(hole_s)
            except ValueError:
                need = -1
            n_args = len(expr.args)
            if n_args == 0 or n_args > need:
                self.diagnostics.append({'code': 'FUNCTION_ARITY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'Partial `{expr.callee.name}` expects 1..{need} remaining args, got {n_args}'})
            for arg in expr.args:
                if isinstance(arg, Hole):
                    self.diagnostics.append({'code': 'PARSE_ERROR', 'line': arg.span.line, 'col': arg.span.col, 'message': 'nested Partial holes on Partial calls are not in this ADR slice'})
                else:
                    self._infer(arg)
            if 0 < n_args < need:
                return Ty('Partial', f'{fun_name}#{need - n_args}', DIMLESS)
            if fun_name in self.fun_returns:
                return self.fun_returns[fun_name][1]
            return Ty('State', 'Any', DIMLESS)
    if isinstance(expr.callee, Var) and expr.callee.name in self.fun_returns:
        fun, result_ty = self.fun_returns[expr.callee.name]
        hole_count = sum((1 for arg in expr.args if isinstance(arg, Hole)))
        if hole_count:
            if len(expr.args) != len(fun.params):
                self.diagnostics.append({'code': 'FUNCTION_ARITY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{fun.name}` Partial expects {len(fun.params)} argument slots, got {len(expr.args)}'})
            for arg in expr.args:
                if not isinstance(arg, Hole):
                    self._infer(arg)
            if self._call_effects(expr):
                self.diagnostics.append({'code': 'PIPE_EFFECT_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'effectful functions cannot form Partial values'})
            return Ty('Partial', f'{fun.name}#{hole_count}', DIMLESS)
        if len(expr.args) != len(fun.params):
            self.diagnostics.append({'code': 'FUNCTION_ARITY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{fun.name}` expects {len(fun.params)} args, got {len(expr.args)}'})
        return result_ty
    if isinstance(expr.callee, Attr):
        recv_ty = self._infer(expr.callee.obj)
        cls = self.class_meta.get(recv_ty.payload)
        if cls is not None:
            method = next((m for m in cls.methods if m.name == expr.callee.name), None)
            if method is not None and method.return_type is not None:
                if len(expr.args) != len(method.params):
                    self.diagnostics.append({'code': 'FUNCTION_ARITY_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{method.name}` expects {len(method.params)} args, got {len(expr.args)}'})
                return self._ty_from_ref(method.return_type)
    if op_name in {'phase', 'path_phase'} and len(expr.args) >= 2:
        th = self._infer(expr.args[1])
        if not th.dim.is_dimensionless():
            self.diagnostics.append({'code': 'DIMENSION_MISMATCH_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{op_name}` angle must be dimensionless, got {th.dim}'})
        if expr.args:
            return self._infer(expr.args[0])
    if op_name == 'Dirac' and expr.args:
        return self._infer(expr.args[0])
    if op_name == 'controlled':
        for arg in expr.args:
            self._infer(arg)
        return Ty('State', 'Any', DIMLESS)
    if op_name == 'finiteize':
        return Ty('State', 'Any', DIMLESS)
    if op_name == 'expect':
        return Ty('Classical', 'Float', DIMLESS)
    if op_name == 'Inspect':
        return Ty('DiagnosticView', 'Any', DIMLESS)
    if op_name == 'occupation':
        return Ty('Classical', 'Float', DIMLESS)
    if op_name == 'converged':
        if expr.args and isinstance(expr.args[0], Var):
            return Ty('Classical', 'Bool', DIMLESS)
        return Ty('Classical', 'Bool', DIMLESS)
    if op_name == 'trace_out':
        if expr.args and isinstance(expr.args[0], Var):
            traced = expr.args[0].name
            _ = traced
        return Ty('State', 'Any', DIMLESS)
    if op_name == 'register':
        return Ty('Register', 'Qubit', DIMLESS)
    return Ty('State', 'Any', DIMLESS)

TRIG_AND_TRANS = frozenset({'sin', 'cos', 'tan', 'exp', 'log', 'cis'})

_CONTINUOUS_COMPATIBLE_OPS = frozenset({'field_from_host', 'weight', 'mask', 'finiteize'})

_PAULI_ATOM_NAMES = frozenset({'I', 'X', 'Y', 'Z', 'H', 'S', 'T'})

def _call_op_name(expr: Call) -> str:
    from ..ast_nodes import Attr, Var
    cal = expr.callee
    if isinstance(cal, Var):
        return cal.name
    if isinstance(cal, Attr):
        return cal.name
    return ''
