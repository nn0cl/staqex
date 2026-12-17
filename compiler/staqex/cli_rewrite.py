"""Cli: rewrite."""

from __future__ import annotations
import argparse
import sys
from pathlib import Path
from .format import format_source
from .migrate_unicode_math import migrate_unicode_math_source


def _migrate_read_source(path: Path) -> str | None:
    """Read UTF-8 source for migrate; print stderr and return None on failure."""
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"migrate: cannot read {path}: {exc}", file=sys.stderr)
        return None
    except UnicodeDecodeError as exc:
        print(f"migrate: invalid UTF-8 in {path}: {exc}", file=sys.stderr)
        return None


def _migrate_write_source(path: Path, text: str) -> bool:
    """Write UTF-8 text for migrate; print stderr and return False on failure."""
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as exc:
        print(f"migrate: cannot write {path}: {exc}", file=sys.stderr)
        return False
    return True


def _emit_rewritten_source(
    *,
    command: str,
    path: Path,
    rewritten: str,
    write_in_place: bool,
    out_path: str | None,
) -> int:
    """Emit rewritten text to in-place file, -o path, or stdout."""
    if write_in_place and out_path:
        print(f"{command}: --write and -o are mutually exclusive", file=sys.stderr)
        return 1
    if write_in_place:
        return 0 if _migrate_write_source(path, rewritten) else 1
    if out_path:
        return 0 if _migrate_write_source(Path(out_path), rewritten) else 1
    print(rewritten, end="")
    return 0


def _check_rewritten_source(*, command: str, path: Path, original: str, rewritten: str) -> int:
    if rewritten == original:
        return 0
    print(f"{command}: {path} would change under canonical formatting", file=sys.stderr)
    return 1


def cmd_migrate(args: argparse.Namespace) -> int:
    """Rewrite Unicode math dual-accept spellings (M-P02–M-P04) via Slice B library."""
    path = Path(args.path)
    source = _migrate_read_source(path)
    if source is None:
        return 1

    migrated = migrate_unicode_math_source(source)

    if getattr(args, "check", False):
        if migrated == source:
            return 0
        print(f"migrate: {path} would change under Unicode math migration", file=sys.stderr)
        return 1

    return _emit_rewritten_source(
        command="migrate",
        path=path,
        rewritten=migrated,
        write_in_place=bool(getattr(args, "write", False)),
        out_path=getattr(args, "output", None),
    )


def cmd_format(args: argparse.Namespace) -> int:
    """Emit the current canonical source spelling for formatter-owned slices."""
    path = Path(args.path)
    source = _migrate_read_source(path)
    if source is None:
        return 1

    formatted = format_source(source)

    if getattr(args, "check", False):
        return _check_rewritten_source(
            command="format",
            path=path,
            original=source,
            rewritten=formatted,
        )

    return _emit_rewritten_source(
        command="format",
        path=path,
        rewritten=formatted,
        write_in_place=bool(getattr(args, "write", False)),
        out_path=getattr(args, "output", None),
    )
