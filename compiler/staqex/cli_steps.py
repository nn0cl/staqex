"""``inspect --steps``: print the state after each statement (LISS-0104)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, TextIO

from .runtime.evaluation.errors import KernelDiagnosticError, KernelError
from .runtime.evaluator import Evaluator
from .stage_observation_port import (
    AmplitudesWithheld,
    AmplitudeTable,
    StageObservation,
)
from .stdlib.io_ops import format_marginal_table

_WITHHELD = {
    AmplitudesWithheld.ENVIRONMENT: (
        "a discarded coordinate was entangled with the rest"
    ),
    AmplitudesWithheld.UNLISTED_VALUE: (
        "rows differ only in a value that is not listed"
    ),
}


class StagePrinter:
    def __init__(
        self, source_lines: list[str], stream: TextIO, *, amplitudes: bool = False
    ) -> None:
        self._source_lines = source_lines
        self._stream = stream
        self._amplitudes = amplitudes

    def after_statement(self, observation: StageObservation) -> None:
        source = self._source_lines[observation.line - 1].strip()
        self._stream.write(f"--- line {observation.line}: {source}\n")
        for name, marginal in observation.marginals:
            self._stream.write(format_marginal_table(dict(marginal), label=name))
        for name in observation.mixed_states:
            self._stream.write(f"{name}: mixed state, contents not shown\n")
        if observation.vacuum:
            self._stream.write("(vacuum)\n")
        if self._amplitudes:
            self._write_amplitudes(observation)

    def _write_amplitudes(self, observation: StageObservation) -> None:
        reason = observation.amplitudes_withheld
        if reason is not None:
            self._stream.write(f"amplitudes not shown: {_WITHHELD[reason]}\n")
        elif observation.amplitudes is not None:
            self._stream.write(_format_amplitudes(observation.amplitudes))


def _format_amplitudes(table: AmplitudeTable) -> str:
    factors = [f"path_phase({name})" for name in table.factor_names]
    lines = ["# amplitudes", "\t".join([*table.names, "amplitude", "mass", *factors])]
    for row in table.rows:
        cells = [str(value) for value in row.values]
        cells.append(_format_complex(row.amplitude))
        cells.append(f"{abs(row.amplitude) ** 2:.6f}")
        cells.extend(_format_complex(factor) for factor in row.factors)
        lines.append("\t".join(cells))
    return "\n".join(lines) + "\n"


def _format_complex(value: complex) -> str:
    # Adding 0.0 turns a rounded -0.0 into 0.0.
    real, imag = (round(part, 6) + 0.0 for part in (value.real, value.imag))
    return f"{real:+.6f}{imag:+.6f}i"


def run_steps(args: Any, compiled: Any) -> int:
    source = Path(args.file).read_text(encoding="utf-8") if args.file else args.expr
    evaluator = Evaluator(
        seed=args.seed,
        inspect_sink=sys.stdout,
        observer=StagePrinter(
            source.splitlines(), sys.stdout, amplitudes=args.amplitudes
        ),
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
