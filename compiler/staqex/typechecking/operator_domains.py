"""Operator-family entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import Call, Expr, Var
from .calls import _call_op_name
from ..ast_nodes import IndexDomain, RevDomain, TypeRef, OpBin, OpVar, OpLit, OpExpr


@staticmethod
def _valid_index_domain(ref: TypeRef) -> bool:
    if ref.name != 'Index':
        return True
    if len(ref.args) == 1:
        try:
            return int(ref.args[0].name) > 0
        except ValueError:
            return False
    if len(ref.args) == 2:
        try:
            return int(ref.args[0].name) >= 0 and int(ref.args[1].name) >= 0
        except ValueError:
            return False
    return False

@staticmethod
def _valid_basis_domain(ref: TypeRef) -> bool:
    """ADR 0118: `Basis<N>` with static non-negative integer N."""
    if ref.name != 'Basis' or len(ref.args) != 1:
        return False
    try:
        return int(ref.args[0].name) >= 0
    except ValueError:
        return False

def _check_index_endpoint_expr(self, expr: OpExpr) -> None:
    """ADR 0117: static additive endpoints only."""
    if isinstance(expr, OpLit):
        return
    if isinstance(expr, OpVar):
        ty = self.env.get(expr.name)
        if ty is not None and ty.kind == 'Register':
            return
        if ty is not None and ty.kind == 'Meta' and (ty.payload == 'Index'):
            return
        if expr.name in self.semantic_values and (self.env.get(expr.name) is not None and self.env[expr.name].kind == 'Register'):
            return
        if ty is None:
            return
        if ty.kind not in {'Meta', 'Register', 'Classical'}:
            self.diagnostics.append({'code': 'BINDER_DOMAIN_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`{expr.name}` cannot be used as a static Index endpoint'})
        return
    if isinstance(expr, OpBin) and expr.op in {'+', '-'}:
        self._check_index_endpoint_expr(expr.lhs)
        self._check_index_endpoint_expr(expr.rhs)
        return
    self.diagnostics.append({'code': 'BINDER_DOMAIN_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'Index endpoints must be static additive expressions'})

def _check_index_domain_expr(self, domain: IndexDomain | RevDomain) -> None:
    while isinstance(domain, RevDomain):
        domain = domain.inner
    if isinstance(domain, IndexDomain):
        self._check_index_endpoint_expr(domain.start)
        self._check_index_endpoint_expr(domain.end)
        if isinstance(domain.start, OpLit) and isinstance(domain.end, OpLit):
            start = int(domain.start.value)
            end = int(domain.end.value)
            if end < start:
                self.diagnostics.append({'code': 'EMPTY_BINDER_DOMAIN_WARNING', 'line': domain.span.line, 'col': domain.span.col, 'message': 'inclusive binder range is empty; using the fold identity'})
            capacity = max((value for name, value in self.semantic_values.items() if self.env.get(name) is not None and self.env[name].kind == 'Register'), default=None)
            if capacity is not None and end >= capacity:
                self.diagnostics.append({'code': 'BINDER_DOMAIN_ERROR', 'line': domain.span.line, 'col': domain.span.col, 'message': 'inclusive binder range exceeds the static register shape'})
        return
    if isinstance(domain, TypeRef):
        ok_index = domain.name == 'Index' and self._valid_index_domain(domain)
        ok_basis = domain.name == 'Basis' and self._valid_basis_domain(domain)
        if not ok_index and (not ok_basis):
            self.diagnostics.append({'code': 'BINDER_DOMAIN_ERROR', 'line': 0, 'col': 0, 'message': 'rev() requires a finite Index or Basis domain'})
        return
    self.diagnostics.append({'code': 'BINDER_DOMAIN_ERROR', 'line': 0, 'col': 0, 'message': 'rev() requires a finite Index domain'})

def _operator_domain(self, expr: Expr) -> str | None:
    if isinstance(expr, Var) and expr.name.upper() in {'I', 'X', 'Y', 'Z', 'H', 'S', 'T'}:
        return 'Qubit'
    if isinstance(expr, Var):
        ty = self.env.get(expr.name)
        return ty.payload if ty is not None and ty.kind == 'Operator' else None
    if isinstance(expr, Call):
        name = _call_op_name(expr)
        if name in {'adjoint', 'commutator', 'anticommutator'} and expr.args:
            return self._operator_domain(expr.args[0])
        if name in {'outer', 'projector'} and expr.args:
            return self._infer(expr.args[0]).payload
    return None

def _operator_domain_payload(self, domain: TypeRef) -> str:
    """Canonical Operator domain payload (LISS-0074 Slice C).

        `QutritRegister<N>` and `QuditRegister<3,N>` share
        `LocalRegister<3,N>` so acting-space checks treat them as
        dimensionally equivalent while remaining nominal at the source.
        """
    if domain.name == 'RegisterSet':
        return 'RegisterSet<{}>'.format(domain.args[0].name if domain.args else 'Any')
    if domain.name == 'QutritRegister':
        shape = domain.args[0].name if len(domain.args) == 1 else '?'
        return f'LocalRegister<3,{shape}>'
    if domain.name == 'QuditRegister' and len(domain.args) == 2:
        return f'LocalRegister<{domain.args[0].name},{domain.args[1].name}>'
    if domain.name == 'Qutrit' and (not domain.args):
        return 'LocalSite<3>'
    if domain.name == 'Qudit' and len(domain.args) == 1:
        return f'LocalSite<{domain.args[0].name}>'
    return domain.name
