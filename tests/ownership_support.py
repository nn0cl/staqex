"""Name-based module ownership checks on the live tree (ADR 0230)."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def parse(path, root=ROOT):
    return ast.parse((Path(root) / path).read_bytes())


def top_level_names(path, root=ROOT):
    """Every top-level function and class name, keeping duplicates."""
    return [node.name for node in parse(path, root).body if isinstance(node, DEFINITIONS)]


def method_names(path, class_name, root=ROOT):
    """Every method name of one top-level class, keeping duplicates."""
    cls, = [node for node in parse(path, root).body
            if isinstance(node, ast.ClassDef) and node.name == class_name]
    return [node.name for node in cls.body if isinstance(node, DEFINITIONS)]
