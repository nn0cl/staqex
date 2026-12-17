"""Hamiltonian: dimensions."""

from __future__ import annotations
from ..ast_nodes import (
    OpBin,
    OpExpr,
    OpGridQuad,
    OpHop,
    OpIdentity,
    OpIndexed,
    OpLit,
    OpNumber,
    OpPauli,
    OpPow,
    OpQuadrature,
    OpVar,
)
from .matrix import identity
from .hamiltonian_atoms import _builtin_op_atom


def hop_basis_dim(
    op: OpExpr,
    env: dict[str, OpExpr],
    scalars: dict[str, float] | None = None,
) -> int:
    """Minimal site-basis dimension implied by `hop(i,j)` (max index + 1)."""
    scalars = scalars or {}
    hi = -1

    def walk(e: OpExpr) -> None:
        nonlocal hi
        if isinstance(e, OpHop):
            hi = max(hi, e.i, e.j)
        elif isinstance(e, OpBin):
            walk(e.lhs)
            walk(e.rhs)
        elif isinstance(e, OpPow):
            walk(e.base)
        elif isinstance(e, OpVar):
            if e.name in scalars:
                return
            if e.name in env:
                walk(env[e.name])

    walk(op)
    return hi + 1 if hi >= 0 else 0


def op_n_qubits(
    op: OpExpr,
    env: dict[str, OpExpr],
    scalars: dict[str, float] | None = None,
) -> int:
    """Infer space size: >0 qubits, 0 Fock, -1 position grid."""
    if isinstance(op, OpIdentity):
        if op.acting_space is None:
            raise ValueError(
                "IDENTITY_ACTING_SPACE_UNDETERMINED: cannot determine the space "
                "this identity acts on; specify QubitRegister<N>"
            )
        return op.acting_space
    mode = op_space(op, env, scalars)
    if mode == "fock":
        return 0
    if mode == "grid":
        return -1
    # qubit
    scalars = scalars or {}
    sites: list[int] = []
    explicit_spaces: list[int] = []

    def walk(e: OpExpr) -> None:
        if isinstance(e, OpIdentity):
            if e.acting_space is None:
                raise ValueError(
                    "IDENTITY_ACTING_SPACE_UNDETERMINED: cannot determine the "
                    "space this identity acts on; specify QubitRegister<N>"
                )
            explicit_spaces.append(e.acting_space)
        elif isinstance(e, OpPauli):
            if e.site is not None:
                sites.append(e.site)
        elif isinstance(e, OpIndexed):
            if isinstance(e.base, OpPauli) and isinstance(e.index, OpLit):
                sites.append(int(e.index.value))
        elif isinstance(e, OpBin):
            walk(e.lhs)
            walk(e.rhs)
        elif isinstance(e, OpPow):
            walk(e.base)
        elif isinstance(e, OpVar):
            if e.name in scalars:
                return
            if e.name in env:
                walk(env[e.name])
                return
            builtin = _builtin_op_atom(e.name, e.span)
            if builtin is not None:
                walk(builtin)
                return
            raise ValueError(f"unbound Operator / scalar `{e.name}`")

    walk(op)
    if explicit_spaces:
        site_space = max(sites) + 1 if sites else 0
        return max(max(explicit_spaces), site_space)
    if sites:
        return max(sites) + 1
    return 1  # bare X/Y/Z


def op_space(
    op: OpExpr,
    env: dict[str, OpExpr],
    scalars: dict[str, float] | None = None,
) -> str:
    """Return `fock` | `grid` | `qubit` for an Operator polynomial.

    Context rule (ADR 0053):
    - Fock: `N` / `Q` (and `P` with them), or tight-binding `hop(i,j)`
    - Position grid: bare `X` (no site) with `P`, no `Y`/`Z`/`N`/`Q`/sites
    - Qubit: Pauli `X,Y,Z,I` (optional sites)
    """
    scalars = scalars or {}
    uses_n = False
    uses_q = False
    uses_p = False
    uses_bare_x = False
    uses_yz = False
    uses_hop = False
    sites: list[int] = []
    legacy_grid = False

    def walk(e: OpExpr) -> None:
        nonlocal uses_n, uses_q, uses_p, uses_bare_x, uses_yz, uses_hop, legacy_grid
        if isinstance(e, OpPauli):
            if e.site is not None:
                sites.append(e.site)
            elif e.kind == "X":
                uses_bare_x = True
            elif e.kind in {"Y", "Z"}:
                uses_yz = True
        elif isinstance(e, OpIndexed):
            if isinstance(e.base, OpPauli) and isinstance(e.index, OpLit):
                sites.append(int(e.index.value))
                if e.base.kind in {"Y", "Z"}:
                    uses_yz = True
        elif isinstance(e, OpNumber):
            uses_n = True
        elif isinstance(e, OpHop):
            uses_hop = True
        elif isinstance(e, OpQuadrature):
            if e.kind == "Q":
                uses_q = True
            elif e.kind == "P":
                uses_p = True
        elif isinstance(e, OpGridQuad):
            legacy_grid = True
        elif isinstance(e, OpBin):
            walk(e.lhs)
            walk(e.rhs)
        elif isinstance(e, OpPow):
            walk(e.base)
        elif isinstance(e, OpVar):
            if e.name in scalars:
                return
            if e.name in env:
                walk(env[e.name])
                return
            builtin = _builtin_op_atom(e.name, e.span)
            if builtin is not None:
                walk(builtin)
                return
            raise ValueError(f"unbound Operator / scalar `{e.name}`")

    walk(op)
    if legacy_grid:
        return "grid"
    fockish = (
        uses_n
        or uses_q
        or uses_hop
        or (uses_p and not uses_bare_x and not uses_yz and not sites)
    )
    # Position-grid HO: H = ½(P² + X²) — bare X + P, no Y/Z/N/Q/sites
    gridish = (
        uses_bare_x
        and uses_p
        and not uses_yz
        and not uses_n
        and not uses_q
        and not uses_hop
        and not sites
    )
    if (uses_n or uses_q or uses_hop) and (gridish or sites or uses_yz):
        raise ValueError("cannot mix Fock N/Q/hop with grid X/P or site Pauli (MVP)")
    if gridish and (uses_n or uses_q or uses_hop or sites or uses_yz):
        raise ValueError("cannot mix position-grid X/P with Fock or site Pauli (MVP)")
    if fockish and not gridish:
        return "fock"
    if gridish:
        return "grid"
    return "qubit"
