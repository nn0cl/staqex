from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union


@dataclass
class Param:
    name: str
    ty: TypeRef | None


@dataclass
class MainDecl:
    params: list[Param]
    body: Block
    span: Span
    return_type: TypeRef | None = None


@dataclass
class FieldDecl:
    """`val name: Type [= expr]` / `var name: Type [= expr]` (ADR 0056 OOP)."""

    name: str
    ty: TypeRef
    mutable: bool
    default: "Expr | None"
    span: Span
    visibility: Visibility = "module"


@dataclass
class EnumDecl:
    """`enum BoundaryCondition { Periodic, Open }` (ADR 0055/0056 OOP)."""

    name: str
    variants: list[str]
    span: Span
    namespace: list[str] = field(default_factory=list)
    visibility: Visibility = "module"

    @property
    def qualified_name(self) -> str:
        if self.namespace:
            return ".".join([*self.namespace, self.name])
        return self.name


@dataclass
class StructDecl:
    """`struct SSHParams { val v: Energy, val w: Energy }` — immutable value type."""

    name: str
    fields: list[FieldDecl]
    span: Span
    namespace: list[str] = field(default_factory=list)
    visibility: Visibility = "module"

    @property
    def qualified_name(self) -> str:
        if self.namespace:
            return ".".join([*self.namespace, self.name])
        return self.name


@dataclass
class AssignStmt:
    """`this.field = expr` or `obj.field = expr` (mutable `var` only)."""

    target: "Expr"  # Attr
    value: "Expr"
    span: Span


@dataclass
class ClassDecl:
    name: str
    ifaces: list[str]
    span: Span
    fields: list[StateBind] = field(default_factory=list)  # Type-First
    members: list[FieldDecl] = field(default_factory=list)  # val/var :
    methods: list[FunDecl] = field(default_factory=list)
    namespace: list[str] = field(default_factory=list)  # ADR 0055
    visibility: Visibility = "module"

    @property
    def qualified_name(self) -> str:
        if self.namespace:
            return ".".join([*self.namespace, self.name])
        return self.name


@dataclass
class NamespaceDecl:
    """`namespace A.B { … }` (ADR 0055). Flattened before typecheck/eval."""

    path: list[str]
    decls: list[Any]
    span: Span


@dataclass
class InterfaceDecl:
    name: str
    span: Span
    type_params: tuple[str, ...] = ()


@dataclass
class ImplDecl:
    interface: TypeRef
    target: TypeRef
    methods: list[FunDecl]
    span: Span


@dataclass
class FunDecl:
    name: str
    params: list[Param]
    body: Block
    span: Span
    return_type: TypeRef | None = None
    visibility: Visibility = "module"
    namespace: list[str] = field(default_factory=list)  # ADR 0055
    effects: tuple[str, ...] = ()
    generic_bounds: tuple[tuple[str, str], ...] = ()

    @property
    def qualified_name(self) -> str:
        if self.namespace:
            return ".".join([*self.namespace, self.name])
        return self.name


@dataclass
class ModuleInfoDecl:
    """`module com.foo { exports …; requires …; }` (ADR 0058)."""

    name: list[str]
    exports: list[list[str]]
    requires: list[list[str]]
    span: Span

    @property
    def qualified_name(self) -> str:
        return ".".join(self.name)


@dataclass
class PackageDecl:
    path: list[str]
    span: Span


@dataclass
class ImportDecl:
    path: list[str]
    name: str
    span: Span
    # ADR 0177: None = whole module; list = selective short names (e.g. {A, B}).
    selected: list[str] | None = None


@dataclass
class EnumUseDecl:
    """`use OpsPhase.*` — bare when-arm variants (ADR 0177)."""

    enum_name: str
    span: Span
