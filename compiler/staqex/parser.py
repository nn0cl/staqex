"""Staqex recursive-descent Parser (Phase 2.1 subset)."""

from __future__ import annotations

from .ast_nodes import (
    AssignStmt,
    Attr,
    BinOp,
    BinderOrigin,
    Block,
    BlockExpr,
    Call,
    ClassDecl,
    Coin,
    CompilationUnit,
    Dirac,
    DiscretizationBridgeDecl,
    DiscretizationDecl,
    DynamicQpuStmt,
    EnumDecl,
    MatchArm,
    MatchStmt,
    ResetStmt,
    ExperimentDecl,
    EvolveBody,
    EvolveExpr,
    Expr,
    ExprStmt,
    FieldDecl,
    ForEachStmt,
    FunDecl,
    ImportDecl,
    ImplDecl,
    Inspect,
    Hole,
    H1BasisDecl,
    H1CoordinateDecl,
    H1Evolve,
    H1CoherentControl,
    H1DynamicControl,
    H1Measure,
    H1Mixture,
    H1Observable,
    H1OperatorDecl,
    H1ParameterDecl,
    H1Prepare,
    H1RealizeDecl,
    H1Superposition,
    H1TraceOut,
    H1Uncompute,
    InterfaceDecl,
    IndexDomain,
    BraLit,
    KetLit,
    Lambda,
    ListExpr,
    LetBind,
    LitBool,
    LitFloat,
    LitInt,
    LitString,
    MeasureExpr,
    MainDecl,
    Measure,
    ModuleInfoDecl,
    NamespaceDecl,
    OpBin,
    OpBinder,
    OpCall,
    OpIndexed,
    OpLit,
    OpNumber,
    OpQuadrature,
    OpGridQuad,
    OpHop,
    OpPauli,
    OpPow,
    OpVar,
    OpAttr,
    PackageDecl,
    Param,
    Pipe,
    ReturnStmt,
    RevDomain,
    Snapshot,
    ScientificScopeDecl,
    Span,
    KetSumBinder,
    NormExpr,
    SetComprehension,
    SetPowerDomain,
    StateBind,
    StructDecl,
    SuzukiPolicy,
    TensorExpr,
    TupleExpr,
    TypeRef,
    TheoryDecl,
    UnitConvert,
    Vacuum,
    Var,
    WhenArm,
    WhenExpr,
    SuperposeArm,
    SuperposeExpr,
)
from .tokens import Token, TokenKind
from .scientific_vocabulary import (
    SCIENTIFIC_NAME_ALIASES,
    normalize_algebra_name,
    normalize_scientific_name,
)


from .parsing.operators import _legacy_parse_operator_expression as _operator_parse_successor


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


# Names the Operator-DSL parser (_op_expression / _op_primary) reserves for
# itself: `sum`/`product` binders and the Pauli/hop atoms. An `Operator`
# bind's factory-call heuristic must never treat these as an ordinary
# function call, even when immediately followed by `(` (LISS-0051).
# Algebra Calls that must parse as expression `Call` under `Operator … =`
# (LISS-0207): reserved OpDSL atoms would otherwise become `OpCall` and lose
# qubit domain when rebound through bare `Operator`.


from .parsing.context import ParseError, _restore_parse_error, register_parser_constructor as _register_parser_constructor
from .parsing.scientific import _SUPPORTED_SOURCE_VERSIONS
from .parsing.statements import _OPERATOR_DSL_RESERVED_ATOMS, _ALGEBRA_EXPR_CALLEES

from .parsing.parser_cursor import ParserCursorMethods as _ParserCursorMethods
from .parsing.parser_declarations import ParserDeclarationsMethods as _ParserDeclarationsMethods
from .parsing.parser_expressions import ParserExpressionsMethods as _ParserExpressionsMethods
from .parsing.parser_operator_dsl import ParserOperatorDslMethods as _ParserOperatorDslMethods
from .parsing.parser_scientific import ParserScientificMethods as _ParserScientificMethods
from .parsing.parser_statements import ParserStatementsMethods as _ParserStatementsMethods
from .parsing.parser_unit import ParserUnitMethods as _ParserUnitMethods

class Parser(_ParserCursorMethods, _ParserDeclarationsMethods, _ParserExpressionsMethods, _ParserOperatorDslMethods, _ParserScientificMethods, _ParserStatementsMethods, _ParserUnitMethods):
    def __init__(
        self,
        tokens: list[Token],
        *,
        experiment_profile: bool = False,
    ) -> None:
        self.tokens = tokens
        self.i = 0
        self.diagnostics: list[dict] = []
        self._prev: Token | None = None
        # ADR 0176: short experiment surface (optional package + bare main body).
        self.experiment_profile = experiment_profile
        # Resolve reserved operator-looking calls against the complete source
        # declaration set.  A user callable named `Z` must remain a callable;
        # only an unresolved `Z(0)` is retired operator-index syntax.
        self._function_names = {
            tokens[index + 1].lexeme
            for index, token in enumerate(tokens[:-1])
            if token.kind == TokenKind.FUN
            and tokens[index + 1].kind == TokenKind.IDENT
        }
        # LISS-0073 Slice F: Operator-context `[A, B]` → commutator (not ListExpr).
        self._commutator_bracket_context = False
        # LISS-0426: depth counter so `_logical_or` doesn't greedily
        # consume `||...||`'s own closing delimiter as a binary `||` --
        # a State-typed norm argument never legitimately needs boolean
        # `||` inside it, so this suppresses binary-`||` matching only
        # while parsing between an unclosed pair.
        self._norm_bars_depth = 0
        # ADR 0189: aliases become canonical only after a quantum-state bind;
        # ordinary/type-first names and Dirac paper labels keep source spelling.
        self._scientific_bindings: dict[str, str] = {}


    _H1_THEORY_MEMBER_KEYWORDS = frozenset({"parameter", "operator", "basis", "coordinate"})


  # type: ignore[return-value]


    # LISS-0419: effect labels are a closed vocabulary that includes
    # several now-capitalized keyword spellings (Measure/Inspect/Snapshot/
    # Evolve/...) -- `_expect_ident_like` alone rejects any keyword token,
    # so `effects { Inspect }` needs this dedicated accessor.
    _EFFECT_KEYWORD_LEXEMES = frozenset(
        {"Evolve", "Measure", "Mix", "Coin", "Dirac", "Vacuum", "Snapshot", "Inspect", "Superpose", "ForEach"}
    )


  # type: ignore[arg-type]


    # --- expressions (precedence climbing) ---


    # --- helpers ---


    # --- Operator expressions (Type-First `Operator H = …`) ---


    _legacy_parse_operator_expression = _operator_parse_successor

    @staticmethod
    def _operator_parse_error(message: str, line: int, col: int) -> ParseError:
        return _operator_parse_error(message, line, col)


_register_parser_constructor(Parser)


# Compatibility aliases preserve existing Parser consumers while grammar
# families migrate one bounded unit at a time. Assignment avoids duplicate
# method definitions in the public facade.
Parser._primary = Parser._legacy_parse_expression
Parser._stmt = Parser._legacy_parse_statement
Parser._op_primary = Parser._legacy_parse_operator_expression
Parser._h1_scope_decl = Parser._legacy_parse_scientific_scope
Parser._skip_until_toplevel_resync = Parser._legacy_recover_top_level

from .parsing.expressions import _call, _call_arg, _comparison, _expression, _factor, _implies, _legacy_parse_expression, _logical_and, _logical_or, _pipe, _power, _tensor, _term, _unary, _when_expr
from .parsing.dirac import _ket_or_outer, _bra_or_inner, _take_ket_lit, _is_paper_var_label, _dirac_operand, _inner_call, _algebra_call, _comma_expr_items, _comma_op_expr_items
from .parsing.evolution import _superpose_expr, _evolve_expr, _evolve_bounded_body, _evolve_explicit_block, _evolve_hamiltonian_block, _render_seeds_hint, _suzuki_policy, _evolve_body
from .parsing.operators import _op_comparison, _op_expression, _op_guard, _op_guard_and, _op_guard_list, _op_implies, _op_postfix, _op_power, _op_product, _op_sum, _op_unary, _operator_parse_error
from .parsing.operator_domains import _static_index_endpoint, _static_index_sum, _static_index_primary, _binder_domain, _set_power_domain, _set_comprehension, _op_binder
from .parsing.recovery import _legacy_recover_top_level
from .parsing.scientific import _at_package_source_version, _discretization_bridge_decl, _discretization_decl, _h1_realize_decl, _legacy_parse_scientific_scope, _looks_like_h1_scope, _package_source_version, _parse_h1_experiment_body, _parse_h1_operator_expression, _parse_h1_theory_members, _parse_system_registers, _scientific_scope_decl, _unsupported_source_version_diag, _use_decl
from .parsing.scientific_workflow import _parse_workflow_fields, _parse_scientific_body_declarations, _check_scientific_scope_graph, _register_scientific_state_names, _check_scientific_bind_collisions, _normalize_contract_value
from .parsing.statements import _block, _dynamic_qpu_stmt, _foreach_stmt, _inferred_bind, _is_type_first_start, _legacy_parse_statement, _match_stmt, _measure, _multi_inferred_bind, _optional_dynamic_timing_intent, _reset_stmt, _return_stmt, _second_quantized_rhs_is_op_dsl, _snapshot, _state_bind, _tuple_bind, _type_first_bind
from .parsing.top_level import _apply_underscore_privacy, _class_decl, _dotted_path, _dotted_path_import, _effects_clause, _enum_decl, _expect_effect_name, _field_decl, _fun_decl, _impl_decl, _import, _interface_decl, _is_toplevel_executable_start, _is_visibility_start, _namespace_decl, _package, _parse_visibility, _peek_after_visibility, _struct_decl, parse_module_info as _parse_module_info
from .parsing.type_references import _generic_bounds, _param, _type_ref
