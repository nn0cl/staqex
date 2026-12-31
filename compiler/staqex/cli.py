"""Staqex CLI — run / check / inspect / emit-qasm / repl / migrate (Phase 3–4)."""

from __future__ import annotations

import argparse
import functools
import json
import sys
from pathlib import Path
from typing import TextIO

from .adapters.aws_braket import (
    AwsBraketAdapter,
    BraketCredentialError,
    BraketDependencyError,
    RealAwsBraketClient,
)
from .codegen.openqasm import emit_openqasm3
from .credentials import EnvCredentialAdapter
from .format import format_source
from .ir.dag import lower_source_ast
from .live_submit import submit_live_qpu
from .live_qpu_config import LiveQpuConfigError, load_aws_braket_config
from .migrate_unicode_math import migrate_unicode_math_source
from .pipeline import HARD_CODES, compile_path, compile_source
from .host import run_path as host_run_path, run_source as host_run_source
from .qpu_submit import ProviderJobId
from .runtime.evaluator import Evaluator
from .stdlib.io_ops import format_marginal_table
from .stdlib.prelude import PRELUDE_NAMES
from .cli_arguments import _run_args, _parse_target
from .cli_jobs import _cmd_qpu_job
from .cli_rewrite import (
    _migrate_read_source,
    _migrate_write_source,
    _emit_rewritten_source,
    _check_rewritten_source,
)
from .cli_io import _load_source, _print_diags
from . import (
    cli_interactive as _interactive,
    cli_jobs as _jobs,
    cli_local as _local,
    cli_rewrite as _rewrite,
)


def _compile_args(args: argparse.Namespace):
    """Prefer path-linked compile when a file is given (ADR 0054)."""
    if getattr(args, "expr", None):
        return compile_source(args.expr)
    if getattr(args, "file", None):
        return compile_path(args.file)
    raise SystemExit("provide a file or -e source")


def cmd_run(args: argparse.Namespace) -> int:
    return _local.cmd_run(args, _compile_args=_compile_args, emit_openqasm3=emit_openqasm3)


def cmd_check(args: argparse.Namespace) -> int:
    return _local.cmd_check(args, _compile_args=_compile_args)


def cmd_inspect(args: argparse.Namespace) -> int:
    return _local.cmd_inspect(args, _compile_args=_compile_args)


def cmd_repl(args: argparse.Namespace) -> int:
    return _interactive.cmd_repl(args)


def cmd_dag(args: argparse.Namespace) -> int:
    return _interactive.cmd_dag(args, _compile_args=_compile_args)


def cmd_emit_qasm(args: argparse.Namespace) -> int:
    compiled = _compile_args(args)
    if compiled.unit is None or any(d.get("code") in HARD_CODES for d in compiled.diagnostics):
        _print_diags(compiled.diagnostics)
        return 1
    emitted = emit_openqasm3(
        compiled.unit,
        semantic_ir=compiled.scientific_semantic_ir,
    )
    for n in emitted.notes:
        print(f"// note: {n}", file=sys.stderr)
    if not emitted.ok:
        return 1
    out = emitted.qasm
    if getattr(args, "output", None):
        Path(args.output).write_text(out if out.endswith("\n") else out + "\n", encoding="utf-8")
    else:
        print(out, end="" if out.endswith("\n") else "\n")
    return 0


def _build_live_qpu_adapter(device_arn: str) -> AwsBraketAdapter:
    """LISS-0396: real client + env credentials, both already-shipped
    (ADR 0202/LISS-0194). Never called by this module's own test suite in
    its real (non-mocked) form except to exercise the deliberate
    fail-closed path when amazon-braket-sdk is absent (RealAwsBraketClient
    itself never touches the network on that path).
    """
    return AwsBraketAdapter(
        client=RealAwsBraketClient(),
        device_arn=device_arn,
        credentials=EnvCredentialAdapter(),
    )


def cmd_submit_live_qpu(args: argparse.Namespace) -> int:
    """LISS-0396 (ADR 0203 named CLI follow-up): wires the already-shipped
    `submit_live_qpu` entrypoint to a real `AwsBraketAdapter`. This agent
    never invokes this command against a real device (ADR 0202 Decision
    5) -- it is the human Adjudicator's own terminal, own AWS credentials,
    own explicit invocation.
    """
    return _jobs.cmd_submit_live_qpu(args)


def cmd_migrate(args: argparse.Namespace) -> int:
    """Rewrite Unicode math dual-accept spellings (M-P02–M-P04) via Slice B library."""
    return _rewrite.cmd_migrate(args)


def cmd_format(args: argparse.Namespace) -> int:
    """Emit the current canonical source spelling for formatter-owned slices."""
    return _rewrite.cmd_format(args)


def _add_target(sp: argparse.ArgumentParser) -> None:
    sp.add_argument(
        "-t",
        "--target",
        default="cpu",
        help="cpu | gpu | qpu:<profile> (ADR 0036; source stays portable)",
    )


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="staqex", description="Staqex toolchain (Phase 3–4)")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_src(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("file", nargs="?", help=".sqx source file")
        sp.add_argument("-e", "--eval", dest="expr", help="source string")
        sp.add_argument("--seed", type=int, default=None)

    pr = sub.add_parser("run", help="compile and execute (terminal measure)")
    add_src(pr)
    _add_target(pr)
    pr.add_argument("--emit-qasm", action="store_true", help="print OpenQASM 3 sketch")
    pr.add_argument("-o", "--output", help="write OpenQASM to file (with qpu / --emit-qasm)")
    pr.add_argument(
        "--also-run",
        action="store_true",
        help="with --target qpu, also run cpu Joint after emit",
    )
    pr.add_argument(
        "--data-parallel-workers",
        type=int,
        default=None,
        help="CPU ThreadPool workers for independent Joint worlds "
        "(ADR 0159; env STAQEX_DATA_PARALLEL_WORKERS)",
    )
    pr.set_defaults(func=cmd_run)

    pc = sub.add_parser("check", help="lint Forbidden/Retired + Early Collapse")
    add_src(pc)
    _add_target(pc)
    pc.add_argument("--dag", action="store_true", help="print DAG node count if ok")
    pc.set_defaults(func=cmd_check)

    pi = sub.add_parser("inspect", help="non-destructive joint dump (no sample)")
    add_src(pi)
    pi.add_argument("--dag", action="store_true", help="also print DOT DAG")
    pi.add_argument(
        "--steps", action="store_true", help="print the state after each statement"
    )
    pi.add_argument(
        "--amplitudes",
        action="store_true",
        help="with --steps, also print the amplitude of each assignment",
    )
    _add_target(pi)
    pi.set_defaults(func=cmd_inspect)

    pd = sub.add_parser("dag", help="lower AST to computation DAG IR")
    add_src(pd)
    pd.add_argument("--dot", action="store_true", help="emit Graphviz DOT")
    pd.set_defaults(func=cmd_dag)

    pe = sub.add_parser("emit-qasm", help="lower to OpenQASM 3 sketch (ADR 0036)")
    add_src(pe)
    pe.add_argument("-o", "--output", help="write QASM to file")
    pe.set_defaults(func=cmd_emit_qasm)

    psl = sub.add_parser(
        "submit-live-qpu",
        help="submit compiled QASM3 to a real QPU provider (ADR 0203; real cost)",
    )
    add_src(psl)
    psl.add_argument(
        "--device-arn", required=False, help="provider device identifier; overrides config"
    )
    psl.add_argument("--shots", type=int, default=None, help="default: adapter's own default")
    psl.add_argument("--cost-ceiling-usd", type=float, default=None, help="declared cost ceiling; overrides config")
    psl.add_argument("--config", help="TOML config path (default: $XDG_CONFIG_HOME/staqex/qpu.toml)")
    psl.add_argument(
        "--provider", default="aws-braket", help="only aws-braket is currently available"
    )
    psl.set_defaults(func=cmd_submit_live_qpu)

    def add_qpu_job_parser(name: str, action: str, help_text: str) -> None:
        pj = sub.add_parser(name, help=help_text)
        pj.add_argument("--id", required=True, help="provider opaque job id")
        pj.add_argument(
            "--device-arn",
            required=True,
            help="required to construct the adapter (unused by this operation)",
        )
        pj.add_argument(
            "--provider", default="aws-braket", help="only aws-braket is currently available"
        )
        pj.set_defaults(func=functools.partial(_cmd_qpu_job, action=action))

    add_qpu_job_parser("qpu-job-status", "status", "query a live QPU job's status")
    add_qpu_job_parser("qpu-job-wait", "wait", "wait for a live QPU job's terminal status")
    add_qpu_job_parser("qpu-job-result", "result", "fetch a live QPU job's result")
    add_qpu_job_parser("qpu-job-cancel", "cancel", "cancel a live QPU job")

    prepl = sub.add_parser("repl", help="interactive shell")
    prepl.add_argument("--seed", type=int, default=None)
    prepl.set_defaults(func=cmd_repl)

    pm = sub.add_parser(
        "migrate",
        help="rewrite ASCII Dirac/tensor/adjoint to Unicode (M-P02–M-P04 only)",
    )
    pm.add_argument("path", help=".sqx (or UTF-8 text) source file")
    pm.add_argument(
        "-w",
        "--write",
        action="store_true",
        help="rewrite the file in place",
    )
    pm.add_argument(
        "--check",
        action="store_true",
        help="exit 0 if already migrated; exit 1 if drift",
    )
    pm.add_argument(
        "-o",
        "--output",
        help="write migrated text to PATH (mutually exclusive with --write)",
    )
    pm.set_defaults(func=cmd_migrate)

    pf = sub.add_parser(
        "format",
        help="emit canonical Unicode formatting for formatter-owned slices",
    )
    pf.add_argument("path", help=".sqx (or UTF-8 text) source file")
    pf.add_argument(
        "-w",
        "--write",
        action="store_true",
        help="rewrite the file in place",
    )
    pf.add_argument(
        "--check",
        action="store_true",
        help="exit 0 if already formatted; exit 1 if drift",
    )
    pf.add_argument(
        "-o",
        "--output",
        help="write formatted text to PATH (mutually exclusive with --write)",
    )
    pf.set_defaults(func=cmd_format)

    return p


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in {
        "run",
        "check",
        "inspect",
        "dag",
        "emit-qasm",
        "submit-live-qpu",
        "qpu-job-status",
        "qpu-job-wait",
        "qpu-job-result",
        "qpu-job-cancel",
        "repl",
        "migrate",
        "format",
        "-h",
        "--help",
    }:
        argv = ["run", *argv]
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
