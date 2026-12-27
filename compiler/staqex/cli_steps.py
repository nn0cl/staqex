"""``inspect --steps``: print the state after each statement (LISS-0104)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, TextIO

from .runtime.evaluation.errors import KernelDiagnosticError, KernelError
from .runtime.evaluator import Evaluator
from .stage_observation_port import StageObservation
from .stdlib.io_ops import format_marginal_table


class StagePrinter:
    def __init__(self, source_lines: list[str], stream: TextIO) -> None:
        self._source_lines = source_lines
        self._stream = stream

    def after_statement(self, observation: StageObservation) -> None:
        source = self._source_lines[observation.line - 1].strip()
        self._stream.write(f"--- line {observation.line}: {source}\n")
        for name, marginal in observation.marginals:
            self._stream.write(format_marginal_table(dict(marginal), label=name))
        for name in observation.mixed_states:
            self._stream.write(f"{name}: mixed state, contents not shown\n")
        if observation.vacuum:
            self._stream.write("(vacuum)\n")


def run_steps(args: Any, compiled: Any) -> int:
    source = Path(args.file).read_text(encoding="utf-8") if args.file else args.expr
    evaluator = Evaluator(
        seed=args.seed,
        inspect_sink=sys.stdout,
        observer=StagePrinter(source.splitlines(), sys.stdout),
    )
    try:
        evaluator.run_canonical_unit(
            compiled.unit,
            semantic_ir=compiled.scientific_semantic_ir,
            stdout=sys.stdout,
        )
    except KernelError as exc:
        code = exc.code if isinstance(exc, KernelDiagnosticError) else "RUNTIME_ERROR"
        print(f"{code}: {exc}", file=sys.stderr)
        return 1
    return 0
