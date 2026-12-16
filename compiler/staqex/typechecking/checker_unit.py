from __future__ import annotations

from ..ast_nodes import (
    AssignStmt,
    CompilationUnit,
    DynamicQpuStmt,
    ExprStmt,
    ForEachStmt,
    Measure,
    Snapshot,
    StateBind,
)
from ..dimensions import DIMLESS
from .checker_state_bindings import _check_state_binding
from .checker_unit_setup import _prepare_unit
from .context import Ty


class TypeCheckerUnitMethods:
    def check_unit(self, unit: CompilationUnit) -> list[dict]:
        if unit.main is None:
            return self.diagnostics

        self.has_entry_main = True
        enum_names, struct_names, class_meta = _prepare_unit(self, unit)
        self._current_effects = frozenset(self._EFFECTS)
        for parameter in unit.main.params:
            if parameter.ty is not None:
                self.env[parameter.name] = self._ty_from_ref(parameter.ty)
            else:
                self.env[parameter.name] = Ty("State", "Any", DIMLESS)

        scope_declarations: dict[str, object] = {}
        for statement in unit.main.body.stmts:
            if isinstance(statement, DynamicQpuStmt):
                self.diagnostics.extend(
                    [
                        {
                            "code": "DYNAMIC_CAPABILITY_REQUIRED_ERROR",
                            "line": statement.span.line,
                            "col": statement.span.col,
                            "message": "dynamic QPU execution requires an explicit target capability profile",
                        },
                        {
                            "code": "DYNAMIC_UNSUPPORTED_FEATURE_ERROR",
                            "line": statement.span.line,
                            "col": statement.span.col,
                            "message": "dynamic QPU lane is not implemented by the current Kernel",
                        },
                    ]
                )
                continue
            if isinstance(statement, ForEachStmt):
                self._check_foreach_stmt(statement)
                continue
            if isinstance(statement, ExprStmt):
                self._infer(statement.expr)
                continue
            if isinstance(statement, AssignStmt):
                self._check_assign_stmt(statement, class_meta)
                continue
            if isinstance(statement, StateBind):
                _check_state_binding(
                    self,
                    statement,
                    enum_names,
                    struct_names,
                    class_meta,
                    scope_declarations,
                )
            elif isinstance(statement, (Measure, Snapshot)):
                ty = self._infer(statement.expr)
                self._assert_is_state(
                    ty, statement.span.line, statement.span.col, "measure/snapshot"
                )
                self._check_unsupported_qudit_runtime_ty(
                    ty, statement.span.line, statement.span.col, allow_mvp_d3=True
                )
        return self.diagnostics
