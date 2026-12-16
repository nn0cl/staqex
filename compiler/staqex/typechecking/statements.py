"""Implementation owner for the accepted responsibility family."""

from __future__ import annotations

from ..ast_nodes import Call, ExprStmt, ForEachStmt, LitInt, Measure, Snapshot, StateBind, Var
from ..dimensions import DIMLESS
from .context import Ty


def _check_foreach_stmt(self, stmt: ForEachStmt) -> None:
    """Check static bounds and an opaque element-handle body."""
    collection = stmt.collection
    collection_ty = self._infer(collection)
    if isinstance(collection, Call) and isinstance(collection.callee, Var) and (collection.callee.name == 'register'):
        self.diagnostics.append({'code': 'STATIC_HILBERT_SURFACE_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': 'the historical `register(N)` spelling is not a compatibility alias; use `QubitRegister<N>`'})
    if isinstance(collection, Var) and collection_ty.kind == 'Register' and (collection.name in self.semantic_values) and (self.semantic_values[collection.name] > 1024):
        self.diagnostics.append({'code': 'STATIC_HILBERT_RESOURCE_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': 'static Hilbert expansion exceeds the MVP logical qubit resource budget (1024)'})
    parameter_bound = collection_ty.kind == 'Param'
    if isinstance(collection, Call) and collection.args:
        parameter_bound = parameter_bound or any((isinstance(arg, Var) and self.env.get(arg.name, Ty('State', 'Any')).kind == 'Param' for arg in collection.args))
    if parameter_bound:
        self.diagnostics.append({'code': 'PARAMETER_CONTROL_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': 'symbolic parameters cannot control register shape or `forEach`'})
    valid_static_register = isinstance(collection, Var) and collection_ty.kind == 'Register' or (isinstance(collection, Call) and isinstance(collection.callee, Var) and (collection.callee.name == 'register') and (len(collection.args) == 1) and isinstance(collection.args[0], LitInt) and (collection.args[0].value > 0))
    if not valid_static_register:
        self.diagnostics.append({'code': 'FOR_EACH_DYNAMIC_BOUND_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': '`forEach` requires a statically known finite register'})
    previous_env = self.env
    self.env = dict(previous_env)
    self.env[stmt.element] = Ty('Wire', 'Qubit', DIMLESS)
    for body_stmt in stmt.body.stmts:
        if isinstance(body_stmt, ExprStmt):
            self._infer(body_stmt.expr)
        elif isinstance(body_stmt, StateBind):
            inferred = self._infer(body_stmt.expr)
            if body_stmt.ty is not None:
                declared = self._ty_from_ref(body_stmt.ty)
                self._check_assign(declared, inferred, body_stmt.span.line, body_stmt.span.col)
            for name in body_stmt.names:
                self.env[name] = inferred
        elif isinstance(body_stmt, (Measure, Snapshot)):
            self.diagnostics.append({'code': 'FOR_EACH_MEASURE_ERROR', 'line': body_stmt.span.line, 'col': body_stmt.span.col, 'message': '`forEach` bodies cannot observe or snapshot'})
        elif isinstance(body_stmt, ForEachStmt):
            self._check_foreach_stmt(body_stmt)
    self.env = previous_env
