from __future__ import annotations
from ..ast_nodes import Call, Expr, Hole, MeasureExpr, Pipe, TupleExpr, Var
from ..dimensions import DIMLESS
from .context import Ty


def _infer_pipe(self, expr: Pipe) -> Ty:
    """Type-check one left-to-right pipeline application."""
    lhs_ty = self._infer(expr.lhs)
    rhs = expr.rhs
    if isinstance(rhs, MeasureExpr):
        self.diagnostics.append({'code': 'PIPE_EFFECT_ERROR', 'line': rhs.span.line, 'col': rhs.span.col, 'message': 'a pipeline stage cannot perform terminal `measure`'})
        self._infer(rhs)
        return lhs_ty
    if isinstance(rhs, Var):
        rhs_ty = self.env.get(rhs.name)
        if rhs_ty is not None and rhs_ty.kind == 'Operator':
            self.diagnostics.append({'code': 'PIPE_CALLABLE_ERROR', 'line': rhs.span.line, 'col': rhs.span.col, 'message': f'operator `{rhs.name}` is not a callable pipeline stage'})
            return lhs_ty
        if rhs_ty is not None and rhs_ty.kind == 'Partial':
            if '#' not in rhs_ty.payload:
                self.diagnostics.append({'code': 'FUNCTION_ARITY_ERROR', 'line': rhs.span.line, 'col': rhs.span.col, 'message': 'pipeline Partial payload is malformed'})
                return lhs_ty
            fun_name, holes_s = rhs_ty.payload.rsplit('#', 1)
            try:
                need = int(holes_s)
            except ValueError:
                need = -1
            if need < 1:
                self.diagnostics.append({'code': 'FUNCTION_ARITY_ERROR', 'line': rhs.span.line, 'col': rhs.span.col, 'message': 'pipeline bare Partial requires at least one remaining hole'})
                return lhs_ty
            if isinstance(expr.lhs, TupleExpr):
                n = len(expr.lhs.items)
                if n != need:
                    self.diagnostics.append({'code': 'FUNCTION_ARITY_ERROR', 'line': rhs.span.line, 'col': rhs.span.col, 'message': f'pipeline tuple arity {n} does not match Partial remaining holes {need}'})
                    return lhs_ty
                for it in expr.lhs.items:
                    self._infer(it)
                return Ty('State', 'Any', DIMLESS)
            if need == 1:
                return Ty('State', lhs_ty.payload, lhs_ty.dim)
            return Ty('Partial', f'{fun_name}#{need - 1}', DIMLESS)
        synthetic = Call(callee=rhs, args=[expr.lhs], span=expr.span)
        if self._call_effects(synthetic):
            self.diagnostics.append({'code': 'PIPE_EFFECT_ERROR', 'line': rhs.span.line, 'col': rhs.span.col, 'message': 'effectful functions cannot be pipeline stages'})
        return self._infer_call(synthetic)
    if isinstance(rhs, Call):
        if self._call_effects(rhs):
            self.diagnostics.append({'code': 'PIPE_EFFECT_ERROR', 'line': rhs.span.line, 'col': rhs.span.col, 'message': 'effectful functions cannot be pipeline stages'})
        return self._infer_call(self._piped_call(expr.lhs, rhs))
    self._pipe_error(rhs, 'pipeline right-hand side must be a function call or unary fn name')
    return lhs_ty


@staticmethod
def _piped_call(lhs: Expr, call: Call) -> Call:
    hole_idxs = [i for i, a in enumerate(call.args) if isinstance(a, Hole)]
    if hole_idxs and isinstance(lhs, TupleExpr) and (len(lhs.items) == len(hole_idxs)):
        it = iter(lhs.items)
        args = [next(it) if isinstance(a, Hole) else a for a in call.args]
        return Call(callee=call.callee, args=args, span=call.span)
    if any((isinstance(a, Hole) for a in call.args)):
        args: list[Expr] = []
        filled = False
        for a in call.args:
            if not filled and isinstance(a, Hole):
                args.append(lhs)
                filled = True
            else:
                args.append(a)
        return Call(callee=call.callee, args=args, span=call.span)
    return Call(callee=call.callee, args=[lhs, *call.args], span=call.span)


def _pipe_error(self, expr: Expr, message: str) -> None:
    self.diagnostics.append({'code': 'PIPE_CALLABLE_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': message})
