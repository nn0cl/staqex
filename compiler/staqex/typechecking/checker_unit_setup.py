from __future__ import annotations

from ..ast_nodes import ClassDecl, DiscretizationBridgeDecl, EnumDecl, FunDecl, ImplDecl, InterfaceDecl, StructDecl, ScientificScopeDecl
from ..dimensions import DIMLESS
from .context import Ty

def _prepare_unit(self, unit):
    from ..stdlib.prelude import PRELUDE_CONSTANTS
    for name in PRELUDE_CONSTANTS:
        self.env[name] = Ty("Classical", "Float", DIMLESS)
        self.static_scalars[name] = float(PRELUDE_CONSTANTS[name])
    for declaration in unit.decls:
        if isinstance(declaration, DiscretizationBridgeDecl):
            self.env[declaration.alias] = Ty("Operator", "Grid", DIMLESS)
    enum_names: set[str] = set()
    struct_names: set[str] = set()
    self.interface_names = set()
    self.system_registers = {
        declaration.name: declaration.registers
        for declaration in unit.decls
        if isinstance(declaration, ScientificScopeDecl)
        and declaration.kind == "system"
    }
    class_meta: dict[str, ClassDecl] = {}
    struct_meta: dict[str, StructDecl] = {}
    for d in unit.decls:
        if isinstance(d, EnumDecl):
            enum_names.add(d.qualified_name)
            enum_names.add(d.name)
            self.enum_variants[d.qualified_name] = list(d.variants)
            self.enum_variants[d.name] = list(d.variants)
        elif isinstance(d, StructDecl):
            struct_names.add(d.qualified_name)
            struct_names.add(d.name)
            struct_meta[d.qualified_name] = d
            struct_meta[d.name] = d
        elif isinstance(d, ClassDecl):
            class_meta[d.qualified_name] = d
            class_meta[d.name] = d
            self._in_class = d.qualified_name
            for m in d.methods:
                self._check_method_assigns(m, d)
            self._in_class = None
        elif isinstance(d, InterfaceDecl):
            self.interface_names.add(d.name)
    self.class_meta = class_meta
    self.struct_meta = struct_meta
    self.fun_returns = {}
    self.fun_effects = {}
    impl_pairs: set[tuple[str, str]] = set()
    for d in unit.decls:
        if isinstance(d, FunDecl) and d.return_type is not None:
            ty = self._ty_from_ref(d.return_type)
            self.fun_returns[d.name] = (d, ty)
            self.fun_returns[d.qualified_name] = (d, ty)
            effects = frozenset(d.effects)
            unknown = effects - self._EFFECTS
            if unknown:
                self.diagnostics.append(
                    {
                        "code": "EFFECT_DECLARATION_ERROR",
                        "line": d.span.line,
                        "col": d.span.col,
                        "message": f"unknown function effect(s): {', '.join(sorted(unknown))}",
                    }
                )
            self.fun_effects[d.name] = effects
            self.fun_effects[d.qualified_name] = effects
            if "Measure" in effects and ty.kind == "State":
                self.diagnostics.append(
                    {
                        "code": "EFFECT_MEASURE_RETURN_ERROR",
                        "line": d.span.line,
                        "col": d.span.col,
                        "message": "a `Measure` function cannot return State<T>",
                    }
                )
        if isinstance(d, ClassDecl):
            for method in d.methods:
                if method.return_type is not None:
                    ty = self._ty_from_ref(method.return_type)
                    self.fun_returns[f"{d.name}.{method.name}"] = (method, ty)
                    self.fun_returns[
                        f"{d.qualified_name}.{method.name}"
                    ] = (method, ty)
        if isinstance(d, ImplDecl):
            self._check_impl_contract(d, impl_pairs)
    base_env = dict(self.env)
    for declaration in unit.decls:
        if isinstance(declaration, FunDecl) and declaration.return_type is not None:
            self._check_function_body(declaration, base_env)
        elif isinstance(declaration, ClassDecl):
            for method in declaration.methods:
                if method.return_type is not None or method.name == "init":
                    self._check_function_body(method, base_env, declaration)
    return enum_names, struct_names, class_meta
