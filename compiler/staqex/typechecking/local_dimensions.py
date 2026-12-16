from __future__ import annotations
from ..ast_nodes import BraLit, Expr, KetLit, TypeRef
from .context import Ty


def _local_dimension_type_error(self, line: int, col: int, message: str) -> None:
    self.diagnostics.append({'code': 'LOCAL_DIMENSION_TYPE_ERROR', 'line': line, 'col': col, 'message': message})


def _unsupported_local_dimension_error(self, line: int, col: int, message: str) -> None:
    self.diagnostics.append({'code': 'UNSUPPORTED_LOCAL_DIMENSION', 'line': line, 'col': col, 'message': message})


@staticmethod
def _ty_is_mvp_d3_state(ty: Ty) -> bool:
    """LISS-0112 Slice A: single-site D=3 carriers eligible for measure SV."""
    if ty.kind != 'State':
        return False
    payload = ty.payload
    return payload == 'Qutrit' or payload == 'Qudit<3>'


@staticmethod
def _ty_is_deferred_qudit_state(ty: Ty) -> bool:
    """Single-site qudit State still blocked from Kernel SV (except MVP D=3)."""
    if ty.kind != 'State':
        return False
    payload = ty.payload
    if payload == 'Qutrit' or payload == 'Qudit<3>':
        return False
    return payload == 'Qudit' or payload.startswith('Qudit')


@staticmethod
def _ty_is_deferred_qudit_operator(ty: Ty) -> bool:
    if ty.kind != 'Operator':
        return False
    payload = ty.payload
    return payload.startswith('LocalRegister<') or payload.startswith('LocalSite<')


def _check_unsupported_qudit_runtime_ty(self, ty: Ty, line: int, col: int, *, allow_mvp_d3: bool=False) -> None:
    """Fail closed on qudit SV entry points (LISS-0074 D / LISS-0112 A–B)."""
    if allow_mvp_d3 and self._ty_is_mvp_d3_state(ty):
        return
    if not (self._ty_is_deferred_qudit_state(ty) or self._ty_is_deferred_qudit_operator(ty) or (not allow_mvp_d3 and self._ty_is_mvp_d3_state(ty))):
        return
    self._unsupported_local_dimension_error(line, col, 'qudit / qutrit carriers are not supported by the shipping Kernel runtime (deferred; no silent qubit embedding)')


@staticmethod
def _positive_type_level_int(ref: TypeRef) -> int | None:
    try:
        value = int(ref.name)
    except ValueError:
        return None
    return value if value > 0 else None


def _validate_local_dimension_surface(self, ref: TypeRef, line: int, col: int) -> None:
    """LISS-0074 Slice A: nominal qutrit/qudit shapes (not Int aliases)."""
    name = ref.name
    if name == 'Qudit':
        if len(ref.args) != 1:
            self._local_dimension_type_error(line, col, '`Qudit<D>` requires exactly one positive integer type-level dimension')
            return
        if self._positive_type_level_int(ref.args[0]) is None:
            self._local_dimension_type_error(line, col, '`Qudit<D>` requires a positive integer type-level dimension `D`')
        return
    if name == 'Qutrit':
        if ref.args:
            self._local_dimension_type_error(line, col, '`Qutrit` takes no type arguments (use `Qudit<D>` for D ≠ 3)')
        return
    if name == 'QutritRegister':
        if len(ref.args) != 1 or self._positive_type_level_int(ref.args[0]) is None:
            self._local_dimension_type_error(line, col, '`QutritRegister<N>` requires a positive integer type-level shape')
        return
    if name == 'QuditRegister':
        if len(ref.args) != 2:
            self._local_dimension_type_error(line, col, '`QuditRegister<D, N>` requires type-level dimension `D` and length `N`')
            return
        if self._positive_type_level_int(ref.args[0]) is None:
            self._local_dimension_type_error(line, col, '`QuditRegister<D, N>` requires a positive integer local dimension `D`')
        if self._positive_type_level_int(ref.args[1]) is None:
            self._local_dimension_type_error(line, col, '`QuditRegister<D, N>` requires a positive integer type-level length `N`')
        return
    if name == 'State':
        for arg in ref.args:
            self._validate_local_dimension_surface(arg, line, col)
        return
    if name == 'Operator':
        for arg in ref.args:
            self._validate_local_dimension_surface(arg, line, col)
        return
    for arg in ref.args:
        self._validate_local_dimension_surface(arg, line, col)


def _local_dim_of_state_carrier(self, ref: TypeRef) -> int | None:
    """Return D for `State<Qubit|Qutrit|Qudit<D>>`, else None."""
    if ref.name != 'State' or not ref.args:
        return None
    inner = ref.args[0]
    if inner.name == 'Qubit' and (not inner.args):
        return 2
    if inner.name == 'Qutrit' and (not inner.args):
        return 3
    if inner.name == 'Qudit' and len(inner.args) == 1:
        return self._positive_type_level_int(inner.args[0])
    return None


def _check_ket_bra_local_dimension(self, ty_ref: TypeRef, expr: Expr, line: int, col: int) -> None:
    """LISS-0074 Slice B: numeric ket/bra labels must satisfy 0 ≤ k < D."""
    if not isinstance(expr, (KetLit, BraLit)):
        return
    dim = self._local_dim_of_state_carrier(ty_ref)
    if dim is None:
        return
    try:
        label_index = int(expr.label)
    except ValueError:
        return
    if 0 <= label_index < dim:
        return
    kind = 'ket' if isinstance(expr, KetLit) else 'bra'
    self._local_dimension_type_error(line, col, f'{kind} label `{expr.label}` is outside local dimension {dim} (require 0 ≤ k < {dim})')
