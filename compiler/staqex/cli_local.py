"""Cli: local."""

from __future__ import annotations
import argparse
import sys
from pathlib import Path
from typing import TextIO
from .ir.dag import lower_source_ast
from .pipeline import HARD_CODES
from .runtime.evaluator import Evaluator
from .stdlib.io_ops import format_marginal_table
from .cli_arguments import _run_args, _parse_target
from .cli_io import _print_diags
from .cli_steps import run_steps


def cmd_run(args: argparse.Namespace, *, _compile_args, emit_openqasm3) -> int:
    family, profile = _parse_target(getattr(args, "target", None))

    if getattr(args, "emit_qasm", False) or family == "qpu":
        compiled = _compile_args(args)
        if compiled.unit is None or any(d.get("code") in HARD_CODES for d in compiled.diagnostics):
            _print_diags(compiled.diagnostics)
            return 1
        topo = "linear"
        if profile and profile.startswith("grid"):
            topo = profile
        elif profile in {"linear", "grid", "grid-2x2", "grid-3x3"}:
            topo = profile
        emitted = emit_openqasm3(
            compiled.unit,
            semantic_ir=compiled.scientific_semantic_ir,
            topology=topo,
            route=True,
        )
        for n in emitted.notes:
            print(f"// note: {n}", file=sys.stderr)
        if not emitted.ok:
            return 1
        text = emitted.qasm if emitted.qasm.endswith("\n") else emitted.qasm + "\n"
        out_path = getattr(args, "output", None)
        if out_path:
            Path(out_path).write_text(text, encoding="utf-8")
            print(f"// wrote {out_path}", file=sys.stderr)
        else:
            print(text, end="")
        if family == "qpu" and profile not in {None, "openqasm3", "linear", "grid", "grid-2x2", "grid-3x3"}:
            print(
                f"// qpu cloud submit reserved (profile={profile}); OpenQASM emitted locally",
                file=sys.stderr,
            )
        if family == "qpu" and not getattr(args, "also_run", False):
            return 0

    if family == "gpu":
        print(
            "gpu target reserved (Phase 4.2); falling back to cpu Joint",
            file=sys.stderr,
        )

    result = _run_args(args, stdout=sys.stdout)
    if result.status != "succeeded":
        _print_diags(list(result.diagnostics))
        return 1
    return 0


def cmd_check(args: argparse.Namespace, *, _compile_args) -> int:
    family, profile = _parse_target(getattr(args, "target", None))
    compiled = _compile_args(args)
    diags = compiled.diagnostics
    # LISS-0199: gate on the same hard-code set as CompileResult.ok.
    hard_diags = [d for d in diags if d.get("code") in HARD_CODES]
    if family == "qpu" and compiled.unit is not None:
        dag = lower_source_ast(compiled.unit)
        coins = sum(1 for k in dag.summary()["kinds"] if k == "coin")
        if coins > 127 and profile and "eagle" in profile:
            print(
                f"TARGET_WARN: estimated logical coins={coins} may exceed profile {profile}",
                file=sys.stderr,
            )
            hard_diags.append(
                {
                    "code": "TARGET_WARN",
                    "message": f"coin-count {coins} vs profile {profile}",
                    "line": "?",
                }
            )

    if not hard_diags and compiled.unit is not None:
        print("ok — no hard compile diagnostics")
        if family != "cpu":
            print(f"target: {family}" + (f":{profile}" if profile else ""))
        if args.dag and compiled.unit is not None:
            dag = lower_source_ast(compiled.unit)
            print(f"dag nodes: {dag.summary()['node_count']}")
        return 0
    for d in hard_diags:
        code = d.get("code")
        msg = d.get("message", "")
        line = d.get("line", "?")
        fix = ""
        if code == "RETIRED_KEYWORD" and d.get("replacement"):
            fix = f"  (fix-it: use `{d['replacement']}`)"
        print(f"{code}:{line}: {msg}{fix}", file=sys.stderr)
    if compiled.unit is None:
        return 1
    return 1 if any(d.get("code") in HARD_CODES for d in hard_diags) else 0


def cmd_inspect(args: argparse.Namespace, *, _compile_args) -> int:
    if _parse_target(args.target)[0] == "qpu":
        print("E_INSPECT_SIMULATOR_ONLY: inspect runs on the simulator", file=sys.stderr)
        return 1
    if args.amplitudes and not args.steps:
        print("E_AMPLITUDES_REQUIRES_STEPS: use --amplitudes with --steps", file=sys.stderr)
        return 1
    compiled = _compile_args(args)
    if compiled.unit is None or any(d.get("code") in HARD_CODES for d in compiled.diagnostics):
        _print_diags(compiled.diagnostics)
        return 1
    unit = compiled.unit
    from .ast_nodes import Measure

    if unit.main is not None:
        unit.main.body.stmts = [s for s in unit.main.body.stmts if not isinstance(s, Measure)]
    if args.steps:
        return run_steps(args, compiled)
    buf: TextIO = sys.stdout
    ev = Evaluator(seed=args.seed, inspect_sink=buf)
    result = ev.run_canonical_unit(
        unit,
        semantic_ir=compiled.scientific_semantic_ir,
        stdout=buf,
    )
    print("--- joint marginals ---")
    for var in result.joint.variables():
        print(format_marginal_table(result.joint.marginal(var), label=var), end="")
    if result.joint.is_vacuum():
        print("(vacuum)")
    if args.dag:
        full = _compile_args(args)
        if full.unit:
            print(lower_source_ast(full.unit).to_dot())
    return 0
