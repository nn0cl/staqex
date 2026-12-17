"""Cli: io."""

from __future__ import annotations
import argparse
import sys
from pathlib import Path


def _load_source(args: argparse.Namespace) -> str:
    if getattr(args, "expr", None):
        return args.expr
    if getattr(args, "file", None):
        return Path(args.file).read_text(encoding="utf-8")
    raise SystemExit("provide a file or -e source")


def _print_diags(diags: list) -> None:
    for d in diags:
        print(f"{d.get('code')}: {d.get('message')}", file=sys.stderr)
