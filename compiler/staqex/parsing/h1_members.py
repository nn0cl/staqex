from __future__ import annotations
from ..ast_nodes import H1BasisDecl, H1CoherentControl, H1CoordinateDecl, H1DynamicControl, H1Evolve, H1Measure, H1Mixture, H1Observable, H1OperatorDecl, H1ParameterDecl, H1Prepare, H1Superposition, H1TraceOut, H1Uncompute, Span, TypeRef
from ..tokens import Token, TokenKind


def _parse_h1_theory_members(self, body: list[Token]) -> tuple[list[H1ParameterDecl], list[H1OperatorDecl], H1BasisDecl | None, H1CoordinateDecl | None]:
    parameters: list[H1ParameterDecl] = []
    operators: list[H1OperatorDecl] = []
    basis: H1BasisDecl | None = None
    coordinate: H1CoordinateDecl | None = None
    index = 0
    while index < len(body):
        token = body[index]
        if token.lexeme == 'parameter' and index + 3 < len(body):
            parameters.append(H1ParameterDecl(name=body[index + 1].lexeme, ty=TypeRef(name=body[index + 3].lexeme, args=[]), span=Span(line=token.line, col=token.col)))
            index += 4
            continue
        if token.lexeme == 'operator' and index + 1 < len(body):
            operator_name = body[index + 1]
            cursor = index + 2
            operator_params: list[str] = []
            if cursor < len(body) and body[cursor].kind == TokenKind.LPAREN:
                cursor += 1
                while cursor < len(body) and body[cursor].kind != TokenKind.RPAREN:
                    if body[cursor].kind == TokenKind.IDENT:
                        operator_params.append(body[cursor].lexeme)
                    cursor += 1
                cursor += 1
            while cursor < len(body) and body[cursor].kind != TokenKind.EQ:
                cursor += 1
            if cursor < len(body):
                cursor += 1
            expression: list[str] = []
            expression_tokens: list[Token] = []
            while cursor < len(body) and body[cursor].lexeme not in self._H1_THEORY_MEMBER_KEYWORDS:
                expression.append(body[cursor].lexeme)
                expression_tokens.append(body[cursor])
                cursor += 1
            parsed_expression = self._parse_h1_operator_expression(expression_tokens)
            parameter_types = {parameter.name: parameter.ty.name for parameter in parameters}
            operators.append(H1OperatorDecl(name=operator_name.lexeme, parameters=operator_params, source_tokens=tuple(expression), span=Span(line=token.line, col=token.col), expression=parsed_expression, dimension=parameter_types[operator_params[0]] if operator_params and operator_params[0] in parameter_types else None, parameter_types=parameter_types))
            index = cursor
            continue
        if token.lexeme == 'basis' and index + 2 < len(body) and (body[index + 2].kind == TokenKind.EQ):
            name = body[index + 1].lexeme
            cursor = index + 3
            expression_tokens: list[Token] = []
            while cursor < len(body) and body[cursor].lexeme not in self._H1_THEORY_MEMBER_KEYWORDS:
                expression_tokens.append(body[cursor])
                cursor += 1
            basis = H1BasisDecl(name=name, expression=self._parse_h1_operator_expression(expression_tokens), source_tokens=tuple((tok.lexeme for tok in expression_tokens)), span=Span(line=token.line, col=token.col))
            index = cursor
            continue
        if token.lexeme == 'coordinate' and index + 3 < len(body):
            name = body[index + 1].lexeme
            kind_name = body[index + 3].lexeme
            cursor = index + 4
            size: int | None = None
            if cursor < len(body) and body[cursor].kind == TokenKind.LT:
                cursor += 1
                if cursor < len(body) and body[cursor].kind == TokenKind.INT:
                    try:
                        size = int(body[cursor].lexeme)
                    except ValueError:
                        size = None
                    cursor += 1
                while cursor < len(body) and body[cursor].kind != TokenKind.GT:
                    cursor += 1
                if cursor < len(body):
                    cursor += 1
            coordinate = H1CoordinateDecl(name=name, kind=kind_name, size=size, span=Span(line=token.line, col=token.col))
            index = cursor
            continue
        index += 1
    return (parameters, operators, basis, coordinate)


def _parse_h1_experiment_body(self, body: list[Token]) -> list[object]:
    """Preserve one reviewed H1 operation per source line."""
    lines: list[list[Token]] = []
    for token in body:
        if not lines or lines[-1][0].line != token.line:
            lines.append([])
        lines[-1].append(token)
    statements: list[object] = []
    for line in lines:
        if not line:
            continue
        lexemes = tuple((token.lexeme for token in line))
        first = line[0]
        span = Span(line=first.line, col=first.col)
        if first.lexeme == 'dynamic' or 'dynamic' in lexemes:
            statements.append(H1DynamicControl(source_tokens=lexemes, span=span))
        elif 'Mix' in lexemes:
            statements.append(H1Mixture(source_tokens=lexemes, span=span))
        elif 'Superpose' in lexemes:
            statements.append(H1Superposition(source_tokens=lexemes, span=span))
        elif 'capply' in lexemes:
            statements.append(H1CoherentControl(source_tokens=lexemes, span=span))
        elif first.lexeme == 'State' or 'prepare' in lexemes:
            state_name = line[1].lexeme if first.lexeme == 'State' and len(line) > 1 else None
            bound_to: tuple[str, str] | None = None
            if 'over' in lexemes:
                over_index = lexemes.index('over')
                if over_index + 3 < len(lexemes) and line[over_index + 2].kind == TokenKind.DOT:
                    bound_to = (lexemes[over_index + 1], lexemes[over_index + 3])
            statements.append(H1Prepare(source_tokens=lexemes, span=span, state_name=state_name, bound_to=bound_to))
        elif 'Evolve' in lexemes:
            state_name = first.lexeme if first.kind == TokenKind.IDENT else None
            theory_name = None
            if 'under' in lexemes:
                under_index = lexemes.index('under')
                if under_index + 1 < len(lexemes):
                    theory_name = lexemes[under_index + 1]
            statements.append(H1Evolve(source_tokens=lexemes, span=span, state_name=state_name, theory_name=theory_name))
        elif 'uncompute' in lexemes:
            statements.append(H1Uncompute(source_tokens=lexemes, span=span))
        elif 'tracing_out' in lexemes:
            statements.append(H1TraceOut(source_tokens=lexemes, span=span))
        elif first.lexeme == 'observable':
            statements.append(H1Observable(source_tokens=lexemes, span=span))
        elif first.lexeme == 'Measure':
            statements.append(H1Measure(source_tokens=lexemes, span=span))
    return statements
