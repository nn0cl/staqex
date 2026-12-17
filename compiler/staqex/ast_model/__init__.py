from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union

from .atoms import (
    Visibility as Visibility,
    Span as Span,
    LitInt as LitInt,
    LitFloat as LitFloat,
    LitBool as LitBool,
    LitString as LitString,
    Var as Var,
    Coin as Coin,
    Dirac as Dirac,
    KetLit as KetLit,
    BraLit as BraLit,
    Vacuum as Vacuum,
    KetSumBinder as KetSumBinder,
    NormExpr as NormExpr,
    SetComprehension as SetComprehension,
    SetPowerDomain as SetPowerDomain,
)
from .expressions import (
    BinOp as BinOp,
    Call as Call,
    WhenArm as WhenArm,
    WhenExpr as WhenExpr,
    SuperposeArm as SuperposeArm,
    SuperposeExpr as SuperposeExpr,
    Pipe as Pipe,
    Lambda as Lambda,
    Attr as Attr,
    Hole as Hole,
    UnitConvert as UnitConvert,
    Inspect as Inspect,
    TupleExpr as TupleExpr,
    BlockExpr as BlockExpr,
    ListExpr as ListExpr,
    LetBind as LetBind,
    EvolveBody as EvolveBody,
    SuzukiPolicy as SuzukiPolicy,
    EvolveExpr as EvolveExpr,
    TensorExpr as TensorExpr,
    UnaryNot as UnaryNot,
    MeasureExpr as MeasureExpr,
)
from .operators import (
    OpPauli as OpPauli,
    OpNumber as OpNumber,
    OpQuadrature as OpQuadrature,
    OpGridQuad as OpGridQuad,
    OpLit as OpLit,
    OpIdentity as OpIdentity,
    OpBin as OpBin,
    OpPow as OpPow,
    OpHop as OpHop,
    OpVar as OpVar,
    OpAttr as OpAttr,
    OpCall as OpCall,
    OpIndexed as OpIndexed,
    BinderOrigin as BinderOrigin,
    OpBinder as OpBinder,
    OpExpr as OpExpr,
)
from .types import (
    TypeRef as TypeRef,
    IndexDomain as IndexDomain,
    RevDomain as RevDomain,
)
from .statements import (
    StateBind as StateBind,
    Measure as Measure,
    Snapshot as Snapshot,
    ReturnStmt as ReturnStmt,
    ExprStmt as ExprStmt,
    ForEachStmt as ForEachStmt,
    DynamicQpuStmt as DynamicQpuStmt,
    MatchArm as MatchArm,
    MatchStmt as MatchStmt,
    ResetStmt as ResetStmt,
    Stmt as Stmt,
    Block as Block,
)
from .declarations import (
    Param as Param,
    MainDecl as MainDecl,
    FieldDecl as FieldDecl,
    EnumDecl as EnumDecl,
    StructDecl as StructDecl,
    AssignStmt as AssignStmt,
    ClassDecl as ClassDecl,
    NamespaceDecl as NamespaceDecl,
    InterfaceDecl as InterfaceDecl,
    ImplDecl as ImplDecl,
    FunDecl as FunDecl,
    ModuleInfoDecl as ModuleInfoDecl,
    PackageDecl as PackageDecl,
    ImportDecl as ImportDecl,
    EnumUseDecl as EnumUseDecl,
)
from .scientific import (
    ScientificScopeContract as ScientificScopeContract,
    ScientificScopeDecl as ScientificScopeDecl,
    H1ParameterDecl as H1ParameterDecl,
    H1OperatorDecl as H1OperatorDecl,
    H1BasisDecl as H1BasisDecl,
    H1CoordinateDecl as H1CoordinateDecl,
    H1RealizeDecl as H1RealizeDecl,
    H1Prepare as H1Prepare,
    H1Evolve as H1Evolve,
    H1Observable as H1Observable,
    H1Measure as H1Measure,
    H1Mixture as H1Mixture,
    H1Superposition as H1Superposition,
    H1CoherentControl as H1CoherentControl,
    H1DynamicControl as H1DynamicControl,
    H1TraceOut as H1TraceOut,
    H1Uncompute as H1Uncompute,
    TheoryDecl as TheoryDecl,
    ExperimentDecl as ExperimentDecl,
    DiscretizationDecl as DiscretizationDecl,
    DiscretizationBridgeDecl as DiscretizationBridgeDecl,
)


Expr = Union[
    LitInt,
    LitFloat,
    LitBool,
    LitString,
    Var,
    Coin,
    Dirac,
    KetLit,
    BraLit,
    Vacuum,
    BinOp,
    Call,
    WhenExpr,
    SuperposeExpr,
    Pipe,
    Lambda,
    Attr,
    Hole,
    UnitConvert,
    Inspect,
    TupleExpr,
    BlockExpr,
    ListExpr,
    EvolveExpr,
    TensorExpr,
    UnaryNot,
    MeasureExpr,
    SetPowerDomain,
    KetSumBinder,
    NormExpr,
    SetComprehension,
]


@dataclass
class CompilationUnit:
    package: PackageDecl | None
    imports: list[ImportDecl]
    decls: list[Any]
    main: MainDecl | None
    span: Span
    source_version: str | None = None
    # ADR 0178: optional source lane (experiment|circuit|open); None = default experiment.
    lane: str | None = None


# Cross-family names for runtime annotation resolution.
atoms.Expr = Expr
atoms.IndexDomain = IndexDomain
atoms.OpExpr = OpExpr
atoms.OpVar = OpVar
atoms.RevDomain = RevDomain
atoms.TypeRef = TypeRef
expressions.Expr = Expr
expressions.Span = Span
operators.IndexDomain = IndexDomain
operators.RevDomain = RevDomain
operators.Span = Span
operators.TypeRef = TypeRef
types.OpExpr = OpExpr
types.Span = Span
statements.Expr = Expr
statements.Span = Span
statements.TypeRef = TypeRef
statements.Visibility = Visibility
declarations.Block = Block
declarations.Expr = Expr
declarations.Span = Span
declarations.StateBind = StateBind
declarations.TypeRef = TypeRef
declarations.Visibility = Visibility
scientific.Param = Param
scientific.Span = Span
scientific.TypeRef = TypeRef
