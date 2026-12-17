"""Diagnostic-only bounded AST compatibility path."""
from __future__ import annotations
from typing import Any
from . import dispatch as _dispatch

def lower_ast_compat(unit: Any, *args: Any, **kwargs: Any):
    return _dispatch._from_ast_patterns(unit, *args, **kwargs)
