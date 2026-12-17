"""Top-level grammar entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import ClassDecl, EnumDecl, FieldDecl, FunDecl, ImplDecl, ImportDecl, InterfaceDecl, ModuleInfoDecl, NamespaceDecl, PackageDecl, Param, StateBind, StructDecl, TypeRef
from ..tokens import TokenKind
from .context import ParseError

from typing import Any

from .context import ParserContext


from .module_headers import (
    _package as _package,
    _import as _import,
    _dotted_path as _dotted_path,
    _dotted_path_import as _dotted_path_import,
    parse_module_info as parse_module_info,
)


def parse_declaration(
    context: ParserContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate declaration parsing without duplicating parser state."""
    return context._legacy_parse_declaration(*args, **kwargs)


def _is_toplevel_executable_start(self) -> bool:
    bare_infer = self._check(TokenKind.IDENT) and self._peek_at_kind(1) == TokenKind.EQ
    multi_infer = self._check(TokenKind.IDENT) and self._peek_at_kind(1) == TokenKind.COMMA
    return bare_infer or multi_infer or self._check(TokenKind.STATE) or self._check(TokenKind.MEASURE) or self._check(TokenKind.SNAPSHOT) or self._check(TokenKind.LET) or self._check(TokenKind.LPAREN) or self._is_type_first_start() or self._check(TokenKind.EVOLVE) or self._check(TokenKind.WHEN) or self._check(TokenKind.SUPERPOSE) or self._check(TokenKind.COIN) or self._check(TokenKind.DIRAC) or self._check(TokenKind.VACUUM) or self._check(TokenKind.INSPECT) or self._check(TokenKind.FOREACH)

def _is_visibility_start(self) -> bool:
    return self._check(TokenKind.PUBLIC) or self._check(TokenKind.PRIVATE)

def _peek_after_visibility(self) -> TokenKind | None:
    """Look at token after an optional visibility keyword (`pub`/`private`)."""
    j = self.i
    if self.tokens[j].kind in {TokenKind.PUBLIC, TokenKind.PRIVATE}:
        j += 1
    if j < len(self.tokens):
        return self.tokens[j].kind
    return None

def _parse_visibility(self) -> str:
    """ADR 0058: `pub` | `private` | (default → module-private)."""
    if self._match(TokenKind.PUBLIC):
        return 'public'
    if self._match(TokenKind.PRIVATE):
        return 'private'
    return 'module'

@staticmethod
def _apply_underscore_privacy(name: str, vis: str) -> str:
    """Leading `_` ⇒ class/file private (noise-free encapsulation)."""
    if name.startswith('_') and (not name.startswith('__')):
        return 'private'
    return vis

def _fun_decl(self) -> FunDecl:
    sp = self._span()
    vis = self._parse_visibility()
    self._expect(TokenKind.FUN)
    name = self._expect_ident_like()
    vis = self._apply_underscore_privacy(name, vis)
    generic_bounds = self._generic_bounds()
    self._expect(TokenKind.LPAREN)
    params: list[Param] = []
    if not self._check(TokenKind.RPAREN):
        params.append(self._param())
        while self._match(TokenKind.COMMA):
            params.append(self._param())
    self._expect(TokenKind.RPAREN)
    return_type = None
    if self._match(TokenKind.ARROW):
        return_type = self._type_ref()
    effects = self._effects_clause()
    operator_return = return_type is not None and return_type.name == 'Operator'
    body = self._block(operator_return=operator_return)
    if name not in {'init', 'main'} and return_type is None:
        self.diagnostics.append({'code': 'MISSING_RETURN_TYPE', 'line': sp.line, 'col': sp.col, 'message': f'`{name}` must declare an explicit return type'})
    return FunDecl(name=name, params=params, body=body, span=sp, return_type=return_type, visibility=vis, effects=tuple(effects), generic_bounds=tuple(generic_bounds))

def _expect_effect_name(self) -> str:
    tok = self._peek()
    if tok.kind == TokenKind.IDENT or tok.lexeme in self._EFFECT_KEYWORD_LEXEMES:
        self._advance()
        return tok.lexeme
    raise ParseError(f'expected effect name, got `{tok.lexeme}`', tok.line, tok.col)

def _effects_clause(self) -> list[str]:
    """Parse the optional fixed effect annotation after a return type."""
    if self._peek().lexeme != 'effects':
        return []
    self._advance()
    self._expect(TokenKind.LBRACE)
    effects: list[str] = []
    if not self._check(TokenKind.RBRACE):
        effects.append(self._expect_effect_name())
        while self._match(TokenKind.COMMA):
            effects.append(self._expect_effect_name())
    self._expect(TokenKind.RBRACE)
    return effects


def _namespace_decl(self) -> NamespaceDecl:
    """`namespace Topology` / `namespace Physics.Parameters { … }` (ADR 0055)."""
    sp = self._span()
    self._expect(TokenKind.NAMESPACE)
    path = [self._expect_ident_like()]
    while self._match(TokenKind.DOT):
        path.append(self._expect_ident_like())
    decls: list = []
    self._expect(TokenKind.LBRACE)
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        if self._check(TokenKind.NAMESPACE):
            decls.append(self._namespace_decl())
        elif self._check(TokenKind.ENUM) or (self._is_visibility_start() and self._peek_after_visibility() == TokenKind.ENUM):
            vis = self._parse_visibility()
            ed = self._enum_decl()
            ed.visibility = vis
            decls.append(ed)
        elif self._check(TokenKind.STRUCT) or (self._is_visibility_start() and self._peek_after_visibility() == TokenKind.STRUCT):
            vis = self._parse_visibility()
            sd = self._struct_decl()
            sd.visibility = vis
            decls.append(sd)
        elif self._check(TokenKind.PUBLIC) or self._check(TokenKind.PRIVATE) or self._check(TokenKind.FUN):
            nxt = self._peek_after_visibility()
            if nxt == TokenKind.CLASS or (self._is_visibility_start() and self._peek_after_visibility() == TokenKind.CLASS):
                vis = self._parse_visibility()
                cd = self._class_decl()
                cd.visibility = vis
                decls.append(cd)
            else:
                decls.append(self._fun_decl())
        elif self._check(TokenKind.CLASS) or (self._is_visibility_start() and self._peek_after_visibility() == TokenKind.CLASS):
            vis = self._parse_visibility()
            cd = self._class_decl()
            cd.visibility = vis
            decls.append(cd)
        elif self._check(TokenKind.INTERFACE):
            decls.append(self._interface_decl())
        elif self._check(TokenKind.FORBIDDEN) or self._check(TokenKind.RETIRED):
            self._advance()
        elif self._check(TokenKind.ERROR):
            self._advance()
        else:
            tok = self._peek()
            self.diagnostics.append({'code': 'PARSE_ERROR', 'line': tok.line, 'col': tok.col, 'message': f'unexpected `{tok.lexeme}` inside namespace `{'.'.join(path)}`'})
            self._advance()
    self._expect(TokenKind.RBRACE)
    return NamespaceDecl(path=path, decls=decls, span=sp)

def _enum_decl(self) -> EnumDecl:
    sp = self._span()
    self._expect(TokenKind.ENUM)
    name = self._expect_ident_like()
    variants: list[str] = []
    self._expect(TokenKind.LBRACE)
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        variants.append(self._expect_ident_like())
        self._match(TokenKind.COMMA)
    self._expect(TokenKind.RBRACE)
    if not variants:
        self.diagnostics.append({'code': 'PARSE_ERROR', 'line': sp.line, 'col': sp.col, 'message': f'enum `{name}` must declare at least one variant'})
    return EnumDecl(name=name, variants=variants, span=sp)

def _struct_decl(self) -> StructDecl:
    sp = self._span()
    self._expect(TokenKind.STRUCT)
    name = self._expect_ident_like()
    fields: list[FieldDecl] = []
    self._expect(TokenKind.LBRACE)
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        fields.append(self._field_decl(default_mutable=False))
        self._match(TokenKind.COMMA)
    self._expect(TokenKind.RBRACE)
    for f in fields:
        f.mutable = False
    return StructDecl(name=name, fields=fields, span=sp)

def _field_decl(self, *, default_mutable: bool) -> FieldDecl:
    """`[vis] val|var name: Type [= e]`."""
    sp = self._span()
    vis = self._parse_visibility()
    mutable = default_mutable
    if self._match(TokenKind.VAR):
        mutable = True
    elif self._match(TokenKind.VAL):
        mutable = False
    name = self._expect_ident_like()
    vis = self._apply_underscore_privacy(name, vis)
    self._expect(TokenKind.COLON)
    ty = self._type_ref()
    default = None
    if self._match(TokenKind.EQ):
        default = self._expression()
    return FieldDecl(name=name, ty=ty, mutable=mutable, default=default, span=sp, visibility=vis)

def _class_decl(self) -> ClassDecl:
    sp = self._span()
    self._expect(TokenKind.CLASS)
    name = self._expect_ident_like()
    ifaces: list[str] = []
    if self._match(TokenKind.COLON):
        ifaces.append(self._expect_ident_like())
        while self._match(TokenKind.COMMA):
            ifaces.append(self._expect_ident_like())
    fields: list[StateBind] = []
    members: list[FieldDecl] = []
    methods: list[FunDecl] = []
    if self._match(TokenKind.LBRACE):
        while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
            if self._check(TokenKind.FORBIDDEN) or self._check(TokenKind.RETIRED):
                self._advance()
                continue
            if self._check(TokenKind.PUBLIC) or self._check(TokenKind.PRIVATE) or self._check(TokenKind.FUN):
                nxt = self._peek_after_visibility()
                if nxt == TokenKind.FUN or self._check(TokenKind.FUN):
                    methods.append(self._fun_decl())
                    continue
                if nxt in {TokenKind.VAL, TokenKind.VAR}:
                    members.append(self._field_decl(default_mutable=False))
                    continue
            if self._check(TokenKind.VAL) or self._check(TokenKind.VAR):
                members.append(self._field_decl(default_mutable=False))
                continue
            if self._is_type_first_start():
                fields.append(self._type_first_bind())
            else:
                tok = self._peek()
                self.diagnostics.append({'code': 'PARSE_ERROR', 'line': tok.line, 'col': tok.col, 'message': f'class `{name}` expects Type-First / val/var field or `fn` method; got `{tok.lexeme}`'})
                self._advance()
        self._expect(TokenKind.RBRACE)
    return ClassDecl(name=name, ifaces=ifaces, span=sp, fields=fields, members=members, methods=methods)

def _interface_decl(self) -> InterfaceDecl:
    sp = self._span()
    self._expect(TokenKind.INTERFACE)
    name = self._expect_ident_like()
    type_params: list[str] = []
    if self._match(TokenKind.LT):
        type_params.append(self._expect_ident_like())
        while self._match(TokenKind.COMMA):
            type_params.append(self._expect_ident_like())
        self._expect(TokenKind.GT)
    if self._match(TokenKind.LBRACE):
        depth = 1
        while depth > 0 and (not self._check(TokenKind.EOF)):
            if self._check(TokenKind.LBRACE):
                depth += 1
            elif self._check(TokenKind.RBRACE):
                depth -= 1
            self._advance()
    return InterfaceDecl(name=name, span=sp, type_params=tuple(type_params))

def _impl_decl(self) -> ImplDecl:
    sp = self._span()
    self._expect(TokenKind.IMPL)
    interface = self._type_ref()
    self._expect(TokenKind.FOR)
    target = self._type_ref()
    self._expect(TokenKind.LBRACE)
    methods: list[FunDecl] = []
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        methods.append(self._fun_decl())
    self._expect(TokenKind.RBRACE)
    return ImplDecl(interface=interface, target=target, methods=methods, span=sp)
