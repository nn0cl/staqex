"""Binder lowering exports."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence
from ..ast_nodes import (
    Call,
    CompilationUnit,
    IndexDomain,
    ListExpr,
    LitFloat,
    LitInt,
    LitString,
    OpBin,
    OpBinder,
    OpCall,
    OpExpr,
    OpIdentity,
    OpIndexed,
    OpLit,
    OpPauli,
    OpVar,
    RevDomain,
    StateBind,
    TypeRef,
    Var,
)
from ..second_quantization import SecondQuantizationMappingError, jordan_wigner_map
from ..kernel_literals import RELATIONAL as _GUARD_OPERATORS
from .bounds import (
    MAX_EXPANSION_TERMS,
    _BINDER_KINDS,
    _INDEX_ACCESSORS,
    _INDEX_ACCESS_ERROR,
    IDENTITY_ACTING_SPACE_UNDETERMINED,
    _REGISTER_TYPES,
    _Context,
    _diagnostic,
    _register_sizes,
    _register_size,
    operator_declared_space,
    _is_site_free_identity,
    _inclusive_bounds,
    _eval_endpoint,
    _domain_bounds,
    _raw_binder_bounds,
    _binder_bounds,
)
from .indices import (
    _resolve_index,
    _resolve_accessor,
    _resolve_bound_index,
    _lower_metadata_expr,
    _lower_executable_expr,
)
from .operators import (
    _fold_operator_terms,
    _contains_second_quantized,
    _contains_pauli,
    _substitute_indices,
    _static_value,
    _guard_matches,
)
from .arrays import (
    _literal_tensor,
    _collect_float_arrays,
    _peel_indexed,
    _lookup_tensor,
    _slice_tensor,
)
from .expansion import (
    _binder_values,
    _lower_binder_ast,
    _candidate_count,
    _retained_leaf_count,
    _accessor_names,
)
from .metadata import _operator_metadata, lower_finite_binders, identity_acting_space_diagnostics
from .coefficients import (
    _host_placeholder_keys,
    merge_host_coefficient_arrays,
    _nested_tuple_to_lists,
)
from .executable import lower_finite_binder_operators, _lower_operator_expr, _contains_binder


__all__ = (
    "annotations",
    "dataclass",
    "field",
    "Any",
    "Mapping",
    "Sequence",
    "Call",
    "CompilationUnit",
    "IndexDomain",
    "ListExpr",
    "LitFloat",
    "LitInt",
    "LitString",
    "OpBin",
    "OpBinder",
    "OpCall",
    "OpExpr",
    "OpIdentity",
    "OpIndexed",
    "OpLit",
    "OpPauli",
    "OpVar",
    "RevDomain",
    "StateBind",
    "TypeRef",
    "Var",
    "SecondQuantizationMappingError",
    "jordan_wigner_map",
    "MAX_EXPANSION_TERMS",
    "IDENTITY_ACTING_SPACE_UNDETERMINED",
    "operator_declared_space",
    "lower_finite_binders",
    "identity_acting_space_diagnostics",
    "merge_host_coefficient_arrays",
    "lower_finite_binder_operators",
)
