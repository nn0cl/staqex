from __future__ import annotations
from ..ast_nodes import Call, Var
from .context import Ty
from ..ast_nodes import TypeRef


@staticmethod
def _register_set_name(payload: str) -> str | None:
    """Extract a composite system name without accepting implicit shapes."""
    prefix = 'RegisterSet<'
    if payload.startswith(prefix) and payload.endswith('>'):
        return payload[len(prefix):-1]
    return None


@staticmethod
def _is_qft_call(expr: Call) -> bool:
    return isinstance(expr.callee, Var) and expr.callee.name in {'qft', 'iqft', 'cqft', 'ciqft'}


def _check_qft_call(self, expr: Call, line: int, col: int) -> None:
    from ..static_hilbert import MVP_MAX_LOGICAL_QUBITS
    name = expr.callee.name if isinstance(expr.callee, Var) else 'qft'
    if name in {'cqft', 'ciqft'}:
        valid = len(expr.args) == 2 and isinstance(expr.args[0], Var) and isinstance(expr.args[1], Var) and (self.env.get(expr.args[0].name, Ty('Unknown', 'Unknown')).kind == 'Register') and (self.env.get(expr.args[1].name, Ty('Unknown', 'Unknown')).kind == 'Register') and (self.semantic_values.get(expr.args[0].name, 0) == 1)
        if not valid:
            self.diagnostics.append({'code': 'QFT_REGISTER_TYPE_ERROR', 'line': line, 'col': col, 'message': 'cqft/ciqft requires QubitRegister<1> control and QubitRegister<N> target'})
            return
        ctrl_size = self.semantic_values.get(expr.args[0].name, 0)
        reg_size = self.semantic_values.get(expr.args[1].name, 0)
        if ctrl_size + reg_size > MVP_MAX_LOGICAL_QUBITS:
            self.diagnostics.append({'code': 'QFT_RESOURCE_ERROR', 'line': line, 'col': col, 'message': f'cqft/ciqft qubit count exceeds the MVP resource budget ({MVP_MAX_LOGICAL_QUBITS})'})
        return
    valid = len(expr.args) == 1 and isinstance(expr.args[0], Var) and (self.env.get(expr.args[0].name, Ty('Unknown', 'Unknown')).kind == 'Register')
    if not valid:
        self.diagnostics.append({'code': 'QFT_REGISTER_TYPE_ERROR', 'line': line, 'col': col, 'message': 'qft/iqft requires a statically typed QubitRegister<N>'})
        return
    register_name = expr.args[0].name
    if self.semantic_values.get(register_name, 0) > MVP_MAX_LOGICAL_QUBITS:
        self.diagnostics.append({'code': 'QFT_RESOURCE_ERROR', 'line': line, 'col': col, 'message': f'qft/iqft register shape exceeds the MVP resource budget ({MVP_MAX_LOGICAL_QUBITS})'})


def _env_has_register_payload(self, predicate) -> bool:
    return any((ty.kind == 'Register' and predicate(ty.payload) for ty in self.env.values()))


def _check_silent_qubit_operator_coercion(self, ty_ref: TypeRef, line: int, col: int) -> None:
    """Reject Operator<QubitRegister<…>> in a qudit-only register context."""
    if not ty_ref.args or ty_ref.args[0].name != 'QubitRegister':
        return
    has_qudit = self._env_has_register_payload(lambda payload: payload == 'Qutrit' or payload.startswith('Qudit'))
    has_qubit = self._env_has_register_payload(lambda payload: payload == 'Qubit')
    if not has_qudit or has_qubit:
        return
    self.diagnostics.append({'code': 'OPERATOR_DOMAIN_ERROR', 'line': line, 'col': col, 'message': 'cannot use `Operator<QubitRegister<…>>` in a qudit-only register context (no silent qubit coercion)'})
