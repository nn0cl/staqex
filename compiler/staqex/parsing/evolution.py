"""Expression grammar entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import (
    EvolveBody,
    EvolveExpr,
    Expr,
    LetBind,
    LitInt,
    Span,
    SuperposeArm,
    SuperposeExpr,
    SuzukiPolicy,
    Var,
)
from ..tokens import TokenKind
from .context import ParseError


def _superpose_expr(self, sp: Span) -> SuperposeExpr:
    """LISS-0320: `superpose (control) { pat -> expr, … }`.

        Structurally mirrors `_when_expr`; produces a distinct
        `SuperposeExpr`/`SuperposeArm` so this is never confused with
        `mix`/`WhenExpr` downstream. Coherent amplitude/phase execution is a
        separate, later slice — this method only builds the AST node.
        """
    self._expect(TokenKind.LPAREN)
    ctrl = self._expression()
    self._expect(TokenKind.RPAREN)
    self._expect(TokenKind.LBRACE)
    arms: list[SuperposeArm] = []
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        if self._match(TokenKind.ELSE):
            self._expect(TokenKind.ARROW)
            body = self._expression()
            self._match(TokenKind.COMMA)
            arms.append(SuperposeArm(pat=None, body=body, is_else=True))
            continue
        pat_tok = self._peek()
        if self._match(TokenKind.INT):
            pat = int(pat_tok.literal)
        elif self._match(TokenKind.FLOAT):
            pat = float(pat_tok.literal)
        elif self._match(TokenKind.TRUE):
            pat = True
        elif self._match(TokenKind.FALSE):
            pat = False
        elif self._match(TokenKind.IDENT):
            pat = pat_tok.lexeme
        else:
            self.diagnostics.append({'code': 'PARSE_ERROR', 'line': pat_tok.line, 'col': pat_tok.col, 'message': f'bad superpose pattern `{pat_tok.lexeme}`'})
            self._advance()
            continue
        self._expect(TokenKind.ARROW)
        body = self._expression()
        self._match(TokenKind.COMMA)
        arms.append(SuperposeArm(pat=pat, body=body, is_else=False))
    self._expect(TokenKind.RBRACE)
    return SuperposeExpr(ctrl=ctrl, arms=arms, span=sp)

def _evolve_expr(self, sp: Span) -> EvolveExpr:
    if self._check(TokenKind.LBRACE):
        return self._evolve_hamiltonian_block(sp)
    if self._match(TokenKind.LPAREN):
        if self._match(TokenKind.RPAREN):
            return self._evolve_explicit_block(sp)
        seeds = [self._expression()]
        while self._match(TokenKind.COMMA):
            seeds.append(self._expression())
        self._expect(TokenKind.RPAREN)
    else:
        seeds = [self._expression()]
    if self._check(TokenKind.UNDER):
        tok = self._peek()
        raise ParseError('evolve … under H for t requires the `{ … }.run()` form (LISS-0414): write `evolve { ' + self._render_seeds_hint(seeds) + " under H for t }.run()` — bare `evolve … under …` with no braces is retired, matching this project's own keyword-migration precedent (no back-compat alias)", tok.line, tok.col, code='EVOLVE_REQUIRES_BLOCK_RUN')
    duration = None
    times = 1
    body: EvolveBody | None = None
    if self._match(TokenKind.TIMES):
        times = self._expression()
        body = self._evolve_body()
        return EvolveExpr(seeds=seeds, times=times, body=body, span=sp, duration=None)
    if self._match(TokenKind.FOR):
        duration = self._expression()
        times = 1
        body = self._evolve_body()
        return EvolveExpr(seeds=seeds, times=times, body=body, span=sp, duration=duration)
    tok = self._peek()
    raise ParseError('evolve expects `times N`, `for duration`, or `{ … under H for t }.run()`', tok.line, tok.col)

def _evolve_explicit_block(self, sp: Span) -> EvolveExpr:
    """Parse explicit transform, optionally with bounded `until`."""
    body, until_predicate, max_steps = self._evolve_bounded_body()
    self._expect(TokenKind.DOT)
    run_tok = self._peek()
    run_name = self._expect_ident_like()
    if run_name != 'run':
        raise ParseError(f'Evolve() must be followed by `.run()`, got `.{run_name}`', run_tok.line, run_tok.col, code='EVOLVE_REQUIRES_BLOCK_RUN')
    self._expect(TokenKind.LPAREN)
    self._expect(TokenKind.RPAREN)
    return EvolveExpr(seeds=[], times=1, body=body, span=sp, explicit_transform=True, until_predicate=until_predicate, max_steps=max_steps)

def _evolve_bounded_body(self) -> tuple[EvolveBody, Expr | None, Expr | None]:
    sp = self._span()
    self._expect(TokenKind.LBRACE)
    lets: list[LetBind] = []
    result = None
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        if self._match(TokenKind.LET):
            lsp = self._span()
            name = self._expect_ident_like()
            self._expect(TokenKind.EQ)
            lets.append(LetBind(name=name, expr=self._expression(), span=lsp))
            continue
        result = self._expression()
        break
    if result is None:
        tok = self._peek()
        raise ParseError('evolve body missing result expression', tok.line, tok.col)
    until_predicate = None
    max_steps = None
    if self._match(TokenKind.UNTIL):
        until_predicate = self._expression()
        if not self._match(TokenKind.MAX):
            tok = self._peek()
            raise ParseError('bounded explicit evolve requires `max N`', tok.line, tok.col, code='EVOLVE_UNTIL_BOUND_ERROR')
        max_steps = self._expression()
    self._expect(TokenKind.RBRACE)
    return (EvolveBody(lets=lets, result=result, span=sp), until_predicate, max_steps)

def _evolve_hamiltonian_block(self, sp: Span) -> EvolveExpr:
    """`evolve { psi under H for t [using Suzuki(...)] [until pred
        [max N]] }.run()` (LISS-0414). Produces the identical `EvolveExpr`
        shape the old bare `evolve psi under H for t` form did -- this is
        a surface-syntax-only change, no new AST/semantics."""
    self._expect(TokenKind.LBRACE)
    if self._match(TokenKind.LPAREN):
        seeds = [self._expression()]
        while self._match(TokenKind.COMMA):
            seeds.append(self._expression())
        self._expect(TokenKind.RPAREN)
    else:
        seeds = [self._expression()]
    self._expect(TokenKind.UNDER)
    hamiltonian = self._expression()
    self._expect(TokenKind.FOR)
    duration = self._expression()
    suzuki = self._suzuki_policy()
    until_predicate = None
    max_steps = None
    until_tok = self._peek()
    if self._match(TokenKind.UNTIL):
        raise ParseError('`until` is only valid in explicit Evolve() transform mode', until_tok.line, until_tok.col, code='EVOLVE_UNTIL_MODE_ERROR')
    self._expect(TokenKind.RBRACE)
    self._expect(TokenKind.DOT)
    run_tok = self._peek()
    run_name = self._expect_ident_like()
    if run_name != 'run':
        raise ParseError(f'evolve {{ … }} must be followed by `.run()`, got `.{run_name}`', run_tok.line, run_tok.col, code='EVOLVE_REQUIRES_BLOCK_RUN')
    self._expect(TokenKind.LPAREN)
    self._expect(TokenKind.RPAREN)
    return EvolveExpr(seeds=seeds, times=1, body=None, span=sp, duration=duration, hamiltonian=hamiltonian, until_predicate=until_predicate, max_steps=max_steps, suzuki=suzuki)

def _render_seeds_hint(self, seeds: list) -> str:
    """Best-effort source-like rendering of already-parsed seed
        expressions, for the LISS-0414 migration error message only --
        not a general pretty-printer."""

    def _one(e) -> str:
        if isinstance(e, Var):
            return e.name
        return '…'
    if len(seeds) == 1:
        return _one(seeds[0])
    return '(' + ', '.join((_one(s) for s in seeds)) + ')'

def _suzuki_policy(self) -> SuzukiPolicy | None:
    if self._peek().lexeme != 'using':
        return None
    sp = self._span()
    self._advance()
    name = self._expect_ident_like()
    if name != 'Suzuki':
        raise ParseError('evolve `using` currently supports only `Suzuki(...)`', sp.line, sp.col)
    self._expect(TokenKind.LPAREN)
    values: dict[str, Expr] = {}
    while not self._check(TokenKind.RPAREN):
        key = self._expect_ident_like()
        self._expect(TokenKind.EQ)
        values[key] = self._expression()
        if not self._match(TokenKind.COMMA):
            break
    self._expect(TokenKind.RPAREN)
    order = values.get('order', LitInt(value=0, span=sp))
    error_mode = None
    error = values.get('error')
    if isinstance(error, Var):
        error_mode = error.name
    return SuzukiPolicy(order=order, steps=values.get('steps'), tolerance=values.get('tolerance'), error_mode=error_mode, span=sp)

def _evolve_body(self) -> EvolveBody:
    sp = self._span()
    self._expect(TokenKind.LBRACE)
    lets: list[LetBind] = []
    result = None
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        if self._match(TokenKind.LET):
            lsp = self._span()
            name = self._expect_ident_like()
            self._expect(TokenKind.EQ)
            expr = self._expression()
            lets.append(LetBind(name=name, expr=expr, span=lsp))
            continue
        result = self._expression()
        break
    if result is None:
        tok = self._peek()
        raise ParseError('evolve body missing result expression', tok.line, tok.col)
    self._expect(TokenKind.RBRACE)
    return EvolveBody(lets=lets, result=result, span=sp)
