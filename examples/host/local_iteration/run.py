"""Sweep an angle and estimate where its terminal Z expectation reaches 0.5."""

from argparse import ArgumentParser
import json
from math import pi
from pathlib import Path

from compiler.staqex.workflow import run_local_iteration


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=(17, 41, 103), default=17)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--stop-after-trials", type=int)
    args = parser.parse_args()
    source = Path(__file__).with_name("rotation.sqx").read_text(encoding="utf-8")
    result = run_local_iteration(
        source=source, parameter="theta", observable="z",
        angles=(0, pi / 4, pi / 2, 3 * pi / 4, pi), seed=args.seed,
        shots=4096, max_iterations=8, max_shots=53248, target=0.5,
        tolerance=0.12, comparison_count=39, checkpoint=args.checkpoint,
        resume=args.resume, stop_after_trials=args.stop_after_trials,
    )
    print(json.dumps(result, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
