from __future__ import annotations

from ..ast_nodes import Block, DynamicQpuStmt, MatchStmt, ResetStmt, ForEachStmt, Measure, ReturnStmt, Snapshot, StateBind
from .recovery import _legacy_recover_top_level
from .statements import _block, _dynamic_qpu_stmt, _foreach_stmt, _inferred_bind, _is_type_first_start, _legacy_parse_statement, _match_stmt, _measure, _multi_inferred_bind, _optional_dynamic_timing_intent, _reset_stmt, _return_stmt, _second_quantized_rhs_is_op_dsl, _snapshot, _state_bind, _tuple_bind, _type_first_bind

class ParserStatementsMethods:
    def _legacy_recover_top_level(self) -> None:
        """Recover after TOPLEVEL_EXECUTION_ERROR: skip one statement-ish chunk."""
        return _legacy_recover_top_level(self)
    def _block(self, *, operator_return: bool=False) -> Block:
        return _block(self, operator_return=operator_return)
    def _return_stmt(self, *, operator_return: bool=False) -> ReturnStmt:
        return _return_stmt(self, operator_return=operator_return)
    def _legacy_parse_statement(self):
        return _legacy_parse_statement(self)
    def _inferred_bind(self) -> StateBind:
        """ADR 0180: `J = 1.0` / `H = Z + X` without a leading type."""
        return _inferred_bind(self)
    def _multi_inferred_bind(self) -> StateBind:
        """ADR 0184: `J, h = 1.0, 0.5` / `s0, s1 = |+>, |+>` (no parens)."""
        return _multi_inferred_bind(self)
    def _foreach_stmt(self) -> ForEachStmt:
        """Parse static circuit elaboration: `forEach q in register(3) { … }`."""
        return _foreach_stmt(self)
    def _dynamic_qpu_stmt(self) -> DynamicQpuStmt:
        """Parse an explicit dynamic lane for capability diagnostics.

            ADR 0193 / LISS-0381: optional contextual soft keyword
            `within <name>` after `dynamic qpu`. `within` is not a global hard
            keyword (vision §2.2 — ordinary identifier `within` must remain
            usable outside this clause).
            """
        return _dynamic_qpu_stmt(self)
    def _match_stmt(self) -> MatchStmt:
        """Parse soft `match <scrutinee> { <pat> => {…} … }` (ADR 0197)."""
        return _match_stmt(self)
    def _reset_stmt(self) -> ResetStmt:
        """Parse soft `reset <wire>` (ADR 0199 Amendment, LISS-0390)."""
        return _reset_stmt(self)
    def _optional_dynamic_timing_intent(self) -> str | None:
        """Parse optional `within <name>`; fail closed on malformed forms."""
        return _optional_dynamic_timing_intent(self)
    def _is_type_first_start(self) -> bool:
        """Type-First: physical quantity / State / Delta heads the declaration."""
        return _is_type_first_start(self)
    def _second_quantized_rhs_is_op_dsl(self) -> bool:
        """`FermionOperator`/`BosonOperator`/`SpinOperator`/`QubitOperator`
            RHS: detect a second-quantized OpDSL expression (`create[i]`/
            `annihilate[i]` atoms) even behind a chain of leading scalar
            coefficients -- a bare literal or name (`1.0 * create[0]...`,
            `e0 * create[0]...`), or a parenthesized compound expression
            (`(e0 + e1) * create[0]...`) -- not just when the atom is the very
            first token (LISS-0331)."""
        return _second_quantized_rhs_is_op_dsl(self)
    def _type_first_bind(self) -> StateBind:
        """`Mass m = e` / `State<(A,B)> (c, x) = e` / `Operator H = …`."""
        return _type_first_bind(self)
    def _tuple_bind(self) -> StateBind:
        """`(x, p) = expr` — Type-First-friendly tuple bind without `state`."""
        return _tuple_bind(self)
    def _state_bind(self) -> StateBind:
        """`state x = e` / ADR 0115 `state x: State<T> = e` / tuple forms."""
        return _state_bind(self)
    def _measure(self) -> Measure:
        return _measure(self)
    def _snapshot(self) -> Snapshot:
        return _snapshot(self)
