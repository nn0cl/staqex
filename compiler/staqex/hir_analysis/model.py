"""Hir analysis model."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Mapping
from ..ast_nodes import Call, Inspect, Measure
from ..typecheck import Ty
from ..runtime.uncompute import LINEAR_UNCOMPUTE_AMPLITUDE_TOL


_KERNEL_PHASE = "kernel"


# LISS-0114 Slice B / R1: authoritative linear consume kinds.
# Gate / apply / hadamard rebinds are not listed here — Call moves are
# governed by ADR 0168 (result-type driven), not by this kind set.
LINEAR_CONSUME_KINDS = frozenset({
    "Measure",
    "static_uncompute_zero_reset",
})


# LISS-0114 Slice C / R2: alias policy (Adjudicator-locked 2026-07-29).
# "strict" → ``State alias = q`` is LINEAR_DUPLICATE_USE (no silent rename).
LINEAR_ALIAS_POLICY = "strict"


# LISS-0114 Slice D / R4: linear carriers at module-symbol + Type-First heads.
# DensityState is stored as Ty(kind="Object", payload="DensityState").
LINEAR_CARRIER_KINDS = frozenset({"State", "DensityState"})


# LINEAR_UNCOMPUTE_AMPLITUDE_TOL imported from runtime.uncompute (Slice F).

_KNOWN_PHASES = frozenset({
    "theory", "experiment", "workflow", "execution", "report",
    "system", _KERNEL_PHASE,
})


_KNOWN_EFFECTS = frozenset({"Measure", "Snapshot", "Inspect", "Host", "Uncompute"})


_LINEAR_DUPLICATE_USE = "LINEAR_DUPLICATE_USE"


_LINEAR_IMPLICIT_DISCARD = "LINEAR_IMPLICIT_DISCARD"


_UNCOMPUTE_WITNESS_MISSING = "UNCOMPUTE_WITNESS_MISSING"


@dataclass(frozen=True, slots=True)
class HirSpan:
    """Decl-level source location."""

    line: int
    col: int


@dataclass(frozen=True, slots=True)
class HirDecl:
    """Top-level declaration with resolved scientific phase, effects, and span."""

    name: str
    phase: str
    effects: frozenset[str] = field(default_factory=frozenset)
    span: HirSpan | None = None


@dataclass(frozen=True, slots=True)
class HirModule:
    """Immutable HIR module snapshot (symbols + typed expression map)."""

    symbols: Mapping[str, Ty]
    typed: Mapping[int, Ty]
    declarations: Mapping[str, HirDecl]
    linear_diagnostics: tuple[dict, ...] = ()
