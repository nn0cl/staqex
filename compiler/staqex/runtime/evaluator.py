"""Kernel evaluator — AST → Joint transformers + terminal measure."""

from __future__ import annotations

import cmath
import math
import random
# Public compatibility re-export: callers historically import replace here.
from dataclasses import dataclass, field, replace
from fractions import Fraction
from typing import TYPE_CHECKING, Any, Callable, Mapping, MutableMapping, TextIO

if TYPE_CHECKING:
    from ..stage_observation_port import ExecutionObserverPort
    from ..scientific_semantic_ir import ScientificSemanticIR

from ..continuous_field import (
    ContinuousFieldPort,
    ContinuousFieldValue,
    continuous_pipeline_ops,
)
from ..host_input_port import HostInputPort
from ..measure_sink_port import (
    MeasureSinkPort,
    TextIOMeasureSinkAdapter,
    resolve_measure_sink,
)
from ..rng_port import RngPort, StdlibRngAdapter
from ..ast_nodes import (
    AssignStmt,
    Attr,
    BinOp,
    BlockExpr,
    Call,
    ClassDecl,
    Coin,
    CompilationUnit,
    Dirac,
    DynamicQpuStmt,
    EnumDecl,
    EvolveExpr,
    Expr,
    ExprStmt,
    FunDecl,
    ForEachStmt,
    Hole,
    Inspect,
    KetLit,
    KetSumBinder,
    Lambda,
    LitBool,
    LitFloat,
    LitInt,
    LitString,
    ListExpr,
    MatchStmt,
    Measure,
    MeasureExpr,
    NormExpr,
    SetComprehension,
    OpHop,
    # Public compatibility re-exports retained after evaluator extraction.
    OpAttr,
    OpBin,
    OpBinder,
    OpCall,
    OpIndexed,
    OpPauli,
    OpPow,
    OpLit,
    OpNumber,
    OpQuadrature,
    OpGridQuad,
    OpVar,
    OpIdentity,
    Pipe,
    ResetStmt,
    ReturnStmt,
    Snapshot,
    Span,
    StateBind,
    StructDecl,
    TensorExpr,
    TupleExpr,
    UnitConvert,
    Vacuum,
    Var,
    WhenExpr,
    SuperposeExpr,
    UnaryNot,
)
from ..continuous_lowering import GridHamiltonian, GridHamiltonianRef
from ..finite_binder import operator_declared_space
from ..second_quantization import SecondQuantizationMappingError, resolve_mapping_expr
from ..stdlib import math_ops
from ..stdlib.io_ops import format_marginal_table, format_snapshot_csv
from .op_attr_elaboration import (
    OpAttrElaborationError,
    materialize_op_attrs,
    materialize_op_scalar_vars,
)
from .joint import EPS, Joint, sample_from_marginal
from .mixed_state import DensityStateValue, density_from_call, matrix_from_list
from .lindblad import evolve_lindblad
from .matrix import Matrix
from .evaluation.calls import bind_call
from .evaluation.classical_scalars import maybe_capture_classical_scalar as _capture_classical_scalar_successor
from .evaluation.closed_expressions import is_closed as _is_closed_successor
from .evaluation.compatibility import install_static_foreach_compatibility as _install_static_foreach_compatibility
from .evaluation.compatibility import install_tensor_binding_compatibility as _install_tensor_binding_compatibility
from .evaluation.compatibility import install_host_coefficient_compatibility as _install_host_coefficient_compatibility
from .evaluation.compatibility import (
    install_classical_compatibility as _install_classical_compatibility,
    install_classical_call_compatibility as _install_classical_call_compatibility,
    install_call_compatibility as _install_call_compatibility,
    install_continuous_compatibility as _install_continuous_compatibility,
    install_evolution_compatibility as _install_evolution_compatibility,
    install_execution_compatibility as _install_execution_compatibility,
    install_binding_compatibility as _install_binding_compatibility,
    install_constructor_compatibility as _install_constructor_compatibility,
    install_assignment_compatibility as _install_assignment_compatibility,
    install_pipe_compatibility as _install_pipe_compatibility,
    install_state_ops_compatibility as _install_state_ops_compatibility,
    install_frame_compatibility as _install_frame_compatibility,
    install_operator_compatibility as _install_operator_compatibility,
    install_operator_projection_compatibility as _install_operator_projection_compatibility,
    install_legacy_control_binding_compatibility as _install_legacy_control_binding_compatibility,
    install_plan_eligibility_compatibility as _install_plan_eligibility_compatibility,
    install_value_compatibility as _install_value_compatibility,
)
from .evaluation.evolution import (
    ExplicitPropagator,
    execute_evolution,
)
from .evaluation.errors import KernelDiagnosticError, KernelError
from .evaluation.operators import resolve_operator
from .evaluation.partial_calls import PartialValue, fill_partial as _fill_partial_successor
from .evaluation.orchestration import (
    execute_binder_plan,
    execute_callable_plan,
    execute_control_mixture_plan,
    execute_dynamic_lane_plan,
    execute_evolution_plan,
    execute_pure_transformation_plan,
)
from .evaluation import dynamic_lane as _dynamic_lane_evaluation
from .evaluation import liveness as _liveness_evaluation
from .evaluation import observation as _observation_evaluation
from .evaluation.values import evaluate_value
from ..static_hilbert import MVP_MAX_LOGICAL_QUBITS
from ..kernel_literals import SECOND_QUANTIZED_FAMILIES as _SECOND_QUANTIZED_FAMILIES
from ..scientific_vocabulary import resolve_scientific_binding
from .evaluator_canonical import _validate_canonical_semantic_ir
from .evaluator_arithmetic import _is_numeric, _apply_op
from .evaluator_formatting import (
    _format_value,
    _call_name,
    _float_scalars,
    _density_matrix_n_qubits,
)
from . import (
    evaluator_classical as _classical,
    evaluator_context as _context,
    evaluator_environment as _environment,
    evaluator_frames as _frames,
    evaluator_liveness as _liveness,
    evaluator_plans as _plans,
)


@dataclass(frozen=True)
class EnumValue:
    """Runtime enum tag (ADR OOP)."""

    enum_name: str
    variant: str

    def __repr__(self) -> str:
        return f"{self.enum_name}.{self.variant}"


@dataclass
class StructValue:
    """Immutable value-type instance (copy-on-pass)."""

    struct_name: str
    fields: dict[str, Any]
    # ADR 0174: optional unit suffix per dimful field (parallel to scalar_units).
    field_units: dict[str, str] = field(default_factory=dict)

    def copy(self) -> "StructValue":
        return StructValue(
            struct_name=self.struct_name,
            fields={
                k: (v.copy() if isinstance(v, StructValue) else v)
                for k, v in self.fields.items()
            },
            field_units=dict(self.field_units),
        )


@dataclass
class ClassInstance:
    """Runtime object for ADR 0056 class instances (reference semantics)."""

    class_name: str
    fields: dict[str, Any]
    mutable: set[str] = field(default_factory=set)
    # ADR 0174: optional unit suffix per dimful field.
    field_units: dict[str, str] = field(default_factory=dict)


@dataclass
class MeasureResult:
    value: Any | None
    vacuum: bool
    marginal: dict[Any, float]
    rng_calls: int
    sink: str | None = None
    output: str = ""


@dataclass
class EvalResult:
    joint: Joint
    measure: MeasureResult | None = None
    rng_calls_before_measure: int = 0
    logs: list[str] = field(default_factory=list)
    mixed_state_measured: bool = False
    execution_lane: str | None = None
    measurement_kind: str | None = None
    # ADR 0140: main body used measure-batched StateBind materialization.
    deferred_pushforward: bool = False
    deferred_binds_applied: int = 0
    # ADR 0141 / 0157: last algebraic pipe collapse evidence (if any).
    last_algebraic_fusion: tuple[float, float] | None = None
    last_poly_fusion: tuple[float, ...] | None = None
    # ADR 0159: CPU data-parallel world workers used for this run (1 = sequential).
    data_parallel_workers: int = 1
    # LISS-0389 (ADR 0198 Amendment): False when a dynamic-lane mid-circuit
    # collapse found a recorded controller binding physically unreachable
    # (the run vacuumed). True (default) when unchecked or all confirmed.
    dynamic_outcomes_confirmed: bool = True
    evolution_provenance: dict[str, Any] | None = None
    execution_authority: str | None = None
    source_id: str = "<memory>"
    authority_evidence: "CanonicalExecutionEvidence | None" = None


@dataclass(frozen=True, slots=True)
class CanonicalExecutionEvidence:
    """Immutable, non-authoritative observation of compile-owned execution input."""

    semantic_ir: "ScientificSemanticIR"
    execution_authority: str
    source_id: str
    source_fingerprint: str


class Evaluator:
    """Discrete PMF Kernel (stance a). Pure stmts are Joint → Joint."""

    SOURCE_LINDBLAD_DT = 0.01

    # Private compatibility attributes retained for earlier plan-family
    # characterization tests. Dispatch itself is owned by orchestration.py.
    _execute_pure_transformation_plan = execute_pure_transformation_plan
    _execute_control_mixture_plan = execute_control_mixture_plan
    _execute_evolution_plan = execute_evolution_plan
    _execute_binder_plan = execute_binder_plan
    _execute_callable_plan = execute_callable_plan
    _execute_dynamic_lane_plan = execute_dynamic_lane_plan

    def __init__(
        self,
        *,
        rng_port: RngPort | None = None,
        rng: random.Random | None = None,
        seed: int | None = None,
        measure_sink: MeasureSinkPort | None = None,
        inspect_sink: TextIO | None = None,
        grid_hamiltonians: dict[str, GridHamiltonian] | None = None,
        data_parallel_workers: int = 1,
        host_input: HostInputPort | None = None,
        continuous_field: ContinuousFieldPort | None = None,
        observer: ExecutionObserverPort | None = None,
    ) -> None:
        # ADR 0170: entropy comes from RngPort; StdlibRngAdapter owns Random.
        if rng_port is not None:
            self.rng: RngPort = rng_port
        elif rng is not None:
            self.rng = StdlibRngAdapter(rng=rng)
        else:
            self.rng = StdlibRngAdapter(seed=seed)
        # Host finiteize (ADR 0185) may reuse the run seed when not passed.
        self.seed = seed
        self.rng_calls = 0
        self._rng_calls_before_measure = 0
        self.last_algebraic_fusion: tuple[float, float] | None = None
        self.last_poly_fusion: tuple[float, ...] | None = None
        # ADR 0171: optional override for measure/snapshot/inspect emission.
        self.measure_sink = measure_sink
        self.inspect_sink = inspect_sink
        # ADR 0194: optional Host-computed structured classical input port.
        self.host_input = host_input
        # ADR 0204: optional Continuous-field Host injection port.
        self.continuous_field = continuous_field
        # ADR 0231: optional observation between statements of `main`.
        self.observer = observer
        self.data_parallel_workers = max(1, int(data_parallel_workers))
        # LISS-0611: coordinates consumed by a call in the current frame.
        self._moved_coordinates: set[str] = set()
        self.operators: dict[str, Any] = {}
        # Typed second-quantized locals (FermionOperator/BosonOperator/...)
        # keyed by name -> raw symbolic expr (create/annihilate atoms),
        # kept separate from self.operators until a mapping resolves them
        # into an ordinary Pauli OpExpr (LISS-0032, ADR 0093).
        self.second_quantized_operators: dict[str, Any] = {}
        # Classical scalars for Operator coefficients (Float J = 1.0 → OpVar J)
        # Seed prelude constants (ADR 0062: pi, …)
        from ..stdlib.prelude import PRELUDE_CONSTANTS

        self.scalars: dict[str, float | Fraction] = dict(PRELUDE_CONSTANTS)
        # ADR 0155: optional unit suffix for Type-First classical scalars.
        self.scalar_units: dict[str, str] = {}
        # ADR 0174: method/init frame units for params and local Mass binds.
        self._frame_units: dict[str, str] = {}
        self.funs: dict[str, FunDecl] = {}
        self.classes: dict[str, ClassDecl] = {}
        self.enums: dict[str, EnumDecl] = {}
        self.structs: dict[str, StructDecl] = {}
        self.objects: dict[str, Any] = {}  # ClassInstance | StructValue | EnumValue
        self._this: ClassInstance | None = None
        self._in_init: bool = False  # `fn init` may assign `val` fields once
        self.mixed_states: dict[str, DensityStateValue] = {}
        self.ket_labels: dict[str, str] = {}
        self.povms: dict[str, tuple[str, str]] = {}
        self.static_register_sizes: dict[str, int] = {}
        self.mixed_state_measured = False
        self.execution_lane: str | None = None
        self.grid_hamiltonians = dict(grid_hamiltonians or {})
        self._canonical_semantic_ir: ScientificSemanticIR | None = None

    @property
    def semantic_ir(self) -> ScientificSemanticIR | None:
        """Read-only compatibility observation; never an authority setter."""

        return self._canonical_semantic_ir

    def _execute_unit(self, unit: CompilationUnit, *, stdout: TextIO | None = None) -> EvalResult:
        """Run evaluator mechanics without selecting a public authority lane."""

        from .joint import world_workers

        with world_workers(self.data_parallel_workers):
            result = self._run_legacy_ast_body(unit, stdout=stdout)
        return result

    def run_canonical_unit(
        self,
        unit: CompilationUnit,
        *,
        semantic_ir: ScientificSemanticIR | None = None,
        stdout: TextIO | None = None,
    ) -> EvalResult:
        """Run one unit after validating its compile-owned semantic authority."""

        # Do not leave a previous successful authority visible after a rejected
        # invocation; the observation always describes the current request.
        self._canonical_semantic_ir = None
        _validate_canonical_semantic_ir(semantic_ir)
        self._canonical_semantic_ir = semantic_ir
        from .evaluation.orchestration import execute_canonical_unit

        result = execute_canonical_unit(self, unit, semantic_ir, stdout=stdout)
        from ..scientific_semantic_ir import semantic_fingerprint

        result.execution_authority = "scientific_semantic_ir"
        result.source_id = semantic_ir.source_id
        result.authority_evidence = CanonicalExecutionEvidence(
            semantic_ir=semantic_ir,
            execution_authority="scientific_semantic_ir",
            source_id=semantic_ir.source_id,
            source_fingerprint=semantic_fingerprint(semantic_ir),
        )
        return result

    _require_runtime_plan_family = staticmethod(_plans._require_runtime_plan_family)
    _execute_first_runtime_family = _plans._execute_first_runtime_family
    def _require_uncompute_zero(self, joint: Joint, name: str) -> None:
        """LISS-0114 F: simulator-equivalence check for ≈ computational |0⟩."""
        from .uncompute import require_computational_basis_zero

        try:
            require_computational_basis_zero(joint, name)
        except ValueError as exc:
            raise KernelError(str(exc)) from exc
    _verify_static_uncompute_bind = _plans._verify_static_uncompute_bind
    def _eval_times(self, times: Expr | int) -> int:
        """ADR 0060: resolve evolve `times` to a non-negative int (Float truncates)."""
        if isinstance(times, int):
            n = times
        else:
            raw = evaluate_value(self, times, {})
            try:
                n = int(float(raw))
            except (TypeError, ValueError) as e:
                raise KernelError(
                    f"evolve times must evaluate to a number, got {raw!r}"
                ) from e
        if n < 0:
            raise KernelError(f"evolve times must be non-negative, got {n}")
        return n
    _unitary_operator_definition = _environment._unitary_operator_definition
    _unitary_operator_environment = _environment._unitary_operator_environment
    _scalar_environment = _environment._scalar_environment
    _unit_for = _environment._unit_for
    _scalar_unit = _environment._scalar_unit
    _make_enum_value = _environment._make_enum_value
    _evaluate_classical_call = _environment._evaluate_classical_call
    _evaluate_classical_op_binder = _environment._evaluate_classical_op_binder
    def _static_register_size(self, name: str) -> int | None:
        """Return a declared register size for QFT-family validation."""
        return self.static_register_sizes.get(name)
    _operator_environment = _environment._operator_environment
    _grid_hamiltonian_environment = _environment._grid_hamiltonian_environment
    _function_environment = _environment._function_environment
    _object_environment = _environment._object_environment
    _class_environment = _environment._class_environment
    _struct_environment = _environment._struct_environment
    _enum_environment = _environment._enum_environment
    _second_quantized_environment = _environment._second_quantized_environment
    _evaluate_value_with_unit = _environment._evaluate_value_with_unit
    _evaluate_unit_convert = _environment._evaluate_unit_convert
    _put_unit = staticmethod(_environment._put_unit)
    _evaluate_set_comprehension = _frames._evaluate_set_comprehension
    _current_receiver = _frames._current_receiver
    _set_current_receiver = _frames._set_current_receiver
    _make_partial_value = _frames._make_partial_value
    _compilation_unit = _frames._compilation_unit
    _expr_qualname = _frames._expr_qualname
    _frame_environment = _frames._frame_environment
    _make_class_instance = _frames._make_class_instance
    _make_struct_value = _frames._make_struct_value
    _copy_runtime_value = staticmethod(_frames._copy_runtime_value)
    _set_initializing = _frames._set_initializing
    _is_initializing = _frames._is_initializing
    _set_frame_units = _frames._set_frame_units
    _call_local_units_environment = _frames._call_local_units_environment
    _set_call_local_units_environment = _frames._set_call_local_units_environment
    _scalar_units_environment = _frames._scalar_units_environment
    _restore_frame = _frames._restore_frame
    _evaluate_nested_value = _context._evaluate_nested_value
    _value_environment = _context._value_environment
    _continuous_field_port = _context._continuous_field_port
    _runtime_seed = _context._runtime_seed
    _store_runtime_object = _context._store_runtime_object
    _joint_coord_names = staticmethod(_context._joint_coord_names)
    _trace_out_dead_fn_locals = _context._trace_out_dead_fn_locals
    _set_fusion_evidence = _context._set_fusion_evidence
    _is_library_user_call = _liveness._is_library_user_call
    _main_interproc_trace_eligible = classmethod(_liveness._main_interproc_trace_eligible)
    _stmts_live_vars = classmethod(_liveness._stmts_live_vars)
    _trace_out_dead_caller_coords = _liveness._trace_out_dead_caller_coords
    _fill_partial = staticmethod(_fill_partial_successor)
    _eval_set_comprehension = _classical._eval_set_comprehension
    _as_unary_fn = _classical._as_unary_fn
    _as_pred_fn = _classical._as_pred_fn
    _maybe_capture_classical_scalar = _capture_classical_scalar_successor
    _is_closed = _is_closed_successor
    _lit = _classical._lit

# Compatibility aliases preserve existing consumers while each domain-family
# body is migrated in its own bounded slice. Assignment avoids duplicate
# method definitions in the public facade.
Evaluator._resolve_operator_expr = resolve_operator
_install_evolution_compatibility(Evaluator)
_install_binding_compatibility(Evaluator)
_install_execution_compatibility(Evaluator)
_install_call_compatibility(Evaluator)
_install_operator_compatibility(Evaluator)
_install_frame_compatibility(Evaluator)
_install_classical_compatibility(Evaluator)
_install_classical_call_compatibility(Evaluator)
_install_value_compatibility(Evaluator)
_install_continuous_compatibility(Evaluator)
_install_constructor_compatibility(Evaluator)
_install_assignment_compatibility(Evaluator)
_install_pipe_compatibility(Evaluator)
_install_state_ops_compatibility(Evaluator)
_install_operator_projection_compatibility(Evaluator)
_install_legacy_control_binding_compatibility(Evaluator)
_install_plan_eligibility_compatibility(Evaluator)
_install_static_foreach_compatibility(Evaluator)
_install_tensor_binding_compatibility(Evaluator)
_install_host_coefficient_compatibility(Evaluator)


# LISS-0561 compatibility wiring: extracted lanes operate on the existing
# Evaluator instance, which remains the sole owner of mutable runtime state.
Evaluator._kernel_error = KernelError
Evaluator._eval_result_type = EvalResult
Evaluator._measure_result_type = MeasureResult
Evaluator._enum_value_type = EnumValue
Evaluator._format_value = staticmethod(_format_value)
Evaluator._call_name = staticmethod(_call_name)
Evaluator._float_scalars = staticmethod(_float_scalars)
Evaluator._density_matrix_n_qubits = staticmethod(_density_matrix_n_qubits)
Evaluator._resolve_scientific_binding = staticmethod(resolve_scientific_binding)

Evaluator._execute_deferred_state_measure_plan = (
    _observation_evaluation.execute_deferred_state_measure_plan
)
Evaluator._prepare_first_family_context = _observation_evaluation._prepare_first_family_context
Evaluator._main_deferred_eligible = staticmethod(
    _observation_evaluation._main_deferred_eligible
)
Evaluator._is_deferred_state_bind = staticmethod(
    _observation_evaluation._is_deferred_state_bind
)
Evaluator._expr_has_inspect = staticmethod(_observation_evaluation._expr_has_inspect)
Evaluator._expr_free_vars = staticmethod(_observation_evaluation._expr_free_vars)
Evaluator._deferred_bind_cone = staticmethod(_observation_evaluation._deferred_bind_cone)
Evaluator._apply_measure_tracing_out = _observation_evaluation._apply_measure_tracing_out
Evaluator._run_deferred_state_binds = _observation_evaluation._run_deferred_state_binds
Evaluator._mixed_state_for_measure = _observation_evaluation._mixed_state_for_measure
Evaluator._resolve_measurement_kind = _observation_evaluation._resolve_measurement_kind
Evaluator._bind_povm = _observation_evaluation._bind_povm
Evaluator._bind_mixed_state = _observation_evaluation._bind_mixed_state
Evaluator._resolve_lindblad_jumps = _observation_evaluation._resolve_lindblad_jumps
Evaluator._resolve_lindblad_hamiltonian = _observation_evaluation._resolve_lindblad_hamiltonian
Evaluator._compile_lindblad_operator = _observation_evaluation._compile_lindblad_operator
Evaluator._emit_measure_text = _observation_evaluation._emit_measure_text
Evaluator._emit_sink = _observation_evaluation._emit_sink
Evaluator._measure_mixed = _observation_evaluation._measure_mixed
Evaluator._expr_marginal = _observation_evaluation._expr_marginal
Evaluator._measure = _observation_evaluation._measure

Evaluator._run_dynamic_qpu_block = _dynamic_lane_evaluation._run_dynamic_qpu_block
Evaluator._reset_dynamic_wire = _dynamic_lane_evaluation._reset_dynamic_wire
Evaluator._run_dynamic_arm_body = _dynamic_lane_evaluation._run_dynamic_arm_body
Evaluator._resolve_dynamic_outcome = _dynamic_lane_evaluation._resolve_dynamic_outcome
Evaluator._collapse_dynamic_wire = _dynamic_lane_evaluation._collapse_dynamic_wire
