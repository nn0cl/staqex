"""Scientific semantic observations."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import Call, Measure, Inspect, StateBind, Var
from .runtime_nodes import _observation_input_name


def _collect_observations(unit, source_node_ids, source_id):
    observation_contracts: dict[str, dict[str, Any]] = {}
    measurement_envelopes: dict[str, dict[str, Any]] = {}
    observation_mappings: dict[str, dict[str, Any]] = {}
    observation_algebra: dict[str, dict[str, Any]] = {}
    povm_observation_requests: dict[str, dict[str, Any]] = {}
    if unit.main is not None:
        povm_names = {
            statement.names[0]: statement.ty.args[0].name
            for statement in unit.main.body.stmts
            if (
                isinstance(statement, StateBind)
                and len(statement.names) == 1
                and statement.ty is not None
                and statement.ty.name == "POVM"
                and statement.ty.args
            )
        }
        state_domains = {
            statement.names[0]: statement.ty.args[0].name
            for statement in unit.main.body.stmts
            if (
                isinstance(statement, StateBind)
                and len(statement.names) == 1
                and statement.ty is not None
                and statement.ty.name in {"State", "DensityState"}
                and statement.ty.args
            )
        }
        for statement in unit.main.body.stmts:
            if isinstance(statement, StateBind) and statement.names and isinstance(statement.expr, Inspect):
                observation_contracts[statement.names[0]] = {
                    "kind": "DiagnosticView",
                    "collapse": False,
                    "sampling": False,
                    "lane": "StaticKernel",
                    "source_id": source_id,
                    "source_node_id": source_node_ids.get(id(statement), ""),
                }
                observation_mappings[statement.names[0]] = {
                    "role": "DiagnosticView",
                    "lane": "StaticKernel",
                    "source_id": source_id,
                    "provenance": {
                        "source_node_id": source_node_ids.get(id(statement), ""),
                        "line": statement.span.line,
                        "col": statement.span.col,
                    },
                    "exactness": "preserved",
                    "dimensions": "preserved",
                    "projection_loss": None,
                    "finite_artifact": False,
                }
                inner = statement.expr.expr
                composition = {
                    "outer": "inspect",
                    "inner": "inspect" if isinstance(inner, Inspect) else "state",
                    "sampling": False,
                }
                observation_algebra[statement.names[0]] = {
                    "operation_kind": "inspect",
                    "lane": "StaticKernel",
                    "sampling": False,
                    "collapse": False,
                    "lineage": {
                        "source_id": source_id,
                        "input": _observation_input_name(inner),
                    },
                    "projection_loss": None,
                    "finite_artifact": False,
                    "composition": composition,
                }
            if isinstance(statement, Measure) and isinstance(statement.expr, Var):
                measurement_envelopes[statement.expr.name] = {
                    "kind": "MeasurementEnvelope",
                    "collapse": True,
                    "sampling": True,
                    "lane": "StaticKernel",
                    "source_id": source_id,
                }
                if isinstance(statement.povm, Var) and statement.povm.name in povm_names:
                    povm_observation_requests[statement.expr.name] = {
                        "effect_set_id": statement.povm.name,
                        "effect_kind": "ComputationalBasis",
                        "state_domain": state_domains.get(statement.expr.name, "Unknown"),
                        "lane": "StaticKernel",
                        "sampling": True,
                        "collapse": True,
                        "post_state_identity": f"{statement.expr.name}:post_measurement",
                        "provenance": {
                            "source_id": source_id,
                            "source_node_id": source_node_ids.get(id(statement), ""),
                        },
                    }
            if (
                isinstance(statement, StateBind)
                and statement.names
                and isinstance(statement.expr, Call)
                and isinstance(statement.expr.callee, Var)
                and statement.expr.callee.name == "trace_out"
            ):
                observation_mappings[statement.names[0]] = {
                    "role": "ReducedState",
                    "lane": "StaticKernel",
                    "source_id": source_id,
                    "provenance": {
                        "source_node_id": source_node_ids.get(id(statement), ""),
                        "line": statement.span.line,
                        "col": statement.span.col,
                    },
                    "exactness": "preserved",
                    "dimensions": "reduced",
                    "projection_loss": "subsystem_reduction",
                    "finite_artifact": False,
                }
                observation_algebra[statement.names[0]] = {
                    "operation_kind": "trace_out",
                    "lane": "StaticKernel",
                    "sampling": False,
                    "collapse": False,
                    "lineage": {
                        "source_id": source_id,
                        "input": (
                            _observation_input_name(statement.expr.args[0])
                            if statement.expr.args
                            else None
                        ),
                    },
                    "projection_loss": "subsystem_reduction",
                    "finite_artifact": False,
                    "composition": {
                        "outer": "trace_out",
                        "inner": "state",
                        "sampling": False,
                    },
                }
    return (
        observation_contracts,
        measurement_envelopes,
        observation_mappings,
        observation_algebra,
        povm_observation_requests,
    )
