from __future__ import annotations

from ..ast_nodes import (
    Block,
    ClassDecl,
    CompilationUnit,
    EnumDecl,
    FunDecl,
    ImportDecl,
    MainDecl,
    NamespaceDecl,
    PackageDecl,
    ReturnStmt,
    StructDecl,
    TypeRef,
)
from ..tokens import TokenKind
from .context import ParseError

def _flatten_namespaces(decls: list) -> list:
    """Expand `namespace A.B { class C … }` → ClassDecl(namespace=[A,B], name=C)."""
    out: list = []
    for d in decls:
        if isinstance(d, NamespaceDecl):
            for inner in _flatten_namespaces(d.decls):
                if isinstance(inner, (ClassDecl, FunDecl, EnumDecl, StructDecl)):
                    inner.namespace = list(d.path) + list(inner.namespace)
                    out.append(inner)
                else:
                    out.append(inner)
        else:
            out.append(d)
    return out

class ParserUnitMethods:
    def parse(self) -> CompilationUnit:
        start = self._span()
        package = None
        source_version = None
        imports: list[ImportDecl] = []
        decls: list = []
        main: MainDecl | None = None
        profile_main_stmts: list = []

        if self._check(TokenKind.PACKAGE):
            package = self._package()
        elif self.experiment_profile:
            from ..experiment_profile import DEFAULT_EXPERIMENT_PACKAGE

            package = PackageDecl(
                path=list(DEFAULT_EXPERIMENT_PACKAGE),
                span=start,
            )

        if self._at_package_source_version():
            source_version = self._package_source_version()

        while self._check(TokenKind.IMPORT):
            imports.append(self._import())

        while not self._check(TokenKind.EOF):
            if self._check(TokenKind.IDENT) and self._peek().lexeme in {
                "theory",
                "experiment",
                "workflow",
                "execution",
                "report",
                "system",
            }:
                if (
                    self._peek().lexeme in {"theory", "experiment"}
                    and self._looks_like_h1_scope()
                ):
                    decls.append(self._h1_scope_decl())
                else:
                    decls.append(self._scientific_scope_decl())
            elif self._check(TokenKind.IDENT) and self._peek().lexeme == "realize":
                decls.append(self._h1_realize_decl())
            elif self._check(TokenKind.IDENT) and self._peek().lexeme == "discretization":
                decls.append(self._discretization_decl())
            elif self._check(TokenKind.IDENT) and self._peek().lexeme == "use":
                decls.append(self._use_decl())
            elif self._check(TokenKind.NAMESPACE):
                decls.append(self._namespace_decl())
            elif self._check(TokenKind.ENUM) or (
                self._is_visibility_start() and self._peek_after_visibility() == TokenKind.ENUM
            ):
                vis = self._parse_visibility()
                ed = self._enum_decl()
                ed.visibility = vis  # type: ignore[assignment]
                decls.append(ed)
            elif self._check(TokenKind.STRUCT) or (
                self._is_visibility_start()
                and self._peek_after_visibility() == TokenKind.STRUCT
            ):
                vis = self._parse_visibility()
                sd = self._struct_decl()
                sd.visibility = vis  # type: ignore[assignment]
                decls.append(sd)
            elif (
                self._check(TokenKind.PUBLIC)

                or self._check(TokenKind.PRIVATE)
                or self._check(TokenKind.FUN)
            ):
                nxt = self._peek_after_visibility()
                if nxt == TokenKind.CLASS:
                    vis = self._parse_visibility()
                    cd = self._class_decl()
                    cd.visibility = vis  # type: ignore[assignment]
                    decls.append(cd)
                elif nxt == TokenKind.ENUM:
                    vis = self._parse_visibility()
                    ed = self._enum_decl()
                    ed.visibility = vis  # type: ignore[assignment]
                    decls.append(ed)
                elif nxt == TokenKind.STRUCT:
                    vis = self._parse_visibility()
                    sd = self._struct_decl()
                    sd.visibility = vis  # type: ignore[assignment]
                    decls.append(sd)
                else:
                    fun = self._fun_decl()
                    if fun.name == "main":
                        if fun.return_type is None:
                            self.diagnostics.append(
                                {
                                    "code": "MISSING_RETURN_TYPE",
                                    "line": fun.span.line,
                                    "col": fun.span.col,
                                    "message": "`main` must declare `-> Unit`",
                                }
                            )
                        elif fun.return_type.name != "Unit":
                            self.diagnostics.append(
                                {
                                    "code": "MAIN_RETURN_TYPE_ERROR",
                                    "line": fun.span.line,
                                    "col": fun.span.col,
                                    "message": "`main` must return `Unit`",
                                }
                            )
                        if any(isinstance(stmt, ReturnStmt) for stmt in fun.body.stmts):
                            self.diagnostics.append(
                                {
                                    "code": "MAIN_RETURN_ERROR",
                                    "line": fun.span.line,
                                    "col": fun.span.col,
                                    "message": (
                                        "`main` must terminate with terminal `measure`; "
                                        "it cannot return a value"
                                    ),
                                }
                            )
                        elif fun.body.result is not None:
                            self.diagnostics.append(
                                {
                                    "code": "MAIN_RESULT_ERROR",
                                    "line": fun.span.line,
                                    "col": fun.span.col,
                                    "message": (
                                        "`main` must terminate with terminal `measure`; "
                                        "it cannot return a final expression"
                                    ),
                                }
                            )
                        if main is not None:
                            self.diagnostics.append(
                                {
                                    "code": "PARSE_ERROR",
                                    "line": fun.span.line,
                                    "col": fun.span.col,
                                    "message": "duplicate `main` entry point",
                                }
                            )
                        main = MainDecl(
                            params=fun.params,
                            body=fun.body,
                            span=fun.span,
                            return_type=fun.return_type,
                        )
                    else:
                        decls.append(fun)
            elif self._check(TokenKind.CLASS) or (
                self._is_visibility_start()
                and self._peek_after_visibility() == TokenKind.CLASS
            ):
                vis = self._parse_visibility()
                cd = self._class_decl()
                cd.visibility = vis  # type: ignore[assignment]
                decls.append(cd)
            elif self._check(TokenKind.INTERFACE):
                decls.append(self._interface_decl())
            elif self._check(TokenKind.IMPL):
                decls.append(self._impl_decl())
            elif self._is_toplevel_executable_start():
                if self.experiment_profile:
                    # ADR 0176: bare top-level statements desugar into synthetic main.
                    try:
                        profile_main_stmts.append(self._stmt())
                    except ParseError as e:
                        self.diagnostics.append(
                            {
                                "code": "PARSE_ERROR",
                                "line": e.line,
                                "col": e.col,
                                "message": e.message,
                            }
                        )
                        self._skip_until_toplevel_resync()
                else:
                    tok = self._peek()
                    self.diagnostics.append(
                        {
                            "code": "TOPLEVEL_EXECUTION_ERROR",
                            "line": tok.line,
                            "col": tok.col,
                            "message": (
                                "executable statements are forbidden at top level; "
                                "place them inside `pub fn main() -> Unit { … }` "
                                "or declare `// staqex-profile: experiment`"
                            ),
                        }
                    )
                    self._skip_until_toplevel_resync()
            elif self._check(TokenKind.FORBIDDEN) or self._check(TokenKind.RETIRED):
                self._advance()
            elif self._check(TokenKind.ERROR):
                self._advance()
            else:
                tok = self._peek()
                if tok.kind == TokenKind.EOF:
                    break
                self.diagnostics.append(
                    {
                        "code": "PARSE_ERROR",
                        "line": tok.line,
                        "col": tok.col,
                        "message": f"unexpected token `{tok.lexeme}` at top level",
                    }
                )
                self._advance()

        if profile_main_stmts:
            if main is not None:
                self.diagnostics.append(
                    {
                        "code": "PARSE_ERROR",
                        "line": profile_main_stmts[0].span.line,
                        "col": profile_main_stmts[0].span.col,
                        "message": (
                            "experiment profile: cannot mix bare top-level "
                            "statements with an explicit `main`"
                        ),
                    }
                )
            else:
                body_span = profile_main_stmts[0].span
                main = MainDecl(
                    params=[],
                    body=Block(
                        stmts=profile_main_stmts,
                        span=body_span,
                        result=None,
                    ),
                    span=body_span,
                    return_type=TypeRef(name="Unit", args=[]),
                )

        self._check_scientific_scope_graph(decls)
        if main is not None:
            self._check_scientific_bind_collisions(main.body.stmts)
        decls = _flatten_namespaces(decls)
        return CompilationUnit(
            package=package,
            imports=imports,
            decls=decls,
            main=main,
            span=start,
            source_version=source_version,
        )
