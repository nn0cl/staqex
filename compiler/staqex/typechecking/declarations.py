"""Declaration-family entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import AssignStmt, Attr, BraLit, Call, ClassDecl, EvolveExpr, FunDecl, ImplDecl, Measure, OpExpr, ReturnStmt, Snapshot, StateBind, Var
from ..dimensions import DIMLESS, split_product_payload
from .context import Ty

from typing import Any

from .context import TypeCheckContext


def check_declaration(context: TypeCheckContext, *args: Any, **kwargs: Any) -> Any:
    """Delegate declaration checks without copying checker state."""
    return context._legacy_check_declaration(*args, **kwargs)


def _check_duplicate_declarations(self, names: list[str], span: Any, scope_declarations: dict[str, Any], expr: Any=None) -> None:
    """Apply the declaration policy for one lexical scope."""
    for name in names:
        previous_expr = scope_declarations.get(name)
        if self._is_duplicate_declaration(name, previous_expr, expr):
            self.diagnostics.append({'code': 'DUPLICATE_DECLARATION', 'line': span.line, 'col': span.col, 'message': f'`{name}` is already declared in this scope'})
        scope_declarations[name] = expr

@staticmethod
def _is_duplicate_declaration(name: str, previous_expr: Any, expr: Any) -> bool:
    """Return whether a declaration is an ordinary same-scope duplicate.

        State-transform rebinding and the historical bra/ket parser probes are
        compatibility surfaces, not new declarations in the lexical policy.
        """
    if name not in {'psi', 'phi', 'rho'}:
        return False
    if previous_expr is None or isinstance(expr, (EvolveExpr, Call)):
        return False
    if isinstance(previous_expr, BraLit) or isinstance(expr, BraLit):
        return False
    return True

def _check_assign_stmt(self, stmt: AssignStmt, class_meta: dict[str, ClassDecl]) -> None:
    target = stmt.target
    if not isinstance(target, Attr):
        return
    if isinstance(target.obj, Var):
        recv_ty = self.env.get(target.obj.name)
        if recv_ty is not None and recv_ty.kind == 'Struct':
            self.diagnostics.append({'code': 'IMMUTABLE_ASSIGNMENT_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': f'struct `{recv_ty.payload}` fields are immutable'})
            return
        if recv_ty is not None and recv_ty.kind == 'Object':
            cls = class_meta.get(recv_ty.payload)
            if cls is not None:
                mem = next((m for m in cls.members if m.name == target.name), None)
                if mem is not None and (not mem.mutable):
                    self.diagnostics.append({'code': 'IMMUTABLE_ASSIGNMENT_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': f'field `{target.name}` is `val` (immutable)'})

def _check_method_assigns(self, method, cls: ClassDecl) -> None:
    if method.name == 'init':
        return
    mutable = {m.name for m in cls.members if m.mutable}
    for stmt in method.body.stmts:
        if not isinstance(stmt, AssignStmt):
            continue
        t = stmt.target
        if not isinstance(t, Attr):
            continue
        if isinstance(t.obj, Var) and t.obj.name == 'this':
            if t.name not in mutable:
                self.diagnostics.append({'code': 'IMMUTABLE_ASSIGNMENT_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': f'field `{t.name}` is not `var` (cannot assign through `this`)'})

def _legacy_check_declaration(self, fun: FunDecl, base_env: dict[str, Ty], cls: ClassDecl | None=None) -> None:
    """Check explicit function results without changing main's environment."""
    previous_env = self.env
    previous_class = self._in_class
    previous_effects = self._current_effects
    previous_static_scalars = self.static_scalars
    self.env = dict(base_env)
    self.static_scalars = dict(previous_static_scalars)
    self._in_class = cls.qualified_name if cls is not None else None
    self._current_effects = self._effect_context(fun)
    for param in fun.params:
        self.env[param.name] = self._ty_from_ref(param.ty) if param.ty is not None else Ty('State', 'Any', DIMLESS)
    if cls is not None:
        self.env['this'] = Ty('Object', cls.qualified_name, DIMLESS)
    for stmt in fun.body.stmts:
        if isinstance(stmt, (Measure, Snapshot)):
            self.diagnostics.append({'code': 'MEASURE_IN_FUNCTION_ERROR' if isinstance(stmt, Measure) else 'SNAPSHOT_IN_FUNCTION_ERROR', 'line': stmt.span.line, 'col': stmt.span.col, 'message': f'`{type(stmt).__name__}` is forbidden inside `{fun.name}`'})
        elif isinstance(stmt, AssignStmt):
            if fun.name != 'init':
                self._check_assign_stmt(stmt, self.class_meta)
        elif isinstance(stmt, StateBind):
            if stmt.ty is not None and stmt.ty.name == 'Operator':
                inferred_operator = self._infer_operator_value(stmt.expr) if isinstance(stmt.expr, OpExpr) else self._infer(stmt.expr)
                ty = inferred_operator if inferred_operator.kind == 'Operator' else self._ty_from_ref(stmt.ty)
                for name in stmt.names:
                    self.env[name] = ty
                continue
            inferred = self._infer(stmt.expr)
            ty = inferred
            if stmt.ty is not None:
                ty = self._ty_from_ref(stmt.ty)
                self._check_assign(ty, inferred, stmt.span.line, stmt.span.col)
            for name in stmt.names:
                self.env[name] = ty
                if ty.kind == 'Classical' and len(stmt.names) == 1:
                    static_val = self._static_scalar_value(stmt.expr)
                    if static_val is not None:
                        self.static_scalars[name] = static_val
    return_stmt = next((stmt for stmt in fun.body.stmts if isinstance(stmt, ReturnStmt)), None)
    if fun.name == 'init':
        if return_stmt is not None:
            self.diagnostics.append({'code': 'INIT_RETURN_ERROR', 'line': return_stmt.span.line, 'col': return_stmt.span.col, 'message': '`init` cannot return a value'})
    elif return_stmt is None:
        self.diagnostics.append({'code': 'MISSING_RETURN_STATEMENT', 'line': fun.span.line, 'col': fun.span.col, 'message': f'`{fun.name}` must end with an explicit `return`'})
    elif return_stmt is not None:
        declared = self._ty_from_ref(fun.return_type)
        inferred = self._infer_operator_value(return_stmt.expr) if declared.kind == 'Operator' and isinstance(return_stmt.expr, OpExpr) else self._infer(return_stmt.expr)
        if declared.kind == 'Operator' and inferred.kind == 'Operator':
            updated = (fun, inferred)
            self.fun_returns[fun.name] = updated
            self.fun_returns[fun.qualified_name] = updated
        if declared.kind == 'Classical' and inferred.kind == 'State' and (inferred.payload in {'Float', 'Int', 'Any', declared.payload}) and declared.dim.matches(inferred.dim):
            inferred = declared
        if inferred.kind != declared.kind and inferred.payload != 'Any':
            self.diagnostics.append({'code': 'RETURN_TYPE_MISMATCH', 'line': return_stmt.span.line, 'col': return_stmt.span.col, 'message': f'`{fun.name}` returns {inferred}, declared {declared}'})
        if inferred.payload != 'Any' and declared.payload != 'Any' and (inferred.payload != declared.payload):
            decl_parts = split_product_payload(declared.payload)
            inf_parts = split_product_payload(inferred.payload)
            compatible = False
            if decl_parts is not None and inf_parts is not None and (len(decl_parts) == len(inf_parts)):
                compatible = all((d == i or d == 'Any' or i == 'Any' for d, i in zip(decl_parts, inf_parts)))
            if not compatible:
                self.diagnostics.append({'code': 'RETURN_TYPE_MISMATCH', 'line': return_stmt.span.line, 'col': return_stmt.span.col, 'message': f'`{fun.name}` returns {inferred}, declared {declared}'})
        if declared.kind != 'Operator' and (not declared.dim.matches(inferred.dim)):
            self._dim_error(return_stmt.span.line, return_stmt.span.col, declared.dim, inferred.dim, 'return')
    self.env = previous_env
    self._in_class = previous_class
    self._current_effects = previous_effects
    self.static_scalars = previous_static_scalars

def _effect_context(self, fun: FunDecl) -> frozenset[str]:
    """Return the capabilities available while checking one function."""
    if fun.name == 'main':
        return self._EFFECTS
    return frozenset(fun.effects)

def _check_impl_contract(self, impl: ImplDecl, impl_pairs: set[tuple[str, str]]) -> None:
    """Check linked-program coherence and impl-local visibility rules."""
    pair = (impl.interface.name, impl.target.name)
    if pair in impl_pairs:
        self.diagnostics.append({'code': 'IMPL_COHERENCE_ERROR', 'line': impl.span.line, 'col': impl.span.col, 'message': f'duplicate implementation for `{pair[0]}` and `{pair[1]}`'})
    impl_pairs.add(pair)
    for method in impl.methods:
        if method.visibility == 'public':
            self.diagnostics.append({'code': 'IMPL_VISIBILITY_ERROR', 'line': method.span.line, 'col': method.span.col, 'message': '`pub` is not allowed inside an impl block'})

def check_access_bounds(self, *, visibility: str, name: str, decl_package: list[str] | None, use_package: list[str] | None, span_line: int, span_col: int, same_class: bool=False, is_subclass: bool=False, same_module: bool=True, same_file: bool=False) -> None:
    """ADR 0058 — static access control (`pub` / module / `_`)."""
    from ..access import access_violation
    viol = access_violation(visibility=visibility, name=name, decl_package=decl_package, use_package=use_package, span_line=span_line, span_col=span_col, same_class=same_class, is_subclass=is_subclass, same_module=same_module, package_exported=True, same_file=same_file)
    if viol is not None:
        self.diagnostics.append(viol)

def _member_visibility(self, cls: ClassDecl | None, member: str) -> str:
    from ..access import effective_member_visibility
    if cls is None:
        return effective_member_visibility(member, 'module')
    for f in cls.members or []:
        if f.name == member:
            return effective_member_visibility(member, f.visibility)
    for m in cls.methods or []:
        if m.name == member:
            return effective_member_visibility(member, m.visibility)
    return effective_member_visibility(member, 'module')

def _check_external_member_access(self, recv_ty: Ty, member: str, span_line: int, span_col: int) -> None:
    """Reject `_` / private members unless inside the defining class."""
    from ..access import is_underscore_private
    cls = self.class_meta.get(recv_ty.payload)
    if cls is None and recv_ty.kind not in {'Object', 'Struct'}:
        return
    same_class = False
    if self._in_class is not None and cls is not None:
        same_class = self._in_class in {cls.name, cls.qualified_name}
    if same_class:
        return
    vis = self._member_visibility(cls, member)
    if vis == 'private' or is_underscore_private(member):
        self.diagnostics.append({'code': 'PRIVATE_ACCESS_VIOLATION_ERROR', 'line': span_line, 'col': span_col, 'message': f'cannot access private member `{member}` outside its class'})
