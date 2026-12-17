"""Quantum semantics validation."""

from __future__ import annotations
from typing import Any
from .evidence import SCHEMA_VERSION, Diagnostic, SemanticId, SemanticOrigin
from .module import JointValueUse, QuantumSemanticModule


def _diagnostic(code: str, message: str, **details: Any) -> Diagnostic:
    result: Diagnostic = {"code": code, "message": message}
    result.update(details)
    return result


def _defined_identities(module: QuantumSemanticModule) -> tuple[SemanticId, ...]:
    """Return every identity the module *defines*, in canonical order.

    Only definition sites count. An identity that merely appears as a reference
    -- `value.space_id`, `value.resources`, `producer_id`, a `JointValueUse`
    target, or `SemanticOrigin.upstream_ids` -- is resolved elsewhere and is
    never a redefinition.
    """

    defined: list[SemanticId] = list(module.roots)
    defined.extend(module.region_roots)
    for space in module.acting_spaces:
        defined.append(space.space_id)
        defined.extend(factor.factor_id for factor in space.factors)
    defined.extend(value.value_id for value in module.values)
    defined.extend(region.region_id for region in module.regions)
    defined.extend(intent.intent_id for intent in module.outcome_intents)
    defined.extend(parameter.parameter_id for parameter in module.parameters)
    defined.extend(scope.scope_id for scope in module.ancilla_scopes)
    defined.extend(
        obligation.obligation_id for obligation in module.uncompute_obligations
    )
    return tuple(defined)


def _origin_is_incomplete(origin: SemanticOrigin) -> bool:
    return (
        not origin.source_id
        or origin.line < 1
        or origin.col < 1
        or not origin.transform_id
    )


def _report_incomplete_origin(
    origin: SemanticOrigin,
    diagnostics: list[Diagnostic],
    message: str,
    **details: Any,
) -> None:
    """Apply the one ancestry predicate to one definition site."""

    if _origin_is_incomplete(origin):
        diagnostics.append(
            _diagnostic("QSEM_PROVENANCE_INCOMPLETE", message, **details, origin=origin)
        )


def _verify_root(
    module: QuantumSemanticModule, diagnostics: list[Diagnostic]
) -> None:
    """Report unsupported schema, duplicate identity, and missing ancestry."""

    if module.schema_version != SCHEMA_VERSION:
        diagnostics.append(
            _diagnostic(
                "QSEM_SCHEMA_VERSION_UNSUPPORTED",
                "unsupported Quantum Semantic IR schema version",
                schema_version=module.schema_version,
            )
        )

    identities = _defined_identities(module)
    seen: set[SemanticId] = set()
    for identity in identities:
        if identity in seen:
            diagnostics.append(
                _diagnostic(
                    "QSEM_IDENTITY_CONFLICT",
                    "semantic identity is defined more than once",
                    identity=identity,
                )
            )
        seen.add(identity)

    if identities and not module.origins:
        diagnostics.append(
            _diagnostic(
                "QSEM_PROVENANCE_INCOMPLETE",
                "semantic roots require at least one source origin",
            )
        )

    for origin in module.origins:
        _report_incomplete_origin(
            origin,
            diagnostics,
            "source origin is missing required ancestry fields",
        )


def _verify_acting_spaces(
    module: QuantumSemanticModule, diagnostics: list[Diagnostic]
) -> None:
    """Report invalid acting-space shape and incomplete acting-space ancestry."""

    for space in module.acting_spaces:
        _report_incomplete_origin(
            space.origin,
            diagnostics,
            "acting space origin is missing required ancestry fields",
            acting_space=space.space_id,
        )

        if not space.factors:
            diagnostics.append(
                _diagnostic(
                    "QSEM_ACTING_SPACE_INVALID",
                    "acting space has no tensor factors",
                    acting_space=space.space_id,
                )
            )
            continue

        product = 1
        has_invalid_factor = False
        for factor in space.factors:
            if factor.dimension < 1:
                diagnostics.append(
                    _diagnostic(
                        "QSEM_ACTING_SPACE_INVALID",
                        "acting space factor dimension must be positive",
                        acting_space=space.space_id,
                        factor=factor.factor_id,
                        dimension=factor.dimension,
                    )
                )
                has_invalid_factor = True
            product *= factor.dimension

        if not has_invalid_factor and space.total_dimension != product:
            diagnostics.append(
                _diagnostic(
                    "QSEM_ACTING_SPACE_INVALID",
                    "acting space total dimension does not match its factors",
                    acting_space=space.space_id,
                    total_dimension=space.total_dimension,
                    factor_product=product,
                )
            )


def _verify_joint_values(
    module: QuantumSemanticModule, diagnostics: list[Diagnostic]
) -> None:
    """Report unknown carriers, resource drift, ancestry, and missing producers."""

    spaces = {space.space_id: space for space in module.acting_spaces}
    for value in module.values:
        _report_incomplete_origin(
            value.origin,
            diagnostics,
            "joint state value origin is missing required ancestry fields",
            value=value.value_id,
        )

        space = spaces.get(value.space_id)
        if space is None:
            diagnostics.append(
                _diagnostic(
                    "QSEM_ACTING_SPACE_INVALID",
                    "joint state value references an unknown acting space",
                    value=value.value_id,
                    acting_space=value.space_id,
                )
            )
        else:
            factor_ids = tuple(factor.factor_id for factor in space.factors)
            if value.resources != factor_ids:
                diagnostics.append(
                    _diagnostic(
                        "QSEM_ACTING_SPACE_INVALID",
                        "joint state value resources do not match the ordered "
                        "acting space factors",
                        value=value.value_id,
                        acting_space=value.space_id,
                        resources=value.resources,
                        factors=factor_ids,
                    )
                )

        if value.producer_id is None:
            diagnostics.append(
                _diagnostic(
                    "QSEM_VALUE_USE_INVALID",
                    "joint state generation has no producer",
                    value=value.value_id,
                )
            )


def _verify_value_uses(
    module: QuantumSemanticModule, diagnostics: list[Diagnostic]
) -> None:
    """Report unknown, fanned-out, or factor-level consumption of a generation."""

    known_values = {value.value_id for value in module.values}
    consumed: set[SemanticId] = set()
    for use in module.value_uses:
        if use.value_id not in known_values:
            diagnostics.append(
                _diagnostic(
                    "QSEM_VALUE_USE_INVALID",
                    "value use references an unknown joint state generation",
                    value=use.value_id,
                    consumer=use.consumer_id,
                )
            )
            continue

        if use.factor_id is not None:
            diagnostics.append(
                _diagnostic(
                    "QSEM_VALUE_USE_INVALID",
                    "a factor cannot be consumed as an independent state value",
                    value=use.value_id,
                    factor=use.factor_id,
                    consumer=use.consumer_id,
                )
            )
            continue

        if use.value_id in consumed:
            diagnostics.append(
                _diagnostic(
                    "QSEM_VALUE_USE_INVALID",
                    "joint state generation has more than one consuming path",
                    value=use.value_id,
                    consumer=use.consumer_id,
                )
            )
        consumed.add(use.value_id)
