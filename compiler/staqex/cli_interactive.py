"""Cli: interactive."""

from __future__ import annotations
import argparse
import sys
from .ir.dag import lower_source_ast
from .host import run_source as host_run_source
from .stdlib.prelude import PRELUDE_NAMES
from .cli_io import _print_diags


def cmd_repl(args: argparse.Namespace) -> int:
    print("Staqex REPL — enter statements; blank line runs; :quit to exit")
    print(f"Prelude: {', '.join(sorted(PRELUDE_NAMES))}")
    buf: list[str] = []
    seed = args.seed
    while True:
        try:
            line = input("staqex> " if not buf else "...   ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if line.strip() in {":quit", ":exit", ":q"}:
            return 0
        if line.strip() == ":clear":
            buf.clear()
            continue
        if line.strip() == "" and buf:
            source = "\n".join(buf) + "\n"
            buf.clear()
            if "Measure" not in source:
                last = None
                for ln in source.splitlines():
                    s = ln.strip()
                    if s.startswith("State "):
                        last = s.split("=")[0].replace("State", "").strip()
                if last:
                    source = source + f"Measure {last}\n"
            result = host_run_source(
                source,
                settings={"target": "local", "seed": seed},
                stdout=sys.stdout,
            )
            if result.status != "succeeded":
                _print_diags(list(result.diagnostics))
            continue
        buf.append(line)


def cmd_dag(args: argparse.Namespace, *, _compile_args) -> int:
    compiled = _compile_args(args)
    if compiled.unit is None:
        _print_diags(compiled.diagnostics)
        return 1
    dag = lower_source_ast(compiled.unit)
    if args.dot:
        print(dag.to_dot(), end="")
    else:
        print(dag.summary())
    return 0
