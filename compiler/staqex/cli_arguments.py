"""Cli: arguments."""

from __future__ import annotations
import argparse
import sys
from typing import TextIO
from .host import run_path as host_run_path, run_source as host_run_source


def _run_args(args: argparse.Namespace, *, stdout: TextIO | None = None):
    seed = getattr(args, "seed", None)
    out = stdout if stdout is not None else sys.stdout
    workers = getattr(args, "data_parallel_workers", None)
    if workers is None:
        import os

        raw = os.environ.get("STAQEX_DATA_PARALLEL_WORKERS")
        workers = int(raw) if raw else 1
    settings = {
        "target": getattr(args, "target", "cpu"),
        "seed": seed,
        "data_parallel_workers": int(workers),
    }
    if getattr(args, "expr", None):
        return host_run_source(args.expr, settings=settings, stdout=out)
    if getattr(args, "file", None):
        return host_run_path(args.file, settings=settings, stdout=out)
    raise SystemExit("provide a file or -e source")


def _parse_target(raw: str | None) -> tuple[str, str | None]:
    """Return (family, profile) e.g. ('cpu', None), ('qpu', 'openqasm3')."""
    if raw is None or raw == "":
        return "cpu", None
    t = raw.strip().lower()
    if t in {"cpu", "local", "sim", "simulator"}:
        return "cpu", None
    if t in {"gpu", "cuda"}:
        return "gpu", None
    if t.startswith("qpu:"):
        return "qpu", t.split(":", 1)[1] or "openqasm3"
    if t == "qpu":
        return "qpu", "openqasm3"
    raise SystemExit(f"unknown --target {raw!r} (use cpu|gpu|qpu:openqasm3|qpu:<profile>)")
